// src/scripts/tools/lever-game.ts: the sums behind /tools/pull-one-lever. A game, with invented numbers.
// No DOM in this file: the page (src/pages/tools/pull-one-lever.astro) draws it, and the balance script
// (C:/Claude/RMA/Site/redesign/game/balance.mjs) plays it thousands of times. Design notes: redesign/game/design.md.
// Levers are keyed by their number in src/data/levers.ts (1 to 10); names and lines stay there.
// Money is in thousands a quarter unless a name says otherwise. Nothing here is how the audit chooses a lever.
//
// Version 2 (after the outside play-test): a second pull of a lever systemizes it (half the owner's hours, ten points
// on one of the three numbers, and for the levers a team can run, work a quarter sooner); a lever that is new this
// year costs SWITCH hours after the first; a price rise reaches clients as they renew, a quarter of them a quarter;
// hiring is a cost against gross profit only while the new people are idle; every event's effect lands inside the year.

export type Goal = 0 | 1 | 2 | 3; // the four choices, in the order of `choices` in levers.ts
export type EventId = 'retention' | 'position' | 'delivery' | 'selling';
export const EVENTS: EventId[] = ['retention', 'position', 'delivery', 'selling'];
/** Why revenue left. The page names each one. */
export type Cause = 'price' | 'wobble' | 'discount' | 'handed' | 'late' | 'hours';
export const CAUSES: Cause[] = ['price', 'wobble', 'discount', 'handed', 'late', 'hours'];
type Dep = 'start' | 'close' | 'call';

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
  rep: number[];                // what the second, third and fourth pull are worth, against the first
  lead?: boolean;               // a team can run it: a later pull starts a quarter further along
  sell?: number; pos?: number;  // how much selling and position move it (0 none, 1 fully)
  toBig?: number;               // share that comes from the biggest client
  dep?: Partial<Record<Dep, number>>; // what the first pull does to the three numbers
  sys: Dep;                     // the number that moves when a later pull hands the lever to the team
}
export const SPECS: Record<number, Spec> = {
  1: { hours: 30, cash: 20, ramp: [35, 90, 115, 125, 130, 130], rep: [0.8, 0.4, 0.2], lead: true, toBig: 0.15, dep: { call: 10 }, sys: 'call' },
  2: { hours: 40, cash: 10, ramp: [0, 1, 2, 3, 4, 4], rep: [1, 1, 1], dep: { close: 5 }, sys: 'close' },   // pricing: see PRICE below
  3: { hours: 20, cash: 10, ramp: [50, 145, 165, 155, 140, 120], rep: [0.7, 0.35, 0.2], lead: true, sell: 0.5, dep: { start: 10 }, sys: 'start' },
  4: { hours: 50, cash: 0, ramp: [0, 95, 165, 205, 220, 220], rep: [1, 0.45, 0.25], lead: true, sell: 1, dep: { start: -5 }, sys: 'start' },
  5: { hours: 60, cash: 30, ramp: [0, 0, 100, 215, 290, 330], rep: [0.8, 0.6, 0.4], sell: 1, pos: 0.5, dep: { start: 10, close: 5 }, sys: 'start' },
  6: { hours: 25, cash: 110, ramp: [0, 25, 90, 170, 240, 300], rep: [1.15, 1.3, 1.5], sell: 1, pos: 1, dep: { start: 5 }, sys: 'start' },
  7: { hours: 90, cash: 50, ramp: [30, 110, 150, 150, 135, 120], rep: [0.6, 0.35, 0.2], sell: 1, pos: 1, dep: { start: -5, close: -5 }, sys: 'close' },
  8: { hours: 45, cash: 25, ramp: [0, 60, 140, 200, 230, 250], rep: [0.85, 0.45, 0.25], lead: true, sell: 1, pos: 0.5, dep: { start: 10, close: 10 }, sys: 'close' },
  9: { hours: 90, cash: 100, ramp: [0, 0, 80, 190, 330, 440], rep: [0.5, 0.3, 0.2], toBig: 0.25, sys: 'call' },
  10: { hours: 100, cash: 180, ramp: [0, 0, 40, 150, 290, 420], rep: [0.6, 0.4, 0.3], sell: 1, pos: 1, sys: 'start' },
};
/** The levers that work with people who already know the firm, or cost no cash: the ones owners tend to skip. */
export const PLAIN = [1, 2, 3, 4];
// A price rise on the other clients, by pull: [rise, share of their work that leaves]. A quarter of the clients renew
// each quarter from the one after the notice, so a rise takes four quarters to reach all of them.
const PRICE: [number, number][] = [[0.04, 0.015], [0.025, 0.015], [0.015, 0.03], [0.01, 0.04]];
export const SWITCH = 15;          // owner hours to start a lever that is new this year, after the first
export const HOUR_SLIP = 2.5;      // revenue a quarter that slips for every owner hour taken from running the firm
const HIRE_GP = 45;                // two more people in delivery, a quarter, from the quarter they start
const HIRE_CAP = 0.1;             // the capacity they add
const HIRE_MARGIN = HIRE_GP / (START.cap * HIRE_CAP); // work they deliver carries no second charge for their pay
const FULL = 0.97;                 // above this, deliveries run late and a few clients leave
export const PITCH = 11;           // the bridge's key for the pitches of the selling event

