// src/data/stories.ts — the proof: short, anonymised stories of real work.
//
// Master copy for Richard to edit: content/pages/stories.md (edit there, then
// sync here). Rendered by src/components/Stories.astro on Home, Work with me
// and /cannabis.
//
// Rules: never a client's name (except Richard's own firm, Switch), nothing
// that identifies a client inside its own market, and only figures Richard has
// approved for publication.

export interface Story {
  meta: string; // mono line: sector · size · role
  title: string;
  figure: string; // the one number, set as type
  figureNote: string;
  short: string; // one-sentence version for compact placements
  body: string[]; // paragraphs for the full version
}

export const stories: Story[] = [
  {
    meta: 'Professional services · about 100 people · fractional chief growth officer since 2026',
    title: 'From “we can’t say why clients choose us” to four areas to grow, each with an owner',
    figure: '85%',
    figureNote: 'how often they won when they proposed new work to a client they already had. They’d done it 29 times in nine months.',
    short: 'Their leaders couldn’t say why a client should choose them. Now four advisory areas have owners, and the partners are aiming to almost double their proposals to existing clients.',
    body: [
      'The owners asked me for help with their marketing. In the audit, their leaders agreed that they couldn’t say why a client should choose them over the firm down the road.',
      'When I recounted their billing, advice came to 5% of fees by department code and about a third by what the work involved: the firm was giving most of its advice away. In their quote book I found they won 85% of the time when they proposed new work to an existing client, and they had done it 29 times in nine months.',
      'The partners chose four advisory areas to grow, each with a lead, and five industries to focus on. We’re working to a draft target of 48 proposals to existing clients in 2027. I work with the managing partner and the COO every month.',
    ],
  },
  {
    meta: 'Switch · my own firm · B2B brand consultancy',
    title: 'From a generic agency chosen on price to retainers four times the size',
    figure: '4×',
    figureNote: 'the monthly retainer we now regularly charge, against what clients paid before we started. Average client spend is up 61%.',
    short: 'Switch, the consultancy I run with my brother Ed, was a generic agency chosen on price. Our retainers now regularly run at four times the old monthly fee.',
    body: [
      'Switch, the consultancy I run with my brother Ed, used to be a 360° agency serving every kind of client in Malta, and clients mostly chose us on price.',
      'We narrowed to B2B brand consultancy and moved from Malta-only clients to mostly the UK and the US. Our retainers now regularly run at four times the monthly fee clients paid before we started, and our clients’ average spend is up 61%.',
    ],
  },
  {
    meta: 'Software development agency · fractional chief growth officer for two years',
    title: 'From a generic development agency to two sharp markets',
    figure: '6 of 12',
    figureNote: 'buyers in one of their markets who booked a meeting after a short session I set up for them at an event.',
    short: 'A development agency that was hard to tell apart from hundreds of others now has two sharp markets. After one short session I set up at an event, 6 of the 12 buyers there booked meetings.',
    body: [
      'When I started as their fractional chief growth officer two years ago, they were a generic development agency, hard to tell apart from hundreds of others.',
      'Together we chose two markets to focus on, built their visibility in both, and turned what they do into a product and a service that are much easier to sell and to tell apart from competitors.',
      'At an event in one of those markets I set up a short session for them with 12 people from the industry. Six of the twelve booked meetings afterwards.',
    ],
  },
];
