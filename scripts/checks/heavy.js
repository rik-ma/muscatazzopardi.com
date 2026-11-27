// () => [count, list] of 6px ink rules (a heavy border or a 6 to 8px tall ink bar over 200px wide).
() => {
  let n = 0; const hit = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('svg') || getComputedStyle(el).display === 'none') continue;
    const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    const sides = ['Top', 'Bottom', 'Left', 'Right'].filter(s => parseFloat(cs['border' + s + 'Width']) >= 6 && cs['border' + s + 'Style'] !== 'none');
    let heavy = sides.length > 0;
    if (!heavy && r.height >= 6 && r.height <= 8 && r.width > 200 && cs.backgroundColor === 'rgb(13, 15, 21)') heavy = true;
    if (!heavy) {
      for (const pseudo of ['::before', '::after']) {
        const ps = getComputedStyle(el, pseudo);
        if (ps.content !== 'none' && parseFloat(ps.height) >= 6 && parseFloat(ps.height) <= 8 && ps.backgroundColor === 'rgb(13, 15, 21)' && ps.position === 'absolute' && el.getBoundingClientRect().width > 200) heavy = true;
      }
    }
    if (heavy) { n++; hit.push(el.tagName + '.' + el.className); }
  }
  return [n, hit];
}
