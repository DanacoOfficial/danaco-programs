---
name: tabulate
description: "Drukuje dane tabelaryczne z pliku albo stdin jako czytelną tabelę tekstową programem tabulate 0.10.0: Markdown (pipe, github), grid, rst, orgtbl, mediawiki, html, latex i latex_booktabs, tsv; nagłówek z pierwszego wiersza (-1), separator jako wyrażenie regularne (-s), format liczb (-F), zapis do pliku (-o). Używaj zawsze, gdy trzeba zrobić tabelę Markdown, HTML albo LaTeX z prostego CSV lub TSV, pokazać wynik w terminalu w kolumnach albo wkleić tabelę do raportu czy dokumentacji. CSV z cudzysłowami najpierw przez parser CSV (qsv, mlr, Python), walidacja tabeli to frictionless."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0221
  program: tabulate
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.10.0"
---

# tabulate

Formatowanie tabel z tekstu. Program nie parsuje CSV: dzieli wiersze wyrażeniem regularnym, więc
dane z cudzysłowami i przecinkami w polach trzeba najpierw rozebrać parserem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tabulate` → `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/tabulate` |
| wersja | biblioteka tabulate 0.10.0 (brak `--version`) |
| Python z biblioteką | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` — 37 formatów (`tabulate.tabulate_formats`) |
| opcje | `-1` nagłówek, `-s REGEXP` separator (domyślnie białe znaki), `-F` format liczb zmiennoprzecinkowych, `-f` format tabeli, `-o PLIK` |
| kody wyjścia | 0 sukces; 3 nieznany format tabeli |

Polecenie pochodzi z zależności środowiska `dzwiek/glos`; przy jego przebudowie sprawdź, czy nadal jest.

Kiedy co innego: tabela z poprawnego CSV z cudzysłowami — `qsv table` albo `mlr --icsv --opprint`;
tabela w dokumencie z danych — `pandoc` albo `python-dane` (`DataFrame.to_markdown`); walidacja — `frictionless`.

## Przepisy

### Markdown z CSV i stała liczba miejsc po przecinku

```bash przepis
printf 'kod,kwota,miasto\n007,1.50,Łódź\n12,1000,Opole\n' > t.csv
tabulate -1 -s , -f pipe t.csv
tabulate -1 -s , -F .2f -f github t.csv | tail -1
# oczekiwane: |   007 |     1.5 | Łódź     |
# oczekiwane: |    12 | 1000.00 | Opole    |
```

Liczby są wyrównywane do prawej i przeformatowane (`1.50` → `1.5`); `-F .2f` przywraca dwa miejsca.
Format `github` działa, choć pomoc go nie wymienia.

### Pole z przecinkiem w cudzysłowie: najpierw parser CSV

```bash przepis
printf 'kod,miasto\n1,"Kraków, Nowa Huta"\n' > c.csv
tabulate -1 -s , -f pipe c.csv | tail -1
python3 -c 'import csv,sys; [print("\t".join(w)) for w in csv.reader(open("c.csv"))]' | tabulate -1 -s '\t' -f pipe | tail -1
# oczekiwane: "Kraków | Nowa Huta"
# oczekiwane: |     1 | Kraków, Nowa Huta |
```

Pole rozpada się na dwie kolumny z cudzysłowami. Gdy nagłówek ma tyle kolumn co dane, nadmiarowa
część pola znika bez ostrzeżenia (sprawdzone: `12,1000,"Kraków, Nowa Huta"` pod nagłówkiem
`kod,kwota,miasto` dało samo `"Kraków`).

### HTML do pliku i LaTeX do raportu

```bash przepis
printf 'n x\n1 2\n' | tabulate -1 -f html -o w.html
grep -c '<tr>' w.html
printf 'n x\n1 2\n' | tabulate -1 -f latex_booktabs | head -2
# oczekiwane: 2
# oczekiwane: \toprule
```

Bez `-s` separatorem są białe znaki: wartość „Jan Kowalski” trafi do dwóch kolumn — dla takich danych
użyj TSV i `-s '\t'`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cały wiersz w jednej kolumnie | domyślny separator to białe znaki | `-s ,` albo `-s ';'` |
| pole urwane na przecinku, reszta znika | `-s` to wyrażenie regularne, nie parser CSV | CSV → TSV parserem, potem `-s '\t'` |
| `1.50` wypisane jako `1.5` | domyślny format `g` | `-F .2f` |
| `is not a supported table format`, kod 3 | literówka w `-f` | lista formatów w `tabulate --help` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tabulate` · danaco-id-0221 · plik `SKILL.md`
