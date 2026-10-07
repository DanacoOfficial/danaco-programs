import StyleDictionary from 'style-dictionary';
for (const [motyw, selektor] of [['jasny', ':root'], ['ciemny', '[data-theme="ciemny"]']]) {
  const sd = new StyleDictionary({
    source: ['tokens/baza/**/*.json', `tokens/${motyw}/**/*.json`],
    platforms: { css: { transformGroup: 'css', buildPath: 'dist/', files: [{
      destination: `${motyw}.css`, format: 'css/variables',
      filter: (t) => motyw === 'jasny' || !t.filePath.includes('/baza/'),
      options: { selector: selektor, outputReferences: true } }] } } });
  await sd.buildAllPlatforms();
}
