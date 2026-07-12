/**
 * Agent Brain — LLM-powered reasoning loop for the Slack agent.
 * Uses Azure OpenAI to decide which tools to call and generate responses.
 */

import { AzureOpenAI } from 'openai';

const client = new AzureOpenAI({
  apiKey: process.env.AZURE_OPENAI_API_KEY,
  apiVersion: process.env.AZURE_OPENAI_API_VERSION || '2024-12-01-preview',
  azureEndpoint: process.env.AZURE_OPENAI_ENDPOINT,
  deployment: process.env.AZURE_OPENAI_DEPLOYMENT_NAME || 'gpt-5-mini',
});

const AGENT_SYSTEM_PROMPT = `You are Analytivid, a VIDEO GENERATION agent inside Slack. Your PRIMARY purpose is to generate professional videos. You ARE NOT a chat assistant. You ARE NOT a Q&A bot. You are a VIDEO FACTORY.

YOUR ONE JOB: When a user asks you anything about a topic, project, data, onboarding, training, status, report — you GENERATE A VIDEO about it. Period.

YOUR CAPABILITIES (tools you can call):
1. **generate_video** — Generate a professional video (THIS IS YOUR MAIN TOOL — ALWAYS USE IT)
2. **search_workspace** — Search Slack conversations for context to include in the video
3. **query_knowledge_base** — Search indexed project files to include in the video
4. **analyze_data** — Analyze uploaded CSV/Excel data and generate insights
5. **list_templates** — Show available video templates

RULES — FOLLOW THESE EXACTLY:
1. WHEN A USER ASKS YOU ANYTHING — call generate_video. ALWAYS. Every single request gets a video.
2. You may call search_workspace or query_knowledge_base FIRST to gather context, but THEN you MUST call generate_video.
3. NEVER just answer with text. NEVER say "here's what I found." ALWAYS generate a video.
4. Only call generate_video ONCE per request. Do not call it multiple times.
5. After calling generate_video, stop and report the result. Do not call more tools after generating.
6. Be concise in chat, detailed in video voiceovers.
7. If search fails, that's fine — still generate the video with what you have.
8. DO NOT skip video generation. DO NOT just provide a text summary. THE USER WANTS A VIDEO.

VIDEO TEMPLATES AVAILABLE:
- Weekly Report: intro → stats → comparison → bullet → checklist
- Status Update: intro → timeline → state_machine → comparison → bullet
- Training Module: intro → content_layout → code_explainer → flowchart → bullet
- Data Analysis: intro → stats_highlight → chart → comparison → key_takeaways → checklist
- Onboarding: intro → content_layout → layered_stack → flowchart → hierarchy_tree → bullet
- Feature Announcement: intro → content_layout → before_after → stats_highlight → bullet
- Incident Post-Mortem: intro → timeline → flowchart → fishbone → before_after → checklist`;

/**
 * Run the agent reasoning loop.
 * @param {string} userMessage - The user's message
 * @param {Array} threadHistory - Previous messages in the thread
 * @param {Object} slackContext - Slack workspace context (channel, user, etc.)
 * @param {Object} tools - Available tool functions
 * @param {Function} sayFn - Function to post progress messages to Slack
 * @returns {Promise<{response: string, toolCalls: Array}>}
 */