/** What each event option costs before the player picks it. */
export const OPTION_COST: Record<EventId, [{ hours: number; cash: number }, { hours: number; cash: number }]> = {
  retention: [{ hours: 30, cash: 0 }, { hours: 0, cash: 0 }],
  position: [{ hours: 0, cash: 150 }, { hours: 15, cash: 0 }],
  delivery: [{ hours: 0, cash: 60 }, { hours: 0, cash: 0 }],
  selling: [{ hours: 0, cash: 0 }, { hours: 30, cash: 0 }],
};

export interface Part { i: number; n: number; q: number; v: number } // one pull's revenue in a quarter (i: its place in pulls; -1 the pitches)
export interface Quarter {
  q: number; lever: number; k: number; event: EventId; option: 0 | 1;
  rev: number; gp: number; util: number; turnedAway: number; conc: number;
  parts: Part[]; lost: Record<Cause, number>;
  metric: number;              // the judged figure after this quarter
  hours: number;               // the owner's hours this quarter, lever and event
  notes: string[];             // codes the page turns into sentences
}
export interface Game {
  goal: Goal; order: number; events: EventId[];
  q: number;                   // the quarter being played, 1 to 4; 5 when the year is over
  pulls: { n: number; q: number; k: number }[]; // k: how many times this lever was pulled before
  pending: number | null;      // the lever pulled this quarter, waiting for the event
  big: number; oth: number; cap: number; capNext: number;
  rises: { i: number; q: number; rise: number; leave: number }[]; // price rises, by the pull that gave notice
  bigCut: number; gpAdj: number; pitch: number;
  sell: number; sellNext: number; pos: number; posAt: [number, number][];
  othNext: number;             // share of the other clients' work that leaves next quarter
  hours: number; cash: number; over: number;
  dep: { start: number; close: number; call: number };
  plans: number;               // the quarter the account leads wrote their plans; 0 when they have none
  hiredAt: number;             // the quarter the two new people start; 0 when nobody was hired
  lost: Record<Cause, number>; // revenue a quarter that left, by cause ('discount' is worked out in sum)
  quarters: Quarter[];
}

// Every order of the four events in which each answer's effect can land inside the year: a hire starts the quarter
// after, and so does a rebrand, so neither event comes in quarter four.
const ORDERS: EventId[][] = (() => {
  const out: EventId[][] = [];
  const go = (rest: EventId[], got: EventId[]) => {
    if (!rest.length) { if (got[3] !== 'delivery' && got[3] !== 'position') out.push(got); return; }
    rest.forEach((e, i) => go([...rest.slice(0, i), ...rest.slice(i + 1)], [...got, e]));
  };
  go(EVENTS, []);
  return out;
})();
export const ORDER_COUNT = ORDERS.length; // 12

const noLoss = (): Record<Cause, number> => ({ price: 0, wobble: 0, discount: 0, handed: 0, late: 0, hours: 0 });

export function newGame(goal: Goal, order: number): Game {
  return {
    goal, order: order % ORDER_COUNT, events: ORDERS[order % ORDER_COUNT], q: 1, pulls: [], pending: null,
    big: START.big, oth: START.oth, cap: START.cap, capNext: START.cap,
    rises: [], bigCut: 0, gpAdj: 0, pitch: 0, sell: START.sell, sellNext: START.sell, pos: START.pos, posAt: [],
    othNext: 0, hours: START.hours, cash: START.cash, over: 0,
    dep: { ...START.dep }, plans: 0, hiredAt: 0, lost: noLoss(), quarters: [],
  };
}

