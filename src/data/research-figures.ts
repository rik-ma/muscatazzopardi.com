// The figures on each research page (components/research/Figure.astro picks the drawing by `type`), keyed by the research entry's slug. Every count
// is a figure from the entry's findings, drawn as squares: the figure in type is exact, the squares are rounded to the
// nearest whole square and the label says so where it matters. Ink is the group the figure counts, yellow a second
// group, an outline the rest.
import type { Kind } from '../scripts/tools/marks';

/** What a square is, and what each kind means. */
type KeyItem = { kind: Kind; text: string };

/** Shared by every figure. `id` is what a marker in the master points at: `<div data-fig="swap-by-trade"></div>` on its own
 *  line puts the figure with that id there. A figure without an `id` (or whose id no marker uses) goes after the facts block. */
interface Base {
  id?: string;
  /** Plain-text label for screen readers. */
  alt: string;
}

/** `squares`: a sentence, then one or more panels of 100 unit squares (components/research/Drawing.astro). `key` is the legend. */
export interface Fig extends Base {
  type?: 'squares';
  say: string;
  panels: { fig: string; label: string; counts: [Kind, number][]; cols?: number }[];
  key: KeyItem[];
}

/** `rows`: a labelled list. Each row is a label, the exact figure in type and a row of unit squares (components/research/Rows.astro).
 *  `value` is the share in percent (0 to 100): ink is `value`, yellow (a second group) is `second`, the rest is an outline.
 *  Rows draw in the order given. */
export interface RowsFig extends Base {
  type: 'rows';
  say: string;
  rows: { label: string; fig: string; note?: string; value: number; second?: number }[];
  key: KeyItem[];
  /** Squares in a row; the whole row is 100% (default 20, so one square is 5%). */
  squares?: number;
}

/** `shots`: a wall of anonymized screenshots under /images/research/<slug>/ (components/research/Shots.astro). The reveal sits
 *  behind a native <details> ("Which trade?"). Firm names, logos, phones, emails and addresses are blurred or removed. */
export interface ShotsFig extends Base {
  type: 'shots';
  say: string;
  items: { src: string; alt: string; width: number; height: number; reveal: string }[];
}

/** `pairs`: two headlines from different firms in the same trade, side by side, with the verdict (components/research/Pairs.astro).
 *  Real headlines only, never tied to a firm. `stops` is what only one firm could say ("a place", "a number"). */
export interface PairsFig extends Base {
  type: 'pairs';
  say: string;
  pairs: { trade: string; a: string; b: string; verdict: 'Could swap' | "Couldn't swap"; stops?: string[] }[];
}

/** `mock`: two made-up homepage headers, before and after, drawn in HTML and CSS (components/research/Mock.astro).
 *  `note` is required: every line about a made-up firm carries that label. `firm` is the wordmark (default "Brackwell Controls"). */
export interface MockFig extends Base {
  type: 'mock';
  say?: string;
  before: { label: string; headline: string; sub: string };
  after: { label: string; headline: string; sub: string };
  firm?: string;
  note: string;
}

/** `compare`: two screenshots side by side with a short label each, e.g. "2019" and "2026" (components/research/Compare.astro). */
export interface CompareFig extends Base {
  type: 'compare';
  say?: string;
  items: [CompareItem, CompareItem];
}
export interface CompareItem { src: string; alt: string; width: number; height: number; label: string }

export type AnyFig = Fig | RowsFig | ShotsFig | PairsFig | MockFig | CompareFig;

