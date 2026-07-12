import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import { spawn } from 'child_process';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import { existsSync } from 'fs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const RUN_PY = join(__dirname, 'videogen', 'run.py');
const RAG_CLI_PY = join(__dirname, 'videogen', 'rag_cli.py');
const PUBLIC_HOST = process.env.PUBLIC_HOST || 'http://40.121.34.142:3000';

function getPythonCmd() {
  const candidates = ['/home/azureuser/slackhack-venv/bin/python3', 'python3', 'python'];
  return candidates.find(c => { try { return require('child_process').spawnSync(c, ['--version']).status === 0; } catch { return false; } }) || 'python3';
}

function callPython(scriptPath, args) {
  return new Promise((resolve, reject) => {
    const proc = spawn(getPythonCmd(), [scriptPath], { stdio: ['pipe', 'pipe', 'pipe'] });
    let stdout = '', stderr = '';
    proc.stdout.on('data', (chunk) => { stdout += chunk; });
    proc.stderr.on('data', (chunk) => { stderr += chunk; });
    proc.on('close', (code) => {
      if (code !== 0) { reject(new Error(stderr.trim() || `Python exited with code ${code}`)); return; }
      try { resolve(JSON.parse(stdout)); }
      catch { reject(new Error(`Failed to parse: ${stdout.substring(0, 200)}`)); }
    });
    proc.on('error', reject);
    proc.stdin.write(JSON.stringify(args));
    proc.stdin.end();
  });
}

const server = new Server(
  { name: 'analytivid-mcp', version: '1.0.0' },
  { capabilities: { tools: {} } }
);

server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    {
      name: 'generate_onboarding_video',
      description: 'Generate an onboarding/training video using AI with RAG context',
      inputSchema: {
        type: 'object',
        properties: {
          title: { type: 'string', description: 'Video title' },
          script: { type: 'string', description: 'Full script or topic description' },
          duration: { type: 'number', description: 'Target duration in seconds' },
          style: { type: 'string', enum: ['professional', 'friendly', 'animated'], description: 'Visual style' },
        },
        required: ['title', 'script'],
      },
    },
    {
      name: 'generate_data_video',
      description: 'Generate a data presentation video',
      inputSchema: {
        type: 'object',
        properties: {
          title: { type: 'string', description: 'Presentation title' },
          data_description: { type: 'string', description: 'Description of the data' },
          chart_type: { type: 'string', enum: ['bar', 'line', 'pie', 'heatmap'], description: 'Preferred chart type' },
          highlights: { type: 'string', description: 'Key insights to highlight' },
        },
        required: ['title', 'data_description'],
      },
    },
    {
      name: 'analyze_and_generate_video',
      description: 'Analyze data rows and generate a video with AI-powered charts',
      inputSchema: {
        type: 'object',
        properties: {
          title: { type: 'string', description: 'Video title' },
          data_rows: { type: 'array', items: { type: 'object' }, description: 'Array of data rows' },
        },
        required: ['title', 'data_rows'],
      },
    },
    {
      name: 'rag_query',
      description: 'Query the project knowledge base (RAG) for context about files and docs',
      inputSchema: {
        type: 'object',
        properties: {
          query: { type: 'string', description: 'Search query about project files, documentation, or code' },
          n_results: { type: 'number', description: 'Number of results to return (default 5)' },
        },
        required: ['query'],
      },
    },
    {
      name: 'rag_index_directory',
      description: 'Index a directory of project files into the knowledge base',
      inputSchema: {
        type: 'object',
        properties: {
          path: { type: 'string', description: 'Directory path to index' },
          pattern: { type: 'string', description: 'Glob pattern (default **/*)' },
        },
        required: ['path'],
      },
    },
    {
      name: 'rag_index_file',
      description: 'Index a single file into the knowledge base',
      inputSchema: {
        type: 'object',
        properties: {
          path: { type: 'string', description: 'File path to index' },
        },
        required: ['path'],
      },
    },
    {
      name: 'rag_status',
      description: 'Check RAG knowledge base status (how many chunks indexed)',
      inputSchema: {
        type: 'object',
        properties: {},
      },
    },
  ],
}));

const RAG_ACTIONS = ['rag_query', 'rag_index_directory', 'rag_index_file', 'rag_status', 'rag_clear'];

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  if (RAG_ACTIONS.includes(name)) {
    const result = await callPython(RAG_CLI_PY, { action: name, ...args });
    return { content: [{ type: 'text', text: JSON.stringify(result, null, 2) }] };
  }
  const result = await callPython(RUN_PY, { action: name, ...args, public_host: PUBLIC_HOST });
  if (!result.success) throw new Error(result.error || 'Video generation failed');
  return { content: [{ type: 'text', text: JSON.stringify(result, null, 2) }] };
});

const transport = new StdioServerTransport();
await server.connect(transport);
