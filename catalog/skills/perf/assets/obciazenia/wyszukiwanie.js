// skill: perf
// danaco-id: danaco-id-0812
// program: perf
// plik: assets/obciazenia/wyszukiwanie.js
function wolny(zamowienia) {
  const unikalne = [];
  for (const klient of zamowienia) {
    if (!unikalne.includes(klient)) unikalne.push(klient);
  }
  return unikalne;
}

function szybki(zamowienia) {
  return [...new Set(zamowienia)];
}

const zamowienia = Array.from({ length: 80000 }, (_, i) => `klient-${i % 8000}`);
const tryb = process.argv[2] === 'wolny' ? 'wolny' : 'szybki';
const wynik = tryb === 'wolny' ? wolny(zamowienia) : szybki(zamowienia);
console.log(tryb, wynik.length);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `perf` · danaco-id-0812 · plik `assets/obciazenia/wyszukiwanie.js`
