---
skill: typograf
danaco-id: danaco-id-0462
program: typograf
plik: references/zasady-typografii-polskiej.md
temat: "Zasady polskiej typografii: cudzysłowy, myślniki, półpauza w zakresach, twarde spacje, liczby, daty, skróty; co robi typograf, a co skrypt uzupełniający"
---

# Zasady polskiej typografii i podział pracy narzędzi

## Kiedy czytać ten plik

Czytaj go, gdy oceniasz, czy tekst ma poprawną typografię polską, gdy trzeba ustalić, który element poprawi
`typograf`, a który wymaga skryptu uzupełniającego, oraz gdy tekst trafia do składu albo na stronę i trzeba
sprawdzić twarde spacje, cudzysłowy i myślniki.

## Zasady

| Element | Poprawnie | Typowy błąd |
|---|---|---|
| cudzysłów | „tekst”, zagnieżdżony „tekst «cytat» tekst” | "tekst", 'tekst', “tekst” |
| myślnik w zdaniu | półpauza ze spacjami: `firma – jak mówi prezes – urosła` | dywiz `-` albo `--` |
| zakres | półpauza bez spacji: `2020–2026`, `s. 12–15` | `2020-2026` |
| dywiz | tylko w wyrazach złożonych: `biało-czerwony`, `PR-owy` | użycie jako myślnika |
| wielokropek | `…` (jeden znak) | `...` |
| twarda spacja | po jednoliterowych (a, i, o, u, w, z), po skrótach przed liczbą lub nazwą (`ul. Polna`, `s. 34`, `nr 12`, `prof. dr hab.`), między liczbą a jednostką (`5 km`, `20 tys. zł`, `2026 r.`) | rozdzielenie na dwa wiersze |
| liczby | grupy tysięcy oddzielone spacją (`1 000 000`), przecinek dziesiętny (`3,14`), procent bez spacji (`50%`) | `1000000`, `3.14`, `1,000,000` |
| daty | `15 października 2026 r.`, `15.10.2026 r.`; ISO `2026-10-15` tylko w danych | `15/10/2026` |
| skróty z kropką | `m.in.`, `np.`, `tzn.`, `ul.`, `godz.`; bez kropki: `nr`, `dr`, `mgr`, `km`, `zł` | `nr.`, `dr.` |

Twarda spacja zapobiega zawieszeniu pojedynczej litery lub liczby na końcu wiersza (sierotka).

## Co robi `typograf -l pl`

Sprawdzone na zdaniach testowych:

| Zmiana | Przykład |
|---|---|
| cudzysłów prosty na polski | `"test"` na `„test”` |
| trzy kropki na wielokropek | `...` na `…` |
| twarde spacje po słowach 1 do 2 liter | po `W`, `i`, `o`, `On`, `nr`, `dr` |
| procent bez spacji | `50 %` na `50%` |
| grupowanie cyfr (z `-e common/number/digitGrouping`) | `1000000` na `1 000 000` (wąska twarda spacja U+202F) |

Bez `-l pl` stosowane są reguły rosyjskie i cudzysłowy `«»`.

## Czego `typograf -l pl` nie robi

- półpauz: `2020-2026`, ` - `, `--` zostają bez zmian,
- cudzysłowu zagnieżdżonego: `'cytat'` zostaje,
- twardych spacji po `ul.`, `s.`, `godz.`, `prof.`, `tel.`,
- twardych spacji przy jednostkach (`5 km`, `20 tys.`).

## Skrypt uzupełniający

`scripts/typografia_pl.py` uzupełnia reguły, których nie stosuje `typograf -l pl`. Uruchamiaj go po `typograf`:

| Reguła | Przykład |
|---|---|
| półpauza w zakresach liczb i dat | `2020-2026` na `2020–2026`, `s. 12-15` na `12–15` |
| półpauza jako myślnik w zdaniu | ` - ` i ` -- ` na ` – ` |
| twarda spacja po skrótach | `ul.`, `nr`, `s.`, `godz.`, `tel.`, `prof.`, `dr`, `hab.` i inne |
| twarda spacja przed jednostką | `5 km`, `20 tys.`, `100 zł`, `2026 r.` |
| twarda spacja po liczbie przed słowem | `3 osoby`, `5 lat` (liczba do 3 cyfr) |
| cudzysłów zagnieżdżony | `'x'` wewnątrz „…” na `«x»` |

Skrypt pomija bloki kodu w Markdown (otoczone ```) i fragmenty w odwrotnych apostrofach, nie rusza dat ISO
(`2026-10-02`) ani numerów telefonów (`600-100-200`). Zakres liczb wykrywa tylko dla 1 do 4 cyfr po obu
stronach; sprawdź wynik poleceniem `diff`.

Tryb kontrolny: `python3 typografia_pl.py --sprawdz < plik.txt` wypisuje wiersze do poprawy i zwraca kod 0, gdy
nic nie ma do poprawy, a kod 1, gdy są uwagi. Twardą spację wypisuje jako `⍽`.

## Kolejność w pracy nad tekstem

1. Treść i zrozumiałość (`fog-pl`): upraszczaj, zanim poprawiasz szczegóły.
2. Pisownia (`cspell`, `hunspell`) i gramatyka (`languagetool`).
3. Typografia (`typograf -l pl`, potem skrypt uzupełniający): ostatnia, bo każda redakcja treści po niej wymaga
   powtórki.
4. Kontrola: skrypt z `--sprawdz` zwraca kod 0.

## Czego nie poprawiać typografem

Nie stosuj typografii do kodu, nazw plików, adresów URL ani danych (CSV, JSON). Typograf przetwarza wszystko, co
dostaje, więc uruchamiaj go na treści, nie na plikach z kodem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typograf` · danaco-id-0462 · plik `references/zasady-typografii-polskiej.md`
