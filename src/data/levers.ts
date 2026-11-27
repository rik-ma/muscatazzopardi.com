// src/data/levers.ts — THE single source of truth for the growth levers.
//
// Source: the public edition of the framework, v2.2
// (C:/Claude/RMA/Site/redesign/content/levers/v2.2-public-edition.md).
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
    summary: 'People who already know your firm.',
    levers: [
      { n: 1, name: 'Account growth', line: 'You win more of what your current clients spend on work like yours. The money a client spends in your field that doesn’t come to you goes to your competitors.' },
      { n: 2, name: 'Pricing and packaging', line: 'You charge properly for the work you already do, and you sell your most repeated work at a fixed scope and price.' },
      { n: 3, name: 'Reactivation', line: 'Someone at your firm goes back, by name, to past clients, to people you quoted who never bought, to buyers who moved company, and to contacts who went quiet.' },
    ],
  },
  {
    name: 'Widen',
    summary: 'New buyers for what you already sell.',
    levers: [
      { n: 4, name: 'Referrals', line: 'A client or a peer who has seen your work puts their own name behind an introduction.' },
      { n: 5, name: 'Partnerships', line: 'Another firm sells your work, or sells alongside you, on written terms.' },
      { n: 6, name: 'Marketing', line: 'You publish and pay so that buyers who have not dealt with you find you, list you, and still trust you when a purchase takes months or years.' },
      { n: 7, name: 'In-person', line: 'Your people get into a room with buyers before anyone has asked for a meeting: shows, talks, dinners, visits to your own site.' },
      { n: 8, name: 'Direct approach', line: 'Someone at your firm picks named accounts that have not asked, and opens the conversation with a reason that is about them.' },
    ],
  },
  {
    name: 'Transform',
    summary: 'Something new.',
    levers: [
      { n: 9, name: 'New offers', line: 'You build something your clients could not buy from you before.' },
      { n: 10, name: 'New markets', line: 'You take what already works to a sector, a region or a kind of buyer where nobody knows you, and you change one thing at a time.' },
    ],
  },
];

/** The four things that cut across all ten levers. */
export const crossCutters: { name: string; line: string }[] = [
  { name: 'Position and reputation', line: 'Buyers choose you.' },
  { name: 'Selling', line: 'You win the work.' },
  { name: 'Delivery capacity', line: 'You deliver it.' },
  { name: 'Retention', line: 'You keep the client.' },
];

/** "First, choose what the growth is for." */
export const choices: { name: string; line: string }[] = [
  { name: 'Earn more without getting bigger', line: 'More profit from the team you have and the hours you work now.' },
  { name: 'A bigger firm', line: 'More clients, more people, more revenue.' },
  { name: 'A safer firm', line: 'The same firm, less exposed to one client, one sector or one person.' },
  { name: 'A firm that runs without me', line: 'Ready to hand over, sell or step back from.' },
];

/** "The foundation: growth that doesn’t need you." Three numbers, counted every cycle. */
export const foundation: string[] = [
  'The share of new revenue where someone other than you started the conversation.',
  'The share of new revenue that someone other than you closed.',
  'The share of revenue from your twenty largest clients where the client’s first call goes to someone other than you.',
];

/** Total count, for prose ("one of {LEVER_COUNT}"). */
export const LEVER_COUNT = leverGroups.reduce((sum, g) => sum + g.levers.length, 0);

/** Written-out count for headlines. Extend if the tool ever grows (the count words above twelve are left out on purpose). */
const WORDS: Record<number, string> = { 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven', 12: 'twelve' };
export const LEVER_COUNT_WORD = WORDS[LEVER_COUNT] ?? String(LEVER_COUNT);
