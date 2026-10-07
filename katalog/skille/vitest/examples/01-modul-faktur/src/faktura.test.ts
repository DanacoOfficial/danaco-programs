import { describe, it, expect, vi, afterEach } from 'vitest';
import { grosze, wartoscPozycji, podsumowanie, terminPlatnosci, przeterminowana, przeliczNaPLN } from './faktura';

describe('grosze', () => {
  it.each([
    [1.005, 1.01],   // klasyczna pułapka binarna: Math.round(1.005*100)/100 === 1
    [2.675, 2.68],
    [-1.005, -1.01], // połówki od zera także dla ujemnych (korekty)
    [0, 0],
  ])('grosze(%d) = %d', (wej, wyj) => expect(grosze(wej)).toBe(wyj));
});

describe('wartoscPozycji', () => {
  it('liczy netto, VAT 23% i brutto', () => {
    expect(wartoscPozycji({ nazwa: 'Kubek', ilosc: 3, cenaNetto: 19.99, stawka: 23 }))
      .toEqual({ netto: 59.97, vat: 13.79, brutto: 73.76 });
  });
  it('zwolnienie z VAT daje VAT 0', () => {
    expect(wartoscPozycji({ nazwa: 'Szkolenie', ilosc: 1, cenaNetto: 1000, stawka: 'zw' }).vat).toBe(0);
  });
  it('odrzuca ilość 0 z czytelnym komunikatem', () => {
    expect(() => wartoscPozycji({ nazwa: 'X', ilosc: 0, cenaNetto: 1, stawka: 23 }))
      .toThrow(new RangeError('Ilość musi być dodatnia: X'));
  });
});

describe('podsumowanie', () => {
  const pozycje = [
    { nazwa: 'Kubek', ilosc: 2, cenaNetto: 10, stawka: 23 as const },
    { nazwa: 'Książka', ilosc: 1, cenaNetto: 50, stawka: 5 as const },
  ];
  it('grupuje po stawkach i sumuje', () => {
    const s = podsumowanie(pozycje);
    expect(s.stawki).toEqual({ 23: { netto: 20, vat: 4.6 }, 5: { netto: 50, vat: 2.5 } });
    expect(s).toMatchObject({ netto: 70, vat: 7.1, brutto: 77.1 });
  });
  it('pusta faktura = zera, nie NaN', () => {
    expect(podsumowanie([])).toMatchObject({ netto: 0, vat: 0, brutto: 0 });
  });
});

describe('terminPlatnosci', () => {
  it('14 dni od środy 2026-10-07 = środa 2026-10-21', () => {
    expect(terminPlatnosci(new Date('2026-10-07T12:00:00Z'), 14)).toBe('2026-10-21');
  });
  it('wypada w sobotę → poniedziałek', () => {
    expect(terminPlatnosci(new Date('2026-10-03T12:00:00Z'), 7)).toBe('2026-10-12');
  });
});

describe('przeterminowana (sztuczny czas)', () => {
  afterEach(() => { vi.useRealTimers(); });
  it('dzień po terminie = przeterminowana', () => {
    vi.useFakeTimers({ now: new Date('2026-10-22T08:00:00Z') });
    expect(przeterminowana('2026-10-21')).toBe(true);
    expect(przeterminowana('2026-10-22')).toBe(false);
  });
});

describe('przeliczNaPLN (atrapa klienta HTTP)', () => {
  it('mnoży przez kurs mid i zaokrągla', async () => {
    const pobierz = vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => ({ rates: [{ mid: 4.2537 }] }) });
    await expect(przeliczNaPLN(100, 'EUR', pobierz)).resolves.toBe(425.37);
    expect(pobierz).toHaveBeenCalledWith('https://api.nbp.pl/api/exchangerates/rates/a/eur/?format=json');
  });
  it('PLN nie woła sieci', async () => {
    const pobierz = vi.fn();
    await expect(przeliczNaPLN(10, 'PLN', pobierz)).resolves.toBe(10);
    expect(pobierz).not.toHaveBeenCalled();
  });
});
