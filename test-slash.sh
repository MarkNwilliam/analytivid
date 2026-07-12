#!/bin/bash
# Test Slack slash commands locally by crafting a properly signed request
# Usage: ./test-slash.sh [command] [text]
#   command: onboard | datavideo | analytivid (default: onboard)
#   text:    command text (default: "Test Video | This is a test script")

set -e

COMMAND=${1:-onboard}
TEXT=${2:-"Test Video | This is a test script"}
SLACK_SIGNING_SECRET="${SLACK_SIGNING_SECRET:?Set SLACK_SIGNING_SECRET in .env}"
LOCAL_URL="http://localhost:3000/slack/events"

# Create the request body as Slack would
TIMESTAMP=$(date +%s)
BODY="command=%2F${COMMAND}&text=$(python3 -c "import urllib.parse; print(urllib.parse.quote('${TEXT}'))")&team_id=T0BDNNS3EN5&team_domain=testhackagent&channel_id=C0BDEH4H5B5&channel_name=all-testhackagent&user_id=U0BEF61DGAC&user_name=testuser&response_url=https%3A%2F%2Fhooks.slack.com%2Fcommands%2FT0BDNNS3EN5%2F0%2Ftest&trigger_id=test_trigger_123"

# Generate the signature using HMAC-SHA256
SIG_BASE="v0:${TIMESTAMP}:${BODY}"
SIGNATURE=$(echo -n "$SIG_BASE" | openssl dgst -sha256 -hmac "$SLACK_SIGNING_SECRET" | sed 's/.* //')

echo "=== Sending /${COMMAND} with text: ${TEXT} ==="
echo ""

# Send the request
curl -s -w "\nHTTP_CODE:%{http_code}" -X POST "$LOCAL_URL" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -H "x-slack-signature: v0=${SIGNATURE}" \
  -H "x-slack-request-timestamp: ${TIMESTAMP}" \
  -d "$BODY"

echo ""

echo ""
echo "=== Raw response above ==="

echo ""
echo "=== Done ==="
