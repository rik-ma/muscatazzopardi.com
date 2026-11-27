// src/data/lever-details.ts — what the Growth Levers page says about each lever beyond its name and one line
// (those stay in ./levers.ts, the single source). Master copy for Richard: content/pages/growth-levers.md.
//
// Public, per the framework v2.2, section 11: the parts of each lever, its first question ("Start with"), what points
// elsewhere ("Wrong lever when"), the bridge, the three statements and one worked example. Private, and never added
// here: how I weigh the levers for one firm, how one is chosen among candidates, the quote and billing analysis, the
// plan and its stop results.
//
// Brackwell Controls is a made-up firm; every figure is invented. Each line below is labeled so on the page.
import { leverGroups, crossCutters } from './levers';

export const slug = (name: string) => name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

export interface LeverDetail {
  /** set before the list of parts, when the list needs a word */
  partsNote?: string;
  parts: string[];
  startWith: string;
  wrongWhen: string;
  brackwell: string;
  /** extra paragraphs, for the levers that get more room */
  more?: string[];
}

export const BRACKWELL_LABEL = 'Brackwell Controls is a made-up firm; every figure is invented.';
export const BRACKWELL_INTRO = 'It has 64 people, and it designs and installs control systems for food and drink plants.';
export const BRACKWELL_PLANTS = { all: 42, agreement: 9 };

/** Keyed by lever number. */
export const details: Record<number, LeverDetail> = {
  1: {
    parts: [
      'A map of what each client buys, and from whom',
      'Your quote record: what you quoted, to whom, and what you won',
      'Their other sites, divisions and budget holders',
      'Account conversations you plan ahead',
      'Proposals to existing clients, counted',
      'Someone with hours and pay tied to it',
    ],
    startWith: 'For each of your twenty largest clients, list what they bought from you last year, line by line.',
    wrongWhen: 'The account is already a quarter of your revenue, or the people who would deliver the extra work are at full stretch.',
    brackwell: 'Brackwell has installed systems at 42 plants and invoices every one of them. Nine have its service agreement. The other 33 buy their servicing from someone else.',
    more: [
      'If you offer six services and a client regularly buys two, the other four are funding your competition.',
      'Most firms pay nobody to grow a client they already have, and owners get more of a thrill from a new name than from a bigger account. So I put a number on account growth, and we check it as often as we count new clients.',
    ],
  },
  2: {
    parts: [
      'Rates and price lists',
      'A discount floor for everyone, you included, with every exception logged',
      'A scope rule for quotes: what is in, what is out, and the rate for work beyond it',
      'Clients you serve at a loss',
      'Your most repeated work, at a fixed scope and a stated price',
      'What a seller earns on packaged work',
      'Contract terms: yearly price steps and notice',
    ],
    startWith: 'The date of the last price rise for each of your twenty largest clients, and your three most repeated pieces of work.',
    wrongWhen: 'A buyer could swap your proposal for a competitor’s and notice only the price. Work on your position first.',
    brackwell: 'Accounts 2 to 20 have paid the same rates for three years, and the owner gives bigger discounts than anyone else at the firm.',
  },
  3: {
    parts: [
      'A written rule for when a client counts as lapsed',
      'Four lists: lapsed clients, quotes that never closed, buyers who changed jobs, and contacts who went quiet',
      'A reason to get back in touch',
      'One name on each list',
    ],
    startWith: 'Four counts: clients past your lapse rule, quotes from the last three years that never closed, buyers at client firms who changed jobs, and contacts nobody has spoken to for a year.',
    wrongWhen: 'The client left over a failure you haven’t fixed. If your lapsed list grows every year, work on retention.',
    brackwell: 'Brackwell sent eleven quotes in the last three years that never closed. Nobody has called any of those plant managers since.',
  },
  4: {
    parts: [
      'Knowing which clients would refer you',
      'A sentence other people can repeat',
      'Recording the source when work starts',
      'Thanking the person who sent it, and telling them what happened',
    ],
    startWith: 'Where your last ten new clients came from, from your records.',
    wrongWhen: 'Nobody outside your firm can say what you do, or the people who refer you are your own network and they are retiring.',
    brackwell: 'Six of Brackwell’s last ten new clients came through one retired plant engineer, a friend of the owner.',
  },
  5: {
    parts: ['A partner who shares your buyers', 'Written terms: shares, who registers a deal, who owns the client', 'A named owner on each side'],
    startWith: 'The revenue each of your three largest partners started, as opposed to touched.',
    wrongWhen: 'Your own people disagree about what the partnership is for.',
    brackwell: 'A packaging-line builder brings Brackwell into two or three jobs a year on a handshake.',
  },
  6: {
    partsNote: 'Owners rarely look past the first two.',
    parts: [
      'The message, taken from your position',
      'Buyers finding you: search, AI answers, directories',
      'Proof: case stories, reviews, what others say',
      'Material for each stage of a long purchase, and for each person in the buying group',
      'Staying present between conversations',
      'Your own list of subscribers and contacts',
      'How fast you answer a new lead, and who answers',
      'Knowing what worked',
    ],
    startWith: 'The hours a week and the share of revenue you spend on it, and the size of your own list today and a year ago.',
    wrongWhen: 'Your firm is full, or your homepage would read as true under a competitor’s logo.',
    brackwell: 'The owner asked for more marketing and a second trade show. His commissioning team was already full.',
  },
  7: {
    parts: [
      'Choosing rooms by who attends',
      'Named accounts and booked meetings before you go',
      'Who goes, and what they give',
      'Rooms you host yourself',
      'Follow-up within days',
      'Senior days, counted as a cost',
    ],
    startWith: 'Last year’s events, their full cost including senior days, and what anyone can trace to each.',
    wrongWhen: 'Your buyers never gather, or nobody will be free to follow up.',
    brackwell: 'Brackwell takes a booth at one show a year. Last year nobody booked a meeting before it, and the team followed up five weeks later.',
    more: ['At one event I set up a short session for a client with 12 buyers from their market. Six of the twelve booked meetings afterward.'],
  },
  8: {
    parts: [
      'A short named list by segment',
      'One written reason for each account',
      'A named sender at your own address',
      'A few touches over a few weeks, then stop',
      'A senior practitioner on the first call',
    ],
    startWith: 'The list of accounts you are going after this quarter, with one reason for each in a sentence.',
    wrongWhen: 'You can’t say why this account should care, or an outside agency with no feel for the work would do the sending.',
    brackwell: 'There are about 300 food and drink plants within a day’s drive. Nobody at Brackwell has a list of the twenty it wants most.',
  },
  9: {
    parts: ['The client problem', 'A first buyer before you build', 'Who builds it', 'Who sells it, and how you pay them', 'The price', 'The result at which you stop'],
    startWith: 'What clients have asked for that you turned down or sent elsewhere.',
    wrongWhen: 'You haven’t touched the Deepen levers and your market is growing.',
    brackwell: 'Three clients have asked Brackwell for remote monitoring. It sent all three to another supplier.',
  },
  10: {
    parts: [
      'The one thing that changes: sector, region or kind of buyer',
      'The proof you lack there',
      'The route in: direct, a partner or a hire',
      'A lead who doesn’t also run the core',
      'Margin after the cost of entry',
    ],
    startWith: 'Every sector and region you invoiced in the last two years, with revenue.',
    wrongWhen: 'Your own segment is growing and you haven’t touched the Deepen levers.',
    brackwell: 'A pharmaceutical plant asked Brackwell to quote last year. Every reference it could offer came from food and drink, and it lost.',
  },
};

