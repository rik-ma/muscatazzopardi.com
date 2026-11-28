// src/scripts/tools/lever-game.ts: the sums behind /tools/pull-one-lever. A game, with invented numbers.
// No DOM in this file: the page (src/pages/tools/pull-one-lever.astro) draws it, and the balance script
// (C:/Claude/RMA/Site/redesign/game/balance.mjs) plays it thousands of times. Design notes: redesign/game/design.md.
// Levers are keyed by their number in src/data/levers.ts (1 to 10); names and lines stay there.
// Money is in thousands a quarter unless a name says otherwise. Nothing here is how the audit chooses a lever.

export type Goal = 0 | 1 | 2 | 3; // the four choices, in the order of `choices` in levers.ts
export type EventId = 'retention' | 'position' | 'delivery' | 'selling';
export const EVENTS: EventId[] = ['retention', 'position', 'delivery', 'selling'];

export const START = {
  big: 1440, oth: 3360,          // the biggest client and the other 23, revenue a quarter (19.2 million a year)
  margin: 0.38,
  cap: 4800 / 0.92,              // delivery runs at 92% of capacity
  hours: 260, cash: 500,         // the owner's hours for growth this year, and the cash set aside for it
  sell: 0.8, pos: 1,
  dep: { start: 20, close: 15, call: 25 },
};
export const START_REV = START.big + START.oth;
export const START_GP = START_REV * START.margin;

interface Spec {
  hours: number; cash: number;
  ramp: number[];               // revenue a quarter, by quarters since the pull (the last value holds)
  rep: number;                  // each later pull of the same lever is worth this much of the one before
  sell?: number; pos?: number;  // how much selling and position move it (0 none, 1 fully)
  toBig?: number;               // share that comes from the biggest client
  dep?: Partial<Record<'start' | 'close' | 'call', number>>;
}
export const SPECS: Record<number, Spec> = {
  1: { hours: 30, cash: 20, ramp: [35, 90, 110, 120, 125, 125], rep: 0.6, toBig: 0.25, dep: { call: 10 } },
  2: { hours: 40, cash: 10, ramp: [0, 1, 1, 1, 1, 1], rep: 1 },   // pricing: see PRICE below
  3: { hours: 20, cash: 10, ramp: [30, 100, 120, 110, 100, 90], rep: 0.5, sell: 0.5, dep: { start: 10 } },
  4: { hours: 50, cash: 0, ramp: [0, 60, 110, 140, 150, 150], rep: 0.6, sell: 1, dep: { start: -5 } },
  5: { hours: 60, cash: 30, ramp: [0, 0, 80, 170, 220, 250], rep: 0.7, sell: 1, pos: 0.5, dep: { start: 15, close: 5 } },
  6: { hours: 25, cash: 110, ramp: [0, 20, 70, 130, 180, 220], rep: 1.15, sell: 1, pos: 1, dep: { start: 5 } },
  7: { hours: 90, cash: 50, ramp: [20, 90, 130, 130, 120, 110], rep: 0.7, sell: 1, pos: 1, dep: { start: -5, close: -5 } },
  8: { hours: 45, cash: 25, ramp: [0, 50, 120, 170, 190, 200], rep: 0.65, sell: 1, dep: { start: 10, close: 5 } },
  9: { hours: 90, cash: 100, ramp: [0, 0, 90, 190, 280, 340], rep: 0.5, toBig: 0.25 },
  10: { hours: 100, cash: 180, ramp: [0, 0, 30, 120, 220, 300], rep: 0.6, sell: 1, pos: 1 },
};
// A price rise on the other clients, from the quarter after the notice: [rise, share of their work that leaves].
const PRICE: [number, number][] = [[0.03, 0.02], [0.02, 0.03], [0.01, 0.04]];
const HOUR_SLIP = 1.3;      // revenue a quarter that slips for every owner hour taken from running the firm
const HIRE_GP = 45;         // two more people in delivery, a quarter
const FULL = 0.97;          // above this, deliveries run late and a few clients leave

/** What each event option costs before the player picks it. */
export const OPTION_COST: Record<EventId, [{ hours: number; cash: number }, { hours: number; cash: number }]> = {
  retention: [{ hours: 30, cash: 0 }, { hours: 0, cash: 0 }],
  position: [{ hours: 0, cash: 180 }, { hours: 15, cash: 0 }],
  delivery: [{ hours: 0, cash: 60 }, { hours: 0, cash: 0 }],
  selling: [{ hours: 0, cash: 0 }, { hours: 30, cash: 0 }],
};

