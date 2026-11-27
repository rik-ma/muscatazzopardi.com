// () => [[top, bottom] of every filled button, page height]. Filled means .btn (not .alt) or a submit button not styled as a text link.
() => {
  const sy = window.scrollY, out = [];
  for (const b of document.querySelectorAll('.btn:not(.alt), button[type=submit]:not(.txtlink):not(.nl-submit)')) {
    if (getComputedStyle(b).display === 'none') continue;
    const r = b.getBoundingClientRect();
    if (r.width === 0) continue;
    out.push([r.top + sy, r.bottom + sy]);
  }
  return [out, document.documentElement.scrollHeight];
}
