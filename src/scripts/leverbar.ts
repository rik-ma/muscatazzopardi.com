// src/scripts/leverbar.ts: the lever bar's behavior (LeverBar.astro) and the banner tally it drives.
//
// One lever at a time. A click, tap, Enter or Space selects it (cell gets the yellow ground via aria-pressed, the
// matching banner stroke gets its block, the line shows in the live region); selecting it again, or Escape, clears it.
// The page opens with Account growth selected (or the lever the address names: /#reactivation), and that first
// selection is not reported as a lever_select. Under the line, Previous and Next step through the ten in order and
// wrap round, and one link goes to the selected lever's own address on /growth-levers.
// Arrow keys move focus and selection (left and right in reading order, up and down by rows). Nothing here scrolls
// the page: clicks never call focus(), and the live region keeps a height that fits the longest line.

const bar = document.querySelector<HTMLElement>('.lb');

if (bar) {
  const buttons = [...bar.querySelectorAll<HTMLButtonElement>('button.lv')];
  const live = bar.querySelector<HTMLElement>('.lb-live');
  const out = bar.querySelector<HTMLElement>('.lb-out');
  const nav = bar.querySelector<HTMLElement>('.lb-nav');
  const more = bar.querySelector<HTMLAnchorElement>('.lb-more');
  const blocks = [...document.querySelectorAll<SVGElement>('.tally--interactive .blk')];

  if (live && out && nav && more && buttons.length) {
    const prompt = live.textContent ?? '';
    const entries = buttons.map((b) => ({
      b,
      n: Number(b.dataset.lever),
      id: b.dataset.id ?? '',
      name: b.querySelector('.nm')?.textContent?.trim() ?? '',
      line: b.closest('li')?.querySelector('.lv-line')?.textContent?.trim() ?? '',
      group: b.closest('.grp'),
    }));

    let current: number | null = null; // lever number, or null at rest
    let tallyReady = !document.documentElement.classList.contains('anim');

    const paintLive = () => {
      const e = entries.find((x) => x.n === current);
      live.textContent = '';
      nav.classList.toggle('off', !e);
      if (!e) {
        live.textContent = prompt;
        live.setAttribute('data-empty', '');
        return;
      }
      live.removeAttribute('data-empty');
      more.textContent = `More on ${e.name}`;
      more.href = `/growth-levers#${e.id}`;
      const strong = document.createElement('strong');
      strong.textContent = `${e.name}.`;
      live.append(strong, ` ${e.line}`);
    };

    const paintTally = () => {
      if (!tallyReady) return;
      for (const r of blocks) r.classList.toggle('on', Number((r as SVGElement).dataset.block) === current);
    };

    const paint = () => {
      for (const e of entries) e.b.setAttribute('aria-pressed', String(e.n === current));
      // roving tab stop: the selected lever, or the first one at rest
      const stop = entries.find((x) => x.n === current) ?? entries[0];
      for (const e of entries) e.b.tabIndex = e === stop ? 0 : -1;
      paintLive();
      paintTally();
    };

    // On a phone the three groups stack, so the one live region (with its row of links) moves to sit directly under the
    // group that holds the selected lever (and back to the foot of the bar at rest). It is moved, never copied: there is always one aria-live.
    const home = out.parentElement as HTMLElement;
    const homeNext = out.nextElementSibling;
    const phone = window.matchMedia('(max-width: 759px)');
    const place = () => {
      const e = entries.find((x) => x.n === current);
      if (phone.matches && e?.group) {
        if (out.parentElement !== e.group) e.group.appendChild(out);
      } else if (out.parentElement !== home) {
        home.insertBefore(out, homeNext);
      }
    };
    phone.addEventListener('change', () => { place(); reserve(); });

    const select = (n: number | null, report = true) => {
      current = n;
      const picked = entries.find((x) => x.n === n);
      if (picked && report) {
        (window.dataLayer = window.dataLayer || []).push({ event: 'lever_select', lever_number: picked.n, lever_name: picked.name });
      }
      place();
      paint();
    };

    // The banner's draw runs first; the tally answers the bar once the last stroke has landed.
    if (!tallyReady) {
      // only the banner tally's own draw: other animations on the page are none of the bar's business
      const running = (document.querySelector('.tally--banner')?.getAnimations({ subtree: true }) ?? []).map((a) => a.finished);
      Promise.allSettled(running).then(() => {
        tallyReady = true;
        paintTally();
      });
    }

    for (const e of entries) {
      e.b.addEventListener('click', () => select(current === e.n ? null : e.n));
    }
    // previous and next, in the order of the ten, wrapping round; with nothing selected both start at the first lever
    for (const step of nav.querySelectorAll<HTMLButtonElement>('.lb-step')) {
      step.addEventListener('click', () => {
        const i = entries.findIndex((x) => x.n === current);
        const to = i < 0 ? 0 : (i + Number(step.dataset.step) + entries.length) % entries.length;
        select(entries[to].n);
      });
    }

    const vertical = (from: (typeof entries)[number], dir: 1 | -1) => {
      const r = from.b.getBoundingClientRect();
      const cy = r.top + r.height / 2;
      const cx = r.left + r.width / 2;
      const pick = (pool: typeof entries) => {
        let best: (typeof entries)[number] | null = null;
        let bestKey = Infinity;
        for (const e of pool) {
          if (e === from) continue;
          const q = e.b.getBoundingClientRect();
          const dy = (q.top + q.height / 2 - cy) * dir;
          if (dy < 4) continue;
          const key = Math.round(dy / 8) * 100000 + Math.abs(q.left + q.width / 2 - cx);
          if (key < bestKey) { bestKey = key; best = e; }
        }
        return best;
      };
      const inGroup = pick(entries.filter((e) => e.group === from.group));
      if (inGroup) return inGroup;
      // end of the group: carry on into the next group (or back into the previous one)
      const i = entries.indexOf(from);
      const other = dir === 1 ? entries.slice(i + 1).find((e) => e.group !== from.group) : [...entries.slice(0, i)].reverse().find((e) => e.group !== from.group);
      if (!other) return null;
      if (dir === 1) return other;
      return [...entries].reverse().find((e) => e.group === other.group) ?? other; // last of the previous group
    };

    bar.addEventListener('keydown', (ev) => {
      if (ev.altKey || ev.ctrlKey || ev.metaKey) return;
      const key = ev.key;
      if (key === 'Escape') {
        if (current !== null) { select(null); ev.preventDefault(); }
        return;
      }
      const from = entries.find((e) => e.b === document.activeElement);
      if (!from) return;
      const i = entries.indexOf(from);
      let to: (typeof entries)[number] | null | undefined;
      if (key === 'ArrowRight') to = entries[Math.min(i + 1, entries.length - 1)];
      else if (key === 'ArrowLeft') to = entries[Math.max(i - 1, 0)];
      else if (key === 'ArrowDown') to = vertical(from, 1);
      else if (key === 'ArrowUp') to = vertical(from, -1);
      else if (key === 'Home') to = entries[0];
      else if (key === 'End') to = entries[entries.length - 1];
      else return;
      ev.preventDefault();
      if (!to) return;
      select(to.n);
      to.b.focus();
    });

    // Reserve the height of the longest line so a selection never moves the page. The probe is a hidden copy,
    // so the live region itself announces nothing while it is measured.
    const reserve = () => {
      const probe = live.cloneNode(false) as HTMLElement;
      probe.removeAttribute('aria-live');
      probe.setAttribute('aria-hidden', 'true');
      probe.style.cssText = `position:absolute;visibility:hidden;pointer-events:none;left:0;width:${live.offsetWidth}px;min-height:0;margin:0`;
      bar.appendChild(probe);
      let tallest = 0;
      for (const text of [prompt, ...entries.map((e) => `${e.name}. ${e.line}`)]) {
        probe.textContent = text;
        tallest = Math.max(tallest, probe.offsetHeight);
      }
      probe.remove();
      live.style.minHeight = `${tallest}px`;
    };

    // the default: the lever the address names, or Account growth
    const named = entries.find((x) => x.id && `#${x.id}` === location.hash);
    select((named ?? entries[0]).n, false);
    reserve();
    let frame = 0;
    window.addEventListener('resize', () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(reserve);
    });
    document.fonts?.ready.then(reserve);
  }
}
