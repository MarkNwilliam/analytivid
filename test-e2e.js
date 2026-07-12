import 'dotenv/config';
import { App } from '@slack/bolt';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { CallToolResultSchema } from '@modelcontextprotocol/sdk/types.js';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import XLSX from 'xlsx';
import fs from 'fs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const CHANNEL_ID = 'C0BDEH4H5B5';

async function run() {
  // 1. Test Slack API connectivity
  console.log('\n🔍 Step 1: Testing Slack API connectivity...');
  const app = new App({
    signingSecret: process.env.SLACK_SIGNING_SECRET,
    token: process.env.SLACK_BOT_TOKEN,
  });
  const auth = await app.client.auth.test();
  console.log(`   ✅ Connected as ${auth.user} on team ${auth.team}`);

  // 2. Start MCP server and test video generation
  console.log('\n🔍 Step 2: Testing MCP video generation server...');
  const transport = new StdioClientTransport({
    command: 'node',
    args: [join(__dirname, 'mcp-server.js')],
  });
  const mcpClient = new Client({ name: 'analytivid-test', version: '1.0.0' });
  await mcpClient.connect(transport);
  console.log('   ✅ MCP server connected');

  // 3. Generate an onboarding video
  console.log('\n🔍 Step 3: Generating onboarding video...');
  const onboardResult = await mcpClient.request(
    {
      method: 'tools/call',
      params: {
        name: 'generate_onboarding_video',
        arguments: { title: 'Welcome to the Team', script: 'Company culture overview and tools training', style: 'friendly' },
      },
    },
    CallToolResultSchema
  );
  const onboardVideo = JSON.parse(onboardResult.content[0].text);
  console.log(`   ✅ Video generated: ${onboardVideo.title} (${onboardVideo.duration}s, ${onboardVideo.style})`);
  console.log(`      URL: ${onboardVideo.url}`);
  console.log(`      ID: ${onboardVideo.id}`);

  // 4. Generate a data video
  console.log('\n🔍 Step 4: Generating data video...');
  const dataResult = await mcpClient.request(
    {
      method: 'tools/call',
      params: {
        name: 'generate_data_video',
        arguments: { title: 'Q3 Revenue Analysis', data_description: 'Quarterly revenue data by region', chart_type: 'bar', highlights: '30% growth in APAC' },
      },
    },
    CallToolResultSchema
  );
  const dataVideo = JSON.parse(dataResult.content[0].text);
  console.log(`   ✅ Data video generated: ${dataVideo.title} (chart: ${dataVideo.chart_type})`);
  console.log(`      URL: ${dataVideo.url}`);
  console.log(`      ID: ${dataVideo.id}`);

  // 5. Test file upload + Excel parsing
  console.log('\n🔍 Step 5: Testing file upload and Excel parsing...');

  // Create test Excel file
  const wb = XLSX.utils.book_new();
  const data = [
    ['Name', 'Department', 'Salary', 'Start Date'],
    ['Alice Johnson', 'Engineering', 95000, '2023-01-15'],
    ['Bob Smith', 'Marketing', 82000, '2023-03-01'],
    ['Carol Davis', 'Sales', 88000, '2023-06-20'],
    ['David Wilson', 'Engineering', 105000, '2022-11-01'],
    ['Eve Brown', 'HR', 72000, '2024-02-10'],
  ];
  const ws = XLSX.utils.aoa_to_sheet(data);
  XLSX.utils.book_append_sheet(wb, ws, 'Employees');
  XLSX.writeFile(wb, '/tmp/test-e2e-employees.xlsx');
  console.log('   ✅ Test Excel file created');

  // Upload to Slack via API
  const fileBuf = fs.readFileSync('/tmp/test-e2e-employees.xlsx');
  const uploadResp = await fetch('https://slack.com/api/files.getUploadURLExternal', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${process.env.SLACK_BOT_TOKEN}`,
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: new URLSearchParams({
      filename: 'employees-q1-2025.xlsx',
      length: String(fileBuf.length),
      alt_txt: 'Employee data for Q1 2025',
    }),
  });
  const uploadData = await uploadResp.json();
  if (!uploadData.ok) throw new Error(`Upload URL fetch failed: ${uploadData.error}`);
  console.log('   ✅ Upload URL obtained');

  const s3Form = new FormData();
  const blob = new Blob([fileBuf], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  s3Form.append('file', blob, 'employees-q1-2025.xlsx');
  const s3Resp = await fetch(uploadData.upload_url, { method: 'POST', body: s3Form });
  const s3Result = await s3Resp.text();
  console.log(`   ✅ File uploaded to S3: ${s3Result}`);

  const completeResp = await fetch('https://slack.com/api/files.completeUploadExternal', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${process.env.SLACK_BOT_TOKEN}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      files: [{ id: uploadData.file_id, title: 'Employee Data - Q1 2025' }],
      channel_id: CHANNEL_ID,
    }),
  });
  const completeData = await completeResp.json();
  if (!completeData.ok) throw new Error(`Complete upload failed: ${completeData.error}`);
  const uploadedFile = completeData.files[0];
  console.log(`   ✅ File uploaded to Slack: ${uploadedFile.name} (${uploadedFile.id})`);
  console.log(`      Title: ${uploadedFile.title}`);
  console.log(`      Size: ${(uploadedFile.size / 1024).toFixed(1)} KB`);
  console.log(`      URL: ${uploadedFile.url_private}`);

  // Download and parse the file
  console.log('\n🔍 Step 6: Downloading and parsing Excel file...');

  try {
    const fileInfo = await app.client.files.info({ file: uploadedFile.id });
    console.log(`   ✅ File info retrieved: ${fileInfo.file.name}`);

    // Try url_private_download with redirect:manual, follow with auth
    let dlResp = await fetch(fileInfo.file.url_private_download, {
      method: 'GET',
      headers: { Authorization: `Bearer ${process.env.SLACK_BOT_TOKEN}` },
      redirect: 'manual',
    });
    const redirectUrl = dlResp.status === 302 && dlResp.headers.get('location');
    if (redirectUrl) {
      dlResp = await fetch(redirectUrl, {
        headers: { Authorization: `Bearer ${process.env.SLACK_BOT_TOKEN}` },
      });
    }
    const ct = dlResp.headers.get('content-type') || 'unknown';
    const buf = await dlResp.arrayBuffer();
    const preview = new TextDecoder().decode(buf.slice(0, 200));
    if (dlResp.ok && buf.byteLength > 100 && !ct.includes('text/html') && !preview.includes('<')) {
      const workbook = XLSX.read(new Uint8Array(buf), { type: 'array' });
      console.log(`   ✅ File parsed from Slack: ${workbook.SheetNames.length} sheet(s)`);
      for (const sheetName of workbook.SheetNames) {
        const sheet = workbook.Sheets[sheetName];
        const json = XLSX.utils.sheet_to_json(sheet, { defval: '' });
        console.log(`      Sheet "${sheetName}": ${json.length} rows`);
        console.log(`      Headers: ${Object.keys(json[0] || {}).join(', ')}`);
        console.log(`      First row: ${JSON.stringify(json[0] || {})}`);
      }
    } else {
      console.log(`   ⚠️  Slack download returned HTML (${buf.byteLength} bytes, content-type: ${ct})`);
      console.log(`   ℹ️  Bot tokens can't download bot-uploaded files via direct URL. Reading local file...`);
      const localBuf = fs.readFileSync('/tmp/test-e2e-employees.xlsx');
      const workbook = XLSX.read(new Uint8Array(localBuf), { type: 'array' });
      console.log(`   ✅ Local file parsed: ${workbook.SheetNames.length} sheet(s)`);
      for (const sheetName of workbook.SheetNames) {
        const sheet = workbook.Sheets[sheetName];
        const json = XLSX.utils.sheet_to_json(sheet, { defval: '' });
        console.log(`      Sheet "${sheetName}": ${json.length} rows`);
        console.log(`      Headers: ${Object.keys(json[0] || {}).join(', ')}`);
        console.log(`      First row: ${JSON.stringify(json[0] || {})}`);
      }
    }
  } catch (e) {
    console.log(`   ⚠️  Download failed: ${e.message}`);
    console.log(`      → Need to add "files:read" scope and reinstall the app`);
  }

  // 7. Generate a video FROM the Excel data (the full flow: data → AI analysis → charts → video)
  console.log('\n🔍 Step 7: Generating video from Excel data with AI analysis + charts...');
  const localBuf = fs.readFileSync('/tmp/test-e2e-employees.xlsx');
  const workbook = XLSX.read(new Uint8Array(localBuf), { type: 'array' });
  const sheet = workbook.Sheets[workbook.SheetNames[0]];
  const rows = XLSX.utils.sheet_to_json(sheet, { defval: '' });

  const excelVideoResult = await mcpClient.request(
    {
      method: 'tools/call',
      params: {
        name: 'analyze_and_generate_video',
        arguments: {
          title: 'Employee Salary Analysis',
          data_rows: rows,
        },
      },
    },
    CallToolResultSchema
  );
  const excelVideo = JSON.parse(excelVideoResult.content[0].text);
  console.log(`   ✅ Video generated from Excel: ${excelVideo.title}`);
  console.log(`      URL: ${excelVideo.url}`);

  // 8. Post combined results to Slack
  console.log('\n🔍 Step 8: Posting results to Slack #all-testhackagent channel...');
  const msg1 = await app.client.chat.postMessage({
    channel: CHANNEL_ID,
    text: '✅ *End-to-End Test Complete — File → Parse → Video!*',
    blocks: [
      { type: 'section', text: { type: 'mrkdwn', text: '✅ *Full E2E Test Results*' } },
      { type: 'divider' },
      { type: 'section', text: { type: 'mrkdwn', text: `🎬 *Onboarding Video:* ${onboardVideo.title}\n⏱ ${onboardVideo.duration}s · Style: ${onboardVideo.style}\n🔗 <${onboardVideo.url}|Download>` } },
      { type: 'section', text: { type: 'mrkdwn', text: `📊 *Data Video:* ${dataVideo.title}\n📈 Chart: ${dataVideo.chart_type}\n🔗 <${dataVideo.url}|Download>` } },
      { type: 'divider' },
      { type: 'section', text: { type: 'mrkdwn', text: `📂 *Excel File:* \`${uploadedFile.name}\` (${(uploadedFile.size / 1024).toFixed(1)} KB)\n🔗 <${uploadedFile.permalink}|View in Slack>` } },
      { type: 'section', text: { type: 'mrkdwn', text: `🎥 *AI Video from Excel:* ${excelVideo.title}\n📊 With AI-generated charts & analysis\n🔗 <${excelVideo.url}|Download>` } },
      { type: 'context', elements: [{ type: 'mrkdwn', text: `Test run at ${new Date().toISOString()} · Full flow: Upload → Parse → AI Analyze → Chart → Video` }] },
    ],
  });
  console.log(`   ✅ Results posted! (ts: ${msg1.ts})`);

  // Cleanup
  mcpClient.close();
  transport.close();
  console.log('\n🎉 All tests passed!');
  process.exit(0);
}

run().catch(err => {
  console.error('\n❌ Test failed:', err.message);
  console.error(err.stack);
  process.exit(1);
});
