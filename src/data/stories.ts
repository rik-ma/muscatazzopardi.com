// src/data/stories.ts — the proof: short, anonymized stories of real work.
//
// Master copy for Richard to edit: content/pages/stories.md (edit there, then
// sync here). The stories are told in full once, on Work with me
// (components/offer/ProofFull.astro). Home and Growth Levers show the compact
// strip (components/ProofStrip.astro), which links there; /cannabis, a landing
// page of its own, keeps the short versions (components/home/ProofMarks.astro).
//
// Every story says what kind of proof it is (`kind`): a client's result, with
// the client anonymized; Richard's own firm; or, for "6 of 12", meetings booked
// at one event. Brackwell Controls, the made-up firm on Growth Levers, is never
// in this file.
//
// Rules: never a client's name (except Richard's own firm, Switch), nothing
// that identifies a client inside its own market, and only figures Richard has
// approved for publication.

export interface Story {
  kind: string; // what kind of proof this is, in a few plain words
  meta: string; // mono line: sector · size · role
  title: string;
  figure: string; // the one number, set as type
  figureNote: string;
  short: string; // one-sentence version for compact placements
  body: string[]; // paragraphs for the full version
}

export const stories: Story[] = [
  {
    kind: 'A client’s result, anonymized',
    meta: 'Professional services · about 100 people · fractional chief growth officer since 2026',
    title: 'From “we can’t say why clients choose us” to four areas to grow, each with an owner',
    figure: 'Over 80%',
    figureNote: 'of the 29 proposals they made to existing clients in nine months converted.',
    short: 'Their leaders couldn’t say why a client should choose them. Now four advisory areas have owners, and the partners are aiming to almost double their proposals to existing clients.',
    body: [
      'The owners asked me for help with their marketing. In the audit, their leaders agreed that they couldn’t say why a client should choose them over the firm down the road.',
      'When I recounted their billing, advice came to 5% of fees by department code and about a third by what the work involved: the firm was giving most of its advice away. In their quote book I found 29 proposals to existing clients in nine months, and more than eight in ten of them had converted.',
      'The partners chose four advisory areas to grow, each with a lead, and five industries to focus on. I work with the managing partner and the COO every month.',
    ],
  },
  {
    kind: 'Switch, my own firm',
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
    kind: 'A client, anonymized: meetings booked at one event',
    meta: 'Software development agency · fractional chief growth officer for two years',
    title: 'From a generic development agency to two sharp markets',
    figure: '6 of 12',
    figureNote: 'buyers in one of their markets who booked a meeting after a short session I set up for them at an event.',
    short: 'A development agency that was hard to tell apart from hundreds of others now has two sharp markets. After one short session I set up at an event, 6 of the 12 buyers there booked meetings.',
    body: [
      'When I started as their fractional chief growth officer two years ago, they were a generic development agency, hard to tell apart from hundreds of others.',
      'Together we chose two markets to focus on, built their visibility in both, and turned what they do into a product and a service that are much easier to sell and to tell apart from competitors.',
      'At an event in one of those markets I set up a short session for them with 12 people from the industry. Six of the twelve booked meetings afterward.',
    ],
  },
];
