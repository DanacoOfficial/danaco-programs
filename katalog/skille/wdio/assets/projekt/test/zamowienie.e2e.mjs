// skill: wdio
// danaco-id: danaco-id-1060
// program: wdio
// plik: assets/projekt/test/zamowienie.e2e.mjs
describe('Formularz zamówienia', () => {
  beforeEach(async () => {
    await browser.url('/formularz.html');
  });

  it('składa zamówienie i pokazuje potwierdzenie', async () => {
    await $('#email').setValue('jan@example.com');
    await $('#ilosc').setValue('3');
    await $('[data-testid="zamow"]').click();
    await expect($('#komunikat')).toHaveText('Zamówiono 3 szt.');
  });

  it('nie wysyła bez e-maila (walidacja HTML5)', async () => {
    await $('aria/Zamów').click();
    expect(await browser.execute(() => document.getElementById('email').validity.valid)).toBe(false);
    await expect($('#komunikat')).toHaveText('');
  });
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `wdio` · danaco-id-1060 · plik `assets/projekt/test/zamowienie.e2e.mjs`