const clamp = (x: number) => Math.max(0, Math.min(100, x));
const five = (x: number) => Math.ceil(x / 5) * 5;

/** What a lever costs now: the hours (half on a later pull, SWITCH more for a lever that is new after the first),
 *  whether the owner has the cash for it, and how many hours short they are. */
export function leverCost(g: Game, n: number) {
  const s = SPECS[n];
  const k = g.pulls.filter((p) => p.n === n).length;
  const fresh = k === 0 && g.pulls.length > 0;
  const hours = k > 0 ? five(s.hours / 2) : s.hours + (fresh ? SWITCH : 0);
  return { hours, cash: s.cash, ok: g.cash >= s.cash, short: Math.max(0, hours - Math.max(0, g.hours)), again: k, fresh };
}
export function optionOk(g: Game, option: 0 | 1) {
  const lever = g.pending === null ? 0 : SPECS[g.pending].cash;
  return g.cash - lever >= OPTION_COST[g.events[g.q - 1]][option].cash;
}
/** The hours an answer would leave the owner short of, after this quarter's lever. */
export function optionShort(g: Game, option: 0 | 1) {
  const left = Math.max(0, g.hours - (g.pending === null ? 0 : leverCost(g, g.pending).hours));
  return Math.max(0, OPTION_COST[g.events[g.q - 1]][option].hours - left);
}

/** In which of the next four quarters a lever pulled now pays: 0 nothing much yet, 1 paying. */
export function pays(g: Game, n: number): number[] {
  const s = SPECS[n], top = Math.max(...s.ramp);
  const ahead = s.lead && g.pulls.some((p) => p.n === n) ? 1 : 0;
  return [0, 1, 2, 3].map((i) => (s.ramp[Math.min(i + ahead, s.ramp.length - 1)] >= top * 0.25 ? 1 : 0));
}

function lose(g: Game, cause: Cause, from: 'big' | 'oth', amount: number) {
  g[from] -= amount; g.lost[cause] += amount;
}

function spend(g: Game, hours: number, cash: number, notes: string[]) {
  g.cash -= cash;
  const had = Math.max(0, g.hours);
  g.hours -= hours;
  const short = Math.max(0, hours - had);
  if (short > 0) {
    // hours the owner doesn't have come out of running the firm, and delivery slips
    g.over += short;
    lose(g, 'hours', 'oth', short * HOUR_SLIP);
    if (!notes.includes('hours-short')) notes.push('hours-short');
  }
}

function bump(g: Game, d: Spec['dep']) {
  if (!d) return;
  for (const k of ['start', 'close', 'call'] as const) if (d[k]) g.dep[k] = clamp(g.dep[k] + d[k]!);
}

export function pull(g: Game, n: number): boolean {
  if (g.q > 4 || g.pending !== null || !SPECS[n] || !leverCost(g, n).ok) return false;
  g.pending = n;
  return true;
}
export function unpull(g: Game) { g.pending = null; }

/** The revenue a quarter each pull brings in quarter q, before capacity. Pricing is apart: it needs no capacity. */
function streams(g: Game, q: number) {
  const out: (Part & { toBig: number })[] = [];
  g.pulls.forEach((p, i) => {
    if (p.n === 2 || p.q > q) return;
    const s = SPECS[p.n];
    const at = Math.min(q - p.q + (p.k > 0 && s.lead ? 1 : 0), s.ramp.length - 1);
    let v = s.ramp[at] * (p.k > 0 ? s.rep[Math.min(p.k, s.rep.length) - 1] : 1);
    if (s.sell) v *= 1 - s.sell + s.sell * g.sell;
    if (s.pos) v *= 1 - s.pos + s.pos * g.pos;
    if (p.n === 9 && g.plans && g.plans <= p.q) v *= 1.15;
    out.push({ i, n: p.n, q: p.q, v, toBig: s.toBig ?? 0 });
  });
  if (g.pitch > 0) out.push({ i: -1, n: PITCH, q: 0, v: g.pitch, toBig: 0 });
  return out;
}

