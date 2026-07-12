import 'dotenv/config';
import { App, ExpressReceiver } from '@slack/bolt';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { CallToolResultSchema } from '@modelcontextprotocol/sdk/types.js';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import XLSX from 'xlsx';
import express from 'express';
import jwt from 'jsonwebtoken';
import jwksClient from 'jwks-rsa';

// Agent modules
import { agentReason } from './agent-brain.js';
import { searchWorkspace, queryKB, generateVideo, analyzeData, listTemplates } from './agent-tools.js';
import { trackUsage, getUsageStats } from './usage-tracker.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const VIDEOS_DIR = join(__dirname, 'videogen', 'output');
const THUMBS_DIR = join(__dirname, 'videogen', 'thumbnails');
const PUBLIC_HOST = process.env.PUBLIC_HOST || 'http://40.121.34.142:3000';

const receiver = new ExpressReceiver({
  signingSecret: process.env.SLACK_SIGNING_SECRET,
  endpoints: '/slack/events',
  logLevel: 'debug',
});

// Azure AD auth middleware for video/thumbnail endpoints
const AZURE_TENANT_ID = process.env.AZURE_TENANT_ID || '';
const AZURE_CLIENT_ID = process.env.AZURE_CLIENT_ID || '';

let azureJwksClient = null;
if (AZURE_TENANT_ID) {
  azureJwksClient = jwksClient({
    jwksUri: `https://login.microsoftonline.com/${AZURE_TENANT_ID}/discovery/v2.0/keys`,
  });
}

async function azureAuth(req, res, next) {
  if (!AZURE_TENANT_ID || process.env.NODE_ENV === 'development') {
    return next();
  }
  const authHeader = req.headers.authorization;
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return res.status(401).json({ error: 'Missing Azure AD Bearer token' });
  }
  const token = authHeader.split(' ')[1];
  try {
    const decoded = await new Promise((resolve, reject) => {
      jwt.verify(token, (header, callback) => {
        azureJwksClient.getSigningKey(header.kid, (err, key) => {
          if (err) return callback(err);
          callback(null, key.getPublicKey());
        });
      }, {
        issuer: `https://login.microsoftonline.com/${AZURE_TENANT_ID}/v2.0`,
        audience: AZURE_CLIENT_ID,
      }, (err, decoded) => {
        if (err) reject(err);
        else resolve(decoded);
      });
    });
    req.user = decoded;
    next();
  } catch {
    return res.status(401).json({ error: 'Invalid or expired Azure AD token' });
  }
}

receiver.app.use('/videos', azureAuth, express.static(VIDEOS_DIR));
receiver.app.use('/thumbnails', azureAuth, express.static(THUMBS_DIR));

const app = new App({ receiver, token: process.env.SLACK_BOT_TOKEN });

// ========== MCP CLIENT ==========
let mcpClient;

async function connectMCP() {
  const transport = new StdioClientTransport({
    command: 'node',
    args: [join(__dirname, 'mcp-server.js')],
  });
  mcpClient = new Client({ name: 'analytivid-slack', version: '1.0.0' });
  await mcpClient.connect(transport);
}

async function callMCP(tool, args) {
  if (!mcpClient) await connectMCP();
  const result = await mcpClient.request(
    { method: 'tools/call', params: { name: tool, arguments: { ...args, public_host: PUBLIC_HOST } } },
    CallToolResultSchema
  );
  return JSON.parse(result.content[0].text);
}

// ========== AGENT: Thread State Management ==========
const threadStates = new Map(); // thread_ts → { messages: [], generating: false }

function getThreadState(threadTs) {
  if (!threadStates.has(threadTs)) {
    threadStates.set(threadTs, { messages: [], generating: false });
  }
  return threadStates.get(threadTs);
}

