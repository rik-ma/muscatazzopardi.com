// (vw) => up to five elements that sit outside the viewport. The portrait bleeds on purpose.
(vw) => {
  const bad = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('.fig') || (el.closest('svg') && el.tagName !== 'svg') || el.closest('.vh') || el.closest('.hp-field')) continue;
    if (getComputedStyle(el).display === 'none') continue;
    if (el.closest('.primary-nav') && getComputedStyle(el.closest('.primary-nav')).display === 'none') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0) continue;
    if (r.right > vw + 1 || r.left < -1) bad.push(el.tagName + '.' + el.className + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
  }
  return bad.slice(0, 5);
}