interface Sum { rev: number; gp: number; util: number; demand: number; turnedAway: number; bigRev: number; parts: Part[]; lost: Record<Cause, number> }
function sum(g: Game, q: number): Sum {
  const st = streams(g, q);
  const extra = st.reduce((a, s) => a + s.v, 0);
  const demand = g.big + g.oth + extra;
  const turnedAway = Math.max(0, demand - g.cap);
  const keep = extra > 0 ? Math.max(0, extra - turnedAway) / extra : 1;
  const parts: Part[] = [];
  let bigExtra = 0;
  for (const s of st) { parts.push({ i: s.i, n: s.n, q: s.q, v: s.v * keep }); bigExtra += s.v * keep * s.toBig; }
  const vol = g.big + g.oth + extra * keep;
  let priceRev = 0;
  for (const r of g.rises) {
    const v = g.oth * r.rise * Math.min(1, Math.max(0, q - r.q) / 4);
    priceRev += v;
    parts.push({ i: r.i, n: 2, q: r.q, v });
  }
  const cut = g.big * g.bigCut;
  const hire = g.hiredAt && q >= g.hiredAt ? Math.max(0, vol - START.cap) * HIRE_MARGIN - HIRE_GP : 0;
  return {
    rev: vol + priceRev - cut, gp: vol * START.margin + priceRev - cut + g.gpAdj + hire,
    util: Math.min(demand, g.cap) / g.cap, demand, turnedAway,
    bigRev: g.big * (1 - g.bigCut) + bigExtra, parts, lost: { ...g.lost, discount: cut },
  };
}

/** What was set in motion earlier and reaches its date in quarter q. */
function arrive(g: Game, q: number, notes: string[]) {
  if (g.othNext > 0) { lose(g, 'late', 'oth', g.oth * g.othNext); g.othNext = 0; }
  g.cap = g.capNext; g.sell = g.sellNext;
  if (g.hiredAt === q) notes.push('hire-started');
  g.posAt = g.posAt.filter(([at, by]) => { if (at <= q) { g.pos += by; notes.push('rebrand-live'); return false; } return true; });
  for (const r of g.rises) {
    if (q <= r.q || q > r.q + 4) continue;
    lose(g, 'price', 'oth', (g.oth * r.leave) / 4);
    if (q === r.q + 1) notes.push('price-in');
  }
}

/** The four judged figures, as the firm stands after quarter q. */
function measure(g: Game, r: Sum) {
  const avg = (d: Game['dep']) => (d.start + d.close + d.call) / 3;
  // A safer firm is judged on the share the others grew past, so work the biggest client took away doesn't count.
  const bigKept = Math.max(r.bigRev, START.big);
  const safeShare = (bigKept / (r.rev - r.bigRev + bigKept)) * 100;
  const revGain = (r.rev - START_REV) * 4, gpGain = (r.gp - START_GP) * 4;
  const depAvg = avg(g.dep), depGain = depAvg - avg(START.dep);
  return { revGain, gpGain, safeShare, safer: (START.big / START_REV) * 100 - safeShare, depAvg, depGain };
}
const judged = (g: Game, m: ReturnType<typeof measure>) => [m.gpGain, m.revGain, m.safer, m.depGain][g.goal];

/** Answer this quarter's event; the quarter then runs. */
export function choose(g: Game, option: 0 | 1): Quarter | null {
  if (g.pending === null || !optionOk(g, option)) return null;
  const n = g.pending, q = g.q, ev = g.events[q - 1], notes: string[] = [];
  const s = SPECS[n], cost = leverCost(g, n), k = cost.again, had = g.hours;

  arrive(g, q, notes);

  // the lever
  spend(g, cost.hours, s.cash, notes);
  g.pulls.push({ n, q, k });
  if (k === 0) bump(g, s.dep);
  else g.dep[s.sys] = clamp(g.dep[s.sys] + (!(s.lead || n === 2) ? 5 : k === 1 ? 15 : 10)); // the team runs it now
  if (n === 1 && !g.plans) g.plans = q;
  if (n === 8 && k === 0) g.sellNext += 0.05;
  if (n === 2) {
    const [rise, leave] = PRICE[Math.min(k, PRICE.length - 1)];
    g.rises.push({ i: g.pulls.length - 1, q, rise, leave: g.pos >= 1.1 ? leave / 3 : g.pos >= 1.05 ? (leave * 2) / 3 : leave });
  }

  // the event
  const oc = OPTION_COST[ev][option];
  spend(g, oc.hours, oc.cash, notes);
  if (ev === 'retention') {
    if (option === 0) { g.bigCut += 0.03; g.dep.call = clamp(g.dep.call - 10); notes.push('wobble-discount'); }
    else if (g.plans) { g.dep.call = clamp(g.dep.call + 15); notes.push('wobble-held'); }
    else { lose(g, 'wobble', 'big', g.big * 0.12); notes.push('wobble-lost'); }
  } else if (ev === 'position') {
    if (option === 0) { g.posAt.push([q + 1, 0.15]); notes.push('rebrand-bought'); }
    else { g.pos += 0.05; notes.push('rebrand-asked'); }
  } else if (ev === 'delivery') {
    if (option === 0) { g.capNext = g.cap * (1 + HIRE_CAP); g.hiredAt = q + 1; notes.push('hired'); }
    else { const out = g.oth * 0.015; lose(g, 'handed', 'oth', out); g.gpAdj += out * (START.margin - 0.15); notes.push('handed-back'); }
  } else if (option === 0) {
    // the sales lead takes two of the three pitches and wins one; from now on two people close
    g.sell += 0.15; g.sellNext += 0.15; g.pitch += 35; g.dep.close = clamp(g.dep.close + 20); notes.push('pitch-shared');
  } else { g.pitch += 80; g.dep.close = clamp(g.dep.close - 5); notes.push('pitch-waited'); }

  const r = sum(g, q);
  if (r.turnedAway > 0) notes.push('turned-away');
  if (r.demand / g.cap > FULL) { g.othNext += 0.01; notes.push('late'); }
  const out: Quarter = {
    q, lever: n, k, event: ev, option, rev: r.rev, gp: r.gp, util: r.util, turnedAway: r.turnedAway, conc: (r.bigRev / r.rev) * 100,
    parts: r.parts, lost: r.lost, metric: judged(g, measure(g, r)), hours: had - g.hours, notes,
  };
  g.quarters.push(out);
  g.pending = null; g.q = q + 1;
  return out;
}

