// scripts/survey-export.mjs: pull the MJBizCon 2026 survey out of Cloudflare KV after the show.
//
//   node scripts/survey-export.mjs [outDir | file.csv] [--local]
//
// Lists the keys under mjbizcon-2026: in the SURVEYS binding (wrangler.toml) with
// `npx wrangler kv key list --binding SURVEYS`, fetches every value, and writes
//   survey-mjbizcon-2026.csv    one row per response, WITH emails (never commit this file)
//   survey-mjbizcon-2026-totals.json   counts per answer, no emails
// The default folder is outside the repo: C:\Claude\RMA\Site\growth\research\mjbizcon-2026\
// (.gitignore also blocks survey-*.csv). `--local` reads the local wrangler KV instead of Cloudflare's.
// The answer codes and labels match functions/api/survey.ts and src/pages/mjbizcon.astro.
import { execFile } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { promisify } from 'node:util';

const run = promisify(execFile);
const PREFIX = 'mjbizcon-2026:';
const DEFAULT_DIR = 'C:\Claude\RMA\Site\growth\research\mjbizcon-2026';

const QUESTIONS = {
  q1: { text: 'Where did most of your new business come from this year?', answers: {
    existing: 'Existing customers buying more', referrals: 'Referrals and introductions', shows: 'Trade shows like this one',
    outreach: 'Our own outreach', marketing: 'Marketing and online', other: 'Something else' } },
  q2: { text: 'After this show, how many times will your team follow up with a lead before moving on?', answers: {
    once: 'Once', twice: 'Twice', three: 'Three times', fourplus: 'Four times or more', noplan: 'We don\u2019t have a plan yet' } },
  q3: { text: 'Have you asked ChatGPT or another AI tool about your own company?', answers: {
    described: 'Yes, and it described us well', wrong: 'Yes, and it got us wrong or refused to answer', notyet: 'No, not yet' } },
};

const args = process.argv.slice(2);
const local = args.includes('--local');
const target = resolve(args.find((a) => !a.startsWith('--')) ?? DEFAULT_DIR);
const csvPath = target.toLowerCase().endsWith('.csv') ? target : join(target, 'survey-mjbizcon-2026.csv');
const totalsPath = join(dirname(csvPath), 'survey-mjbizcon-2026-totals.json');

// shell: true so Windows finds npx.cmd; every argument below is a fixed flag or a key made of letters, digits, : - .
const wrangler = (...a) => run('npx', ['wrangler', ...a, '--binding', 'SURVEYS', local ? '--local' : '--remote'], { shell: true, maxBuffer: 64 * 1024 * 1024 });

const { stdout } = await wrangler('kv', 'key', 'list', '--prefix', PREFIX);
const keys = JSON.parse(stdout.slice(stdout.indexOf('['))).map((k) => k.name);
console.log(`${keys.length} responses under ${PREFIX}`);

const rows = [];
let next = 0;
async function worker() {
  while (next < keys.length) {
    const key = keys[next++];
    const { stdout: v } = await wrangler('kv', 'key', 'get', key);
    try { rows.push({ key, ...JSON.parse(v) }); } catch { console.warn('skipped an unreadable value:', key); }
  }
}
await Promise.all(Array.from({ length: 6 }, worker));
rows.sort((a, b) => String(a.ts).localeCompare(String(b.ts)));

const cell = (s) => `"${String(s ?? '').replace(/"/g, '""')}"`;
const lines = [['timestamp', 'country', 'q1', 'q2', 'q3', 'q1_answer', 'q2_answer', 'q3_answer', 'email'].join(',')];
for (const r of rows) {
  lines.push([r.ts, r.country, r.q1, r.q2, r.q3, QUESTIONS.q1.answers[r.q1], QUESTIONS.q2.answers[r.q2], QUESTIONS.q3.answers[r.q3], r.email].map(cell).join(','));
}
mkdirSync(dirname(csvPath), { recursive: true });
writeFileSync(csvPath, '\uFEFF' + lines.join('\r\n') + '\r\n', 'utf8');

const totals = { survey: 'mjbizcon-2026', responses: rows.length, withEmail: rows.filter((r) => r.email).length, questions: {} };
for (const [q, def] of Object.entries(QUESTIONS)) {
  const counts = Object.fromEntries(Object.keys(def.answers).map((c) => [c, 0]));
  for (const r of rows) if (r[q] in counts) counts[r[q]]++;
  totals.questions[q] = {
    text: def.text,
    answers: Object.entries(def.answers).map(([code, label]) => ({ code, label, count: counts[code], share: rows.length ? Math.round((counts[code] / rows.length) * 1000) / 10 : 0 })),
  };
}
writeFileSync(totalsPath, JSON.stringify(totals, null, 2) + '\n', 'utf8');
console.log(`wrote ${csvPath} (holds emails, do not commit)\nwrote ${totalsPath} (totals only)`);
