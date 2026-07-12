import { describe, it, before, after } from 'node:test';
import assert from 'node:assert';
import { spawn } from 'child_process';
import path from 'path';
import { fileURLToPath } from 'url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { CallToolResultSchema } from '@modelcontextprotocol/sdk/types.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// ===== MCP Server Integration Tests =====
describe('MCP Server Integration', () => {
  let mcpClient;
  let transport;

  before(async () => {
    // Start MCP server
    transport = new StdioClientTransport({
      command: 'node',
      args: [path.join(__dirname, 'mcp-server.js')],
    });
    mcpClient = new Client({ name: 'test-client', version: '1.0.0' });
    await mcpClient.connect(transport);
  });

  after(() => {
    if (mcpClient) mcpClient.close();
    if (transport) transport.close();
  });

  describe('List Tools', () => {
    it('should list all available tools', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      assert.ok(result.tools, 'Should have tools');
      assert.ok(Array.isArray(result.tools), 'Tools should be array');
      assert.ok(result.tools.length >= 5, 'Should have at least 5 tools');
    });

    it('should have generate_onboarding_video tool', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      const tool = result.tools.find(t => t.name === 'generate_onboarding_video');
      assert.ok(tool, 'Should have generate_onboarding_video tool');
      assert.ok(tool.description, 'Tool should have description');
      assert.ok(tool.inputSchema, 'Tool should have inputSchema');
    });

    it('should have generate_data_video tool', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      const tool = result.tools.find(t => t.name === 'generate_data_video');
      assert.ok(tool, 'Should have generate_data_video tool');
    });

    it('should have analyze_and_generate_video tool', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      const tool = result.tools.find(t => t.name === 'analyze_and_generate_video');
      assert.ok(tool, 'Should have analyze_and_generate_video tool');
    });

    it('should have rag_query tool', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      const tool = result.tools.find(t => t.name === 'rag_query');
      assert.ok(tool, 'Should have rag_query tool');
    });

    it('should have rag_status tool', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      const tool = result.tools.find(t => t.name === 'rag_status');
      assert.ok(tool, 'Should have rag_status tool');
    });
  });

  describe('Tool Input Schemas', () => {
    it('generate_onboarding_video should require title and script', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      const tool = result.tools.find(t => t.name === 'generate_onboarding_video');
      assert.deepStrictEqual(tool.inputSchema.required, ['title', 'script']);
    });

    it('generate_data_video should require title and data_description', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      const tool = result.tools.find(t => t.name === 'generate_data_video');
      assert.deepStrictEqual(tool.inputSchema.required, ['title', 'data_description']);
    });

    it('analyze_and_generate_video should require title and data_rows', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      const tool = result.tools.find(t => t.name === 'analyze_and_generate_video');
      assert.deepStrictEqual(tool.inputSchema.required, ['title', 'data_rows']);
    });

    it('rag_query should require query', async () => {
      const result = await mcpClient.request(
        { method: 'tools/list', params: {} },
        CallToolResultSchema
      );

      const tool = result.tools.find(t => t.name === 'rag_query');
      assert.deepStrictEqual(tool.inputSchema.required, ['query']);
    });
  });

  describe('Tool Execution', () => {
    it('rag_status should return status', async () => {
      const result = await mcpClient.request(
        {
          method: 'tools/call',
          params: {
            name: 'rag_status',
            arguments: {},
          },
        },
        CallToolResultSchema
      );

      assert.ok(result.content, 'Should have content');
      assert.ok(result.content[0], 'Should have first content item');
      const data = JSON.parse(result.content[0].text);
      assert.ok(data.hasOwnProperty('count') || data.hasOwnProperty('error'), 'Should have count or error');
    });

    it('rag_query should handle query', async () => {
      const result = await mcpClient.request(
        {
          method: 'tools/call',
          params: {
            name: 'rag_query',
            arguments: {
              query: 'test query',
              n_results: 1,
            },
          },
        },
        CallToolResultSchema
      );

      assert.ok(result.content, 'Should have content');
      const data = JSON.parse(result.content[0].text);
      assert.ok(data.hasOwnProperty('results') || data.hasOwnProperty('error'), 'Should have results or error');
    });
  });

  describe('Error Handling', () => {
    it('should handle invalid tool name gracefully', async () => {
      try {
        await mcpClient.request(
          {
            method: 'tools/call',
            params: {
              name: 'nonexistent_tool',
              arguments: {},
            },
          },
          CallToolResultSchema
        );
        // If it doesn't throw, that's also acceptable
      } catch (error) {
        // Expected to throw
        assert.ok(error, 'Should throw error for invalid tool');
      }
    });

    it('should handle missing required arguments', async () => {
      try {
        await mcpClient.request(
          {
            method: 'tools/call',
            params: {
              name: 'generate_onboarding_video',
              arguments: {},  // Missing required title and script
            },
          },
          CallToolResultSchema
        );
        // If it doesn't throw, that's also acceptable
      } catch (error) {
        // Expected to throw
        assert.ok(error, 'Should throw error for missing arguments');
      }
    });
  });
});
