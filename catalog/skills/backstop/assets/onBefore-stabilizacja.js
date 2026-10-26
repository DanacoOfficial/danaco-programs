// skill: backstop
// danaco-id: danaco-id-1004
// program: backstop
// plik: assets/onBefore-stabilizacja.js
// Hak przed nawigacją: zamraża zegar i losowość strony oraz odrzuca żądania poza lokalnymi,
// więc data, licznik i zewnętrzne widżety nie zmieniają zrzutu.
module.exports = async (page) => {
  await page.evaluateOnNewDocument(() => {
    const zamrozony = Date.UTC(2026, 0, 15, 12, 0, 0);
    const PrawdziwaData = Date;
    class StalaData extends PrawdziwaData {
      constructor(...a) { if (a.length === 0) super(zamrozony); else super(...a); }
      static now() { return zamrozony; }
    }
    window.Date = StalaData;
    let ziarno = 12345;
    Math.random = () => { ziarno = (ziarno * 1664525 + 1013904223) % 4294967296; return ziarno / 4294967296; };
  });
  await page.setRequestInterception(true);
  page.on('request', (zadanie) => {
    const adres = zadanie.url();
    const lokalny = /^(file:|data:|blob:|about:)/.test(adres) || /^https?:\/\/(127\.0\.0\.1|localhost)[:/]/.test(adres);
    if (lokalny) zadanie.continue(); else zadanie.abort();
  });
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `backstop` · danaco-id-1004 · plik `assets/onBefore-stabilizacja.js`
