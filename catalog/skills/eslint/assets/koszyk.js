// skill: eslint
// danaco-id: danaco-id-0701
// program: eslint
// plik: assets/koszyk.js
// Stary kod sklepu (przed wdrożeniem ESLint).
var rabaty = { STALY: 0.05, NOWY: 0.1 };
var nieuzywany = 42;

function suma(pozycje) {
  var s = 0;
  for (var i = 0; i < pozycje.length; i++) {
    s = s + pozycje[i].cena * pozycje[i].ilosc;
  }
  return s;
}

function rabat(klient, kwota) {
  if (klient.typ == "STALY") return kwota * (1 - rabaty.STALY);
  if (klient.typ == "NOWY") return kwota * (1 - rabaty.NOWY);
  return kwota;
}

function kup(klient, pozycje) {
  var k = rabat(klient, suma(pozycje));
  console.log("Do zapłaty", k);
  return k;
}

module.exports = { kup };

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `eslint` · danaco-id-0701 · plik `assets/koszyk.js`
