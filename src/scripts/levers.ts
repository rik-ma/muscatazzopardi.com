// src/scripts/levers.ts: the Growth Levers page's four small behaviors. The page is complete without this file:
// every drawing is finished in the HTML, every lever has its own address, and the controls below stay hidden.
//
// 1. The table reveal (Distance.astro). On a wide screen with motion allowed, the table beside the text shows the
//    stage of whichever block is at the middle of the screen. Anywhere else the table stays complete.
// 2. The lever index (TenLevers.astro) marks the lever on screen.
// 3. Take one of the four away (CrossCutters.astro): sets data-weak on the section, and every square opens on that side.
// 4. The three numbers (Foundation.astro): a slider moves each row of ten squares. Nothing is stored or sent.

const anim = document.documentElement.classList.contains('anim');
const hasIO = 'IntersectionObserver' in window;

// 1. the reveal
const reveal = document.querySelector<HTMLElement>('[data-reveal]');
if (reveal && anim && hasIO) {
  const blocks = [...reveal.querySelectorAll<HTMLElement>('[data-stage-at]')];
  const wide = window.matchMedia('(min-width: 1060px)');
  const middle = () => {
    // the last block whose top has passed the middle of the screen; the first one until then
    const mid = window.innerHeight * 0.55;
    let stage = blocks[0]?.dataset.stageAt ?? '5';
    for (const b of blocks) if (b.getBoundingClientRect().top < mid) stage = b.dataset.stageAt!;
    // past the section's end the table is complete
    if (reveal.getBoundingClientRect().bottom < mid) stage = blocks[blocks.length - 1].dataset.stageAt!;
    return stage;
  };
  let frame = 0;
  const paint = () => {
    frame = 0;
    if (!wide.matches) {
      reveal.classList.remove('live');
      reveal.removeAttribute('data-stage');
      return;
    }
    reveal.classList.add('live');
    reveal.dataset.stage = middle();
  };
  const ask = () => { if (!frame) frame = requestAnimationFrame(paint); };
  // only listen while the section is near the screen
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (e.isIntersecting) window.addEventListener('scroll', ask, { passive: true });
      else window.removeEventListener('scroll', ask);
    }
    ask();
  }, { rootMargin: '50% 0px 50% 0px' });
  io.observe(reveal);
  wide.addEventListener('change', ask);
  window.addEventListener('resize', ask);
  paint();
}

// 2. the index
const index = document.querySelector<HTMLElement>('[data-lever-index]');
if (index && hasIO) {
  const links = new Map([...index.querySelectorAll<HTMLAnchorElement>('a[data-lever]')].map((a) => [a.dataset.lever!, a]));
  const sections = [...document.querySelectorAll<HTMLElement>('[data-lever-section]')];
  const seen = new Set<string>();
  const mark = () => {
    // the first lever in reading order that is on screen
    const current = sections.find((s) => seen.has(s.dataset.leverSection!))?.dataset.leverSection;
    for (const [n, a] of links) {
      if (n === current) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    }
  };
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      const n = (e.target as HTMLElement).dataset.leverSection!;
      if (e.isIntersecting) seen.add(n); else seen.delete(n);
    }
    mark();
  }, { rootMargin: '-25% 0px -55% 0px' });
  for (const s of sections) io.observe(s);
}

// 3. take one away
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

// 4. the three numbers
for (const input of document.querySelectorAll<HTMLInputElement>('[data-three-input]')) {
  const meter = input.closest('.meter');
  const out = meter?.querySelector<HTMLElement>('[data-three-out]');
  const units = [...(meter?.querySelectorAll<SVGGElement>('[data-u]') ?? [])];
  const paint = () => {
    const n = Number(input.value);
    units.forEach((u, i) => u.classList.toggle('on', i < n));
    if (out) out.textContent = String(n);
    input.setAttribute('aria-valuetext', `${n} in 10`);
  };
  input.addEventListener('input', paint);
  paint();
}

export {};