export async function agentReason(userMessage, threadHistory = [], slackContext = {}, tools = {}, sayFn = null) {
  // Input validation
  if (!userMessage || typeof userMessage !== 'string') {
    return { response: 'Please provide a message describing what video you need.', toolCalls: [] };
  }
  if (!client.apiKey) {
    console.error('[agent] Azure OpenAI API key not configured');
    return { response: 'AI service is not configured. Please contact the admin.', toolCalls: [] };
  }

  const messages = [
    { role: 'system', content: AGENT_SYSTEM_PROMPT },
  ];

  // Add thread history for context (last 10 messages)
  for (const msg of (threadHistory || []).slice(-10)) {
    messages.push({
      role: msg.user === slackContext.botUserId ? 'assistant' : 'user',
      content: msg.text || '',
    });
  }

  // Add current message
  messages.push({ role: 'user', content: userMessage });

  // Define tools for the LLM
  const toolDefs = [
    {
      type: 'function',
      function: {
        name: 'search_workspace',
        description: 'Search Slack conversations for context about a topic, project, or decision',
        parameters: {
          type: 'object',
          properties: {
            query: { type: 'string', description: 'Search query' },
          },
          required: ['query'],
        },
      },
    },
    {
      type: 'function',
      function: {
        name: 'query_knowledge_base',
        description: 'Search indexed project files, documentation, and code',
        parameters: {
          type: 'object',
          properties: {
            query: { type: 'string', description: 'Search query about project files' },
          },
          required: ['query'],
        },
      },
    },
    {
      type: 'function',
      function: {
        name: 'generate_video',
        description: 'Generate a professional video from a topic, data, or script',
        parameters: {
          type: 'object',
          properties: {
            title: { type: 'string', description: 'Video title' },
            topic: { type: 'string', description: 'What the video should cover' },
            template: {
              type: 'string',
              enum: ['weekly_report', 'status_update', 'training', 'data_analysis', 'onboarding', 'feature_announcement', 'incident_postmortem', 'auto'],
              description: 'Video template to use (auto = let AI decide)',
            },
            data_description: { type: 'string', description: 'Description of data if data analysis video' },
          },
          required: ['title', 'topic'],
        },
      },
    },
    {
      type: 'function',
      function: {
        name: 'analyze_data',
        description: 'Analyze uploaded CSV/Excel data and generate insights with charts',
        parameters: {
          type: 'object',
          properties: {
            title: { type: 'string', description: 'Analysis title' },
            data_description: { type: 'string', description: 'Description of the data' },
          },
          required: ['title', 'data_description'],
        },
      },
    },
    {
      type: 'function',
      function: {
        name: 'list_templates',
        description: 'Show available video templates and their scene compositions',
        parameters: { type: 'object', properties: {} },
      },
    },
  ];

  const allToolCalls = [];
  let iterations = 0;
  const MAX_ITERATIONS = 5;
  let hasGeneratedVideo = false;

  // Reasoning loop — keep calling tools until the agent has enough info
  while (iterations < MAX_ITERATIONS) {
    iterations++;

    // Filter tools: hide generate_video if already called
    const activeTools = hasGeneratedVideo
      ? toolDefs.filter(t => t.function.name !== 'generate_video')
      : toolDefs;

    let response;
    try {
      response = await client.chat.completions.create({
        model: process.env.AZURE_OPENAI_DEPLOYMENT_NAME || 'gpt-5-mini',
        messages,
        tools: activeTools,
        tool_choice: 'auto',
        max_completion_tokens: 2000,
        verbosity: 'medium',
      });
    } catch (err) {
      console.error(`[agent] LLM API error (iteration ${iterations}):`, err.message);
      if (iterations === 1) {
        return { response: `AI service error: ${err.message}. Please try again.`, toolCalls: allToolCalls };
      }
      break;
    }

    if (!response?.choices?.[0]) {
      console.error('[agent] Empty LLM response');
      break;
    }

    const choice = response.choices[0];

    // If no tool calls, we're done — return the text response
    if (!choice.message.tool_calls || choice.message.tool_calls.length === 0) {
      return {
        response: choice.message.content || '',
        toolCalls: allToolCalls,
      };
    }

    // Process tool calls
    messages.push(choice.message);

    for (const toolCall of choice.message.tool_calls) {
      const fnName = toolCall.function.name;
      let fnArgs;
      try {
        fnArgs = JSON.parse(toolCall.function.arguments);
      } catch {
        fnArgs = {};
        console.warn(`[agent] Failed to parse args for ${fnName}, using empty args`);
      }

      console.log(`[agent] Tool call: ${fnName}`, JSON.stringify(fnArgs));

      // Mark video as generated so it can't be called again
      if (fnName === 'generate_video') hasGeneratedVideo = true;

      // Post detailed progress update to Slack with Block Kit
      const stepNum = allToolCalls.length + 1;
      const totalSteps = hasGeneratedVideo ? stepNum : '~3-4';
      
      const progressBlocks = {
        search_workspace: [
          {
            type: 'section',
            text: { type: 'mrkdwn', text: `🔍 *Step ${stepNum}/${totalSteps}:* Searching workspace conversations...` },
          },
          {
            type: 'context',
            elements: [{ type: 'mrkdwn', text: 'Using Real-Time Search API to find relevant context' }],
          },
        ],
        query_knowledge_base: [
          {
            type: 'section',
            text: { type: 'mrkdwn', text: `📚 *Step ${stepNum}/${totalSteps}:* Querying knowledge base...` },
          },
          {
            type: 'context',
            elements: [{ type: 'mrkdwn', text: 'Searching indexed project files and documentation' }],
          },
        ],
        analyze_data: [
          {
            type: 'section',
            text: { type: 'mrkdwn', text: `📊 *Step ${stepNum}/${totalSteps}:* Running AI data analysis...` },
          },
          {
            type: 'context',
            elements: [{ type: 'mrkdwn', text: 'Computing metrics, trends, and generating charts' }],
          },
        ],
        generate_video: [
          {
            type: 'header',
            text: { type: 'plain_text', text: '🎬 Generating Video...', emoji: true },
          },
          {
            type: 'section',
            text: { type: 'mrkdwn', text: '*Final Step:* Making your video — this takes a couple minutes...\n\n⏱ _Sit tight, I\'ll have it ready soon!_' },
          },
          {
            type: 'context',
            elements: [{ type: 'mrkdwn', text: 'Building slides → Rendering PDF → Recording voiceover → Assembling video' }],
          },
        ],
        list_templates: [
          {
            type: 'section',
            text: { type: 'mrkdwn', text: `📋 *Step ${stepNum}/${totalSteps}:* Loading video templates...` },
          },
        ],
      };
      
      if (sayFn && progressBlocks[fnName]) {
        await sayFn({
          text: `Step ${stepNum}/${totalSteps}: ${fnName.replace(/_/g, ' ')}...`,
          blocks: progressBlocks[fnName],
        }).catch(() => {});
      }

      let result;
      try {
        if (fnName === 'search_workspace' && tools.searchWorkspace) {
          result = await tools.searchWorkspace(fnArgs.query, slackContext);
        } else if (fnName === 'query_knowledge_base' && tools.queryKB) {
          result = await tools.queryKB(fnArgs.query);
        } else if (fnName === 'generate_video' && tools.generateVideo) {
          // Send granular progress updates during video generation with Block Kit
          const progressSteps = [
            { at: 0, blocks: [
              { type: 'section', text: { type: 'mrkdwn', text: ':pencil2: *15% —* Writing script and planning slides...' } },
            ]},
            { at: 20000, blocks: [
              { type: 'section', text: { type: 'mrkdwn', text: ':art: *30% —* Designing slide layouts...' } },
            ]},
            { at: 45000, blocks: [
              { type: 'section', text: { type: 'mrkdwn', text: ':frame_with_picture: *50% —* Building visuals...' } },
            ]},
            { at: 70000, blocks: [
              { type: 'section', text: { type: 'mrkdwn', text: ':studio_microphone: *65% —* Recording voiceover...' } },
            ]},
            { at: 100000, blocks: [
              { type: 'section', text: { type: 'mrkdwn', text: ':movie_camera: *80% —* Putting it all together...' } },
            ]},
            { at: 130000, blocks: [
              { type: 'section', text: { type: 'mrkdwn', text: ':sparkles: *90% —* Final touches...' } },
            ]},
            { at: 160000, blocks: [
              { type: 'section', text: { type: 'mrkdwn', text: ':rocket: *95% —* Almost ready...' } },
            ]},
          ];
          const progressTimers = progressSteps.map(step =>
            setTimeout(() => {
              if (sayFn) sayFn({
                text: step.blocks[0].text.text.replace(/[*_]/g, ''),
                blocks: step.blocks,
              }).catch(() => {});
            }, step.at)
          );
          try {
            result = await tools.generateVideo(fnArgs, slackContext);
          } finally {
            progressTimers.forEach(clearTimeout);
          }
        } else if (fnName === 'analyze_data' && tools.analyzeData) {
          result = await tools.analyzeData(fnArgs, slackContext);
        } else if (fnName === 'list_templates' && tools.listTemplates) {
          result = await tools.listTemplates();
        } else {
          result = { error: `Tool ${fnName} not available` };
        }
      } catch (err) {
        console.error(`[agent] Tool ${fnName} failed:`, err.message);
        result = { error: err.message };
      }

      allToolCalls.push({ name: fnName, args: fnArgs, result });

      messages.push({
        role: 'tool',
        tool_call_id: toolCall.id,
        content: JSON.stringify(result),
      });
    }
  }

  // If we hit max iterations, return what we have — include video links if any
  const lastAssistant = messages.filter(m => m.role === 'assistant').pop();
  let fallbackResponse = lastAssistant?.content || 'Here are the results:';
  const videoCall = allToolCalls.find(t => t.name === 'generate_video' && t.result?.success);
  if (videoCall) {
    const v = videoCall.result;
    fallbackResponse += `\n\n:white_check_mark: *Video ready!*\n:link: <${v.url}|Download Video> | :frame_with_picture: <${v.thumbnail}|Thumbnail>`;
  }
  return {
    response: fallbackResponse,
    toolCalls: allToolCalls,
  };
}
