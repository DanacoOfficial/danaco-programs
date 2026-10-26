---
name: marimo
description: "Reaktywne notatniki Pythona zapisywane jako zwykłe pliki .py (marimo 0.25.0): graf zależności zamiast kolejności komórek, kontrola marimo check (kod 1 przy błędach krytycznych, --strict, --fix), wykonanie jak skrypt, eksport do HTML z kodem i bez kodu (kod 1, gdy komórki zawiodą), Markdown, skryptu i WASM, aplikacja marimo run z widżetami. Używaj zawsze, gdy powstaje nowa analiza z narracją, która ma być powtarzalna i czytelna w git, gdy trzeba zrobić raport HTML z kodu Pythona albo prostą aplikację z filtrami z notatnika. Istniejące .ipynb wykonuje papermill, konwertuje jupyter; aplikacja z wieloma widokami to streamlit."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0149
  program: marimo
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.25.0"
---

# marimo

Notatnik marimo to moduł Pythona: każda komórka to funkcja `@app.cell`, która w argumentach deklaruje,
czego potrzebuje, a w `return` — co udostępnia. marimo wykonuje komórki według grafu zależności, więc
nie ma ukrytego stanu, a plik daje czytelne różnice w git.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `marimo` → `/danaco-nexus/danaco-programs/code/marimo/srodowisko/bin/marimo` |
| wersja | `marimo --version` → `0.25.0`, Python 3.13.15 |
| brak w środowisku | pandas, polars, numpy, matplotlib, altair, duckdb, nbformat |
| biblioteki danych | `PYTHONPATH=/danaco-nexus/danaco-programs/code/python/srodowiska/dane/lib/python3.13/site-packages` (ten sam Python 3.13) |
| interpreter środowiska | `/danaco-nexus/danaco-programs/code/marimo/srodowisko/bin/python notatnik.py` wykonuje graf jak skrypt |
| opcje globalne | `-y`, `-q`, `-d` przed podpoleceniem: `marimo -y run …` |

Kiedy co innego: notatnik `.ipynb` od klienta, seria raportów z parametrami — `papermill`, konwersja —
`jupyter`; aplikacja z wieloma stronami i formularzami — `streamlit`; skrypt bez narracji — `python-dane`;
statyczny raport z SQL — `evidence-nowy`.

## Zasady reaktywności

1. **Każda nazwa globalna w dokładnie jednej komórce.** Druga definicja to `critical[multiple-definitions]`
   w `check` i `MultipleDefinitionError` przy wykonaniu. Zmienne robocze nazywaj z podkreśleniem (`_tmp`) —
   są lokalne dla komórki.
2. **Mutacje nie są śledzone.** `df["nowa"] = …` w innej komórce niż utworzenie `df` nie przeliczy komórek
   zależnych. Twórz nowy obiekt (`df2 = df.assign(nowa=…)`) albo mutuj w komórce, w której obiekt powstał.
3. **Widżety** (`mo.ui.slider`, `dropdown`, `table`) zwracaj z komórki, a `.value` czytaj w innej.
4. **Ciężkie obliczenia:** `@mo.cache`; warunkowe zatrzymanie dalszych komórek: `mo.stop(warunek, mo.md("…"))`.
5. **Ostatnie wyrażenie komórki jest jej wynikiem** (tabela, wykres, `mo.md`).

## Przepisy

### Kontrola i błąd podwójnej definicji

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py dobry.py
$SKILL_DIR/scripts/notatnik-probny.py zly.py --blad-definicji
marimo check dobry.py && echo dobry-ok
marimo check zly.py 2>&1 | head -1 || true
marimo check zly.py >/dev/null 2>&1 || echo "kod=$?"
# oczekiwane: dobry-ok
# oczekiwane: critical[multiple-definitions]: Variable 'miasta' is defined in multiple cells
# oczekiwane: kod=1
```

`--strict` kończy się kodem 1 także przy ostrzeżeniach (np. brak `__generated_with`), `--fix` poprawia
formatowanie. W automatach używaj `--strict`.

### Raport HTML i wykonanie jak skrypt

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py raport.py
marimo export html raport.py -o raport.html 2>/dev/null
grep -o 'Suma: 150' raport.html | head -1
marimo export html --no-include-code raport.py -o bez-kodu.html 2>/dev/null && test -s bez-kodu.html && echo bez-kodu
/danaco-nexus/danaco-programs/code/marimo/srodowisko/bin/python raport.py && echo skrypt-ok
# oczekiwane: Suma: 150
# oczekiwane: bez-kodu
# oczekiwane: skrypt-ok
```