export interface Quarter {
  q: number; lever: number; event: EventId; option: 0 | 1;
  rev: number; gp: number; util: number; turnedAway: number; conc: number;
  notes: string[];             // codes the page turns into sentences
}
export interface Game {
  goal: Goal; order: number; events: EventId[];
  q: number;                   // the quarter being played, 1 to 4; 5 when the year is over
  pulls: { n: number; q: number; k: number }[]; // k: how many times this lever was pulled before
  pending: number | null;      // the lever pulled this quarter, waiting for the event
  big: number; oth: number; cap: number; capNext: number;
  rise: number; rises: [number, number, number][]; // price rises waiting for their date: [quarter, rise, share that leaves]
  bigCut: number; gpAdj: number;
  sell: number; sellNext: number; pos: number; posAt: [number, number][];
  othNext: number;             // share of the other clients' work that leaves next quarter
  hours: number; cash: number; over: number;
  dep: { start: number; close: number; call: number };
  plans: boolean; hired: boolean; lost: number;
  quarters: Quarter[];
}

const ORDERS: EventId[][] = (() => {
  const out: EventId[][] = [];
  const go = (rest: EventId[], got: EventId[]) => {
    if (!rest.length) { out.push(got); return; }
    rest.forEach((e, i) => go([...rest.slice(0, i), ...rest.slice(i + 1)], [...got, e]));
  };
  go(EVENTS, []);
  return out;
})();
export const ORDER_COUNT = ORDERS.length; // 24

export function newGame(goal: Goal, order: number): Game {
  return {
    goal, order: order % ORDER_COUNT, events: ORDERS[order % ORDER_COUNT], q: 1, pulls: [], pending: null,
    big: START.big, oth: START.oth, cap: START.cap, capNext: START.cap,
    rise: 0, rises: [], bigCut: 0, gpAdj: 0, sell: START.sell, sellNext: START.sell, pos: START.pos, posAt: [],
    othNext: 0, hours: START.hours, cash: START.cash, over: 0,
    dep: { ...START.dep }, plans: false, hired: false, lost: 0, quarters: [],
  };
}

const clamp = (x: number) => Math.max(0, Math.min(100, x));

/** What a lever costs now, whether the owner has the cash for it, and how many hours short they are. */
export function leverCost(g: Game, n: number) {
  const s = SPECS[n];
  return { hours: s.hours, cash: s.cash, ok: g.cash >= s.cash, short: Math.max(0, s.hours - Math.max(0, g.hours)) };
}
export function optionOk(g: Game, option: 0 | 1) {
  const lever = g.pending === null ? 0 : SPECS[g.pending].cash;
  return g.cash - lever >= OPTION_COST[g.events[g.q - 1]][option].cash;
}

/** In which of the next four quarters a lever pulled now pays: 0 nothing much yet, 1 paying. */
export function pays(n: number): number[] {
  const s = SPECS[n], top = Math.max(...s.ramp);
  return [0, 1, 2, 3].map((i) => (s.ramp[i] >= top * 0.25 ? 1 : 0));
}

function spend(g: Game, hours: number, cash: number, notes: string[]) {
  g.cash -= cash;
  const had = Math.max(0, g.hours);
  g.hours -= hours;
  const short = Math.max(0, hours - had);
  if (short > 0) {
    // hours the owner doesn't have come out of running the firm, and delivery slips
    g.over += short;
    const slip = short * HOUR_SLIP;
    g.oth -= slip; g.lost += slip;
    if (!notes.includes('hours-short')) notes.push('hours-short');
  }
}

function bump(g: Game, d: Spec['dep'], scale: number) {
  if (!d) return;
  for (const k of ['start', 'close', 'call'] as const) {
    const by = d[k];
    if (by) g.dep[k] = clamp(g.dep[k] + Math.trunc((by * scale) / 5) * 5);
  }
}

export function pull(g: Game, n: number): boolean {
  if (g.q > 4 || g.pending !== null || !SPECS[n] || !leverCost(g, n).ok) return false;
  g.pending = n;
  return true;
}
export function unpull(g: Game) { g.pending = null; }

/** The revenue a quarter each pull brings in quarter q, before capacity. */
function streams(g: Game, q: number) {
  return g.pulls.filter((p) => p.n !== 2 && p.q <= q).map((p) => {
    const s = SPECS[p.n];
    const i = Math.min(q - p.q, s.ramp.length - 1);
    let v = s.ramp[i] * Math.pow(s.rep, p.k);
    if (s.sell) v *= 1 - s.sell + s.sell * g.sell;
    if (s.pos) v *= 1 - s.pos + s.pos * g.pos;
    if (p.n === 9 && g.plans) v *= 1.15;
    return { n: p.n, v, toBig: s.toBig ?? 0 };
  });
}

