/**
 * Agent Tools — wraps MCP tools + Real-Time Search API for the agent brain.
 * Each tool returns structured results the LLM can reason about.
 */

import { spawn } from 'child_process';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __dirname = dirname(fileURLToPath(import.meta.url));
const RUN_PY = join(__dirname, 'videogen', 'run.py');
const RAG_CLI_PY = join(__dirname, 'videogen', 'rag_cli.py');
const PUBLIC_HOST = process.env.PUBLIC_HOST || 'http://40.121.34.142:3000';

function callPython(scriptPath, args) {
  return new Promise((resolve, reject) => {
    const pythonCmd = '/home/azureuser/slackhack-venv/bin/python3';
    const proc = spawn(pythonCmd, [scriptPath], { stdio: ['pipe', 'pipe', 'pipe'] });
    let stdout = '', stderr = '';
    proc.stdout.on('data', (chunk) => { stdout += chunk; });
    proc.stderr.on('data', (chunk) => { stderr += chunk; });
    proc.on('close', (code) => {
      if (code !== 0) { reject(new Error(stderr.trim() || `Python exited with code ${code}`)); return; }
      try { resolve(JSON.parse(stdout)); }
      catch { reject(new Error(`Failed to parse: ${stdout.substring(0, 500)}`)); }
    });
    proc.on('error', reject);
    proc.stdin.write(JSON.stringify(args));
    proc.stdin.end();
  });
}

/**
 * Search workspace conversations via Slack Real-Time Search API.
 * Uses the assistant.search.context endpoint — the official RTS API.
 * Returns permission-aware results from conversations the bot/user can access.
 */
async function searchWorkspace(query, slackContext) {
  const { client, channel } = slackContext;
  if (!client) {
    return { results: [], note: 'Slack client not available' };
  }

  try {
    // Call the Real-Time Search API: assistant.search.context
    // This is the official RTS endpoint — direct Web API call with bot token
    const botToken = process.env.SLACK_BOT_TOKEN;
    const apiUrl = 'https://slack.com/api/assistant.search.context';
    
    // Build query params - RTS API expects query and count
    const params = new URLSearchParams({ 
      query, 
      count: '10',
    });

    console.log(`[agent-tools] RTS API call: ${apiUrl}?${params.toString()}`);
    
    const rtsResp = await fetch(`${apiUrl}?${params}`, {
      headers: { 
        Authorization: `Bearer ${botToken}`,
        'Content-Type': 'application/json',
      },
    }).then(r => r.json()).catch(err => {
      console.log(`[agent-tools] RTS API fetch error: ${err.message}`);
      return null;
    });

    console.log(`[agent-tools] RTS response:`, JSON.stringify(rtsResp).substring(0, 500));

    if (rtsResp && rtsResp.ok && rtsResp.messages && rtsResp.messages.length > 0) {
      return {
        results: rtsResp.messages.map(m => ({
          text: (m.text || '').substring(0, 400),
          user: m.user || m.username,
          channel: m.channel_id,
          timestamp: m.ts,
          permalink: m.permalink,
          context: m.context || '',
        })),
        count: rtsResp.messages.length,
        source: 'rts_api',
      };
    }
    
    // If RTS returned ok but no messages, try with simpler query
    if (rtsResp && rtsResp.ok && (!rtsResp.messages || rtsResp.messages.length === 0)) {
      console.log('[agent-tools] RTS returned no messages, trying simpler query');
      const simpleParams = new URLSearchParams({ query: query.split(' ')[0], count: '5' });
      const retryResp = await fetch(`${apiUrl}?${simpleParams}`, {
        headers: { Authorization: `Bearer ${botToken}` },
      }).then(r => r.json()).catch(() => null);
      
      if (retryResp && retryResp.ok && retryResp.messages && retryResp.messages.length > 0) {
        return {
          results: retryResp.messages.map(m => ({
            text: (m.text || '').substring(0, 400),
            user: m.user || m.username,
            channel: m.channel_id,
            timestamp: m.ts,
            permalink: m.permalink,
            context: m.context || '',
          })),
          count: retryResp.messages.length,
          source: 'rts_api_retry',
        };
      }
    }

    // Fallback: Use conversations.history to search recent messages
    // This works with bot tokens and searches channels the bot is in
    console.log('[agent-tools] RTS API unavailable, using conversations.history fallback');
    try {
      // Get list of channels the bot is in
      const channelsResp = await client.users.conversations({
        token: botToken,
        types: 'public_channel,private_channel',
        exclude_archived: true,
        limit: 100,
      });
      
      if (!channelsResp.ok) {
        console.log(`[agent-tools] Failed to get channels: ${channelsResp.error}`);
        return { results: [], count: 0, note: 'Channel list unavailable' };
      }
      
      const channels = channelsResp.channels || [];
      const searchTerms = query.toLowerCase().split(/\s+/).filter(t => t.length > 2);
      
      // Search recent messages in each channel
      const allResults = [];
      const maxChannels = 10; // Limit to avoid rate limits
      
      for (const ch of channels.slice(0, maxChannels)) {
        try {
          const historyResp = await client.conversations.history({
            token: botToken,
            channel: ch.id,
            limit: 50,
          });
          
          if (!historyResp.ok || !historyResp.messages) continue;
          
          // Filter messages that match search terms
          for (const msg of historyResp.messages) {
            const text = (msg.text || '').toLowerCase();
            const matchesSearch = searchTerms.some(term => text.includes(term));
            
            if (matchesSearch && msg.text && msg.text.length > 10) {
              allResults.push({
                text: msg.text.substring(0, 400),
                user: msg.user,
                channel: ch.name,
                timestamp: msg.ts,
                permalink: `https://slack.com/archives/${ch.id}/p${msg.ts.replace('.', '')}`,
              });
            }
          }
        } catch (err) {
          // Skip channels we can't access
          continue;
        }
      }
      
      // Sort by relevance (number of matching terms) and recency
      allResults.sort((a, b) => {
        const aMatches = searchTerms.filter(t => a.text.toLowerCase().includes(t)).length;
        const bMatches = searchTerms.filter(t => b.text.toLowerCase().includes(t)).length;
        return bMatches - aMatches;
      });
      
      if (allResults.length > 0) {
        return {
          results: allResults.slice(0, 5),
          count: allResults.length,
          source: 'conversations_fallback',
          note: `Found ${allResults.length} messages across ${channels.length} channels`,
        };
      }
    } catch (err) {
      console.log(`[agent-tools] Conversations fallback failed: ${err.message}`);
    }

    return { results: [], count: 0, note: 'Search unavailable - try query_knowledge_base for file context' };
  } catch (err) {
    console.error('[agent-tools] Workspace search failed:', err.message);
    return { results: [], error: err.message, note: 'Search failed - continuing without workspace context' };
  }
}

