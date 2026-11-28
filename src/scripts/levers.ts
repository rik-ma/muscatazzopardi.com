// src/scripts/levers.ts: the Growth Levers page's small behaviors. The page is complete without this file:
// every drawing is finished in the HTML, every lever has its own address and opens by hand, and the controls below
// stay hidden. (The calculator has its own script, in components/tools/MoneyTable.astro.)
//
// 1. A lever opens when something points at it (TenLevers.astro): the address the page was opened with, or any link
//    on the page to #account-growth and the rest.
//    A lever a reader opens by hand writes its address into the address bar (no scroll, no history entry), "Previous"
//    and "Next" close the lever they are in, and the index under the menu (LeverIndex.astro) marks the lever on screen.
// 2. Take one of the four away (CrossCutters.astro): sets data-weak on the section, and every square opens on that side.

// the index under the menu (LeverIndex.astro): its height goes into --idx-h, which html adds to scroll-padding-top,
// so a lever a reader jumps to lands with its title under both bars. Measured before anything scrolls.
const index = document.querySelector<HTMLElement>('[data-lever-index]');
const measure = () => { if (index) document.documentElement.style.setProperty('--idx-h', `${Math.ceil(index.getBoundingClientRect().height)}px`); };
measure();
addEventListener('resize', measure);
if (index && 'ResizeObserver' in window) new ResizeObserver(measure).observe(index);

// 1. open the lever an address points at
const at = (hash: string): HTMLElement | null => {
  if (hash.length < 2) return null;
  try { return document.getElementById(decodeURIComponent(hash.slice(1))); } catch { return null; }
};
const openAt = (hash: string, scroll: boolean) => {
  const el = at(hash);
  const lever = el?.closest<HTMLDetailsElement>('details[data-lever-section]');
  if (lever && !lever.open) lever.open = true;
  if (scroll && el) el.scrollIntoView();
};
// on a phone the list starts closed, Account growth included, unless the address asks for a lever
if (!location.hash && window.matchMedia('(max-width: 759px)').matches) document.querySelector<HTMLDetailsElement>('details[data-lever-section][open]')?.removeAttribute('open');
openAt(location.hash, true);
// the page above a lever can still grow after the first jump (fonts, the calculator): land again once it has settled,
// unless the reader has moved by then
if (location.hash) {
  let moved = false;
  for (const ev of ['wheel', 'touchstart', 'keydown', 'pointerdown']) addEventListener(ev, () => { moved = true; }, { once: true, passive: true });
  const settle = () => { if (!moved) at(location.hash)?.scrollIntoView(); };
  document.fonts?.ready.then(settle);
  if (document.readyState === 'complete') settle(); else addEventListener('load', settle, { once: true });
}
window.addEventListener('hashchange', () => openAt(location.hash, true));
document.addEventListener('click', (ev) => {
  const a = ev.target instanceof Element ? ev.target.closest<HTMLAnchorElement>('a[href^="#"]') : null;
  // open it before the browser scrolls, so the reader lands on the open lever
  if (a) openAt(a.getAttribute('href')!, false);
});

// previous and next close the lever a reader is leaving, so the list stays one lever long
document.addEventListener('click', (ev) => {
  const a = ev.target instanceof Element ? ev.target.closest<HTMLAnchorElement>('a[data-step]') : null;
  a?.closest('details')?.removeAttribute('open');
}, true);
// an opened lever's address goes into the address bar, for sharing
for (const lever of document.querySelectorAll<HTMLDetailsElement>('details[data-lever-section]')) {
  lever.querySelector('summary')?.addEventListener('click', () => {
    setTimeout(() => { if (lever.open) history.replaceState(null, '', `#${lever.id}`); }, 0);
  });
}
// the index marks the lever on screen: the last one whose top has passed under the index. Before the list and after
// it, none is marked. In the row a phone swipes, the marked lever is brought into view.
if (index) {
  const links = [...index.querySelectorAll<HTMLAnchorElement>('a[data-to]')];
  const levers = links.map((a) => document.getElementById(a.dataset.to!));
  const row = index.querySelector<HTMLElement>('[data-swipe]');
  let frame = 0, was = -2;
  const mark = () => {
    frame = 0;
    const edge = index.getBoundingClientRect().bottom;
    let on = -1;
    levers.forEach((el, i) => { if (el && el.getBoundingClientRect().top <= edge + 48) on = i; });
    const last = levers[levers.length - 1];
    if (last && last.getBoundingClientRect().bottom < edge) on = -1;
    if (on === was) return;
    was = on;
    links.forEach((a, i) => { if (i === on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    const a = links[on];
    if (a && row && row.scrollWidth > row.clientWidth) row.scrollLeft = a.offsetLeft - (row.clientWidth - a.offsetWidth) / 2;
  };
  addEventListener('scroll', () => { if (!frame) frame = requestAnimationFrame(mark); }, { passive: true });
  addEventListener('resize', () => { was = -2; if (!frame) frame = requestAnimationFrame(mark); });
  mark();
}

// 2. take one away
const weaken = document.querySelector<HTMLElement>('[data-weaken]');
if (weaken) {
  const buttons = [...weaken.querySelectorAll<HTMLButtonElement>('button[data-weak-side]')];
  for (const b of buttons) {
    b.addEventListener('click', () => {
      const on = b.getAttribute('aria-pressed') !== 'true';
      for (const x of buttons) x.setAttribute('aria-pressed', String(on && x === b));
      if (on) weaken.dataset.weak = b.dataset.weakSide!;
      else weaken.removeAttribute('data-weak');
    });
  }
}

export {};
