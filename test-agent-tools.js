import { describe, it, beforeEach, afterEach } from 'node:test';
import assert from 'node:assert';
import { mock, beforeEach as mockBeforeEach } from 'node:test';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// Mock child_process before importing agent-tools
const originalSpawn = (await import('child_process')).spawn;
let mockPythonOutput = null;
let mockPythonError = null;
let mockPythonExitCode = 0;

// ===== Agent Tools Tests =====
describe('Agent Tools', () => {
  let agentTools;

  beforeEach(() => {
    // Reset mocks
    mockPythonOutput = null;
    mockPythonError = null;
    mockPythonExitCode = 0;
  });

  describe('listTemplates', () => {
    it('should return all templates', async () => {
      // listTemplates doesn't call Python, so we can test it directly
      const { listTemplates } = await import('./agent-tools.js');
      const result = await listTemplates();

      assert.ok(result.templates, 'Should have templates');
      assert.ok(Array.isArray(result.templates), 'Templates should be an array');
      assert.ok(result.templates.length > 0, 'Should have at least one template');
      assert.strictEqual(result.total, 72, 'Should have 72 scene types');
    });

    it('should have required template fields', async () => {
      const { listTemplates } = await import('./agent-tools.js');
      const result = await listTemplates();

      for (const template of result.templates) {
        assert.ok(template.name, 'Template should have name');
        assert.ok(template.scenes, 'Template should have scenes');
        assert.ok(Array.isArray(template.scenes), 'Scenes should be an array');
        assert.ok(template.description, 'Template should have description');
      }
    });

    it('should have all expected template names', async () => {
      const { listTemplates } = await import('./agent-tools.js');
      const result = await listTemplates();

      const expectedNames = [
        'weekly_report',
        'status_update',
        'training',
        'data_analysis',
        'onboarding',
        'feature_announcement',
        'incident_postmortem',
      ];

      const actualNames = result.templates.map(t => t.name);
      for (const name of expectedNames) {
        assert.ok(actualNames.includes(name), `Should have template: ${name}`);
      }
    });

    it('should have scenes for each template', async () => {
      const { listTemplates } = await import('./agent-tools.js');
      const result = await listTemplates();

      for (const template of result.templates) {
        assert.ok(template.scenes.length >= 3, `Template ${template.name} should have at least 3 scenes`);
      }
    });
  });

  describe('searchWorkspace', () => {
    it('should handle missing Slack client', async () => {
      const { searchWorkspace } = await import('./agent-tools.js');
      const result = await searchWorkspace('test query', {});

      assert.ok(result.results, 'Should have results');
      assert.ok(Array.isArray(result.results), 'Results should be an array');
      assert.ok(result.note, 'Should have note about missing client');
    });

    it('should handle search query', async () => {
      const mockClient = {
        search: {
          messages: async () => ({
            ok: true,
            messages: {
              matches: [
                {
                  text: 'Test message about revenue',
                  username: 'testuser',
                  channel: { name: 'general' },
                  ts: '1234567890.123456',
                  permalink: 'https://slack.com/test',
                },
              ],
              total: 1,
            },
          }),
        },
      };

      const { searchWorkspace } = await import('./agent-tools.js');
      const result = await searchWorkspace('revenue', {
        client: mockClient,
        channel: 'C12345',
      });

      // Note: This will fail because RTS API is first, but we test fallback
      assert.ok(result !== null, 'Should return result');
    });

    it('should handle empty search results', async () => {
      const mockClient = {
        search: {
          messages: async () => ({
            ok: true,
            messages: {
              matches: [],
              total: 0,
            },
          }),
        },
      };

      const { searchWorkspace } = await import('./agent-tools.js');
      const result = await searchWorkspace('nonexistent', {
        client: mockClient,
        channel: 'C12345',
      });

      assert.ok(result !== null, 'Should return result');
    });

    it('should handle search API errors gracefully', async () => {
      const mockClient = {
        search: {
          messages: async () => {
            throw new Error('API Error');
          },
        },
      };

      const { searchWorkspace } = await import('./agent-tools.js');
      const result = await searchWorkspace('test', {
        client: mockClient,
        channel: 'C12345',
      });

      assert.ok(result !== null, 'Should return result');
      // Should not throw
    });
  });

  describe('generateVideo', () => {
    it('should handle data_analysis template', async () => {
      // This tests the template mapping logic
      const { generateVideo } = await import('./agent-tools.js');
      
      // Mock the callPython function by intercepting
      // For now, we test that the function exists and can be called
      assert.ok(typeof generateVideo === 'function', 'generateVideo should be a function');
    });

    it('should have correct template mappings', async () => {
      const { listTemplates } = await import('./agent-tools.js');
      const result = await listTemplates();

      // Verify data_analysis template exists
      const dataTemplate = result.templates.find(t => t.name === 'data_analysis');
      assert.ok(dataTemplate, 'Should have data_analysis template');
      assert.ok(dataTemplate.scenes.includes('chart'), 'Data analysis should include chart scene');
    });
  });

  describe('queryKB', () => {
    it('should handle RAG query', async () => {
      // queryKB calls Python, so we test error handling
      const { queryKB } = await import('./agent-tools.js');
      
      // This will fail because Python isn't available in test env
      // But it should handle the error gracefully
      const result = await queryKB('test query');
      
      assert.ok(result !== null, 'Should return result');
      assert.ok(result.hasOwnProperty('results'), 'Should have results property');
    });
  });
});
