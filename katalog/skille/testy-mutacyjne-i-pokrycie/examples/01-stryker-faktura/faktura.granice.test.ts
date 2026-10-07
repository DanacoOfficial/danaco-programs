// Testy dopisane na podstawie 3 mutantów, które przeżyły mimo 100 % pokrycia linii i gałęzi.
import { it, expect } from 'vitest';
import { wartoscPozycji, podsumowanie } from './faktura';

it('cena 0 zł jest dozwolona (gratis) – zabija mutant `cenaNetto <= 0`', () => {
  expect(wartoscPozycji({ nazwa: 'Gratis', ilosc: 1, cenaNetto: 0, stawka: 23 })).toEqual({ netto: 0, vat: 0, brutto: 0 });
});
it('rabat 100 % jest dozwolony – zabija mutant `rabatProc >= 100`', () => {
  expect(podsumowanie([{ nazwa: 'A', ilosc: 1, cenaNetto: 50, stawka: 23 }], 100)).toMatchObject({ brutto: 0 });
});
it('komunikat błędu rabatu jest dokładny – zabija mutant pustego komunikatu', () => {
  expect(() => podsumowanie([], 101)).toThrow('Rabat poza zakresem 0–100');
});
