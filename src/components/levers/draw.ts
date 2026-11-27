// The levers drawings share one hand with the home graphics (../home/hand.ts): slightly wobbly strokes worked out
// from a seed at build time, so a stroke looks the same on every build. This file adds the square and the arc.
import { stroke, line, block } from '../home/hand';
export { stroke, line, block };

const f = (n: number) => (Math.round(n * 10) / 10).toString();

function rand(seed: number) {
  let s = (seed * 9301 + 49297) % 233280;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280 - 0.5;
  };
}

export type Side = 't' | 'r' | 'b' | 'l';

/** A square in four strokes, one a side, each running a little past the corner. Returns the four paths by side. */
export function square(x: number, y: number, s: number, seed: number, over = 1.5, wobble = 1): Record<Side, string> {
  return {
    t: stroke(x - over, y, x + s + over, y, seed, wobble),
    r: stroke(x + s, y - over, x + s, y + s + over, seed + 1, wobble),
    b: stroke(x + s + over, y + s, x - over, y + s, seed + 2, wobble),
    l: stroke(x, y + s + over, x, y - over, seed + 3, wobble),
  };
}

/** The same square as one path. */
export function box(x: number, y: number, s: number, seed: number, over = 1.5, wobble = 1): string {
  const q = square(x, y, s, seed, over, wobble);
  return `${q.t} ${q.r} ${q.b} ${q.l}`;
}

/** A hand-drawn arc. Angles in degrees, turning left from the x axis (y grows down). */
export function arc(cx: number, cy: number, rad: number, a0: number, a1: number, seed: number, wobble = 2): string {
  const r = rand(seed);
  const n = Math.max(4, Math.floor(Math.abs(a1 - a0) / 12));
  const pts: number[][] = [];
  for (let i = 0; i <= 2 * n; i++) {
    const a = ((a0 + ((a1 - a0) * i) / (2 * n)) * Math.PI) / 180;
    const rr = rad + (i > 0 && i < 2 * n ? r() * 2 * wobble : 0);
    pts.push([cx + rr * Math.cos(a), cy - rr * Math.sin(a)]);
  }
  let d = `M${f(pts[0][0])} ${f(pts[0][1])}`;
  for (let i = 1; i < pts.length; i += 2) {
    const p0 = pts[i - 1], pm = pts[i], p1 = pts[i + 1];
    d += ` Q${f(2 * pm[0] - (p0[0] + p1[0]) / 2)} ${f(2 * pm[1] - (p0[1] + p1[1]) / 2)} ${f(p1[0])} ${f(p1[1])}`;
  }
  return d;
}
