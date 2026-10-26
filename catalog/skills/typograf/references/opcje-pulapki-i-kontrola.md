---
skill: typograf
danaco-id: danaco-id-0462
program: typograf
plik: references/opcje-pulapki-i-kontrola.md
temat: "Opcje typograf: język, wejście z pliku, encje HTML, reguły -e; pułapki, kontrola twardych spacji, praca z plikami"
---

# Opcje, pułapki i kontrola `typograf`

## Kiedy czytać ten plik

Czytaj go przed pierwszym użyciem `typograf` na tekście produkcyjnym, gdy wynik ma niewłaściwe cudzysłowy,
gdy plik po przetworzeniu jest pusty, gdy twarde spacje mają trafić do HTML jako encje albo gdy trzeba
sprawdzić, czy twarda spacja faktycznie została wstawiona.

## Składnia

```bash
typograf -l pl,en-US --no-color tekst.txt > gotowy.txt
```

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-l JĘZYKI` | języki reguł; `pl` albo `pl,en-US` |
| `--no-color` | bez kolorów w wyniku |
| `-e REGUŁA` | włącz regułę, na przykład `common/number/digitGrouping` |
| `--html-entity-type name` | twarda spacja jako encja `&nbsp;` |
| `--version` | wersja (6.2.1) |

## Pułapki

1. **Zawsze podawaj `-l pl`.** Bez niego `typograf` stosuje reguły rosyjskie i wstawia cudzysłowy `«»`.
2. **Wejście tylko z pliku.** Standardowe wejście (`-`) kończy się komunikatem „no such file”. Zapisz tekst
   do pliku, potem wywołaj program.
3. **Wynik nie kończy się znakiem nowego wiersza.** Dopisz go, jeśli dalszy krok tego wymaga.
4. **Nigdy `typograf plik > plik`.** Powłoka obetnie plik przed odczytem i powstanie plik pusty. Zapisuj do nowego
   pliku.
5. **Twarde spacje to znak U+00A0.** W HTML, gdzie potrzebna encja, dodaj `--html-entity-type name`.
6. **Typografia nie dla kodu.** Nie przetwarzaj plików z kodem, nazw plików, adresów URL ani danych.

## Kontrola twardych spacji

Twardej spacji nie widać. Sposoby sprawdzenia:

```bash
typograf -l pl --no-color t.txt | od -An -tx1 | tr -d ' \n' | grep -q c2a0 && echo twarda-spacja
python3 scripts/typografia_pl.py --sprawdz < gotowy.txt
```

Pierwsze polecenie szuka bajtów `c2 a0` (U+00A0). Drugie zwraca kod 0, gdy nie ma niczego do poprawy.
Wąska twarda spacja z grupowania cyfr (U+202F) to bajty `e2 80 af`.

## Praca z plikami

| Zadanie | Polecenie |
|---|---|
| przetworzenie pliku | `typograf -l pl --no-color wejscie.txt > wyjscie.txt` |
| grupowanie cyfr | `typograf -l pl --no-color -e common/number/digitGrouping wejscie.txt > wyjscie.txt` |
| encje w HTML | `typograf -l pl --no-color --html-entity-type name strona.html > strona-typ.html` |
| uzupełnienie skryptem | `... \| python3 scripts/typografia_pl.py > gotowy.txt` |
| kontrola | `python3 scripts/typografia_pl.py --sprawdz < gotowy.txt` |

Przykład z rejestru: `typograf -l pl,en-US --no-color ty.txt` zamienił `"test"` na `„test”`, `...` na `…` i
wstawił twarde spacje po „i”, „z”, „w”; bez `-l` dał `«test»`.

## Zakres odpowiedzialności

`typograf` poprawia znaki i spacje, nie pisownię ani gramatykę. Pisownię sprawdzają `hunspell` i `languagetool`,
styl i terminologię `vale`. Szerszy zestaw reguł (półpauza, znak ×) daje program `typografia-pl`, miękkie
dzielenie wyrazów program `dziel-wyrazy`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cudzysłowy `«»` | brak `-l pl` | `-l pl` |
| plik pusty po przetworzeniu | `typograf plik > plik` | nowy plik wynikowy |
| „no such file” | wejście ze stdin | zapisz tekst do pliku |
| `2020-2026` bez zmian | brak reguły półpauz | `scripts/typografia_pl.py` |
| zepsuty kod w Markdown | typograf przetwarza wszystko | skrypt pomija kod; unikaj plików z kodem |
| w HTML widać znak zamiast encji | brak opcji | `--html-entity-type name` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typograf` · danaco-id-0462 · plik `references/opcje-pulapki-i-kontrola.md`
