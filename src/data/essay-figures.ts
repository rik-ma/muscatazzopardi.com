// The figures inside essays, keyed by the essay's slug (content/essays/<slug>.md). Same types and components as the research
// pages (src/data/research-figures.ts, components/research/Figure.astro). Every figure has an `id` and a marker on its own
// line in the essay: <div data-fig="id"></div>. Ink is yours, yellow money that isn't yours yet, an outline the rest.
import type { AnyFig } from './research-figures';

export const figures: Record<string, AnyFig[]> = {
  'why-owners-give-discounts-and-put-off-price-rises': [
    {
      id: 'discount-or-rise',
      say: 'Take the made-up firm: 20 equal clients at a 40% gross margin. To keep the same gross profit, a 5% discount needs nearly three more clients, and a 5% rise can lose two. Each square is one client.',
      alt: 'Two grids, one square per client, for a made-up firm. After a 5% discount: the 20 clients plus 3 new ones to win. After a 5% rise: 18 clients kept and 2 who can leave.',
      panels: [
        { fig: '3 more', label: 'clients to win after a 5% discount (14% more work, nearly three clients, drawn as 3)', counts: [['ink', 20], ['gap', 3]], cols: 10 },
        { fig: '2 fewer', label: 'clients you can lose after a 5% rise (11% of the work, a little over two clients, drawn as 2)', counts: [['ink', 18], ['empty', 2]], cols: 10 },
      ],
      key: [
        { kind: 'ink', text: 'A client you keep' },
        { kind: 'gap', text: 'A new client you have to win' },
        { kind: 'empty', text: 'A client who can leave' },
      ],
    },
    {
      id: 'thin-margin',
      say: 'At a 20% gross margin, a 5% discount needs a third more work to keep the same gross profit. A 5% rise can lose a fifth of the work. Each square is a fifteenth of today’s work.',
      alt: 'Two grids starting from 15 squares of current work, for a made-up firm. After a 5% discount: 15 squares plus 5 more to win. After a 5% rise: 12 squares kept and 3 that can go.',
      panels: [
        { fig: 'A third more', label: 'work to win after a 5% discount, to keep the same gross profit', counts: [['ink', 15], ['gap', 5]], cols: 5 },
        { fig: 'A fifth less', label: 'work you can lose after a 5% rise and keep the same gross profit', counts: [['ink', 12], ['empty', 3]], cols: 5 },
      ],
      key: [
        { kind: 'ink', text: 'Today’s work you keep' },
        { kind: 'gap', text: 'Extra work to win' },
        { kind: 'empty', text: 'Work you can lose' },
      ],
    },
    {
      id: 'price-or-scope',
      say: 'Maria’s made-up firm has a 900,000-dollar client who asks for 5% off. Cut the price and the firm gives up 45,000 of gross profit. Cut 5% of the work and it gives up 18,000, if the team has other paid work to go to. Each square is 1,000 dollars.',
      alt: 'Two grids of 45 squares, 1,000 dollars each, for a made-up firm. Price cut: 45 squares of gross profit given up. Scope cut: 18 squares of gross profit given up and 27 squares of delivery cost freed.',
      panels: [
        { fig: '45,000', label: 'of gross profit given up when the price falls 5%', counts: [['ink', 45]], cols: 9 },
        { fig: '18,000', label: 'of gross profit given up when 5% of the work goes, and 27,000 of delivery cost freed for other paid work', counts: [['ink', 18], ['empty', 27]], cols: 9 },
      ],
      key: [
        { kind: 'ink', text: '1,000 of gross profit given up' },
        { kind: 'empty', text: '1,000 of delivery cost freed' },
      ],
    },
  ],
};