/** Every lever with its address on the page (/growth-levers#account-growth). */
export const leverList = leverGroups.flatMap((g) => g.levers.map((l) => ({ ...l, group: g.name, id: slug(l.name), ...details[l.n] })));
export const leverId = (n: number) => leverList.find((l) => l.n === n)!.id;

/** The four that cut across, with the side of the square each one draws (the framework's own four words). */
export const cutterSides = ['Chosen', 'Won', 'Delivered', 'Kept'];
export const cutterList = crossCutters.map((c, i) => ({ ...c, id: slug(c.name), side: cutterSides[i], edge: (['t', 'r', 'b', 'l'] as const)[i] }));
export const BRACKWELL_SELLING = 'Most of the bids Brackwell recorded as “lost on price” were late requests to quote from outside its sector.';
export const BRACKWELL_FOUNDATION = 'The operations director “owned growth” until the week a large project came in.';
export const BRACKWELL_CYCLE = 'Brackwell’s owner opened with “we need more marketing and a second trade show.” The first lever was Account growth: the service manager took the service agreement to the 33 plants without one. Two repairs ran beside it. Everyone kept to the price list the firm already had, the owner included, and a second named person joined the largest account.';
/** The three numbers at Brackwell, in tenths (invented): started, closed, first call. */
export const BRACKWELL_NUMBERS = [2, 1, 3];

/** How you know each choice worked. Keyed by the order of `choices` in ./levers.ts. */
export const choiceWorked = [
  'Gross profit per person rises while headcount and your own week stay flat.',
  'Gross profit grows, and you hire a little ahead of it.',
  'The make-up of your revenue changes. A top client falling from 33% of revenue to 28% in a year is a good result.',
  'You see the three numbers improve.',
];

/** The bridge: last year's revenue to this year's, every client tagged once. `lever` is a lever number, `cutter` a cross-cutter's index. */
export const bridge: { sign: '+' | '-'; text: string; lever?: number[]; cutter?: number; note?: string }[] = [
  { sign: '+', text: 'Clients you kept, buying more', lever: [1] },
  { sign: '+', text: 'Price on the same work', lever: [2] },
  { sign: '-', text: 'Clients you kept, buying less', cutter: 3 },
  { sign: '-', text: 'Clients you lost', cutter: 3 },
  { sign: '+', text: 'People who knew you, revived', lever: [3] },
  { sign: '+', text: 'New clients, by how the first conversation started', lever: [4, 5, 6, 7, 8] },
  { sign: '+', text: 'Revenue you bought', note: 'Outside the ten' },
];

/** "What your numbers might mean": the framework's wording. `to` is an address higher up the page. */
export const symptoms: { say: string; might: { text: string; to?: string }[] }[] = [
  {
    say: '“We need more marketing.”',
    might: [
      { text: 'A real shortage of chances.' },
      { text: 'Or enough chances and a poor win rate.', to: 'selling' },
      { text: 'Or a full firm that charges too little.', to: 'pricing-and-packaging' },
      { text: 'Or a conversation about price, handover or a hire that marketing lets you avoid.' },
    ],
  },
  {
    say: 'Revenue is flat, clients are staying, everyone is busy.',
    might: [
      { text: 'Prices have not moved.', to: 'pricing-and-packaging' },
      { text: 'Or each client gives you the same share as before.', to: 'account-growth' },
      { text: 'Or the firm is full.', to: 'delivery-capacity' },
      { text: 'Or your own hours are the cap.', to: 'foundation' },
    ],
  },
  {
    say: 'You win when you are in the meeting and lose when you are not.',
    might: [
      { text: 'Nobody else has learned to sell.', to: 'selling' },
      { text: 'Or only you can explain the offer.', to: 'position-and-reputation' },
      { text: 'Or you win by discounting.', to: 'pricing-and-packaging' },
    ],
  },
];
