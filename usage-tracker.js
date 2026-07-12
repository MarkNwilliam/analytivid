/**
 * Usage Tracker — Logs all bot interactions to a JSON file on the server.
 * Tracks: user, action, channel, timestamp, success, duration, metadata.
 */
import { appendFileSync, readFileSync, writeFileSync, existsSync, mkdirSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const USAGE_DIR = join(__dirname, 'usage_data');
const USAGE_FILE = join(USAGE_DIR, 'usage.jsonl');
const SUMMARY_FILE = join(USAGE_DIR, 'summary.json');

// Ensure directory exists
if (!existsSync(USAGE_DIR)) {
  mkdirSync(USAGE_DIR, { recursive: true });
}

/**
 * Log a usage event.
 * @param {Object} event
 * @param {string} event.action - What happened (message, slash_command, file_upload, video_generated, etc.)
 * @param {string} event.user - Slack user ID
 * @param {string} event.channel - Channel ID
 * @param {string} [event.channelName] - Human-readable channel name
 * @param {boolean} [event.success=true] - Did it succeed
 * @param {number} [event.duration] - Duration in ms
 * @param {string} [event.detail] - Extra info (command name, video title, error msg)
 * @param {Object} [event.metadata] - Additional data
 */
export function trackUsage(event) {
  const entry = {
    ts: new Date().toISOString(),
    action: event.action,
    user: event.user || 'unknown',
    channel: event.channel || 'unknown',
    channelName: event.channelName || '',
    success: event.success !== false,
    duration: event.duration || 0,
    detail: event.detail || '',
    metadata: event.metadata || {},
  };

  // Append to JSONL file (one JSON object per line)
  try {
    appendFileSync(USAGE_FILE, JSON.stringify(entry) + '\n');
  } catch (err) {
    console.error('[usage] Failed to write:', err.message);
  }

  // Update summary
  updateSummary(entry);

  return entry;
}

/**
 * Update the rolling summary stats.
 */
function updateSummary(entry) {
  let summary = {
    total_events: 0,
    total_users: new Set(),
    total_channels: new Set(),
    actions: {},
    users: {},
    channels: {},
    videos_generated: 0,
    videos_failed: 0,
    first_seen: entry.ts,
    last_seen: entry.ts,
    daily: {},
  };

  // Load existing summary
  try {
    if (existsSync(SUMMARY_FILE)) {
      const raw = readFileSync(SUMMARY_FILE, 'utf-8');
      const saved = JSON.parse(raw);
      summary = { ...summary, ...saved };
      summary.total_users = new Set(saved.total_users || []);
      summary.total_channels = new Set(saved.total_channels || []);
      
      // Convert channel users arrays back to Sets
      for (const chName of Object.keys(summary.channels)) {
        if (summary.channels[chName].users && Array.isArray(summary.channels[chName].users)) {
          summary.channels[chName].users = new Set(summary.channels[chName].users);
        } else {
          summary.channels[chName].users = new Set();
        }
      }
      
      // Convert daily users arrays back to Sets
      for (const day of Object.keys(summary.daily)) {
        if (summary.daily[day].users && Array.isArray(summary.daily[day].users)) {
          summary.daily[day].users = new Set(summary.daily[day].users);
        } else {
          summary.daily[day].users = new Set();
        }
      }
    }
  } catch (err) {
    // Start fresh
  }

  // Update counts
  summary.total_events++;
  summary.total_users.add(entry.user);
  summary.total_channels.add(entry.channel);
  summary.last_seen = entry.ts;

  // Action counts
  summary.actions[entry.action] = (summary.actions[entry.action] || 0) + 1;

  // Per-user tracking
  if (!summary.users[entry.user]) {
    summary.users[entry.user] = { count: 0, first: entry.ts, last: entry.ts, actions: {} };
  }
  summary.users[entry.user].count++;
  summary.users[entry.user].last = entry.ts;
  summary.users[entry.user].actions[entry.action] =
    (summary.users[entry.user].actions[entry.action] || 0) + 1;

  // Per-channel tracking
  const chName = entry.channelName || entry.channel;
  if (!summary.channels[chName]) {
    summary.channels[chName] = { count: 0, users: new Set() };
  }
  summary.channels[chName].count++;
  summary.channels[chName].users.add(entry.user);

  // Video-specific tracking
  if (entry.action === 'video_generated') summary.videos_generated++;
  if (entry.action === 'video_failed') summary.videos_failed++;

  // Daily tracking
  const day = entry.ts.slice(0, 10);
  if (!summary.daily[day]) {
    summary.daily[day] = { events: 0, users: new Set(), videos: 0 };
  }
  summary.daily[day].events++;
  summary.daily[day].users.add(entry.user);
  if (entry.action === 'video_generated') summary.daily[day].videos++;

  // Save (convert Sets to arrays for JSON)
  try {
    const toSave = {
      ...summary,
      total_users: [...summary.total_users],
      total_channels: [...summary.total_channels],
      channels: Object.fromEntries(
        Object.entries(summary.channels).map(([k, v]) => [k, { count: v.count, users: [...v.users] }])
      ),
      daily: Object.fromEntries(
        Object.entries(summary.daily).map(([k, v]) => [k, { events: v.events, users: [...v.users], videos: v.videos }])
      ),
    };
    writeFileSync(SUMMARY_FILE, JSON.stringify(toSave, null, 2));
  } catch (err) {
    console.error('[usage] Failed to write summary:', err.message);
  }
}

/**
 * Get formatted usage stats for Slack.
 */
export function getUsageStats() {
  try {
    if (!existsSync(SUMMARY_FILE)) {
      return { text: ':bar_chart: No usage data yet.' };
    }
    const raw = readFileSync(SUMMARY_FILE, 'utf-8');
    const s = JSON.parse(raw);

    const topActions = Object.entries(s.actions)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 5)
      .map(([action, count]) => `• ${action.replace(/_/g, ' ')}: ${count}`)
      .join('\n');

    const topUsers = Object.entries(s.users)
      .sort((a, b) => b[1].count - a[1].count)
      .slice(0, 5)
      .map(([user, data]) => `• <@${user}>: ${data.count} actions`)
      .join('\n');

    const topChannels = Object.entries(s.channels)
      .sort((a, b) => b[1].count - a[1].count)
      .slice(0, 5)
      .map(([ch, data]) => `• ${ch}: ${data.count} events`)
      .join('\n');

    const dailyEntries = Object.entries(s.daily)
      .sort((a, b) => b[0].localeCompare(a[0]))
      .slice(0, 7)
      .map(([day, data]) => `• ${day}: ${data.events} events, ${data.videos} videos`)
      .join('\n');

    return {
      text: `:bar_chart: *Analytivid Usage Stats*`,
      blocks: [
        { type: 'header', text: { type: 'plain_text', text: ':bar_chart: Usage Analytics', emoji: true } },
        { type: 'section', fields: [
          { type: 'mrkdwn', text: `*Total Events:*\n${s.total_events}` },
          { type: 'mrkdwn', text: `*Unique Users:*\n${s.total_users.length}` },
          { type: 'mrkdwn', text: `*Videos Generated:*\n${s.videos_generated}` },
          { type: 'mrkdwn', text: `*Videos Failed:*\n${s.videos_failed}` },
        ]},
        { type: 'divider' },
        { type: 'section', text: { type: 'mrkdwn', text: `*Top Actions:*\n${topActions || '_None yet_'}` } },
        { type: 'section', text: { type: 'mrkdwn', text: `*Most Active Users:*\n${topUsers || '_None yet_'}` } },
        { type: 'section', text: { type: 'mrkdwn', text: `*Most Active Channels:*\n${topChannels || '_None yet_'}` } },
        { type: 'divider' },
        { type: 'section', text: { type: 'mrkdwn', text: `*Daily Activity (last 7 days):*\n${dailyEntries || '_None yet_'}` } },
        { type: 'context', elements: [{ type: 'mrkdwn', text: `First seen: ${s.first_seen?.slice(0, 10) || 'N/A'} | Last seen: ${s.last_seen?.slice(0, 10) || 'N/A'}` }] },
      ],
    };
  } catch (err) {
    return { text: `:x: Failed to load stats: ${err.message}` };
  }
}

/**
 * Get raw recent events.
 */
export function getRecentEvents(limit = 20) {
  try {
    if (!existsSync(USAGE_FILE)) return [];
    const lines = readFileSync(USAGE_FILE, 'utf-8').trim().split('\n').filter(Boolean);
    return lines.slice(-limit).map(line => JSON.parse(line));
  } catch (err) {
    return [];
  }
}
