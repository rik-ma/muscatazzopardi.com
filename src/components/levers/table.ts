// The Table: one row for each client, one column for each thing the firm sells. A solid square is work a client buys;
// an outlined square on yellow is work that client buys from someone else. The ten levers are ten places in it:
//   1 the empty squares in a row you already have      2 the same square, drawn taller
//   3 the grey rows that went quiet                    4 to 8 five new rows, one for each way a first conversation starts
//   9 a new column                                     10 a patch of the same columns, set apart
// Outside the ten: another firm's table in grey. Under everything: the ground line, which is the foundation.
// The firm in the drawing is an illustration with invented squares; it is nobody's data.
import { stroke, line, block, square, type Side } from './draw';

export const S = 32; // a square
export const P = 44; // the pitch from one square to the next
const X0 = 44, Y0 = 34;

/** Which of the six things each of six clients buys. Row 0 is the opening row: two bought, four not. */
export const CORE = [[0, 1], [0, 1, 2, 4], [1], [0, 2, 3], [0, 1, 2, 3, 5], [2, 3]];
const PRICED = 3; // the row whose bought squares are drawn taller (lever 2)
const QUIET = [[0, 1, 3], [2]]; // squares these two clients used to buy
const NEW = [1, 0, 3, 0, 2]; // the one thing each new client bought first
export const CORE_SQUARES = CORE.length * 6;
export const CORE_EMPTY = CORE_SQUARES - CORE.reduce((n, r) => n + r.length, 0);

export type View = 'row' | 'core' | 'quiet' | 'new' | 'full';
export type Layout = 'wide' | 'tall';
type Region = 'row' | 'core' | 'quiet' | 'new' | 'far';

export interface Mark {
  kind: 'fill' | 'stroke' | 'tag';
  cls: string;
  d?: string;
  /** the stage at which the mark arrives: 1 one client, 2 every client, 3 the quiet rows, 4 the new rows, 5 the rest */
  stage: number;
  /** order inside its stage, for the step-in delay */
  k: number;
  region: Region;
  side?: Side;
  n?: number;
  x?: number;
  y?: number;
}

