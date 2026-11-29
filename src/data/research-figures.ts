// The drawings on each research page (components/research/Drawing.astro), keyed by the research entry's slug. Every count
// is a figure from the entry's findings, drawn as squares: the figure in type is exact, the squares are rounded to the
// nearest whole square and the label says so where it matters. Ink is the group the figure counts, yellow a second
// group, an outline the rest.
import type { Kind } from '../scripts/tools/marks';

export interface Fig {
  say: string;
  alt: string;
  panels: { fig: string; label: string; counts: [Kind, number][]; cols?: number }[];
  key: { kind: Kind; text: string }[];
}

export const figures: Record<string, Fig[]> = {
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
  ],
};
