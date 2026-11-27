// src/scripts/draw.ts: the home graphics draw once, when they scroll into view.
//
// Every [data-draw] block is complete in the HTML. This script marks each one .pre (its CSS start state) and swaps that for
// .in (the transitions and the end state) the first time it is on screen. It does nothing without html.anim, which BaseLayout leaves off under reduced motion,
// so a visitor with reduced motion, or without script, sees the finished drawing.

const blocks = [...document.querySelectorAll<HTMLElement>('[data-draw]')];

if (blocks.length && document.documentElement.classList.contains('anim') && 'IntersectionObserver' in window) {
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      // on screen, or already scrolled past (a reload or a link that lands lower down the page)
      if (e.isIntersecting || e.boundingClientRect.bottom < 0) {
        e.target.classList.replace('pre', 'in');
        io.unobserve(e.target);
      }
    }
  }, { threshold: 0.35, rootMargin: '0px 0px -8% 0px' });
  for (const b of blocks) { b.classList.add('pre'); io.observe(b); }
}

export {};