// ========== ONBOARDING: Home Tab ==========
app.event('app_home_opened', async ({ event, client }) => {
  const userId = event.user;
  trackUsage({ action: 'home_opened', user: userId, channel: 'home' });
  try {
    await client.views.publish({
      user_id: userId,
      view: {
        type: 'home',
        blocks: [
          { type: 'header', text: { type: 'plain_text', text: '🎬 Analytivid — AI Video Agent', emoji: true } },
          { type: 'section', text: { type: 'mrkdwn', text: 'Turn conversations, data, and project context into professional videos — without leaving Slack.' } },
          { type: 'divider' },
          { type: 'section', text: { type: 'mrkdwn', text: '*🚀 Quick Start*\n\n*Option 1: Just talk to me*\nMention me in any channel or send a DM. I\'ll understand what you need and generate a video.\n\n*Option 2: Use slash commands*\n• `/onboard <title> | <topic>` — Generate onboarding/training videos\n• `/datavideo <title> | <description>` — Generate data analysis videos\n• `/ask <question>` — Query the knowledge base\n• `/index` — Index project files\n• `/analytivid` — Show all commands' } },
          { type: 'divider' },
          { type: 'section', text: { type: 'mrkdwn', text: '*💡 Example Prompts*\n\n• _"Create a 10-slide training video on our Q4 sales performance"_\n• _"Make a project status update video for the team"_\n• _"Generate a competitive analysis video comparing us to MarketLeader"_\n• _"Create an onboarding video for new engineers joining next week"_\n• _"Make a data analysis video from this sales data"_ (after uploading a CSV)' } },
          { type: 'divider' },
          { type: 'section', text: { type: 'mrkdwn', text: '*🎯 What I Can Do*\n\n• *72 scene types* — Flowcharts, timelines, data charts, comparisons, mindmaps, fishbone diagrams, and more\n• *17 business templates* — Weekly reports, sprint demos, training modules, competitive analysis\n• *AI voiceover* — Professional narration with cohesive flow\n• *Data analysis* — Upload CSV/Excel, get insights visualized as video\n• *Knowledge base* — Index project files for context-aware generation' } },
          { type: 'context', elements: [{ type: 'mrkdwn', text: 'Powered by MCP server integration + Slack AI + 72 video scene types | Built for the Slack Agent Builder Challenge' }] },
        ],
      },
    });
  } catch (err) {
    console.error('[onboarding] Failed to publish home view:', err.message);
  }
});

