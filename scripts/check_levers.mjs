// Stage 3 Task 1 check: the site data holds the ten levers of v2.2 (3-5-2), four cross-cutters,
// four choices and a three-item foundation, and no page copy still says thirteen.
//
//   node scripts/check_levers.mjs
//
// Reads src/data/levers.ts as text (no TypeScript runtime needed). Exit code 1 on any FAIL.
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(fileURLToPath(import.meta.url), '..', '..');
const src = readFileSync(join(ROOT, 'src/data/levers.ts'), 'utf8');
let failed = 0;
const record = (label, ok, detail = '') => {
  if (!ok) failed++;
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${label}${!ok && detail ? `  (${detail})` : ''}`);
};

const WANT = [
  ['Deepen', ['Account growth', 'Pricing and packaging', 'Reactivation']],
  ['Widen', ['Referrals', 'Partnerships', 'Marketing', 'In-person', 'Direct approach']],
  ['Transform', ['New offers', 'New markets']],
];
const WANT_CUTTERS = ['Position and reputation', 'Selling', 'Delivery capacity', 'Retention'];
const WANT_CHOICES = ['Earn more without getting bigger', 'A bigger firm', 'A safer firm', 'A firm that runs without me'];

const block = (name) => {
  const m = src.match(new RegExp(`export const ${name}\\b[^=]*=\\s*\\[(.*?)\\n\\];`, 's'));
  return m ? m[1] : '';
};
const TEXT = "((?:[^'\\\\]|\\\\.)+)"; // a single-quoted string body, escapes allowed

// ---- the groups
const groupsSrc = block('leverGroups');
const groupRx = new RegExp("name: '([^']+)',\\s*summary: '[^']+',\\s*levers: \\[(.*?)\\n\\s*\\],", 'gs');
const leverRx = new RegExp(`\\{ n: (\\d+), name: '([^']+)', line: '${TEXT}' \\}`, 'g');
const groups = [...groupsSrc.matchAll(groupRx)].map((m) => ({
  name: m[1],
  levers: [...m[2].matchAll(leverRx)].map((l) => ({ n: +l[1], name: l[2], line: l[3] })),
}));
record('three groups: Deepen, Widen, Transform', JSON.stringify(groups.map((g) => g.name)) === JSON.stringify(WANT.map((w) => w[0])), JSON.stringify(groups.map((g) => g.name)));
record('groups run 3-5-2', JSON.stringify(groups.map((g) => g.levers.length)) === '[3,5,2]', JSON.stringify(groups.map((g) => g.levers.length)));
const flat = groups.flatMap((g) => g.levers);
record('ten levers numbered 1 to 10 in order', flat.map((l) => l.n).join() === '1,2,3,4,5,6,7,8,9,10', flat.map((l) => l.n).join());
record("lever names are v2.2's, in order", JSON.stringify(flat.map((l) => l.name)) === JSON.stringify(WANT.flatMap((w) => w[1])), JSON.stringify(flat.map((l) => l.name)));
record('every lever has a one-line description of 30 words or fewer', flat.length === 10 && flat.every((l) => l.line.split(/\s+/).length <= 30), flat.map((l) => l.line.split(/\s+/).length).join());

// ---- cross-cutters, choices, foundation
const pairRx = new RegExp(`\\{ name: '([^']+)', line: '${TEXT}' \\}`, 'g');
const pairs = (name) => [...block(name).matchAll(pairRx)].map((m) => ({ name: m[1], line: m[2] }));
const cutters = pairs('crossCutters');
record("four cross-cutters, v2.2's names", JSON.stringify(cutters.map((c) => c.name)) === JSON.stringify(WANT_CUTTERS), JSON.stringify(cutters.map((c) => c.name)));
const choices = pairs('choices');
record("four choices, v2.2's names", JSON.stringify(choices.map((c) => c.name)) === JSON.stringify(WANT_CHOICES), JSON.stringify(choices.map((c) => c.name)));
const foundation = [...block('foundation').matchAll(new RegExp(`^\\s*'${TEXT}',?\\s*$`, 'gm'))].map((m) => m[1]);
record('the foundation has three items', foundation.length === 3, String(foundation.length));
record('LEVER_COUNT sums the groups and LEVER_COUNT_WORD reads "ten"',
  /export const LEVER_COUNT\s*=\s*leverGroups\.reduce/.test(src) && /10:\s*'ten'/.test(src) && flat.length === 10);
record('no export named MARKETING_N and none named layers', !/export\s+const\s+(MARKETING_N|layers)\b/.test(src));
record('the file keeps the "names and one line only" header', /Names and one line each only/.test(src));

// ---- no stale count in src/, content/ or public/llms.txt
// The pages are rewritten (Task 5), so content/pages/ is read like everything else.
const EXCLUDE = [];
const STALE = /\bthirteen\b|\b13 levers\b|\bone of 13\b/i;
const files = [];
const walk = (dir) => {
  for (const f of readdirSync(dir)) {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) walk(p);
    else if (/\.(astro|ts|md|mdx|txt|json|css|js|mjs|html)$/.test(f)) files.push(p);
  }
};
for (const d of ['src', 'content']) if (existsSync(join(ROOT, d))) walk(join(ROOT, d));
if (existsSync(join(ROOT, 'public/llms.txt'))) files.push(join(ROOT, 'public/llms.txt'));
const hits = [];
for (const f of files) {
  const rel = relative(ROOT, f).split(sep).join('/');
  if (EXCLUDE.some((x) => rel.startsWith(x))) continue;
  readFileSync(f, 'utf8').split('\n').forEach((line, i) => { if (STALE.test(line)) hits.push(`${rel}:${i + 1}`); });
}
record(`no "thirteen", "13 levers" or "one of 13" in src/, content/ or public/llms.txt (${files.length} files read)`, hits.length === 0, hits.join(' '));

// ---- no Marketing highlight, and "brand and reputation" is gone (the cross-cutter is "Position and reputation")
const HIGHLIGHT = /marketing[^\n]{0,60}(highlight|marker|emphasi[sz]e|accent)|(highlight|marker|emphasi[sz]e|accent)[^\n]{0,60}marketing|\bMARKETING_N\b|(^|[^\w-])\.mk(?![\w-])|class="[^"]*\bmk\b/i;
const BRAND_REP = /brand and reputation/i;
const hl = [], br = [];
for (const f of files) {
  const rel = relative(ROOT, f).split(sep).join('/');
  readFileSync(f, 'utf8').split('\n').forEach((line, i) => {
    if (HIGHLIGHT.test(line)) hl.push(`${rel}:${i + 1}`);
    if (BRAND_REP.test(line)) br.push(`${rel}:${i + 1}`);
  });
}
record('no page, style or copy file singles out Marketing with a highlight, marker or .mk class', hl.length === 0, hl.join(' '));
record('"brand and reputation" appears nowhere (Position and reputation is the cross-cutter)', br.length === 0, br.join(' '));

console.log(failed ? `\n${failed} FAIL` : '\nall PASS');
process.exit(failed ? 1 : 0);