/**
 * Query the RAG knowledge base for project context.
 */
async function queryKB(query) {
  try {
    const result = await callPython(RAG_CLI_PY, {
      action: 'rag_query',
      query,
      n_results: 3,
    });
    return {
      results: (result.results || []).map(r => ({
        source: r.source,
        text: r.text?.substring(0, 500),
        relevance: r.relevance,
      })),
      count: result.count || 0,
    };
  } catch (err) {
    return { results: [], error: err.message };
  }
}

/**
 * Generate a video via the MCP pipeline.
 */
async function generateVideo(args, slackContext) {
  const { title, topic, template, data_description } = args;

  // Map template names to actions
  const actionMap = {
    weekly_report: 'generate_onboarding_video',
    status_update: 'generate_onboarding_video',
    training: 'generate_onboarding_video',
    data_analysis: 'generate_data_video',
    onboarding: 'generate_onboarding_video',
    feature_announcement: 'generate_onboarding_video',
    incident_postmortem: 'generate_onboarding_video',
    auto: 'generate_onboarding_video',
  };

  const action = template === 'data_analysis' ? 'generate_data_video' : 'generate_onboarding_video';

  try {
    const result = await callPython(RUN_PY, {
      action,
      title,
      script: topic,
      data_description: data_description || topic,
      style: 'professional',
      public_host: PUBLIC_HOST,
    });

    return {
      success: result.success,
      id: result.id,
      title: result.title,
      url: result.url,
      thumbnail: result.thumbnail,
      status: result.status,
      error: result.error,
    };
  } catch (err) {
    return { success: false, error: err.message };
  }
}

/**
 * Analyze data using the two-stage pipeline.
 */
async function analyzeData(args, slackContext) {
  const { title, data_description } = args;
  try {
    const result = await callPython(RUN_PY, {
      action: 'generate_data_video',
      title,
      data_description,
      chart_type: 'auto',
      public_host: PUBLIC_HOST,
    });

    return {
      success: result.success,
      id: result.id,
      url: result.url,
      thumbnail: result.thumbnail,
      status: result.status,
      error: result.error,
    };
  } catch (err) {
    return { success: false, error: err.message };
  }
}

/**
 * List available video templates.
 */
async function listTemplates() {
  return {
    templates: [
      { name: 'weekly_report', scenes: ['intro', 'stats_highlight', 'comparison', 'bullet', 'checklist'], description: 'Weekly team metrics and priorities' },
      { name: 'status_update', scenes: ['intro', 'timeline', 'state_machine', 'comparison', 'bullet'], description: 'Project status with milestones' },
      { name: 'training', scenes: ['intro', 'content_layout', 'code_explainer', 'flowchart', 'bullet'], description: 'Technical training module' },
      { name: 'data_analysis', scenes: ['intro', 'stats_highlight', 'chart', 'comparison', 'key_takeaways', 'checklist'], description: 'Data-driven insights video' },
      { name: 'onboarding', scenes: ['intro', 'content_layout', 'layered_stack', 'flowchart', 'hierarchy_tree', 'bullet'], description: 'New hire onboarding' },
      { name: 'feature_announcement', scenes: ['intro', 'content_layout', 'before_after', 'stats_highlight', 'bullet'], description: 'Product feature launch' },
      { name: 'incident_postmortem', scenes: ['intro', 'timeline', 'flowchart', 'fishbone', 'before_after', 'checklist'], description: 'Incident review and prevention' },
    ],
    total: 72,
    note: '72 scene types available for custom compositions',
  };
}

export { searchWorkspace, queryKB, generateVideo, analyzeData, listTemplates };