// ========== AGENT: Core Message Handler ==========
async function handleAgentMessage({ message, client, say }) {
  // Ignore bot messages and message_changed events
  if (message.subtype || message.bot_id) return;

  const threadTs = message.thread_ts || message.ts;
  const state = getThreadState(threadTs);

  // Prevent concurrent generation on same thread
  if (state.generating) {
    await say({ text: ':hourglass_flowing_sand: Still working on the previous request...', thread_ts: threadTs });
    return;
  }

  state.generating = true;
  state.messages.push({ user: message.user, text: message.text, ts: message.ts });

  // Track incoming message
  const msgStart = Date.now();
  trackUsage({ action: 'message_received', user: message.user, channel: message.channel, detail: message.text?.slice(0, 100) });

  // Show thinking indicator
  await client.reactions.add({ name: 'brain', channel: message.channel, timestamp: message.ts }).catch(() => {});

  // Post initial status message with Block Kit
  const statusMsg = await say({
    text: ':brain: *Got it! Let me work on that...*',
    thread_ts: threadTs,
    blocks: [
      {
        type: 'section',
        text: { type: 'mrkdwn', text: ':brain: *Got it! Let me work on that...*' },
      },
      {
        type: 'context',
        elements: [{ type: 'mrkdwn', text: 'Analyzing your request and planning the best approach' }],
      },
    ],
  }).catch(() => null);
  const statusTs = statusMsg?.ts;

  try {
    // Build Slack context for tools
    const slackContext = {
      client,
      botUserId: (await client.auth.test()).user_id,
      channel: message.channel,
      threadTs,
      userToken: process.env.SLACK_USER_TOKEN || null,
    };

    // Run the agent reasoning loop
    const { response, toolCalls } = await agentReason(
      message.text,
      state.messages,
      slackContext,
      { searchWorkspace, queryKB, generateVideo, analyzeData, listTemplates },
      say
    );

    // Build response with tool call summary
    let responseText = response;

    // If a video was generated, add a rich response
    const videoCall = toolCalls.find(t => t.name === 'generate_video' && t.result?.success);
    if (videoCall) {
      const v = videoCall.result;
      const steps = toolCalls.map(t => {
        const icons = { search_workspace: ':mag:', query_knowledge_base: ':books:', analyze_data: ':bar_chart:', generate_video: ':clapper:' };
        return `${icons[t.name] || ':white_check_mark:'} ${t.name.replace(/_/g, ' ')}`;
      }).join(' → ');

      // Track video generated
      trackUsage({
        action: 'video_generated',
        user: message.user,
        channel: message.channel,
        duration: Date.now() - msgStart,
        detail: v.title || 'untitled',
        metadata: { slides: v.slides, url: v.url, tools_used: toolCalls.map(t => t.name) },
      });

      // 100% delivered message
      await say({
        text: ':white_check_mark: *100% — Video delivered!*',
        thread_ts: threadTs,
      });

      // Rich video delivery with thumbnail preview
      const thumbUrl = v.thumbnail || '';
      const videoUrl = v.url || '';
      const duration = v.duration || 60;
      const toolsUsed = toolCalls.map(t => t.name.replace(/_/g, ' ')).join(', ');
      
      await say({
        text: `🎬 *${v.title || 'Your Video'}*\n⏱ ${duration}s | 🛠 ${toolsUsed}`,
        thread_ts: threadTs,
        blocks: [
          {
            type: 'header',
            text: { type: 'plain_text', text: '🎬 Video Ready!', emoji: true },
          },
          {
            type: 'section',
            text: { type: 'mrkdwn', text: `*${v.title || 'Your Video'}*\n\n⏱ Duration: ${duration}s\n🛠 Tools used: ${toolsUsed}` },
            ...(thumbUrl ? { thumbnail: { image_url: thumbUrl, alt_text: 'Video thumbnail' } } : {}),
          },
          {
            type: 'actions',
            elements: [
              {
                type: 'button',
                text: { type: 'plain_text', text: '▶️ Watch Video', emoji: true },
                url: videoUrl,
                style: 'primary',
              },
              ...(thumbUrl
                ? [{
                    type: 'button',
                    text: { type: 'plain_text', text: '🖼 View Thumbnail', emoji: true },
                    url: thumbUrl,
                  }]
                : []),
            ],
          },
          {
            type: 'context',
            elements: [
              { type: 'mrkdwn', text: `Generated by Analytivid • ${new Date().toLocaleString()} • Powered by MCP + RAG + 72 scene types` },
            ],
          },
        ],
      });
    } else {
      // No video generated — just post the text response
      trackUsage({
        action: 'text_response',
        user: message.user,
        channel: message.channel,
        duration: Date.now() - msgStart,
        detail: responseText?.slice(0, 100),
        metadata: { tools_used: toolCalls.map(t => t.name) },
      });
      await say({ text: responseText, thread_ts: threadTs });
    }

    // Log tool calls for debugging
    if (toolCalls.length > 0) {
      console.log(`[agent] Thread ${threadTs}: ${toolCalls.map(t => t.name).join(' → ')}`);
    }

  } catch (err) {
    console.error('[agent] Error:', err);
    trackUsage({
      action: 'error',
      user: message.user,
      channel: message.channel,
      success: false,
      detail: err.message?.slice(0, 200),
    });
    await say({
      text: `:x: Sorry, I ran into an error: ${err.message}`,
      thread_ts: threadTs,
      blocks: [
        {
          type: 'section',
          text: { type: 'mrkdwn', text: `:x: *Oops! Something went wrong*\n\n\`${err.message?.slice(0, 200)}\`` },
        },
        {
          type: 'context',
          elements: [{ type: 'mrkdwn', text: 'Try rephrasing your request or contact support if this persists' }],
        },
      ],
    });
  } finally {
    state.generating = false;
    await client.reactions.remove({ name: 'brain', channel: message.channel, timestamp: message.ts }).catch(() => {});
  }
}

