// () => Archivo text whose stretch does not match its size (62% at 110px+, 74% at 28 to 109px, 100% below), plus any font family outside Archivo and Newsreader.
() => {
  const bad = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const t = walker.currentNode;
    if (!t.textContent.trim()) continue;
    const el = t.parentElement;
    if (seen.has(el) || el.closest('.vh') || el.closest('script,style') || getComputedStyle(el).display === 'none') continue;
    seen.add(el);
    const cs = getComputedStyle(el), size = parseFloat(cs.fontSize), st = parseFloat(cs.fontStretch);
    const first = cs.fontFamily.split(',')[0].replace(/["']/g, '').trim();
    if (first !== 'Archivo' && first !== 'Newsreader') { bad.push('family ' + first + ' on ' + el.tagName + '.' + el.className); continue; }
    if (first !== 'Archivo' || st >= 100) continue;
    const need = size >= 110 ? 62 : (size >= 28 ? 74 : 100);
    if (st !== need) bad.push(el.tagName + '.' + el.className + ' ' + size + 'px at ' + st + '%');
  }
  return bad.slice(0, 5);
}
