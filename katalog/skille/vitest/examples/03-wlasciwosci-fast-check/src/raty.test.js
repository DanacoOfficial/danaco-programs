import { describe, it, expect } from 'vitest';
import fc from 'fast-check';
import { rozloz, rozlozNaiwnie } from './raty.js';

const kwotaWGroszach = fc.integer({ min: 1, max: 10_000_000 }).map((g) => g / 100);  // 0,01 – 100 000,00 zł
const liczbaRat = fc.integer({ min: 1, max: 48 });
const suma = (xs) => Math.round(xs.reduce((a, b) => a + b * 100, 0));               // w groszach

describe('podział na raty – własności', () => {
  it('przykład: 100 zł na 3 raty', () => {
    expect(rozloz(100, 3)).toEqual([33.34, 33.33, 33.33]);
  });

  it('[naiwnie] suma rat = kwota (oczekujemy kontrprzykładu)', () => {
    const wynik = fc.check(fc.property(kwotaWGroszach, liczbaRat,
      (k, n) => suma(rozlozNaiwnie(k, n)) === Math.round(k * 100)), { seed: 2026 });
    expect(wynik.failed).toBe(true);
    console.log('kontrprzykład (kwota, raty):', JSON.stringify(wynik.counterexample), 'po', wynik.numRuns, 'próbach');
  });

  it('suma rat = kwota co do grosza', () => {
    fc.assert(fc.property(kwotaWGroszach, liczbaRat,
      (k, n) => suma(rozloz(k, n)) === Math.round(k * 100)), { numRuns: 2000 });
  });

  it('raty różnią się najwyżej o 1 grosz i są nierosnące', () => {
    fc.assert(fc.property(kwotaWGroszach, liczbaRat, (k, n) => {
      const r = rozloz(k, n).map((x) => Math.round(x * 100));
      return Math.max(...r) - Math.min(...r) <= 1 && r.every((x, i) => i === 0 || x <= r[i - 1]);
    }), { numRuns: 2000 });
  });

  it('nieprawidłowa liczba rat', () => {
    fc.assert(fc.property(fc.oneof(fc.integer({ max: 0 }), fc.double({ noInteger: true })), (n) => {
      expect(() => rozloz(100, n)).toThrow(RangeError);
    }));
  });
});
