// () => the text a reader sees plus alt, title, aria-label and meta content, for the forbidden-string scan.
() => {
  const parts = [document.body.innerText];
  for (const el of document.querySelectorAll('[alt],[title],[aria-label]')) parts.push(el.getAttribute('alt') || '', el.getAttribute('title') || '', el.getAttribute('aria-label') || '');
  for (const m of document.querySelectorAll('meta[content]')) parts.push(m.getAttribute('content'));
  parts.push(document.title);
  return parts.join('\n');
}