// ========== AGENT: Thread Started Event ==========
app.event('assistant_thread_started', async ({ event, client }) => {
  const threadTs = event.assistant_thread.thread_ts;
  const channel = event.assistant_thread.channel_id;

  // Show welcome message in the thread
  await client.chat.postMessage({
    channel,
    thread_ts: threadTs,
    text: ':wave: Hi! I\'m *Analytivid*, your AI video agent.\n\nI can help you:\n• :clapper: *Create videos* from conversations and data\n• :mag: *Search workspace* for project context\n• :bar_chart: *Analyze data* with charts and insights\n\nJust tell me what you need!',
    blocks: [
      { type: 'section', text: { type: 'mrkdwn', text: ':wave: Hi! I\'m *Analytivid*, your AI video agent.\n\nI can turn conversations, data, and project context into professional videos — right here in Slack.' } },
      { type: 'section', text: { type: 'mrkdwn', text: '*Try one of these:*\n• _"Create a 5-slide training video on our onboarding process"_\n• _"Make a project status update video"_\n• _"Generate a data analysis video from our Q4 sales"_\n• _"Create a competitive analysis video"_\n\nOr just describe what you need — I\'ll figure out the best approach!' } },
      { type: 'context', elements: [{ type: 'mrkdwn', text: ':bulb: Tip: Upload a CSV/Excel file first, then ask me to analyze it for richer data videos' }] },
    ],
  });
});

// ========== AGENT: @Mention in Channel (non-threaded) ==========
app.event('app_mention', async ({ event, client, say }) => {
  if (event.bot_id) return;
  const botUserId = (await client.auth.test()).user_id;
  const cleanText = (event.text || '').replace(new RegExp(`<@${botUserId}>\\s*`, 'g'), '').trim();
  if (!cleanText) return;

  const modifiedMessage = { ...event, text: cleanText };
  await handleAgentMessage({ message: modifiedMessage, client, say });
});

// ========== AGENT: Message in Thread ==========
app.message(async ({ message, client, say }) => {
  if (message.bot_id) return;

  const botUserId = (await client.auth.test()).user_id;
  const isMention = message.text && message.text.includes(`<@${botUserId}>`);

  // Threaded messages: handle if bot was mentioned or if it's in an active assistant thread
  if (message.thread_ts) {
    if (isMention || getThreadState(message.thread_ts).messages.length > 0) {
      const cleanText = message.text.replace(new RegExp(`<@${botUserId}>\\s*`, 'g'), '').trim();
      if (!cleanText) return;
      const modifiedMessage = { ...message, text: cleanText };
      await handleAgentMessage({ message: modifiedMessage, client, say });
    }
  }
});

// ========== AGENT: Direct Messages ==========
app.event('message', async ({ event, client, say }) => {
  if (event.channel_type !== 'im') return;
  if (event.subtype || event.bot_id) return;

  await handleAgentMessage({ message: event, client, say });
});

// ========== SLASH COMMANDS (backward compatible) ==========

app.command('/onboard', async ({ command, ack, say }) => {
  await ack();
  trackUsage({ action: 'slash_command', user: command.user_id, channel: command.channel_id, detail: '/onboard' });
  const text = command.text;
  if (!text) { await say('Usage: `/onboard <title> | <script/topic>`'); return; }
  const [title, ...scriptParts] = text.split('|').map(s => s.trim());
  const script = scriptParts.join(' ') || title;
  await say(`:clapper: Generating onboarding video: *${title}*...`);
  try {
    const video = await callMCP('generate_onboarding_video', { title, script, style: 'professional' });
    await say({ text: `Onboarding video ready: ${video.url}`, blocks: [
      { type: 'section', text: { type: 'mrkdwn', text: `:white_check_mark: *Onboarding video ready!*` } },
      { type: 'section', text: { type: 'mrkdwn', text: `*Title:* ${video.title}\n*Duration:* ${video.duration}s\n*Style:* ${video.style}` } },
      { type: 'section', text: { type: 'mrkdwn', text: `:link: <${video.url}|Download Video> | :frame_with_picture: <${video.thumbnail}|Thumbnail>` } },
      { type: 'context', elements: [{ type: 'mrkdwn', text: `ID: \`${video.id}\`` }] },
    ]});
  } catch (e) { await say(`:x: Error: ${e.message}`); }
});

