#!/bin/sh
# skill: jest
# danaco-id: danaco-id-1029
# program: jest
# plik: scripts/projekt-probny.sh
# Zakłada w KATALOG projekt Node (CommonJS) do prób Jest: suma.js (brutto z odrzuceniem ujemnych,
# kursEUR z wstrzykiwanym fetch, przypomnienie przez setTimeout), suma.test.js (test.each, wyjątek,
# atrapa fetch, zegary), migawka.test.js (toMatchSnapshot) i package.json z progiem pokrycia gałęzi 90%.
# Użycie: projekt-probny.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K"
cat > "$K/package.json" <<'JSON'
{
  "name": "proba-jest",
  "private": true,
  "jest": {
    "testEnvironment": "node",
    "coverageThreshold": {"global": {"branches": 90, "lines": 90}}
  }
}
JSON
cat > "$K/suma.js" <<'JS'
function brutto(netto, vat = 0.23) {
  if (netto < 0) throw new Error('ujemna kwota');
  return Math.round(netto * (1 + vat) * 100) / 100;
}

async function kursEUR(pobierz = fetch) {
  const odp = await pobierz('https://api.nbp.pl/api/exchangerates/rates/a/eur/?format=json');
  const dane = await odp.json();
  return dane.rates[0].mid;
}

function przypomnienie(cb) {
  setTimeout(() => cb('termin'), 24 * 3600 * 1000);
}

function rabat(kwota) {
  if (kwota >= 1000) return kwota * 0.9;
  return kwota;
}

module.exports = { brutto, kursEUR, przypomnienie, rabat };
JS
cat > "$K/suma.test.js" <<'JS'
const { brutto, kursEUR, przypomnienie, rabat } = require('./suma');

describe('brutto', () => {
  test.each([[100, 123], [10.5, 12.92], [0, 0]])('brutto(%p) = %p', (n, b) => {
    expect(brutto(n)).toBe(b);
  });
  test('odrzuca ujemne', () => {
    expect(() => brutto(-1)).toThrow('ujemna');
  });
});

test('kurs z atrapy fetch', async () => {
  const atrapa = jest.fn().mockResolvedValue({ json: async () => ({ rates: [{ mid: 4.27 }] }) });
  await expect(kursEUR(atrapa)).resolves.toBe(4.27);
  expect(atrapa).toHaveBeenCalledWith(expect.stringContaining('api.nbp.pl'));
});

test('przypomnienie po dobie', () => {
  jest.useFakeTimers();
  const cb = jest.fn();
  przypomnienie(cb);
  expect(cb).not.toHaveBeenCalled();
  jest.advanceTimersByTime(24 * 3600 * 1000);
  expect(cb).toHaveBeenCalledWith('termin');
  jest.useRealTimers();
});

test('rabat ponizej progu', () => {
  expect(rabat(500)).toBe(500);
});
JS
cat > "$K/migawka.test.js" <<'JS'
const { brutto } = require('./suma');

test('struktura faktury', () => {
  expect({ netto: 100, brutto: brutto(100) }).toMatchSnapshot();
});
JS
echo "$K"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jest` · danaco-id-1029 · plik `scripts/projekt-probny.sh`
