// Figure markers in a rendered master: <div data-fig="swap-by-trade"></div> on its own line. Shared by the research pages and
// the essay pages. `pieces` splits HTML at each marker; `checkMarkers` stops the build for a marker with no figure or a repeat.
type Piece = { html: string } | { fig: string };
const MARKER = /<div data-fig="([^"]+)"><\/div>/g;

export const pieces = (h: string): Piece[] => {
  const out: Piece[] = [];
  let at = 0;
  for (const m of h.matchAll(MARKER)) {
    out.push({ html: h.slice(at, m.index) }, { fig: m[1] });
    at = m.index + m[0].length;
  }
  out.push({ html: h.slice(at) });
  return out;
};

/** Returns the ids the markers place. `where` and `file` only shape the error message. */
export function checkMarkers(all: Piece[], figs: { id?: string }[], where: string, file: string): Set<string> {
  const placed = new Set<string>();
  for (const p of all) {
    if (!('fig' in p)) continue;
    if (!figs.some((f) => f.id === p.fig)) throw new Error(`${where}: marker data-fig="${p.fig}" has no figure with that id in ${file}`);
    if (placed.has(p.fig)) throw new Error(`${where}: marker data-fig="${p.fig}" is used twice`);
    placed.add(p.fig);
  }
  return placed;
}
