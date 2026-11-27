// () => which of the two faces are loaded once fonts settle.
() => document.fonts.ready.then(() => ({
  archivo: document.fonts.check('800 20px Archivo'),
  newsreader: document.fonts.check('400 20px Newsreader'),
  loaded: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/"/g, '')),
}))
