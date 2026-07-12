#!/bin/bash
set -e

APP_TOKEN="${APP_TOKEN:?Set APP_TOKEN in .env}"
APP_ID="${APP_ID:?Set APP_ID in .env}"
NGROK_URL="${NGROK_URL:?Set NGROK_URL in .env}"

MANIFEST=$(cat <<JSON
{
  "display_information": {
    "name": "Analytivid",
    "description": "Generate onboarding and data presentation videos from Slack",
    "background_color": "#2C2D30"
  },
  "features": {
    "slash_commands": [
      {
        "command": "/onboard",
        "url": "${NGROK_URL}/slack/events",
        "description": "Generate an onboarding/training video",
        "usage_hint": "<title> | <script or topic>",
        "should_escape": false
      },
      {
        "command": "/datavideo",
        "url": "${NGROK_URL}/slack/events",
        "description": "Generate a data presentation video",
        "usage_hint": "<title> | <data description>",
        "should_escape": false
      },
      {
        "command": "/analytivid",
        "url": "${NGROK_URL}/slack/events",
        "description": "Show Analytivid help and available commands",
        "usage_hint": "",
        "should_escape": false
      }
    ]
  },
  "oauth_config": {
    "scopes": {
      "bot": [
        "chat:write",
        "commands",
        "files:write",
        "channels:history",
        "files:read"
      ]
    }
  },
  "settings": {
    "event_subscriptions": {
      "request_url": "${NGROK_URL}/slack/events"
    },
    "interactivity": {
      "is_enabled": true,
      "request_url": "${NGROK_URL}/slack/events"
    },
    "org_deploy_enabled": false,
    "socket_mode_enabled": false,
    "token_rotation_enabled": false
  }
}
JSON
)

echo "Updating app manifest..."
RESPONSE=$(curl -s -H "Authorization: Bearer ${APP_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{\"app_id\":\"${APP_ID}\",\"manifest\":$(echo "$MANIFEST" | python3 -c 'import sys,json; print(json.dumps(json.load(sys.stdin)))')}" \
  https://slack.com/api/apps.manifest.update)

echo "$RESPONSE" | python3 -m json.tool

if echo "$RESPONSE" | grep -q '"ok":true'; then
  echo ""
  echo "✅ Manifest updated! Reinstalling app..."
  curl -s -H "Authorization: Bearer ${APP_TOKEN}" \
    -H "Content-Type: application/json" \
    -d "{\"app_id\":\"${APP_ID}\"}" \
    https://slack.com/api/apps.manifest.export | python3 -m json.tool
else
  echo ""
  echo "❌ Failed. Check error above."
fi
