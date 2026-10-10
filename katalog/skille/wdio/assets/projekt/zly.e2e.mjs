// skill: wdio
// danaco-id: danaco-id-1060
// program: wdio
// plik: assets/projekt/zly.e2e.mjs
// Antywzorzec: odczyt bez czekania. Uruchamiaj jawnie: wdio run wdio.conf.mjs --spec zly.e2e.mjs
describe('Antywzorzec', () => {
  it('odczytuje komunikat od razu po kliknięciu', async () => {
    await browser.url('/formularz.html');
    await $('#email').setValue('jan@example.com');
    await $('[data-testid="zamow"]').click();
    expect(await $('#komunikat').getText()).toBe('Zamówiono 1 szt.');
  });
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `wdio` · danaco-id-1060 · plik `assets/projekt/zly.e2e.mjs`
