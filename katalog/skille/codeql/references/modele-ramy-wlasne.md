---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/modele-ramy-wlasne.md
temat: "Modele źródeł i ujść własnego frameworka (data extensions) zamiast własnego zapytania"
---

# Modele zagrożeń i rozszerzenia modeli: własny framework

Kiedy czytać ten plik: gdy kod używa firmowego opakowania (własne `pobierz_parametr`, własne `surowe_sql`), a standardowe zapytania o nim nie wiedzą i zwracają zero wyników.

## Objaw

Standardowe zapytanie `SqlInjection.ql` na `assets/ramy-wewnetrzne/aplikacja.py` zwraca **0 wyników**, choć wiersz 7 sklejał parametr
z zapytaniem. CodeQL nie wie, że `ramy.pobierz_parametr` zwraca dane od użytkownika ani że `ramy.surowe_sql` jest ujściem SQL.
Zero wyników z poprawnie zbudowanej bazy to najgroźniejszy wynik: wygląda jak czysty audyt.

## Rozwiązanie: pakiet modelu

`assets/modele/qlpack.yml` (pakiet rozszerzenia) i `assets/modele/modele/ramy-wewnetrzne.yml`:

```yaml
extensions:
  - addsTo: { pack: codeql/python-all, extensible: sourceModel }
    data:
      - ["wewnetrzne_ramy", "Member[pobierz_parametr].ReturnValue", "remote"]
  - addsTo: { pack: codeql/python-all, extensible: sinkModel }
    data:
      - ["wewnetrzne_ramy", "Member[surowe_sql].Argument[0]", "sql-injection"]
```

Kolumny: typ (moduł), ścieżka w grafie API, rodzaj. `remote` to źródło zdalne (dane od użytkownika); rodzaj ujścia nazywa
klasę zapytania (`sql-injection`, `path-injection`, `command-injection`, `html-injection`…). Ścieżka: `Member[nazwa]` wchodzi do składowej,
`ReturnValue` to wynik wywołania, `Argument[0]` pierwszy argument.

Użycie:

```bash
codeql database analyze BAZA codeql/python-queries:Security/CWE-089/SqlInjection.ql --rerun \
  --additional-packs=assets/modele --model-packs=danaco/modele-ramy@0.0.1 --format=csv --output=w.csv
```

Pomiar: bez modelu 0 wyników, z modelem 1 (wiersz 7); bezpieczny sobowtór (`sql_z_parametrami`) i stałe zapytanie bez alertu.

## Model zagrożeń a model frameworka

| Potrzeba | Rozwiązanie |
|---|---|
| źródła lokalne: `sys.argv`, środowisko, pliki | `--threat-model=all` (bez własnego pakietu) |
| własne źródło lub ujście w firmowym module | pakiet modelu `sourceModel` / `sinkModel` |
| własna funkcja przekazująca wartość dalej (np. `zlacz(a, b)`) | `summaryModel` (przepływ przez funkcję) |
| zupełnie nowa klasa podatności | własne zapytanie QL (`references/wlasne-zapytanie-ql.md`) |

Model dla własnych funkcji składa się z tych samych trzech tabel (`sourceModel`, `sinkModel`, `summaryModel`); kolumny i dozwolone
rodzaje sprawdzaj w dokumentacji pakietu języka na dysku: `codeql/python-all` w `qlpacks` (`codeql resolve packs`), pliki `*.model.yml`.
Nie zgaduj nazw rodzajów: źle nazwany rodzaj nie powoduje błędu, tylko brak efektu, więc **zawsze mierz zero→jeden** jak wyżej.

## Gdzie trzymać model

Pakiet modelu leży w repozytorium projektu (np. `.github/codeql/extensions/`) razem z kodem, który opisuje, i jest sprawdzany w CI
tym samym pomiarem: kod próbny z podatnością musi dawać alert, sobowtór bezpieczny nie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/modele-ramy-wlasne.md`
