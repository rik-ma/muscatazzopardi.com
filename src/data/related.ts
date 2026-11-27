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
  if (data.related === 'foundation') return { kind: 'foundation', name: 'Growth that doesn’t need you', line: 'The foundation under all ten levers.', href: '/growth-levers#foundation' };
  if (data.related === 'four-day-week') return { kind: 'week', name: 'Switch’s four-day week', line: '', href: null };
  const i = crossCutters.findIndex((c) => slug(c.name) === data.related);
  if (i >= 0) return { kind: 'cutter', edge: EDGES[i], name: crossCutters[i].name, line: `${cutterSides[i]}. ${crossCutters[i].line}`, href: `/growth-levers#${slug(crossCutters[i].name)}` };
  return null;
}
