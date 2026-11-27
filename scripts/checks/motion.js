// () => stroke-dashoffset of every tally stroke, and how many animations are still running.
() => ({
  offsets: [...document.querySelectorAll('.tally path:not(.blk)')].map(p => parseFloat(getComputedStyle(p).strokeDashoffset) || 0),
  running: document.getAnimations().filter(a => a.playState === 'running').length,
})