export type Style = 'one' | 'two' | 'hands' | 'attention' | 'four' | 'three';
export interface Result {
  goal: Goal; code: string;
  rev: number; gp: number;                 // a year, at the pace of the fourth quarter (thousands)
  revGain: number; gpGain: number;
  /** A year, by lever (n 11: the pitches): what it brings at the pace of quarter four, and what is still on its way. */
  bridge: { n: number; qs: number[]; v: number; way: number }[];
  losses: { cause: Cause; v: number }[];   // revenue a year that left, by cause (negative)
  onWay: number;                           // more a year, by the second quarter of next year, from levers pulled late
  conc: number; safeShare: number; dep: Game['dep']; depAvg: number; depGain: number;
  hired: boolean; hoursLeft: number; cashSpent: number; util: number;
  levers: number[]; answers: (0 | 1)[]; events: EventId[];
  metric: number;                          // the one figure the choice is judged on
  bar: number;                             // what "did it" takes
  tier: 0 | 1 | 2;                         // 2: did what they chose; 1: part of the way; 0: no
  flag: '' | 'bigger' | 'gp-fell';
  style: Style;
}

// The lines each choice is judged against, set from the balance runs (design.md).
export const BARS: Record<Goal, [number, number]> = {
  0: [450, 250],    // gross profit added a year, with nobody hired
  1: [1500, 900],   // revenue added a year
  2: [2.5, 1.5],     // points off the biggest client's share that came from the others growing
  3: [20, 10],      // points added to the average of the three numbers
};

function styleOf(g: Game): Style {
  const ns = g.pulls.map((p) => p.n);
  const distinct = new Set(ns).size;
  const ownerLed = ns.filter((n, i) => [4, 7, 9, 10].includes(n) && ns.indexOf(n) === i).length;
  if (distinct === 1) return 'one';
  if (g.hours < 0 || ownerLed >= 2) return 'hands';
  if (distinct === 2 && ns.filter((n) => n === ns[0]).length === 2) return 'two';
  if (ns.filter((n) => n === 6).length >= 2) return 'attention';
  return distinct === 4 ? 'four' : 'three';
}

