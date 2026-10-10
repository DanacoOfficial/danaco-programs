#!/bin/bash
# skill: tree-sitter
# danaco-id: danaco-id-0899
# program: tree-sitter
# plik: scripts/gramatyka-kv.sh
# Zakłada katalog gramatyki „kv” (klucz=wartość, jedna para w wierszu) bez tree-sitter init:
# grammar.js, tree-sitter.json z metadata, queries/highlights.scm, test korpusowy i przyklad.kv.
# Użycie: gramatyka-kv.sh KATALOG
set -euo pipefail
katalog=${1:?podaj katalog}
mkdir -p "$katalog/queries" "$katalog/test/corpus"
cd "$katalog"
cat > grammar.js <<'KOD'
module.exports = grammar({
  name: 'kv',
  extras: $ => [/[ \t]/, $.komentarz],
  rules: {
    plik: $ => repeat(choice($.wpis, '\n')),
    wpis: $ => seq(field('klucz', $.klucz), '=', field('wartosc', $.wartosc), '\n'),
    klucz: $ => /[a-zA-Z_][a-zA-Z0-9_]*/,
    wartosc: $ => /[^\n#]+/,
    komentarz: $ => /#[^\n]*/,
  },
});
KOD
cat > tree-sitter.json <<'KOD'
{
  "grammars": [
    {"name": "kv", "camelcase": "Kv", "scope": "source.kv", "path": ".", "file-types": ["kv"],
     "highlights": "queries/highlights.scm"}
  ],
  "metadata": {"version": "0.1.0"}
}
KOD
printf '(klucz) @property\n(wartosc) @string\n(komentarz) @comment\n' > queries/highlights.scm
cat > test/corpus/podstawowe.txt <<'KOD'
==================
Prosty wpis
==================

klucz=wartosc

---

(plik
  (wpis
    klucz: (klucz)
    wartosc: (wartosc)))

==================
Komentarz między wpisami
==================

a=1
# uwaga
b=2

---

(plik
  (wpis klucz: (klucz) wartosc: (wartosc))
  (komentarz)
  (wpis klucz: (klucz) wartosc: (wartosc)))
KOD
printf 'nazwa_klienta=Danaco\nport=8080\n' > przyklad.kv
echo "gramatyka kv: $katalog"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tree-sitter` · danaco-id-0899 · plik `scripts/gramatyka-kv.sh`
