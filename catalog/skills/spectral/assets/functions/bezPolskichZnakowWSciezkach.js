// skill: spectral
// danaco-id: danaco-id-0885
// program: spectral
// plik: assets/functions/bezPolskichZnakowWSciezkach.js
export default function (input) {
  if (/[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]/.test(input)) {
    return [{ message: `Ścieżka „${input}” zawiera polskie znaki – użyj ASCII (np. „zamowienia”)` }];
  }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `spectral` · danaco-id-0885 · plik `assets/functions/bezPolskichZnakowWSciezkach.js`