interface Sum { rev: number; gp: number; util: number; demand: number; turnedAway: number; bigRev: number; by: Record<number, number>; lost: number }
function sum(g: Game, q: number): Sum {
  const st = streams(g, q);
  const extra = st.reduce((a, s) => a + s.v, 0);
  const demand = g.big + g.oth + extra;
  const turnedAway = Math.max(0, demand - g.cap);
  const keep = extra > 0 ? Math.max(0, extra - turnedAway) / extra : 1;
  const by: Record<number, number> = {};
  let bigExtra = 0;
  for (const s of st) { const v = s.v * keep; by[s.n] = (by[s.n] ?? 0) + v; bigExtra += v * s.toBig; }
  const vol = g.big + g.oth + extra * keep;
  const priceRev = g.oth * g.rise;
  const cut = g.big * g.bigCut;
  if (g.rise > 0) by[2] = priceRev;
  const rev = vol + priceRev - cut;
  return {
    rev, gp: vol * START.margin + priceRev - cut + g.gpAdj, util: Math.min(demand, g.cap) / g.cap, demand, turnedAway,
    bigRev: g.big * (1 - g.bigCut) + bigExtra, by, lost: g.big + g.oth - START_REV - cut,
  };
}

/** What was set in motion earlier and reaches its date in quarter q. */
function arrive(g: Game, q: number, notes: string[]) {
  if (g.othNext > 0) { const out = g.oth * g.othNext; g.oth -= out; g.lost += out; g.othNext = 0; }
  g.cap = g.capNext; g.sell = g.sellNext;
  g.posAt = g.posAt.filter(([at, by]) => { if (at <= q) { g.pos += by; return false; } return true; });
  g.rises = g.rises.filter(([at, rise, leave]) => {
    if (at > q) return true;
    g.rise += rise; const out = g.oth * leave; g.oth -= out; g.lost += out; notes.push('price-in');
    return false;
  });
}

/** Answer this quarter's event; the quarter then runs. */
export function choose(g: Game, option: 0 | 1): Quarter | null {
  if (g.pending === null || !optionOk(g, option)) return null;
  const n = g.pending, q = g.q, ev = g.events[q - 1], notes: string[] = [];
  const s = SPECS[n], k = g.pulls.filter((p) => p.n === n).length;

  arrive(g, q, notes);

  // the lever
  spend(g, s.hours, s.cash, notes);
  g.pulls.push({ n, q, k });
  bump(g, s.dep, k === 0 ? 1 : k === 1 ? 0.5 : 0);
  if (n === 1) g.plans = true;
  if (n === 8 && k === 0) g.sellNext += 0.05;
  if (n === 2) {
    // the rise starts next quarter, after notice; the clients who leave over it go then too
    const [rise, leave] = PRICE[Math.min(k, PRICE.length - 1)];
    g.rises.push([q + 1, rise, g.pos >= 1.05 ? leave / 3 : leave]);
  }

  // the event
  const cost = OPTION_COST[ev][option];
  spend(g, cost.hours, cost.cash, notes);
  let quarterMult = 1;
  if (ev === 'retention') {
    if (option === 0) { g.bigCut += 0.03; g.dep.call = clamp(g.dep.call - 10); notes.push('wobble-discount'); }
    else if (g.plans) { g.dep.call = clamp(g.dep.call + 10); notes.push('wobble-held'); }
    else { const out = g.big * 0.12; g.big -= out; g.lost += out; notes.push('wobble-lost'); }
  } else if (ev === 'position') {
    if (option === 0) { g.posAt.push([q + 2, 0.1]); notes.push('rebrand-bought'); }
    else { g.posAt.push([q + 1, 0.05]); notes.push('rebrand-asked'); }
  } else if (ev === 'delivery') {
    if (option === 0) { g.capNext = g.cap * 1.08; g.gpAdj -= HIRE_GP; g.hired = true; notes.push('hired'); }
    else { const out = g.oth * 0.02; g.oth -= out; g.lost += out; g.gpAdj += out * (START.margin - 0.15); notes.push('handed-back'); }
  } else if (option === 0) { g.sellNext += 0.15; g.dep.close = clamp(g.dep.close + 20); quarterMult = 0.9; notes.push('pitch-shared'); }
  else { g.dep.close = clamp(g.dep.close - 5); notes.push('pitch-waited'); }

  const hold = g.sell; g.sell *= quarterMult;
  const r = sum(g, q);
  g.sell = hold;
  if (r.turnedAway > 0) notes.push('turned-away');
  if (r.demand / g.cap > FULL) { g.othNext += 0.01; notes.push('late'); }
  const out: Quarter = { q, lever: n, event: ev, option, rev: r.rev, gp: r.gp, util: r.util, turnedAway: r.turnedAway, conc: (r.bigRev / r.rev) * 100, notes };
  g.quarters.push(out);
  g.pending = null; g.q = q + 1;
  return out;
}

