// src/scripts/tools/benchmark.ts: "Add my result to the benchmark" (tools/Actions.astro, with its `benchmark` prop).
// The one exception to "nothing an owner types leaves the browser", and only when the owner clicks Send it. The panel
// lists every line that goes out, as plain text: the tool's name, the result rounded into bands, a revenue band the
// owner picks, and nothing else (the server adds the country from request.cf). Never a raw figure, a money amount, a
// name or an email. Posts to /api/benchmark (Turnstile action `benchmark`) and says how many owners are in it.
// From MIN_N owners on, the comparison is fetched (GET /api/benchmark?tool=) and drawn as unit squares.
import { square, toolUse } from './marks';
import { attachTurnstile, TURNSTILE_BLOCKED_MESSAGE } from '../turnstile';

/** One number of a result. `value` is the owner's own figure in percent; `step` is what it rounds to (10 or 5). */
export interface BenchField { key: string; label: string; value: number; step: 5 | 10 }

const REVENUE: Record<string, string> = {
  lt5: 'Under 5 million', '5-10': '5 to 10 million', '10-25': '10 to 25 million',
  '25-50': '25 to 50 million', gt50: 'Over 50 million', na: 'Rather not say',
};
const MIN_N = 50;
const band = (f: BenchField) => Math.max(0, Math.min(100, Math.round(f.value / f.step) * f.step));
const tens = (v: number) => Math.min(100, Math.floor(v / 10) * 10);
const FAILED = 'That didn’t go through. Your result stays here. Try again in a minute.';

export function benchmark(app: HTMLElement, tool: string): (fields: BenchField[] | null) => void {
  const q = <T extends HTMLElement>(s: string) => app.querySelector<T>(s);
  const invite = q('[data-bench-invite]');
  const open = q<HTMLButtonElement>('[data-bench-open]'), panel = q('[data-bench]'), ask = q('[data-bench-ask]'),
    what = q('[data-bench-what]'), rev = q<HTMLSelectElement>('[data-bench-rev]'), send = q<HTMLButtonElement>('[data-bench-send]'),
    status = q('[data-bench-status]'), thanks = q('[data-bench-thanks]'), cmp = q('[data-bench-cmp]'), cf = q('[data-bench-cf]');
  if (!invite || !open || !panel || !ask || !what || !rev || !send || !status || !thanks || !cmp || !cf) return () => {};

  const check = attachTurnstile(panel, cf, 'benchmark');
  let fields: BenchField[] | null = null;
  let sent = false;
  let counts: Record<string, Record<string, number>> | null = null;
  let total = 0;

  const lines = () => [`Tool: ${tool}`, ...fields!.map((f) => `${f.label}: ${band(f)}% (rounded to the nearest ${f.step}%)`),
    `Revenue band: ${REVENUE[rev.value]}`, 'Country: my server reads it from your connection'].join('\n');

  const draw = () => {
    if (!sent || !counts || !fields) { cmp.hidden = true; return; }
    const blocks = fields.map((f) => {
      const per: number[] = new Array(11).fill(0);
      for (const [k, c] of Object.entries(counts![f.key] ?? {})) per[tens(Number(k)) / 10] += Number(c) || 0;
      const mine = tens(band(f)) / 10;
      const cols = per.map((c, i) => {
        const n = Math.max(i === mine ? 1 : 0, c > 0 ? Math.round((c / total) * 10) : 0);
        let sq = '';
        for (let j = 0; j < n; j++) sq += square(i === mine ? 'ink' : 'empty', i * 13 + j + 5, i * 3 + j);
        return `<div class="bcol">${sq}</div>`;
      }).join('');
      return `<div class="bfield"><p class="blabel">${f.label}: you are at ${tens(band(f))}%</p><div class="bgrid" role="img" aria-label="${f.label}, owners by tenth: you are in the ${tens(band(f))}% band.">${cols}</div><p class="bax"><span>0%</span><span>100%</span></p></div>`;
    }).join('');
    cmp.innerHTML = `<p class="bhead">You against ${total} owners</p>${blocks}<p class="bsmall">One square is about 1 owner in 10. The ink squares are your band.</p>`;
    cmp.hidden = false;
  };

  const set = (f: BenchField[] | null) => {
    fields = f;
    invite.hidden = !f || sent;
    if (!f) { panel.hidden = true; cmp.hidden = true; open.setAttribute('aria-expanded', 'false'); return; }
    if (sent) { panel.hidden = false; draw(); return; }
    what.textContent = lines();
  };

  open.addEventListener('click', () => {
    if (!fields) return;
    panel.hidden = !panel.hidden;
    open.setAttribute('aria-expanded', String(!panel.hidden));
    if (!panel.hidden) { what.textContent = lines(); rev.focus(); }
  });
  rev.addEventListener('change', () => { if (fields) what.textContent = lines(); });

  send.addEventListener('click', async () => {
    if (!fields || sent) return;
    send.disabled = true;
    status.textContent = 'Sending…';
    try {
      let token: string;
      try { token = await check.getToken(); } catch { status.textContent = TURNSTILE_BLOCKED_MESSAGE; return; }
      const res = await fetch('/api/benchmark', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tool, bands: Object.fromEntries(fields.map((f) => [f.key, band(f)])), revenue: rev.value, token }),
      });
      if (!res.ok) { status.textContent = FAILED; return; }
      const { n } = (await res.json()) as { n: number };
      sent = true;
      toolUse(tool, 'benchmark');
      invite.hidden = true;
      ask.hidden = true;
      status.textContent = '';
      thanks.textContent = n >= MIN_N
        ? `Thank you. You’re one of ${n} owners in this benchmark so far.`
        : `Thank you. You’re one of ${n} owners in this benchmark so far. Once 50 owners have added theirs, run the tool again and you’ll see how you compare.`;
      thanks.hidden = false;
      if (n >= MIN_N) {
        try {
          const r = await fetch(`/api/benchmark?tool=${encodeURIComponent(tool)}`);
          const d = (await r.json()) as { n: number; bands?: Record<string, Record<string, number>> };
          if (r.ok && d.bands && d.n >= MIN_N) { counts = d.bands; total = d.n; draw(); }
        } catch { /* the thank-you stands; the comparison can wait */ }
      }
    } catch {
      status.textContent = FAILED;
    } finally {
      check.reset();
      if (!sent) send.disabled = false;
    }
  });
  return set;
}
