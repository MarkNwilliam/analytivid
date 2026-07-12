import { describe, it, before, after, beforeEach } from 'node:test';
import assert from 'node:assert';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// ===== Usage Tracker Tests =====
describe('Usage Tracker', () => {
  const USAGE_DIR = path.join(__dirname, 'usage_data');
  const USAGE_FILE = path.join(USAGE_DIR, 'usage.jsonl');
  const SUMMARY_FILE = path.join(USAGE_DIR, 'summary.json');
  let usageTracker;

  before(async () => {
    usageTracker = await import('./usage-tracker.js');
  });

  beforeEach(() => {
    // Clean up before each test
    if (fs.existsSync(USAGE_FILE)) fs.unlinkSync(USAGE_FILE);
    if (fs.existsSync(SUMMARY_FILE)) fs.unlinkSync(SUMMARY_FILE);
  });

  after(() => {
    // Final cleanup
    if (fs.existsSync(USAGE_FILE)) fs.unlinkSync(USAGE_FILE);
    if (fs.existsSync(SUMMARY_FILE)) fs.unlinkSync(SUMMARY_FILE);
  });

  describe('trackUsage', () => {
    it('should track a message received event', () => {
      const event = {
        action: 'message_received',
        user: 'U12345',
        channel: 'C12345',
        channelName: 'test-channel',
      };

      const result = usageTracker.trackUsage(event);

      assert.ok(result.ts, 'Should have timestamp');
      assert.strictEqual(result.action, 'message_received');
      assert.strictEqual(result.user, 'U12345');
      assert.strictEqual(result.channel, 'C12345');
      assert.strictEqual(result.channelName, 'test-channel');
      assert.strictEqual(result.success, true);
      assert.strictEqual(result.duration, 0);
      assert.strictEqual(result.detail, '');
      assert.deepStrictEqual(result.metadata, {});
    });

    it('should track a video generated event with duration', () => {
      const event = {
        action: 'video_generated',
        user: 'U67890',
        channel: 'C67890',
        duration: 5000,
        detail: 'Q3 Revenue Analysis',
        success: true,
      };

      const result = usageTracker.trackUsage(event);

      assert.strictEqual(result.action, 'video_generated');
      assert.strictEqual(result.duration, 5000);
      assert.strictEqual(result.detail, 'Q3 Revenue Analysis');
      assert.strictEqual(result.success, true);
    });

    it('should track a failed video generation', () => {
      const event = {
        action: 'video_failed',
        user: 'U11111',
        channel: 'C11111',
        success: false,
        detail: 'pdflatex compilation error',
      };

      const result = usageTracker.trackUsage(event);

      assert.strictEqual(result.success, false);
      assert.strictEqual(result.detail, 'pdflatex compilation error');
    });

    it('should track slash command events', () => {
      const event = {
        action: 'slash_command',
        user: 'U22222',
        channel: 'C22222',
        detail: '/usage',
        metadata: { command: '/usage' },
      };

      const result = usageTracker.trackUsage(event);

      assert.strictEqual(result.action, 'slash_command');
      assert.strictEqual(result.detail, '/usage');
      assert.deepStrictEqual(result.metadata, { command: '/usage' });
    });

    it('should default user to unknown if not provided', () => {
      const event = {
        action: 'message_received',
        channel: 'C33333',
      };

      const result = usageTracker.trackUsage(event);

      assert.strictEqual(result.user, 'unknown');
    });

    it('should default channel to unknown if not provided', () => {
      const event = {
        action: 'message_received',
        user: 'U44444',
      };

      const result = usageTracker.trackUsage(event);

      assert.strictEqual(result.channel, 'unknown');
    });

    it('should write to JSONL file', () => {
      const event = {
        action: 'message_received',
        user: 'U55555',
        channel: 'C55555',
      };

      usageTracker.trackUsage(event);

      assert.ok(fs.existsSync(USAGE_FILE), 'Usage file should exist');
      const content = fs.readFileSync(USAGE_FILE, 'utf-8');
      const lines = content.trim().split('\n');
      assert.strictEqual(lines.length, 1, 'Should have 1 line');
      
      const parsed = JSON.parse(lines[0]);
      assert.strictEqual(parsed.user, 'U55555');
    });

    it('should append multiple events', () => {
      for (let i = 0; i < 5; i++) {
        usageTracker.trackUsage({
          action: 'message_received',
          user: `U${i}`,
          channel: `C${i}`,
        });
      }

      const content = fs.readFileSync(USAGE_FILE, 'utf-8');
      const lines = content.trim().split('\n');
      assert.strictEqual(lines.length, 5, 'Should have 5 lines');
    });
  });

  describe('getUsageStats', () => {
    it('should return no data message when no files exist', () => {
      const stats = usageTracker.getUsageStats();
      assert.strictEqual(stats.text, ':bar_chart: No usage data yet.');
    });

    it('should return formatted stats after tracking events', () => {
      // Track some events
      for (let i = 0; i < 3; i++) {
        usageTracker.trackUsage({
          action: i % 2 === 0 ? 'video_generated' : 'message_received',
          user: 'U12345',
          channel: 'C12345',
          channelName: 'general',
        });
      }

      const stats = usageTracker.getUsageStats();

      assert.ok(stats.text.includes('Usage Stats'), 'Should have usage stats title');
      assert.ok(stats.blocks, 'Should have blocks');
      assert.ok(stats.blocks.length > 0, 'Should have at least one block');
      
      // Check that summary file exists
      assert.ok(fs.existsSync(SUMMARY_FILE), 'Summary file should exist');
    });

    it('should track video generation stats', () => {
      usageTracker.trackUsage({
        action: 'video_generated',
        user: 'U12345',
        channel: 'C12345',
      });
      usageTracker.trackUsage({
        action: 'video_generated',
        user: 'U12345',
        channel: 'C12345',
      });
      usageTracker.trackUsage({
        action: 'video_failed',
        user: 'U12345',
        channel: 'C12345',
      });

      const stats = usageTracker.getUsageStats();
      assert.ok(stats.text.includes('Usage Stats'), 'Should have stats');
      
      // Check summary has correct counts
      const summary = JSON.parse(fs.readFileSync(SUMMARY_FILE, 'utf-8'));
      assert.strictEqual(summary.videos_generated, 2);
      assert.strictEqual(summary.videos_failed, 1);
    });

    it('should track multiple users', () => {
      usageTracker.trackUsage({
        action: 'message_received',
        user: 'U111',
        channel: 'C111',
      });
      usageTracker.trackUsage({
        action: 'message_received',
        user: 'U222',
        channel: 'C111',
      });

      const summary = JSON.parse(fs.readFileSync(SUMMARY_FILE, 'utf-8'));
      assert.strictEqual(summary.total_users.length, 2);
      assert.ok(summary.users['U111']);
      assert.ok(summary.users['U222']);
    });

    it('should track multiple channels', () => {
      usageTracker.trackUsage({
        action: 'message_received',
        user: 'U111',
        channel: 'C111',
        channelName: 'general',
      });
      usageTracker.trackUsage({
        action: 'message_received',
        user: 'U111',
        channel: 'C222',
        channelName: 'random',
      });

      const summary = JSON.parse(fs.readFileSync(SUMMARY_FILE, 'utf-8'));
      assert.strictEqual(summary.total_channels.length, 2);
      assert.ok(summary.channels['general']);
      assert.ok(summary.channels['random']);
    });

    it('should track daily activity', () => {
      usageTracker.trackUsage({
        action: 'video_generated',
        user: 'U111',
        channel: 'C111',
      });

      const summary = JSON.parse(fs.readFileSync(SUMMARY_FILE, 'utf-8'));
      const today = new Date().toISOString().slice(0, 10);
      assert.ok(summary.daily[today], 'Should have today in daily');
      assert.strictEqual(summary.daily[today].events, 1);
      assert.strictEqual(summary.daily[today].videos, 1);
    });
  });

  describe('getRecentEvents', () => {
    it('should return empty array when no events', () => {
      const events = usageTracker.getRecentEvents();
      assert.deepStrictEqual(events, []);
    });

    it('should return recent events in order', () => {
      for (let i = 0; i < 10; i++) {
        usageTracker.trackUsage({
          action: 'message_received',
          user: `U${i}`,
          channel: 'C111',
        });
      }

      const events = usageTracker.getRecentEvents(5);
      assert.strictEqual(events.length, 5);
      // Should be last 5 events
      assert.strictEqual(events[0].user, 'U5');
      assert.strictEqual(events[4].user, 'U9');
    });

    it('should respect limit parameter', () => {
      for (let i = 0; i < 20; i++) {
        usageTracker.trackUsage({
          action: 'message_received',
          user: `U${i}`,
          channel: 'C111',
        });
      }

      const events = usageTracker.getRecentEvents(10);
      assert.strictEqual(events.length, 10);
    });

    it('should return all events if limit exceeds count', () => {
      for (let i = 0; i < 3; i++) {
        usageTracker.trackUsage({
          action: 'message_received',
          user: `U${i}`,
          channel: 'C111',
        });
      }

      const events = usageTracker.getRecentEvents(100);
      assert.strictEqual(events.length, 3);
    });
  });
});
