---
name: radon
description: "Mierzy kod Pythona bez uruchamiania go (radon 6.0.1): złożoność cyklomatyczną funkcji, metod i klas z rangami A–F (cc), indeks utrzymywalności plików A–C (mi), metryki surowe LOC, SLOC i komentarzy (raw) oraz Halsteada (hal); wynik tekstowy, JSON, Markdown, XML i Code Climate. Używaj zawsze, gdy pada „które funkcje są najbardziej złożone”, „co refaktoryzować najpierw”, „audyt jakości kodu Pythona”, „porównaj złożoność przed i po”, „próg złożoności w CI”, także gdy użytkownik nie wymienia radon."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0844
  program: radon
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.0.1"
---

# radon

Analizuje pliki `.py` statycznie (nie importuje kodu, więc jest bezpieczny dla cudzych projektów).
Rangi złożoności cyklomatycznej: **A** 1–5, **B** 6–10, **C** 11–20, **D** 21–30, **E** 31–40,
**F** 41+. Indeks utrzymywalności (0–100): **A** powyżej 19, **B** 10–19, **C** poniżej 10.

## 1. Kiedy radon, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ranking złożonych funkcji Pythona, MI, Halstead, raport do audytu | `radon` |
| próg złożoności z kodem wyjścia, wiele języków | `lizard -C 30` |
| próg w linterze, który i tak działa | `ruff` z regułą `C901` (inna skala — liczy tylko sterowanie) |
| rozmiar i skład repozytorium | `scc` |
| martwy kod | `vulture` |
| czas wykonania | `pyinstrument`, `py-spy` |