export function buildTable({ view = 'full', layout = 'wide', tags = true, sides = false }: { view?: View; layout?: Layout; tags?: boolean; sides?: boolean }) {
  const marks: Mark[] = [];
  let seed = 100;
  const next = () => (seed += 7);
  const order: Record<number, number> = {};
  const tick = (stage: number) => (order[stage] = (order[stage] ?? -1) + 1);

  const outline = (x: number, y: number, cls: string, stage: number, k: number, region: Region) => {
    const sq = square(x, y, S, next());
    if (sides) (Object.keys(sq) as Side[]).forEach((side) => marks.push({ kind: 'stroke', cls: `${cls} sd-${side}`, d: sq[side], stage, k, region, side }));
    else marks.push({ kind: 'stroke', cls, d: `${sq.t} ${sq.r} ${sq.b} ${sq.l}`, stage, k, region });
  };
  const cell = (x: number, y: number, what: 'full' | 'money' | 'open' | 'quiet' | 'was' | 'theirs', stage: number, region: Region, rise = 0) => {
    const k = tick(stage);
    if (what === 'full') {
      if (sides) {
        // every square shows its four strokes, so one of them can go missing
        marks.push({ kind: 'fill', cls: 'k', d: block(x + 5, x + S - 5, y + 5, y + S - 5, next(), 0.8), stage, k, region });
        outline(x, y, 's', stage, k, region);
      } else marks.push({ kind: 'fill', cls: 'k', d: block(x - 1, x + S + 1, y - 1 - rise, y + S + 1, next(), 1.4), stage, k, region });
    } else if (what === 'money') {
      marks.push({ kind: 'fill', cls: 'y', d: block(x + 1, x + S - 1, y + 1, y + S - 1, next(), 0.8), stage, k, region });
      outline(x, y, 's', stage, k, region);
    } else if (what === 'open') outline(x, y, 's', stage, k, region);
    else if (what === 'theirs') marks.push({ kind: 'fill', cls: 'gr', d: block(x, x + S - 6, y, y + S - 6, next(), 0.8), stage, k, region });
    else {
      outline(x, y, 's g', stage, k, region);
      if (what === 'was') marks.push({ kind: 'stroke', cls: 's g', d: stroke(x - 3, y + S + 3, x + S + 3, y - 3, next(), 1.2), stage, k, region });
    }
  };
  // a tag: the lever's number, and a short stroke toward the place it changes
  const tagLeft = (n: number, y: number, stage: number, region: Region) => {
    const k = tick(stage);
    marks.push({ kind: 'tag', cls: 'tg', n, x: 14, y: y + S / 2 + 5.5, stage, k, region });
    marks.push({ kind: 'stroke', cls: 's tk', d: stroke(26, y + S / 2 + 0.5, X0 - 7, y + S / 2, next(), 0.6), stage, k, region });
  };
  const tagTop = (n: number, x: number, y: number, stage: number, region: Region) => {
    const k = tick(stage);
    marks.push({ kind: 'tag', cls: 'tg', n, x: x + S / 2, y: y - 16, stage, k, region });
    marks.push({ kind: 'stroke', cls: 's tk', d: stroke(x + S / 2, y - 12, x + S / 2 + 0.5, y - 5, next(), 0.4), stage, k, region });
  };

  // the clients you have
  CORE.forEach((bought, r) => {
    const stage = r === 0 ? 1 : 2;
    const region: Region = r === 0 ? 'row' : 'core';
    for (let c = 0; c < 6; c++) cell(X0 + c * P, Y0 + r * P, bought.includes(c) ? 'full' : 'money', stage, region, r === PRICED && !sides ? 8 : 0);
  });
  if (tags) {
    tagLeft(1, Y0, 2, 'core');
    tagLeft(2, Y0 + PRICED * P, 2, 'core');
  }
  // people who went quiet
  const yq = Y0 + CORE.length * P + 8;
  QUIET.forEach((was, r) => {
    for (let c = 0; c < 6; c++) cell(X0 + c * P, yq + r * P, was.includes(c) ? 'was' : 'quiet', 3, 'quiet');
  });
  if (tags) tagLeft(3, yq, 3, 'quiet');
  // new buyers, one row for each way a first conversation starts
  const yw = yq + QUIET.length * P + 20;
  NEW.forEach((c, r) => {
    cell(X0 + c * P, yw + r * P, 'full', 4, 'new');
    if (tags) tagLeft(4 + r, yw + r * P, 4, 'new');
  });
  // something new: a column, and a patch set apart
  const xn = X0 + 6 * P + 14;
  CORE.forEach((_, r) => cell(xn, Y0 + r * P, r === 1 ? 'full' : 'open', 5, 'far'));
  if (tags) tagTop(9, xn, Y0, 5, 'far');
  const wide = layout === 'wide';
  const xm = wide ? xn + S + 48 : X0;
  const ym = wide ? Y0 + P : yw + NEW.length * P + 34;
  ([[0, 0, 'full'], [0, 1, 'open'], [1, 0, 'open'], [1, 1, 'open'], [1, 2, 'full'], [2, 1, 'open']] as const).forEach(([r, c, what]) => cell(xm + c * P, ym + r * P, what, 5, 'far'));
  if (tags) tagTop(10, xm, ym, 5, 'far');
  // outside the ten: someone else's table
  const xb = wide ? xm + 6 : X0 + 3 * P + 50;
  const yb = wide ? yw + P + 6 : ym;
  {
    const k = tick(5);
    const [l, t, r, b] = [xb - 10, yb - 10, xb + 3 * P - 8, yb + 3 * P - 8];
    marks.push({ kind: 'stroke', cls: 's g', d: `${line(l, t, r, t - 1, 901, 2, 1.5)} ${line(r, t - 1, r + 1, b, 902, 2, 1.5)} ${line(r + 1, b, l - 1, b + 1, 903, 2, 1.5)} ${line(l - 1, b + 1, l, t, 904, 2, 1.5)}`, stage: 5, k, region: 'far' });
  }
  ([[0, 0], [0, 1], [1, 1], [2, 0], [2, 2]] as const).forEach(([r, c]) => cell(xb + c * P, yb + r * P, 'theirs', 5, 'far'));
  // the ground line
  const yg = wide ? yw + NEW.length * P + 14 : ym + 3 * P + 10;
  const W = wide ? xb + 3 * P + 6 : Math.max(xn + S, xb + 3 * P) + 8;
  marks.push({ kind: 'stroke', cls: 's hv', d: line(8, yg + 1, W - 8, yg, 950, 7, 2.2), stage: 5, k: tick(5), region: 'far' });

  const keep: Record<View, Region[]> = { row: ['row'], core: ['row', 'core'], quiet: ['quiet'], new: ['new'], full: ['row', 'core', 'quiet', 'new', 'far'] };
  const coreW = X0 + 6 * P - 12 + 10;
  const boxes: Record<View, number[]> = {
    row: [X0 - 8, Y0 - 10, 6 * P - 12 + 16, S + 20],
    core: [tags ? 0 : X0 - 10, 12, tags ? coreW : coreW - X0 + 10, Y0 + 6 * P - 12],
    quiet: [0, yq - 10, coreW, 2 * P - 12 + 20],
    new: [0, yw - 10, coreW, 5 * P - 12 + 20],
    full: [0, 0, W, yg + 16],
  };
  return { marks: marks.filter((m) => keep[view].includes(m.region)), viewBox: boxes[view].join(' '), width: boxes[view][2], height: boxes[view][3] };
}