Eksport wykonuje cały kod notatnika — także pobieranie danych i ciężkie obliczenia.

### Brak pandas: kod 1, choć plik HTML powstaje

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py dane.py --pandas
marimo export html dane.py -o dane.html > log.txt 2>&1 || echo "kod=$?"
test -s dane.html && echo plik-jest
tail -1 log.txt
PYTHONPATH=/danaco-nexus/danaco-programs/code/python/srodowiska/dane/lib/python3.13/site-packages \
  marimo export html dane.py -o dane.html 2>/dev/null && echo z-pandas-ok
# oczekiwane: kod=1
# oczekiwane: plik-jest
# oczekiwane: Export was successful, but some cells failed to execute.
# oczekiwane: z-pandas-ok
```

Sprawdzaj kod wyjścia, nie obecność pliku: raport z błędem zawiera tracebacki.

### Inne formaty

```bash przepis
$SKILL_DIR/scripts/notatnik-probny.py n.py
marimo export script n.py -o plaski.py 2>/dev/null && grep -c '^# %%' plaski.py
marimo export md n.py -o n.md 2>/dev/null && grep -c 'python {.marimo}' n.md
marimo export ipynb n.py -o n.ipynb 2>&1 | grep -o 'nbformat' | head -1 || true
# oczekiwane: 3
# oczekiwane: 3
# oczekiwane: nbformat
```

`export script` daje bloki `# %%` (format Jupytext), `export md` — Markdown z blokami `python {.marimo}`,
który `marimo convert` zamienia z powrotem. `export ipynb` nie działa bez nbformat — gdy klient wymaga
`.ipynb`, pracuj od początku w `python-notatniki`. `export html-wasm` daje stronę z Pythonem w przeglądarce
(Pyodide) — pakiety muszą być dostępne w Pyodide.

## Aplikacja

```bash
PYTHONPATH=/danaco-nexus/danaco-programs/code/python/srodowiska/dane/lib/python3.13/site-packages \
  marimo run notatnik.py --headless --host 127.0.0.1 --port 27080 > run.log 2>&1 &
```

`run` pokazuje wyniki i widżety bez kodu. Port powyżej 20000, adres 127.0.0.1, po pracy zatrzymaj proces.
`marimo edit` wymaga przeglądarki użytkownika — na serwerze pracuj na pliku `.py`. Treść strony aplikacji
leży w Shadow DOM: przy zrzucie ekranu czekaj na element selektorem przebijającym Shadow DOM (`>>>td`
w WebdriverIO), nie na `document.body.innerText`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: No module named 'pandas'` | środowisko bez bibliotek danych | `PYTHONPATH` bibliotek `python-dane` |
| `MultipleDefinitionError` | ta sama nazwa w dwóch komórkach | jedna definicja, zmienne robocze `_nazwa` |
| komórki nie przeliczają się | mutacja obiektu w innej komórce | nowy obiekt zamiast mutacji |
| eksport „udany”, w HTML tracebacki | komórki zawiodły, kod 1 | sprawdzaj kod wyjścia |
| `unexpected argument '-y'` | opcja globalna po podpoleceniu | `marimo -y run …` |
| polskie litery w HTML jako `\u…` | dane osadzone w JSON | szukaj tekstu w wyrenderowanym widoku albo eksporcie md |
| plik `.py` uruchomiony systemowym `python3` | brak modułu marimo | interpreter środowiska marimo |

## Pliki paczki

- `scripts/notatnik-probny.py` — zapisuje notatnik próbny (wariant poprawny, z podwójną definicją, z importem pandas); do prób kontroli i eksportu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `marimo` · danaco-id-0149 · plik `SKILL.md`
