// () => the dateline state, for the no-JS check: absent, or [display of the time line, its text].
() => {
  const dl = document.querySelector('.dl');
  if (!dl) return null;
  const times = dl.querySelector('.dl-times');
  return [getComputedStyle(times).display, dl.innerText.trim()];
}
