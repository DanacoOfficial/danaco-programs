---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/diagnoza.md
temat: "Diagnoza: objaw, przyczyna i naprawa przy generowaniu kodu z danych i schematów"
---

# Diagnoza: objaw, przyczyna, naprawa

Kiedy czytać ten plik: gdy generator zgłasza ostrzeżenie albo błąd, gdy wygenerowany kod nie przechodzi
kompilacji lub odrzuca poprawne dane, gdy skrypty paczki kończą się kodem różnym od zera.

## quicktype

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Issue in line N: The only value for this in the input is null` | pole zawsze `null` w próbkach | próbka z wartością albo `ustaw` w poprawkach; typ wynikowy to `any`, `interface{}` albo `Option<Value>` |
| konwerter odrzuca poprawną odpowiedź: `Expected one of [...]` | wyliczenie zgadnięte z próbek | `--no-enums`, wyliczenie w poprawkach |
| `Expected X but got undefined` dla pola opcjonalnego | pole wyglądało na wymagane (za mało próbek bez niego) | więcej próbek, `wymagane.usun` |
| `Expected boolean but got "api"` albo inny absurdalny typ pola | zbyt mało próbek: klucze o zmiennych nazwach (metadane) wnioskowane jak stałe pola | poprawka z mapą (`additionalProperties`), więcej próbek |
| `Invalid value for key "nowe_pole" ... Expected boolean` | dostawca dodał pole, konwerter ścisły | tryb tolerancyjny albo nowa próbka i regeneracja po przeglądzie różnicy |
| typ o nazwie `Wca`, `Pozycje`, `Nazwa` | nazwa z wspólnej końcówki albo pola | `nazwy` w poprawkach; `--top-level` dla głównego |
| nazwa typu głównego wynika z pliku (`Faktura001`) | brak `--top-level` | zawsze podawaj `--top-level` |
| pole daty ma typ `Date`, a dane mają napis | `--just-types` z formatem `date` lub `date-time` | poprawka: napis ze wzorcem; konwerter zamiast samych typów |
| data wraca z godziną po zapisie | konwerter zamienia napis w `Date` | napis ze wzorcem w poprawkach |
| Python: pole napisowe stało się `int` albo `bool` | wnioskowanie z napisów złożonych z cyfr | `--no-integer-strings --no-boolean-strings --no-uuids` |
| Python: `ModuleNotFoundError: dateutil` | pola `date-time` | `--no-date-times` albo zainstaluj `python-dateutil` |
| Python: `AssertionError` bez wskazania pola | kontrole `assert` w kodzie wygenerowanym | zmierz odrzucenia przez `scripts/pomiar-odrzucen.mjs` (TS) lub użyj `jsonschema`, który wskazuje ścieżkę pola |
| Go: pole `interface{}` | pole zawsze `null` | patrz pierwszy wiersz |
| Go: stałe `The23` dla wartości wyliczenia `"23"` | nazwa stałej z wartości liczbowej w napisie | nie używaj stałych w kodzie, porównuj z napisem; albo wartości opisowe w API |
| Rust: nie buduje się, brak `serde` | brak zależności | `cargo add serde serde_json --features serde/derive`; offline tylko z pamięci konta |
| Java: kilka plików zamiast jednego | `-o Plik.java` tworzy klasę na plik i `Converter.java` | traktuj katalog jako całość |
| `-o plik` bez rozszerzenia wybiera zły język | język z rozszerzenia | `-l` jawnie |
| `quicktype: command not found` | sesja bez nakładki | wywołanie po nazwie z `/danaco-nexus/danaco-programs/bin/quicktype` |

## scripts/zbuduj-typy.sh

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 1, „quicktype zgłosił ostrzeżenia” | pole zawsze `null` w próbkach | patrz wyżej; skrypt celowo się zatrzymuje |
| kod 2, „brak definicji X” | poprawka wskazuje nazwę, której schemat surowy nie ma | skrypt wypisuje dostępne nazwy; zmień poprawkę |
| kod 2, „brak pola Definicja.pole” | pole zniknęło z próbek albo zmieniło nazwę | zaktualizuj poprawkę; to sygnał zmiany formatu |
| `--sprawdz` kod 1, „ROZJAZD” | ręczna zmiana pliku wygenerowanego albo zmiana próbek bez regeneracji | zregeneruj bez `--sprawdz`, obejrzyj `git diff`; ręczne zmiany przenieś do poprawek |
| nazwa pliku wynikowego nie pasuje do `ignoruj` | inna nazwa typu głównego | wzorzec z `-t`: `Faktura` daje `faktura.gen.ts`, `faktura_gen.py`; dopasuj `.quality-check.toml` |
| „nieobsługiwany język” | język spoza listy skryptu | wywołaj `quicktype` bezpośrednio z `-s schema schemat.json -l JĘZYK` |

## scripts/kontrola-kontraktu.sh

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „sprawdzian ma N odpowiedzi, wymagane co najmniej 200” | za mały zestaw sprawdzający | zbierz więcej odpowiedzi; bez zestawu mów w raporcie, że odrzuceń nie zmierzono |
| „schemat: N niezgodnych” | schemat zbyt ścisły (wzorzec, enum) albo dane łamią kontrakt | wiersze ze ścieżką pola pokazują pierwszą przyczynę |
| „konwerter TypeScript: ...” | konwerter odrzucił dane | pole w `powody` mówi, które i dlaczego |
| „pól z typem dowolnym” | pole zawsze `null` w próbkach | próbka z wartością albo typ w poprawkach |
| `jsonschema: command not found` | sesja bez nakładki | wywołanie z `/danaco-nexus/danaco-programs/bin/jsonschema` |
| ostrzeżenie `DeprecationWarning` na ekranie | CLI `jsonschema` jest wycofywane przez autorów | skrypt ustawia `PYTHONWARNINGS`; w ręcznym wywołaniu ustaw tak samo |

## ast-grep

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| reguła nic nie znajduje w pliku `.tsx` | reguła ma `language: TypeScript` | skopiuj regułę z `language: Tsx` |
| `ast-grep test` kod 4 z `FAIL ... WW` | brak snapshotów | `--skip-snapshot-tests` |
| poprawka zadziałała, a `scan` nadal kończy się błędem | nakładająca się reguła bez poprawki | warunek `not` w ogólnej regule (rozdział „ast-grep” w `references/potok-kontrola-ast-grep.md`) |
| po zamianie kompilator zgłasza `Cannot find name 'Convert'` | brak importu | dopisz import; `ast-grep` nie dodaje importów |
| po zamianie `TS6196: 'Typ' is declared but never used` | import typu stał się zbędny | usuń import |

## kontrola

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pokrycie zmian poniżej 100% i przeżyte mutanty w plikach `.gen.*` | plik wygenerowany jest w mierniku | `ignoruj` w `.quality-check.toml` (`assets/quality-check.toml`) |
| `uruchomione 0` | czyste drzewo po commicie | `--od` z rewizją początku zadania |
| `ruff` zgłasza błędy w pliku wygenerowanym | plik jest w zakresie lintu | `ignoruj` obejmuje także lint zmienionych plików |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/diagnoza.md`
