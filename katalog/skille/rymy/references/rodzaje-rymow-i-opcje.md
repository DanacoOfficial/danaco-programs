---
skill: rymy
danaco-id: danaco-id-0447
program: rymy
plik: references/rodzaje-rymow-i-opcje.md
temat: "Rodzaje rymów (dokładne, męskie, przybliżone, asonanse), opcje polecenia rymy, rymy angielskie z CMUdict, polska prozodia, typowe błędy"
---

# Rodzaje rymów, opcje i prozodia

**Kiedy czytać ten plik.** Sięgnij po niego, gdy wybierasz rodzaj rymu do sloganu, `rymy` zwraca za mało albo za dużo wyników, rymy wyglądają „gramatycznie” (te same końcówki) albo chcesz zrozumieć, jak polskie rymy liczą się z fonetyki i akcentu. Przykłady sprawdzono 01.10.2026 (rymy 1.0, warsztat-copy).

## Skąd się biorą rymy

- Program korzysta ze słownika `dane/rymy.sqlite`: 228 165 słów z listy częstości (wordfreq), z kluczami rymu i klasą części mowy z Morfeusza 2.
- Fonetyka (`copylib/fonetyka.py`) zamienia zapis na dźwięki i wyznacza akcent, a rym liczy się od samogłoski akcentowanej.
- Angielskie rymy pochodzą z CMUdict przez pakiet `pronouncing` (opcja `--en`).
- Całość działa lokalnie i w czasie krótszym niż sekunda.

## Cztery rodzaje rymów

| Rodzaj (`--rodzaj`) | Co to jest | Przykład dla „kawa” |
|---|---|---|
| `dokladne` | identyczne brzmienie od samogłoski akcentowanej | prawa, sprawa, ustawa, ciekawa, zabawa, wystawa, sława, trawa |
| `meskie` | ostatnia sylaba (otwarta lub ze spółgłoską) | dwa, słowa, nowa, mowa, głowa, budowa |
| `przyblizone` | te same samogłoski, podobne klasy spółgłosek | nasza, klasa, kasa, baza, prasa |
| `asonanse` | te same samogłoski od akcentu | została, świata, taka, lata, miasta, prawda |

Można podać kilka rodzajów naraz: `rymy promocja --rodzaj dokladne przyblizone`.

## Opcje polecenia

| Opcja | Działanie |
|---|---|
| `--rodzaj RODZAJ …` | rodzaj rymu (jeden lub kilka) |
| `--klasa rzecz\|przym\|czas\|przysł` | ogranicza część mowy rymowanych słów |
| `--sylaby N` | liczba sylab rymowanych słów |
| `--min-zipf X` | próg częstości słowa; domyślnie 2,5 (słowa znane) |
| `--limit N` | liczba wyników |
| `--nazwy` | uwzględnia imiona i nazwy miast |
| `--obce` | uwzględnia słowa nieznane słownikowi |
| `--wulgarne` | domyślnie pomijane |
| `--json` | wynik maszynowy |
| `--en` | rymy angielskie z CMUdict |

Fraza: rym liczony jest do ostatniego słowa, na przykład `rymy "smak lata"`.

## Rymy między częściami mowy

- Rym między różnymi częściami mowy brzmi lepiej niż rym gramatyczny, na przykład „-anie” z „-anie”.
- Opcja `--klasa` pozwala wybrać część mowy, z której mają pochodzić rymy.
- Przykład z rejestru: `rymy promocja --rodzaj dokladne przyblizone --klasa przym`.

## Przykłady wyników

| Wywołanie | Wynik (fragment) |
|---|---|
| `rymy cena --rodzaj dokladne --min-zipf 2` | scena, ocena, domena, arena, antena, syrena, higiena |
| `rymy zdrowie` | głowie, powie, połowie, rozmowie |
| `rymy oszczędzasz` | spędzasz |
| `rymy smak --rodzaj dokladne meskie --limit 12` | dokładne: jak, tak, brak, znak, szlak, ptak, wszak; męskie: jednak, atak, plecak, kurczak |
| `rymy aroma --rodzaj dokladne przyblizone asonanse --limit 15` | dokładne: dwoma, wieloma, kilkoma, znajoma, świadoma, paroma; przybliżone: ona, strona, ochrona, zielona |
| `rymy price --en` | nice, ice, advice, twice, device, slice |
| `rymy fun --en --limit 8` | one, done, run, sun, won |

Angielskie słowa funkcyjne jednosylabowe (the, of, to) są w CMUdict nieakcentowane.

Zasady polskiej prozodii (akcent, klityki, sylaby, rym fonetyczny) opisuje `SKILL.md`, w rozdziale 5.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| mało wyników | słowo rzadkie albo nietypowa końcówka | `--rodzaj przyblizone asonanse`, `--min-zipf 1.5` |
| rymy „gramatyczne” (-anie z -anie) | ta sama końcówka fleksyjna | `--klasa` innej części mowy |
| akcent w złym miejscu | wyraz obcy albo wyjątek (-yka) | traktuj wzór orientacyjnie; czytaj na głos |
| brak rymów dla nazwy własnej | nazwa spoza słownika | `--nazwy` albo `--obce` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rymy` · danaco-id-0447 · plik `references/rodzaje-rymow-i-opcje.md`
