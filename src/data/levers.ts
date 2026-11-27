// src/data/levers.ts — THE single source of truth for the growth levers.
//
// Richard may refresh the tool (names, count, grouping). Change it here and
// every page that imports this file updates. Pages that only mention the
// count in prose are listed in C:/Claude/RMA/Site/offer-decisions.md
// ("Growth levers register"); check that list after any change.
//
// Names and one line each only. The method (scoring, diagnosis, choosing a
// lever) stays private: never add it here.

export interface Lever {
  n: number;
  name: string;
  line: string;
}

export interface LeverGroup {
  name: string;
  summary: string;
  levers: Lever[];
}

export const leverGroups: LeverGroup[] = [
  {
    name: 'Deepen',
    summary: 'Get more from the clients who already trust you.',
    levers: [
      { n: 1, name: 'Pricing', line: 'Charging properly for the value you already deliver, starting with the accounts that haven’t seen an increase in years.' },
      { n: 2, name: 'Organic growth', line: 'Selling more to the clients you have, once you know how much of their spend you get.' },
      { n: 3, name: 'Reactivation', line: 'Winning back the clients who went quiet, with someone’s name on the job.' },
    ],
  },
  {
    name: 'Widen',
    summary: 'Win new clients on someone else’s credibility.',
    levers: [
      { n: 4, name: 'Referrals', line: 'Turning the clients who say they’d refer you into clients who do.' },
      { n: 5, name: 'Partnerships', line: 'Selling through firms your buyers already trust, once you’ve written down the economics.' },
      { n: 6, name: 'Marketing', line: 'Becoming the firm one kind of buyer knows for one thing, clearly enough to make their shortlist.' },
      { n: 7, name: 'In-person', line: 'Shows, talks and meetings, where people vouch for you face to face.' },
    ],
  },
  {
    name: 'Transform',
    summary: 'Change what you sell, who you sell to, or what you own.',
    levers: [
      { n: 8, name: 'New products', line: 'Turning the work you’ve delivered again and again into something with a fixed scope and price.' },
      { n: 9, name: 'New markets', line: 'Taking what already works to a new sector or region, one change at a time.' },
      { n: 10, name: 'M&A', line: 'Buying the capability, clients or reach you can’t build fast enough.' },
    ],
  },
];

export const layers: LeverGroup = {
  name: 'The three layers',
  summary: 'You don’t pull these once. Run them badly and you get less from every lever above.',
  levers: [
    { n: 11, name: 'Sales effectiveness', line: 'How well your team turns trust into revenue without discounting it away.' },
    { n: 12, name: 'Retention', line: 'Keeping the clients you have, and knowing how much of your revenue depends on the top five.' },
    { n: 13, name: 'Brand and reputation', line: 'Being the name buyers already know when they build a shortlist, whether they ask three peers or an AI tool.' },
  ],
};

/** Total count, for prose ("one of {LEVER_COUNT}"). */
export const LEVER_COUNT = leverGroups.reduce((sum, g) => sum + g.levers.length, 0) + layers.levers.length;

/** Written-out count for headlines. Extend if the tool ever grows. */
const WORDS: Record<number, string> = { 10: 'ten', 11: 'eleven', 12: 'twelve', 13: 'thirteen', 14: 'fourteen', 15: 'fifteen' };
export const LEVER_COUNT_WORD = WORDS[LEVER_COUNT] ?? String(LEVER_COUNT);

/** Where marketing sits, for "marketing is one of thirteen" lines. */
export const MARKETING_N = leverGroups.flatMap((g) => g.levers).find((l) => l.name === 'Marketing')?.n ?? 6;
