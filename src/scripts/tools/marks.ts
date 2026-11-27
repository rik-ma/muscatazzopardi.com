// src/scripts/tools/marks.ts: the unit marks the owner tools draw, in the tally's hand (src/components/home/hand.ts).
// A square is one unit. Ink is what the owner has, yellow inside an ink line is money that isn't theirs yet,
// and a hairline outline is an empty unit (the system's unit chart). Every square is seeded, so it keeps its shape.
import { block } from '../../components/home/hand';

export type Kind = 'ink' | 'gap' | 'empty';

export function square(kind: Kind, seed: number, k = 0): string {
  return `<svg class="sq sq-${kind}" viewBox="0 0 100 100" style="--k:${k}" aria-hidden="true"><path d="${block(7, 93, 7, 93, seed, 3.2)}"/></svg>`;
}

/** A run of squares: `counts` in order, e.g. [['ink', 4], ['gap', 6]]. */
export function squares(counts: [Kind, number][], seed = 1): string {
  let out = '', k = 0;
  for (const [kind, n] of counts) for (let i = 0; i < n; i++, k++) out += square(kind, seed * 31 + k, k);
  return out;
}

/** 1,240,000 */
export const num = (n: number) => Math.round(n).toLocaleString('en-US');

/** 250000, 250,000, 250k and 1.2m all read as money. null is an empty field; NaN is something else. */
export function parseMoney(raw: string): number | null {
  const s = raw.trim().toLowerCase().replace(/[\s,'_]|[^\d.a-z]/g, '');
  if (!s) return raw.trim() ? NaN : null;
  const m = s.match(/^(\d+(?:\.\d+)?)(k|m)?$/);
  if (!m) return NaN;
  const v = parseFloat(m[1]) * (m[2] === 'k' ? 1e3 : m[2] === 'm' ? 1e6 : 1);
  return v > 0 && v <= 1e10 ? v : NaN;
}

/** Three significant figures: the inputs are guesses, so 1,827,083 reads as 1,830,000. */
export function approx(n: number): number {
  if (!(n >= 1000)) return Math.round(n);
  const p = Math.pow(10, Math.floor(Math.log10(n)) - 2);
  return Math.round(n / p) * p;
}

/** A figure an owner would say out loud: 640,000 or 12.4 million. */
export function money(n: number): string {
  n = approx(n);
  if (n >= 1e9) return `${(n / 1e9).toFixed(n >= 1e10 ? 0 : 1).replace(/\.0$/, '')} billion`;
  if (n >= 1e7) return `${(n / 1e6).toFixed(n >= 1e8 ? 0 : 1).replace(/\.0$/, '')} million`;
  return num(n);
}

/** Round up to 1, 2, 2.5 or 5 times a power of ten. */
export function niceCeil(x: number): number {
  if (!(x > 0)) return 1;
  const p = Math.pow(10, Math.floor(Math.log10(x)));
  for (const m of [1, 2, 2.5, 5, 10]) if (m * p >= x - 1e-9) return m * p;
  return 10 * p;
}

/** tool_use reaches dataLayer once for each step of each tool (start, complete, and share where a tool has it). GTM listens for the name. */
const sent = new Set<string>();
export function toolUse(tool: string, step: 'start' | 'complete' | 'share') {
  const key = `${tool}:${step}`;
  if (sent.has(key)) return;
  sent.add(key);
  const w = window as unknown as { dataLayer?: Record<string, unknown>[] };
  w.dataLayer = w.dataLayer || [];
  w.dataLayer.push({ event: 'tool_use', tool, step });
}