app.command('/datavideo', async ({ command, ack, say }) => {
  await ack();
  trackUsage({ action: 'slash_command', user: command.user_id, channel: command.channel_id, detail: '/datavideo' });
  const text = command.text;
  if (!text) { await say('Usage: `/datavideo <title> | <data description>`\nFor CSV/Excel files, upload the file first then use this command with the title.'); return; }
  const [title, ...descParts] = text.split('|').map(s => s.trim());
  const dataDescription = descParts.join(' ') || title;
  await say(`:bar_chart: Generating data analysis video: *${title}*\nUsing two-stage AI pipeline: data analysis → video generation...`);
  try {
    const video = await callMCP('generate_data_video', { title, data_description: dataDescription, chart_type: 'bar' });
    await say({ text: `Data video ready: ${video.url}`, blocks: [
      { type: 'section', text: { type: 'mrkdwn', text: `:white_check_mark: *Data analysis video ready!*` } },
      { type: 'section', text: { type: 'mrkdwn', text: `*Title:* ${video.title}\n*Slides:* ${video.slides || 'N/A'}` } },
      { type: 'section', text: { type: 'mrkdwn', text: `:link: <${video.url}|Download Video> | :frame_with_picture: <${video.thumbnail}|Thumbnail>` } },
      { type: 'context', elements: [{ type: 'mrkdwn', text: `ID: \`${video.id}\`` }] },
    ]});
  } catch (e) { await say(`:x: Error: ${e.message}`); }
});

app.command('/analytivid', async ({ command, ack, say }) => {
  await ack();
  trackUsage({ action: 'slash_command', user: command.user_id, channel: command.channel_id, detail: '/analytivid' });
  await say({ blocks: [
    { type: 'section', text: { type: 'mrkdwn', text: `*Analytivid Video Agent*\n\n:robot_face: *Agent mode:* Just mention me in a thread or DM!\n:clapper: \`/onboard\` Generate onboarding/training videos\n:bar_chart: \`/datavideo\` Generate data presentation videos\n:brain: \`/index\` Index project files into knowledge base\n:mag: \`/ask\` Ask the knowledge base about your project\n:information_source: \`/analytivid\` Show this help` } },
  ]});
});

app.command('/index', async ({ command, ack, say }) => {
  await ack();
  trackUsage({ action: 'slash_command', user: command.user_id, channel: command.channel_id, detail: '/index' });
  const text = command.text || '/opt/slackhack';
  await say(`:brain: Indexing project files from \`${text}\`...`);
  try {
    const result = await callMCP('rag_index_directory', { path: text, pattern: '**/*.{md,txt,py,js,json,yaml,yml,csv}' });
    await say(`:white_check_mark: Indexed *${result.files}* files (*${result.indexed}* chunks) into knowledge base.`);
  } catch (e) { await say(`:x: Indexing failed: ${e.message}`); }
});

app.command('/ask', async ({ command, ack, say }) => {
  await ack();
  trackUsage({ action: 'slash_command', user: command.user_id, channel: command.channel_id, detail: '/ask' });
  const query = command.text;
  if (!query) { await say('Usage: `/ask <your question about the project>`'); return; }
  try {
    const result = await callMCP('rag_query', { query, n_results: 3 });
    const blocks = [{ type: 'section', text: { type: 'mrkdwn', text: `:mag: *Knowledge Base Results:*\n> ${query}` } }];
    for (const r of result.results || []) {
      if (r.source === 'error') continue;
      blocks.push({ type: 'section', text: { type: 'mrkdwn', text: `*From:* \`${r.source}\`\n${r.text.slice(0, 300)}...` } });
    }
    if (blocks.length === 1) blocks.push({ type: 'section', text: { type: 'mrkdwn', text: '_No relevant results found._' } });
    await say({ text: `Results for: ${query}`, blocks });
  } catch (e) { await say(`:x: Query failed: ${e.message}`); }
});

// ========== USAGE STATS ==========
app.command('/usage', async ({ command, ack, say }) => {
  await ack();
  trackUsage({ action: 'slash_command', user: command.user_id, channel: command.channel_id, detail: '/usage' });
  const stats = getUsageStats();
  await say(stats);
});

