// skill: tauri-driver
// danaco-id: danaco-id-1056
// program: tauri-driver
// plik: assets/wdio/test/aplikacja.e2e.mjs
describe('Aplikacja próbna', () => {
  it('liczy kliknięcia', async () => {
    const licznik = await $('#licznik');
    await licznik.click();
    await licznik.click();
    await expect(licznik).toHaveText('Kliknięto 2 razy');
  });

  it('wywołuje komendę Rusta przez invoke', async () => {
    await $('#imie').setValue('Ola');
    await $('#przywitaj').click();
    await expect($('#wynik')).toHaveText('Witaj, Ola! Pozdrowienia z Rusta.');
  });
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `tauri-driver` · danaco-id-1056 · plik `assets/wdio/test/aplikacja.e2e.mjs`
