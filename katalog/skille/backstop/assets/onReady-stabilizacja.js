// skill: backstop
// danaco-id: danaco-id-1004
// program: backstop
// plik: assets/onReady-stabilizacja.js
// Hak przed zrzutem: wyłącza animacje, czeka na fonty i obrazy, przewija stronę dla treści
// ładowanej leniwie, a potem wykonuje hover i klik ze scenariusza. Własny onReadyScript zastępuje
// domyślny hak BackstopJS, więc hoverSelector i clickSelector obsługuje ten plik.
module.exports = async (page, scenariusz) => {
  await page.addStyleTag({
    content: '*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important;scroll-behavior:auto!important}',
  });
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(async () => {
    const wysokosc = document.documentElement.scrollHeight;
    for (let y = 0; y < wysokosc; y += window.innerHeight) {
      window.scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 40));
    }
    window.scrollTo(0, 0);
    await Promise.all([...document.images].filter((i) => !i.complete)
      .map((i) => new Promise((r) => { i.onload = i.onerror = r; })));
  });
  for (const s of [].concat(scenariusz.hoverSelectors || scenariusz.hoverSelector || [])) {
    await page.waitForSelector(s);
    await page.hover(s);
  }
  for (const s of [].concat(scenariusz.clickSelectors || scenariusz.clickSelector || [])) {
    await page.waitForSelector(s);
    await page.click(s);
  }
  if (scenariusz.postInteractionWait) await new Promise((r) => setTimeout(r, scenariusz.postInteractionWait));
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `backstop` · danaco-id-1004 · plik `assets/onReady-stabilizacja.js`