export function result(g: Game): Result | null {
  if (g.q <= 4) return null;
  const r = sum(g, 4);
  // the next two quarters with no new lever: what is still on its way
  const f: Game = { ...g, posAt: [...g.posAt], rises: [...g.rises], dep: { ...g.dep }, lost: { ...g.lost } };
  arrive(f, 5, []); arrive(f, 6, []);
  const later = sum(f, 6);
  const m = measure(g, r);
  const metric = judged(g, m);
  const [top, mid] = BARS[g.goal];
  let tier: 0 | 1 | 2 = metric >= top ? 2 : metric >= mid ? 1 : 0;
  let flag: Result['flag'] = '';
  if (g.goal === 0 && g.hiredAt && tier > 0) { tier = (tier - 1) as 0 | 1; flag = 'bigger'; }
  if (g.goal !== 0 && m.gpGain < 0 && tier > 0) { tier = (tier - 1) as 0 | 1; flag = 'gp-fell'; }
  const rows = new Map<number, Result['bridge'][number]>();
  for (const p of r.parts) {
    const row = rows.get(p.n) ?? { n: p.n, qs: [], v: 0, way: 0 };
    const then = later.parts.find((x) => x.i === p.i && x.n === p.n);
    row.v += p.v * 4; row.way += Math.max(0, ((then ? then.v : p.v) - p.v) * 4);
    if (p.q) row.qs.push(p.q);
    rows.set(p.n, row);
  }
  const losses = CAUSES.map((cause) => ({ cause, v: -r.lost[cause] * 4 })).filter((l) => l.v <= -1);
  return {
    goal: g.goal, code: encode(g), rev: r.rev * 4, gp: r.gp * 4, revGain: m.revGain, gpGain: m.gpGain,
    bridge: [...rows.values()], losses, onWay: Math.max(0, (later.rev - r.rev) * 4),
    conc: (r.bigRev / r.rev) * 100, safeShare: m.safeShare, dep: { ...g.dep }, depAvg: m.depAvg, depGain: m.depGain,
    hired: !!g.hiredAt, hoursLeft: g.hours, cashSpent: START.cash - g.cash, util: r.util,
    levers: g.pulls.map((p) => p.n), answers: g.quarters.map((x) => x.option), events: [...g.events],
    metric, bar: top, tier, flag, style: styleOf(g),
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
  const m = /^([0-3])(\d{4})([a-l])([0-9a-f])$/.exec(code);
  if (!m) return null;
  const g = newGame(+m[1] as Goal, m[3].charCodeAt(0) - 97);
  const answers = parseInt(m[4], 16);
  for (let i = 0; i < 4; i++) {
    if (!pull(g, +m[2][i] || 10)) return null;
    if (!choose(g, ((answers >> i) & 1) as 0 | 1)) return null;
  }
  return g;
}

// A challenge link carries the whole year as one scrambled number, so the page can give the next owner the same
// choice and the same events and keep the first owner's levers out of sight until both have played.
const MASK = 0x7fffff, MUL = 5915587, XOR = 0x2b5a1d;
const INV = (() => { let x = MUL; for (let i = 0; i < 6; i++) x = Math.imul(x, 2 - Math.imul(MUL, x)); return x & MASK; })();
export function seal(code: string): string {
  const m = /^([0-3])(\d{4})([a-l])([0-9a-f])$/.exec(code);
  if (!m) return '';
  const n = ((+m[1] * 10000 + +m[2]) * 12 + (m[3].charCodeAt(0) - 97)) * 16 + parseInt(m[4], 16);
  return ((Math.imul(n, MUL) & MASK) ^ XOR).toString(36).padStart(5, '0');
}
export function unseal(seed: string): string | null {
  if (!/^[0-9a-z]{5}$/.test(seed)) return null;
  const x = parseInt(seed, 36);
  if (x > MASK) return null;
  const n = Math.imul(x ^ XOR, INV) & MASK;
  const answers = n % 16, order = Math.floor(n / 16) % 12, rest = Math.floor(n / 192);
  if (rest >= 40000) return null;
  const code = `${Math.floor(rest / 10000)}${String(rest % 10000).padStart(4, '0')}${String.fromCharCode(97 + order)}${answers.toString(16)}`;
  return replay(code) ? code : null;
}

/** The same year again (the choice, the events and the answers) with one plain lever the owner left alone, pulled
 *  every quarter. When they left several alone it is the one that does most for their choice; when they pulled all
 *  four once, it is the first of them. */
export function ghost(g: Game): { lever: number; game: Game; result: Result } | null {
  if (g.q <= 4) return null;
  const pulled = new Set(g.pulls.map((p) => p.n));
  let pool = PLAIN.filter((n) => !pulled.has(n));
  if (!pool.length) pool = [g.pulls.find((p) => PLAIN.includes(p.n))!.n];
  const tail = encode(g).slice(5);
  let best: { lever: number; game: Game; result: Result } | null = null;
  for (const n of pool) {
    const game = replay(`${g.goal}${String(n).repeat(4)}${tail}`);
    const res = game && result(game);
    if (game && res && (!best || res.tier > best.result.tier || (res.tier === best.result.tier && res.metric > best.result.metric))) best = { lever: n, game, result: res };
  }
  return best;
}