export const figures: Record<string, AnyFig[]> = {
  'what-b2b-firms-hire-to-grow': [
    {
      say: 'Of 100 firms with a growth role open, 64 were hiring for sales, 30 for account management and 25 for marketing. A firm can hire for more than one, so the three add up to more than 100.',
      alt: 'Three grids of 100 squares. Sales: 64 inked. Account management and customer success: 30 inked. Marketing: 25 inked.',
      panels: [
        { fig: '64', label: 'had a sales or new-business role open', counts: [['ink', 64], ['empty', 36]] },
        { fig: '30', label: 'had an account management or customer success role open', counts: [['ink', 30], ['empty', 70]] },
        { fig: '25', label: 'had a marketing role open', counts: [['ink', 25], ['empty', 75]] },
      ],
      key: [{ kind: 'ink', text: 'A firm with that role open' }, { kind: 'empty', text: 'A firm without it' }],
    },
    {
      say: 'Marketing was the only growth role open at one firm in eight.',
      alt: 'A row of eight squares with one inked: 807 of the 6,436 firms.',
      panels: [{ fig: '1 in 8', label: '807 of the 6,436 firms with a growth role open (12.5%)', counts: [['ink', 1], ['empty', 7]], cols: 8 }],
      key: [{ kind: 'ink', text: 'Marketing was the only growth role' }, { kind: 'empty', text: 'A sales, account or other growth role was open too' }],
    },
    {
      say: 'Most firms of this size had no growth role open on the day I counted.',
      alt: 'A grid of 100 squares with 7 inked: 6.7 of every 100 firms in scope had a growth role open.',
      panels: [{ fig: '6.7', label: 'in every 100 firms had a growth role open: 6,436 of 95,865. Drawn as 7 squares.', counts: [['ink', 7], ['empty', 93]] }],
      key: [{ kind: 'ink', text: 'A growth role open' }, { kind: 'empty', text: 'None open' }],
    },
  ],

  'who-comes-back-to-the-stand': [
    {
      say: 'At the larger US show, 29% of the companies new to the 2025 list came back in 2026, against 74% of the companies that had exhibited in 2024 and 2025. Each square stands for 5 in 100.',
      alt: 'Two rows of 20 squares. Newcomers: 6 inked. Companies on both earlier lists: 15 inked.',
      panels: [
        { fig: '29%', label: 'of 733 companies new to the 2025 list came back in 2026', counts: [['ink', 6], ['empty', 14]], cols: 10 },
        { fig: '74%', label: 'of 1,008 companies on both the 2024 and 2025 lists came back', counts: [['ink', 15], ['empty', 5]], cols: 10 },
      ],
      key: [{ kind: 'ink', text: 'Came back in 2026' }, { kind: 'empty', text: 'Did not' }],
    },
    {
      say: 'Take 100 companies that exhibited at the larger US show in 2024 and follow them for two more years.',
      alt: 'A grid of 100 squares: 46 came back in 2025 and 2026, 20 came back in one of the two years, 34 never came back.',
      panels: [{ fig: '34', label: 'of every 100 never exhibited there again (550 of 1,617)', counts: [['ink', 46], ['gap', 20], ['empty', 34]] }],
      key: [{ kind: 'ink', text: 'Back in 2025 and 2026' }, { kind: 'gap', text: 'Back in one of the two years' }, { kind: 'empty', text: 'Never back' }],
    },
  ],

  'do-b2b-homepages-all-sound-the-same': [
    {
      say: 'Of 100 B2B homepages, 11 say in the headline who the firm serves.',
      alt: 'A grid of 100 squares with 11 inked: 32 of 300 homepages name the customer in the headline.',
      panels: [{ fig: '11', label: 'of every 100 homepages name the customer in the headline (32 of 300)', counts: [['ink', 11], ['empty', 89]] }],
      key: [{ kind: 'ink', text: 'The headline names who the firm serves' }, { kind: 'empty', text: 'It does not' }],
    },
    {
      say: 'I paired headlines from different firms in the same trade, 350 pairs in all. In 28 of every 100 pairs the two firms could swap headlines and a reader would not notice.',
      alt: 'A grid of 100 squares with 28 inked: 99 of 350 pairs could swap headlines.',
      panels: [{ fig: '28', label: 'of every 100 pairs could swap headlines (99 of 350)', counts: [['ink', 28], ['empty', 72]] }],
      key: [{ kind: 'ink', text: 'The two headlines could swap' }, { kind: 'empty', text: 'They could not' }],
    },
    {
      say: 'What the headline leads with, in every 100 homepages. The labels are a model’s reading, so I give round figures.',
      alt: 'Three grids of 100 squares. Solutions or innovation: 20 inked. Years of experience: 13 inked. A specific result with a number: 6 inked.',
      panels: [
        { fig: '20', label: 'lead with solutions or innovation', counts: [['ink', 20], ['empty', 80]] },
        { fig: '13', label: 'lead with years of experience', counts: [['ink', 13], ['empty', 87]] },
        { fig: '6', label: 'lead with a result that has a number in it', counts: [['ink', 6], ['empty', 94]] },
      ],
      key: [{ kind: 'ink', text: 'Headline leads with it' }, { kind: 'empty', text: 'Leads with something else' }],
    },
    // PLACEHOLDER figures, one of each new type, to see the page work. Replace with the real data before publishing.
    {
      type: 'rows',
      id: 'swap-by-trade',
      say: 'Share of headline pairs that could swap, by trade. Each square is 5%.',
      alt: 'Rows of 20 squares. Engineering consultancy: 48% (24 of 50 pairs). IT managed services: 36%. Logistics: 20%.',
      rows: [
        { label: 'Engineering consultancy', fig: '48%', note: '24 of 50 pairs', value: 48 },
        { label: 'IT managed services', fig: '36%', note: '18 of 50 pairs', value: 36 },
        { label: 'Logistics', fig: '20%', note: '10 of 50 pairs', value: 20, second: 10 },
      ],
      key: [{ kind: 'ink', text: 'Pairs that could swap' }, { kind: 'gap', text: 'Pairs that nearly could' }, { kind: 'empty', text: 'Pairs that could not' }],
    },
    {
      type: 'shots',
      id: 'wall',
      say: 'Six homepages, firm names and logos blurred. Guess the trade, then open it.',
      alt: 'Six anonymized homepage screenshots, each with the trade hidden behind a Which trade? control.',
      items: [
        { src: '/images/research/do-b2b-homepages-all-sound-the-same/placeholder-1.jpg', alt: 'A B2B homepage with the firm name and logo blurred', width: 1440, height: 900, reveal: 'IT managed services, UK' },
        { src: '/images/research/do-b2b-homepages-all-sound-the-same/placeholder-2.jpg', alt: 'A B2B homepage with the firm name and logo blurred', width: 1440, height: 900, reveal: 'Logistics, US' },
        { src: '/images/research/do-b2b-homepages-all-sound-the-same/placeholder-3.jpg', alt: 'A B2B homepage with the firm name and logo blurred', width: 1440, height: 900, reveal: 'Engineering consultancy, UK' },
        { src: '/images/research/do-b2b-homepages-all-sound-the-same/placeholder-4.jpg', alt: 'A B2B homepage with the firm name and logo blurred', width: 1440, height: 900, reveal: 'Industrial automation, US' },
        { src: '/images/research/do-b2b-homepages-all-sound-the-same/placeholder-5.jpg', alt: 'A B2B homepage with the firm name and logo blurred', width: 1440, height: 900, reveal: 'Professional services, UK' },
        { src: '/images/research/do-b2b-homepages-all-sound-the-same/placeholder-6.jpg', alt: 'A B2B homepage with the firm name and logo blurred', width: 1440, height: 900, reveal: 'Commercial fit-out, US' },
      ],
    },
    {
      type: 'pairs',
      id: 'swap-pairs',
      say: 'Two pairs of headlines from different firms in the same trade.',
      alt: 'Two pairs of headlines. The first pair could swap; the second could not.',
      pairs: [
        { trade: 'IT managed services', a: 'Technology solutions that move your business forward', b: 'Expert IT support you can rely on', verdict: 'Could swap' },
        { trade: 'Logistics', a: 'Freight for Leeds importers, delivered in 48 hours', b: 'Your trusted logistics partner', verdict: "Couldn't swap", stops: ['a place', 'a number'] },
      ],
    },
    {
      type: 'mock',
      id: 'mock-header',
      say: 'The same header, with and without a headline another firm could not say.',
      alt: 'Two made-up homepage headers for Brackwell Controls, before and after the headline change.',
      before: { label: 'Before', headline: 'Innovative control solutions', sub: 'Quality and expertise you can trust since 1994.' },
      after: { label: 'After', headline: 'Panels for Midlands food plants, wired in 6 weeks', sub: 'We have built 212 since 1994.' },
      note: 'Brackwell Controls is a made-up firm. These headlines are not real.',
    },
    {
      type: 'compare',
      id: 'then-and-now',
      say: 'One homepage, seven years apart.',
      alt: 'Two anonymized screenshots of the same homepage, 2019 and 2026.',
      items: [
        { src: '/images/research/do-b2b-homepages-all-sound-the-same/placeholder-1.jpg', alt: 'The homepage in 2019, firm name blurred', width: 1440, height: 900, label: '2019' },
        { src: '/images/research/do-b2b-homepages-all-sound-the-same/placeholder-2.jpg', alt: 'The homepage in 2026, firm name blurred', width: 1440, height: 900, label: '2026' },
      ],
    },
  ],
};
