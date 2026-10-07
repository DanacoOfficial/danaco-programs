---
skill: dziel-wyrazy
danaco-id: danaco-id-0396
program: dziel-wyrazy
plik: references/sklad-i-poprawki.md
temat: "Dzielenie w składzie: wyjustowane kolumny, adresy, e-maile i nazwy marek, skrypt poprawiający, zasady typografii, potok do PDF"
---

# Dzielenie wyrazów w składzie i poprawki po dzieleniu

## Kiedy czytać ten plik

Czytaj go, gdy wstawiasz miękkie łączniki do tekstu na stronę lub do składu PDF, gdy po dzieleniu psują się adresy, e-maile albo nazwy marek, gdy
wybierasz między `dziel-wyrazy` a automatycznym dzieleniem silnika składu, albo gdy ustalasz kolejność kroków przed publikacją. Opcje wywołania
opisuje `references/opcje-i-pulapki.md`.

## Do czego służy miękkie dzielenie

Miękki łącznik (U+00AD) jest niewidoczny w normalnym renderowaniu i wskazuje przeglądarce lub silnikowi składu dopuszczalne miejsce podziału wyrazu
na końcu wiersza. Kluczowe jest dla wąskich kolumn tekstu wyjustowanego (układ wielokolumnowy, wąskie karty produktowe, widoki mobilne z dużą czcionką).
Bez łączników długie polskie złożenia przechodzą w całości do następnego wiersza i zostawiają rażącą pustą przestrzeń w akapicie.

## Kiedy nie wstawiać łączników

Dzielenie przy składzie PDF wykonują same `typst` i `weasyprint` (reguła `hyphens: auto` z `lang="pl"`), więc tam nie wstawiaj U+00AD. Chromium nie dzieli
polskich wyrazów samo, dlatego przy składzie PDF z HTML w przeglądarce (na przykład przez `vivliostyle` lub `pagedjs-cli`) `dziel-wyrazy` jest potrzebne.
W nagłówkach i krótkich wierszach nie dziel wcale (`hyphens: manual` w CSS i brak U+00AD w tych elementach).

## Co psuje się po dzieleniu

Program dzieli typowe słownictwo poprawnie (`przed-się-bior-stwo`, `nie-prze-wi-dzia-nych`, `in-ter-na-cjo-na-li-za-cyj-nych`, `dżdżow-ni-ca`), ale nie
rozpoznaje adresów, e-maili ani nazw własnych w zwykłym tekście:

| Wejście | Wynik z `--widoczne` | Problem |
|---|---|---|
| `https://danaco.pl/oferta-specjalna` | `https://da-na-co.pl/oferta-` i spacja zerowej szerokości `specjalna` | skopiowany adres przestaje działać |
| `biuro@danaco.pl` | `biuro@da-na-co.pl` | jw. |
| `Danaco` | `Da-na-co` | marka dzielona, zwykle niepożądane |
| `zmarznąć` | `zmar-z-nąć` | jednoliterowa cząstka między dywizami, brzydki podział |

## Skrypt poprawiający

Skrypt `scripts/popraw-dzielenie.py` usuwa U+00AD i U+200B z adresów WWW, adresów e-mail i nazw podanych jako argumenty (domyślnie `Danaco`, `Nexus`):

```bash
dziel-wyrazy strona.html > strona-dz.html
python3 "$SKILL_DIR/scripts/popraw-dzielenie.py" strona-dz.html > strona-gotowa.html
```

Pomiar: po poprawce adresy `https://danaco.pl/oferta-specjalna` i `biuro@danaco.pl` są czyste, `Danaco Nexus` jest niedzielone, a reszta tekstu zachowała
podziały. Własne nazwy marek dopisz jako dodatkowe argumenty skryptu.

## Zasady typografii polskiej przy przenoszeniu

- Nie zostawiaj jednej litery na końcu ani początku wiersza.
- Nie przenoś skrótów, liczb z jednostkami ani numerów dokumentów.
- Używaj twardej spacji po jednoliterowych spójnikach i przyimkach (w, z, i, a, o, u).
- W nagłówkach i krótkich wierszach nie dziel wyrazów.

## Kolejność kroków przed publikacją

1. Napisz i zredaguj tekst (korekta, synonimy, typografia).
2. Zatwierdź treść; dalsza edycja unieważnia wstawione łączniki w zmienionych miejscach.
3. Uruchom `dziel-wyrazy` jako ostatni krok przed składem lub publikacją.
4. Uruchom skrypt poprawiający dla adresów, e-maili i marek.
5. Sprawdź efekt w przeglądarce lub w PDF przy docelowej szerokości kolumny.

## Weryfikacja po poprawce

- Adres w wyniku jest ciągły: `grep -o 'https://[^ ]*'` pokazuje adres bez łączników.
- Nazwy marek nie zawierają U+00AD: `grep -c` po bajtach `C2 AD` w wierszach z markami daje 0.
- Pozostały tekst ma podziały (porównanie liczby bajtów `C2 AD` przed i po poprawce).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dziel-wyrazy` · danaco-id-0396 · plik `references/sklad-i-poprawki.md`
