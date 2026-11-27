// src/scripts/levers.ts: the Growth Levers page's three small behaviors. The page is complete without this file:
// every drawing is finished in the HTML, every lever has its own address and opens by hand, and the controls below
// stay hidden. (The calculator has its own script, in components/tools/MoneyTable.astro.)
//
// 1. A lever opens when something points at it (TenLevers.astro): the address the page was opened with, or any link
//    on the page to #account-growth and the rest.
// 2. Take one of the four away (CrossCutters.astro): sets data-weak on the section, and every square opens on that side.
// 3. The three numbers (Foundation.astro): a slider moves each row of ten squares. Nothing is stored or sent.

// 1. open the lever an address points at
const openAt = (hash: string, scroll: boolean) => {
  if (hash.length < 2) return;
  let el: HTMLElement | null = null;
  try { el = document.getElementById(decodeURIComponent(hash.slice(1))); } catch { return; }
  const lever = el?.closest<HTMLDetailsElement>('details[data-lever-section]');
  if (!lever || lever.open) return;
  lever.open = true;
  if (scroll) lever.scrollIntoView();
};
// on a phone the list starts closed, Account growth included, unless the address asks for a lever
if (!location.hash && window.matchMedia('(max-width: 759px)').matches) document.querySelector<HTMLDetailsElement>('details[data-lever-section][open]')?.removeAttribute('open');
openAt(location.hash, true);
window.addEventListener('hashchange', () => openAt(location.hash, true));
document.addEventListener('click', (ev) => {
  const a = ev.target instanceof Element ? ev.target.closest<HTMLAnchorElement>('a[href^="#"]') : null;
  // open it before the browser scrolls, so the reader lands on the open lever
  if (a) openAt(a.getAttribute('href')!, false);
});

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

// 3. the three numbers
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
