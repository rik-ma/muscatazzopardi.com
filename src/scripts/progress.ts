// src/scripts/progress.ts: the tally as a reading mark on essays and playbooks.
//
// Every [data-progress] tally is drawn in full in the HTML. With script, a stroke is ink once the reader has passed that
// tenth of the article and grey before it (class `read` on the stroke, `live` on the tally). Nothing moves, so reduced
// motion gets the same mark; without script the tally stays as drawn.

const body = document.querySelector<HTMLElement>('[data-progress-body]');
const marks = [...document.querySelectorAll<SVGElement>('[data-progress]')];

if (body && marks.length) {
  const strokes = marks.map((m) => [...m.querySelectorAll<SVGPathElement>('path[data-lever]')]);
  for (const m of marks) m.classList.add('live');
  let frame = 0, last = -1;
  const paint = () => {
    frame = 0;
    const r = body.getBoundingClientRect();
    // how far the middle of the screen is through the article
    const done = (window.innerHeight * 0.6 - r.top) / Math.max(1, r.height);
    const atEnd = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
    const n = atEnd || r.bottom < window.innerHeight * 0.6 ? 10 : Math.max(0, Math.min(10, Math.floor(done * 10)));
    if (n === last) return;
    last = n;
    for (const set of strokes) set.forEach((p, i) => p.classList.toggle('read', i < n));
  };
  const ask = () => { if (!frame) frame = requestAnimationFrame(paint); };
  window.addEventListener('scroll', ask, { passive: true });
  window.addEventListener('resize', ask);
  paint();
}

export {};