Liczby z radon, lizard i ruff nie są porównywalne: radon dolicza operatory `and`/`or` i warunki
w wyrażeniach listowych (na module `danaco-quality-check`: `analizuj` 57 w radon, 29 w ruff). Wybierz jedną skalę
dla projektu.

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/radon` (skrypt) → `kod/narzedzia/python-analiza-kodu/srodowisko/bin/radon` |
| wersja | `6.0.1`, Python 3.13 |
| konfiguracja | sekcja `[radon]` w `radon.cfg`, `setup.cfg` albo `tox.ini` (`cc_min = D`, `show_complexity = True`, `exclude = …`) |

## 3. Zasady pracy

1. radon raportuje, nie egzekwuje: kod wyjścia jest 0 także przy blokach F. Kontrolę buduj na wyniku
   `-j` (przepis 4) albo użyj `lizard -C`.
2. Błąd składni nie przerywa analizy: plik dostaje wpis `ERROR: invalid syntax`, reszta jest liczona,
   kod wyjścia 0. W skryptach szukaj też słowa `ERROR`.
3. `-a` liczy średnią tylko z wyświetlonych bloków (po `-n`), `--total-average` ze wszystkich.
4. Wykluczaj kod, którego nikt nie refaktoryzuje: `-i 'tests,migrations,.venv'` (nazwy katalogów),
   `-e '*_pb2.py'` (ścieżki plików). Testy bez kary za `assert`: `--no-assert`.
5. Funkcje zagnieżdżone nie są doliczane do zewnętrznej — pokaż je `--show-closures`.
6. `mi` jest wolne (biblioteka standardowa: `cc` 3 s, `mi` prawie 2 min) — w CI licz je tylko dla
   zmienionych plików.
7. Nie przepuszczaj wyniku przez `| head` — przy zamkniętym potoku radon wypisuje długi ślad
   `BrokenPipeError`. Zapisz do pliku (`-O`) albo użyj `tail`.
8. Refaktoryzacja: najpierw test równoważności, potem zmiana, potem pomiar (przepis 5).

## 4. Przepisy

### Przepis 1: ranking złożoności z liczbami

```bash przepis
cp "$SKILL_DIR/assets/przed.py" "$SKILL_DIR/assets/po.py" .
radon cc -s przed.py po.py
radon cc -s -n B --total-average przed.py po.py > ranking.txt; tail -1 ranking.txt
# oczekiwane: F 2:0 stawka_vat - B (10)
# oczekiwane: F 6:0 stawka_vat - A (4)
# oczekiwane: Average complexity: B (7.0)
```

### Przepis 2: jak radon liczy — operatory, zagnieżdżenia, asercje

```bash przepis
printf 'def warunki(a, b, c):\n    if a and b or c:\n        return 1\n    return 0\n' > w.py
printf 'def zewn(xs):\n    def filtr(x):\n        return x > 0 and x < 10\n    return [x for x in xs if filtr(x)]\n' > z.py
printf 'def z_assert(x):\n    assert x > 0\n    return x\n' > a.py
radon cc -s w.py; radon cc -s --show-closures z.py; radon cc -s --no-assert a.py
# oczekiwane: warunki - A (4)
# oczekiwane: zewn.filtr - A (2)
# oczekiwane: z_assert - A (1)
```

### Przepis 3: indeks utrzymywalności, metryki surowe, błąd składni

```bash przepis
cp "$SKILL_DIR/assets/przed.py" .
printf 'def (:\n' > zly.py
radon mi -s przed.py
radon raw -s przed.py > raw.txt; grep -E 'LOC|Comments' raw.txt | sed -n '1p;4p'
radon cc -s zly.py przed.py && echo "kod=0 mimo bledu skladni"
# oczekiwane: przed.py - A
# oczekiwane: LOC: 21
# oczekiwane: ERROR: invalid syntax
# oczekiwane: kod=0 mimo bledu skladni
```

### Przepis 4: kontrola w CI z progiem na wyniku JSON

```bash przepis
cp "$SKILL_DIR/assets/przed.py" "$SKILL_DIR/assets/po.py" .
radon cc -j przed.py po.py > cc.json
python3 "$SKILL_DIR/scripts/radon-prog.py" cc.json 8 || echo "kontrola kod=$?"
python3 "$SKILL_DIR/scripts/radon-prog.py" cc.json 10 && echo "prog 10: czysto"
# oczekiwane: przed.py:2 stawka_vat 10 B
# oczekiwane: kontrola kod=1
# oczekiwane: prog 10: czysto
```

`scripts/radon-prog.py PLIK.json PROG` wypisuje bloki powyżej progu i kończy się kodem 1. Na starym
kodzie zamiast twardego progu blokuj tylko pogorszenia względem zapisanego stanu
(`references/opcje-i-audyt.md`).

### Przepis 5: refaktoryzacja z testem równoważności i pomiarem

```bash przepis
cp "$SKILL_DIR/assets/przed.py" "$SKILL_DIR/assets/po.py" .
python3 -c "
import itertools, przed, po
k = ['ksiazka', 'zywnosc', 'lek', 'usluga', 'inne']; kr = ['PL', 'DE', 'FR', 'US']
zle = [w for w in itertools.product(k, kr, [True, False]) if przed.stawka_vat(*w) != po.stawka_vat(*w)]
print('kombinacji:', 40, 'roznic:', len(zle))"
radon cc -s przed.py po.py | grep stawka_vat
# oczekiwane: kombinacji: 40 roznic: 0
# oczekiwane: B (10)
# oczekiwane: A (4)
```

Słownik zamiast łańcucha `elif` i wczesne `return` obniżyły złożoność z 10 do 4 przy identycznych
wynikach dla wszystkich 40 kombinacji wejść.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kontrola przechodzi mimo funkcji F | radon zawsze zwraca 0 | przepis 4, `lizard -C`, `ruff` C901 |
| liczby inne niż w ruff i lizard | inne zasady liczenia | jedna skala na projekt |
| średnia nagle wysoka | `-a` liczy tylko wyświetlone bloki | `--total-average` |
| analiza bardzo wolna | `mi` na dużym drzewie, wejście do `.venv` | `cc` zamiast `mi`, `-i '.venv,node_modules'` |
| ślad `BrokenPipeError` | wynik w potoku do `head` | `-O plik` albo `tail` |
| brak wyników z `--include-ipynb` | środowisko radon nie ma `nbformat` | `jupyter nbconvert --to script`, potem radon na `.py` |
| `ERROR: invalid syntax` przy pliku | plik nie parsuje się | `ruff check`, `python3 -m py_compile` |
| testy zawyżają średnią | `assert` liczony jako rozgałęzienie | `--no-assert` albo `-i tests` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-i-audyt.md` | pełne opcje `cc`, `mi`, `raw`, `hal`, formaty wyniku, blokada pogorszeń względem stanu bazowego, tylko zmienione pliki, wzór opisu wyniku w audycie, pomiary wydajności |
| `scripts/radon-prog.py` | kontrola w CI: bloki powyżej progu z wyniku `radon cc -j`, kod 1 przy przekroczeniu |
| `assets/przed.py`, `assets/po.py` | funkcja VAT przed i po refaktoryzacji (przepisy 1, 3–5) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `radon` · danaco-id-0844 · plik `SKILL.md`
