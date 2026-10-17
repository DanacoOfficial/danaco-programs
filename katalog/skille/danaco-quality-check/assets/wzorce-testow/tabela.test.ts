// skill: kontrola
// danaco-id: danaco-id-0643
// program: kontrola
// plik: assets/wzorce-testow/tabela.test.ts
// Wzór testu tabelarycznego (vitest). Wartości oczekiwane pochodzą z wymagania:
// odsetki 8% rocznie do 30 dni zwłoki włącznie, 12% od 31 dnia, wynik do groszy.
import { expect, test } from "vitest";
import { odsetki } from "../src/vat";

test.each([
  ["zero dni", 1000, 0, 0],
  ["ujemne dni", 1000, -3, 0],
  ["jeden dzień", 36500, 1, 8],
  ["stawka podstawowa", 1000, 10, 2.19],
  ["granica 30 dni", 1000, 30, 6.58],
  ["stawka podwyższona", 1000, 31, 10.19],
  ["pełny rok", 36500, 365, 4380],
])("%s", (_nazwa, kwota, dni, oczekiwane) => {
  expect(odsetki(kwota, dni)).toBe(oczekiwane);
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `danaco-quality-check` · danaco-id-0643 · plik `assets/wzorce-testow/tabela.test.ts`
