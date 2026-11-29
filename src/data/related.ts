// What an essay or playbook is about, from its frontmatter (`lever: 1` or `related: ...`; src/content.config.ts).
// Every name and line comes from src/data/levers.ts and every address is a place on /growth-levers, so nothing here
// is new copy. An entry with neither field gets no mark.
import { leverGroups, crossCutters } from './levers';
import { slug, cutterSides } from './lever-details';

export type Related =
  | { kind: 'lever'; n: number; name: string; line: string; href: string }
  | { kind: 'cutter'; edge: 't' | 'r' | 'b' | 'l'; name: string; line: string; href: string }
  | { kind: 'all'; name: string; line: string; href: string }
  | { kind: 'foundation'; name: string; line: string; href: string }
  | { kind: 'week'; name: string; line: string; href: null };

const levers = leverGroups.flatMap((g) => g.levers);
const EDGES = ['t', 'r', 'b', 'l'] as const;

export function related(data: { lever?: number; related?: string }): Related | null {
  if (data.lever) {
    const l = levers.find((x) => x.n === data.lever);
    return l ? { kind: 'lever', n: l.n, name: l.name, line: l.line, href: `/growth-levers#${slug(l.name)}` } : null;
  }
  if (data.related === 'all') return { kind: 'all', name: 'The ten levers', line: `${leverGroups.map((g) => g.name).join(', ')}.`, href: '/growth-levers' };
  if (data.related === 'foundation') return { kind: 'foundation', name: 'Growth that doesn’t need you', line: '', href: '/growth-levers#foundation' };
  if (data.related === 'four-day-week') return { kind: 'week', name: 'Switch’s four-day week', line: '', href: null };
  const i = crossCutters.findIndex((c) => slug(c.name) === data.related);
  if (i >= 0) return { kind: 'cutter', edge: EDGES[i], name: crossCutters[i].name, line: `${cutterSides[i]}. ${crossCutters[i].line}`, href: `/growth-levers#${slug(crossCutters[i].name)}` };
  return null;
}

// The tool that goes with an essay: one link under the byline, early and once (ArticleLayout's `tool`).
// An essay about lever 1 gets the share-of-wallet sum, the feast-and-famine essay the three numbers, an essay about
// being chosen on price the discount sum; any other essay gets the index of all five. A `tool:` line in the
// frontmatter (a tool's slug, or `all` for the index of five) overrides the match.
export interface ToolLink { href: string; name: string; lead: string }
const TOOLS: Record<string, ToolLink> = {
  'money-on-the-table': { href: '/tools/money-on-the-table', name: 'Money on the table', lead: 'Count it for your own clients:' },
  'price-rise-and-discount': { href: '/tools/price-rise-and-discount', name: 'Price rise and discount', lead: 'See what you give up when you discount:' },
  'owner-dependence': { href: '/tools/owner-dependence', name: 'How much does the firm depend on you?', lead: 'Count the three numbers for your own firm:' },
  'client-concentration': { href: '/tools/client-concentration', name: 'How much rides on your biggest clients?', lead: 'Check it for your own firm:' },
  'quotes-gone-quiet': { href: '/tools/quotes-gone-quiet', name: 'What’s in the quotes nobody chased?', lead: 'Estimate it for your own firm:' },
};
const ALL_TOOLS: ToolLink = { href: '/tools', name: 'Five tools for owners', lead: 'Do the sums for your own firm:' };

export function toolFor(data: { lever?: number; related?: string; tool?: string }): ToolLink {
  if (data.tool === 'all') return ALL_TOOLS;
  if (data.tool && TOOLS[data.tool]) return TOOLS[data.tool];
  if (data.lever === 1) return TOOLS['money-on-the-table'];
  if (data.lever === 2 || data.related === 'position-and-reputation') return TOOLS['price-rise-and-discount'];
  if (data.lever === 3) return TOOLS['quotes-gone-quiet'];
  if (data.related === 'foundation') return TOOLS['owner-dependence'];
  if (data.related === 'retention') return TOOLS['client-concentration'];
  return ALL_TOOLS;
}