export interface Result {
  goal: Goal; code: string;
  rev: number; gp: number;                 // a year, at the pace of the fourth quarter (thousands)
  revGain: number; gpGain: number;
  bridge: { n: number; v: number }[];      // a year, by lever number; n 0 is clients who left or bought less
  onWay: number;                           // more a year, by the second quarter of next year, from levers pulled late
  conc: number; dep: Game['dep']; depAvg: number; depGain: number;
  hired: boolean; hoursLeft: number; cashSpent: number; util: number;
  levers: number[];
  metric: number;                          // the one figure the choice is judged on
  tier: 0 | 1 | 2;                         // 2: did what they chose; 1: part of the way; 0: no
  flag: '' | 'bigger' | 'gp-fell';
}

// The lines each choice is judged against, set from the balance runs (design.md).
export const BARS: Record<Goal, [number, number]> = {
  0: [380, 200],    // gross profit added a year, with nobody hired
  1: [1000, 600],  // revenue added a year
  2: [1.6, 1.0],    // points off the biggest client's share, gross profit no lower
  3: [16.5, 10],    // points added to the average of the three numbers
};

export function result(g: Game): Result | null {
  if (g.q <= 4) return null;
  const r = sum(g, 4);
  // the next two quarters with no new lever: what is still on its way
  const f: Game = { ...g, posAt: [...g.posAt], rises: [...g.rises], dep: { ...g.dep } };
  arrive(f, 5, []); arrive(f, 6, []);
  const later = sum(f, 6);
  const rev = r.rev * 4, gp = r.gp * 4;
  const conc = (r.bigRev / r.rev) * 100;
  const avg = (d: Game['dep']) => (d.start + d.close + d.call) / 3;
  const depAvg = avg(g.dep), depGain = depAvg - avg(START.dep);
  const revGain = rev - START_REV * 4, gpGain = gp - START_GP * 4;
  // A safer firm is judged on the share the others grew past, so work the biggest client took away doesn't count.
  const bigKept = Math.max(r.bigRev, START.big);
  const safer = (START.big / START_REV) * 100 - (bigKept / (r.rev - r.bigRev + bigKept)) * 100;
  const metric = [gpGain, revGain, safer, depGain][g.goal];
  const [top, mid] = BARS[g.goal];
  let tier: 0 | 1 | 2 = metric >= top ? 2 : metric >= mid ? 1 : 0;
  let flag: Result['flag'] = '';
  if (g.goal === 0 && g.hired && tier > 0) { tier = (tier - 1) as 0 | 1; flag = 'bigger'; }
  if (g.goal !== 0 && gpGain < 0 && tier > 0) { tier = (tier - 1) as 0 | 1; flag = 'gp-fell'; }
  const bridge = Object.entries(r.by).map(([n, v]) => ({ n: +n, v: v * 4 })).filter((b) => Math.abs(b.v) >= 1);
  if (Math.abs(r.lost) >= 0.25) bridge.push({ n: 0, v: r.lost * 4 });
  return {
    goal: g.goal, code: encode(g), rev, gp, revGain, gpGain, bridge, onWay: Math.max(0, (later.rev - r.rev) * 4),
    conc, dep: { ...g.dep }, depAvg, depGain, hired: g.hired, hoursLeft: g.hours, cashSpent: START.cash - g.cash, util: r.util,
    levers: g.pulls.map((p) => p.n), metric, tier, flag,
  };
}

/** A finished game as a short code for the link: choice, four levers, the order of the events, four answers. */
export function encode(g: Game): string {
  const levers = g.quarters.map((x) => (x.lever % 10).toString()).join('');
  const answers = g.quarters.reduce((a, x, i) => a | (x.option << i), 0).toString(16);
  return `${g.goal}${levers}${String.fromCharCode(97 + g.order)}${answers}`;
}

/** Play a code back. null when it isn't a game anyone could have played. */
export function replay(code: string): Game | null {
  const m = /^([0-3])(\d{4})([a-x])([0-9a-f])$/.exec(code);
  if (!m) return null;
  const g = newGame(+m[1] as Goal, m[3].charCodeAt(0) - 97);
  const answers = parseInt(m[4], 16);
  for (let i = 0; i < 4; i++) {
    if (!pull(g, +m[2][i] || 10)) return null;
    if (!choose(g, ((answers >> i) & 1) as 0 | 1)) return null;
  }
  return g;
}