// ========== FILE UPLOAD HANDLER ==========

app.event('file_shared', async ({ event, client }) => {
  const fileId = event.file_id;
  trackUsage({ action: 'file_uploaded', user: event.user_id, channel: event.channel_id, detail: fileId });
  try {
    const result = await client.files.info({ file: fileId });
    const file = result.file;
    if (!file.name.match(/\.(xlsx|xls|csv|txt|md|py|js|json|yaml|yml|pdf)$/i)) return;
    let resp = await fetch(file.url_private, { headers: { Authorization: `Bearer ${process.env.SLACK_BOT_TOKEN}` }, redirect: 'manual' });
    if (resp.status === 302 && resp.headers.get('location')) {
      resp = await fetch(resp.headers.get('location'), { headers: { Authorization: `Bearer ${process.env.SLACK_BOT_TOKEN}` } });
    }
    if (!resp.ok) { console.error('Failed to download file', fileId, resp.status); return; }
    const buffer = await resp.arrayBuffer();
    const blocks = [
      { type: 'section', text: { type: 'mrkdwn', text: `:file_folder: *File detected:* ${file.name}` } },
    ];

    // Save file locally and index into RAG
    const fs = await import('fs');
    const saveDir = join(__dirname, 'rag_files');
    if (!fs.existsSync(saveDir)) fs.mkdirSync(saveDir, { recursive: true });
    const savePath = join(saveDir, `${Date.now()}_${file.name}`);
    fs.writeFileSync(savePath, Buffer.from(buffer));
    try {
      const ragResult = await callMCP('rag_index_file', { path: savePath });
      blocks.push({ type: 'context', elements: [{ type: 'mrkdwn', text: `:brain: Indexed into knowledge base (${ragResult.chunks_indexed || 0} chunks)` }] });
    } catch (e) {
      blocks.push({ type: 'context', elements: [{ type: 'mrkdwn', text: `:warning: Indexing failed: ${e.message.slice(0, 50)}` }] });
    }

    // If Excel, show preview
    if (file.name.match(/\.(xlsx|xls)$/i)) {
      const workbook = XLSX.read(new Uint8Array(buffer), { type: 'array' });
      for (const sheetName of workbook.SheetNames) {
        const sheet = workbook.Sheets[sheetName];
        const json = XLSX.utils.sheet_to_json(sheet, { defval: '' });
        const rows = json.slice(0, 6);
        if (rows.length === 0) continue;
        const headers = Object.keys(rows[0]);
        const lines = rows.map(r => headers.map(h => String(r[h] ?? '')).join(' \u00b7 '));
        blocks.push({ type: 'divider' });
        blocks.push({ type: 'section', text: { type: 'mrkdwn', text: `*Sheet:* ${sheetName} (${json.length} rows)` } });
        blocks.push({ type: 'section', text: { type: 'mrkdwn', text: `\`\`\`${lines.slice(0, 5).join('\n')}\`\`\`` } });
        blocks.push({ type: 'context', elements: [{ type: 'mrkdwn', text: `Headers: ${headers.join(', ')}` }] });
      }
    }

    // For CSV/Excel files, offer to generate a data analysis video
    if (file.name.match(/\.(xlsx|xls|csv)$/i)) {
      blocks.push({ type: 'divider' });
      blocks.push({ type: 'section', text: { type: 'mrkdwn', text: `:bar_chart: *Want a data analysis video?*\nUse \`/datavideo ${file.name.replace(/\.[^.]+$/, '')} | description of the data\` or just ask me in a thread!` } });
    }
    await client.chat.postMessage({ channel: event.channel_id, text: `Parsed and indexed: ${file.name}`, blocks });
  } catch (err) { console.error('Error processing file', fileId, err.message); }
});

// ========== START ==========

(async () => {
  await app.start(process.env.PORT || 3000);
  console.log('Analytivid agent is running on port', process.env.PORT || 3000);
  console.log('Agent features: assistant threads, DMs, slash commands, file uploads');
})();
