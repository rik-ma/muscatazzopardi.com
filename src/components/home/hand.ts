// The tally's hand, for the home graphics: straight strokes with a slight wobble, drawn with round caps.
// Every path is worked out at build time from a seed, so a stroke looks the same on every build.

function rand(seed: number) {
  let s = seed * 9301 + 49297;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280 - 0.5; // -0.5 to 0.5
  };
}
const f = (n: number) => (Math.round(n * 10) / 10).toString();

/** One stroke from a to b, as the tally draws them: a single curve whose middle sits a little off the line. */
export function stroke(x1: number, y1: number, x2: number, y2: number, seed: number, wobble = 3): string {
  const r = rand(seed);
  const dx = x2 - x1, dy = y2 - y1;
  const len = Math.hypot(dx, dy) || 1;
  const nx = -dy / len, ny = dx / len;
  const t = 0.5 + r() * 0.2;
  const off = r() * 2 * wobble;
  return `M${f(x1)} ${f(y1)} Q${f(x1 + dx * t + nx * off)} ${f(y1 + dy * t + ny * off)} ${f(x2)} ${f(y2)}`;
}

/** A long stroke in several joined curves, for lines that run the width of the page. */
export function line(x1: number, y1: number, x2: number, y2: number, seed: number, parts = 4, wobble = 3): string {
  const r = rand(seed);
  const dx = x2 - x1, dy = y2 - y1;
  const len = Math.hypot(dx, dy) || 1;
  const nx = -dy / len, ny = dx / len;
  let d = `M${f(x1)} ${f(y1)}`;
  let px = x1, py = y1;
  for (let i = 1; i <= parts; i++) {
    const end = i / parts;
    const ex = i === parts ? x2 : x1 + dx * end + nx * r() * wobble;
    const ey = i === parts ? y2 : y1 + dy * end + ny * r() * wobble;
    const mx = (px + ex) / 2 + nx * r() * 2 * wobble;
    const my = (py + ey) / 2 + ny * r() * 2 * wobble;
    d += ` Q${f(mx)} ${f(my)} ${f(ex)} ${f(ey)}`;
    px = ex; py = ey;
  }
  return d;
}

/** A filled block with hand-cut edges: x from a to b, y from top to bottom, in a 0 0 1000 100 box. */
export function block(a: number, b: number, top: number, bottom: number, seed: number, wobble = 2.5): string {
  const r = rand(seed);
  const j = () => r() * 2 * wobble;
  const tl = [a + j() * 0.4, top + j()], tr = [b + j() * 0.4, top + j()];
  const br = [b + j() * 0.4, bottom + j()], bl = [a + j() * 0.4, bottom + j()];
  const mid = (p: number[], q: number[], vertical: boolean) => {
    const m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    return vertical ? [m[0] + j() * 0.5, m[1]] : [m[0], m[1] + j()];
  };
  const q = (p: number[], c: number[]) => `Q${f(c[0])} ${f(c[1])} ${f(p[0])} ${f(p[1])}`;
  return `M${f(tl[0])} ${f(tl[1])} ${q(tr, mid(tl, tr, false))} ${q(br, mid(tr, br, true))} ${q(bl, mid(br, bl, false))} ${q(tl, mid(bl, tl, true))} Z`;
}
