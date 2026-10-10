---
name: tac
description: "Wypisuje wiersze od ostatniego do pierwszego, także rekordy rozdzielone własnym separatorem albo wyrażeniem regularnym (-s, -r, -b) — uutils coreutils 0.10 na danaco-nexus. Sięgaj po ten skill, gdy trzeba pokazać najnowsze wpisy logu na górze, znaleźć ostatnie wystąpienie wzorca w pliku (tac | grep -m 1), odwrócić kolejność listy albo bloków tekstu z nagłówkiem. Do odwrócenia znaków w wierszu służy rev, do ostatnich N wierszy w zwykłej kolejności tail."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0222
  program: tac
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# tac

`tac` to `cat` od końca: wypisuje rekordy w odwrotnej kolejności. Na serwerze to uutils coreutils
0.10.0; wersja GNU: `gnutac`. Plik czyta od końca, więc `tac plik | grep -m 1` jest szybkie
nawet dla dużego logu.

## Kiedy `tac`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| najnowsze wpisy na górze, ostatnie wystąpienie wzorca | `tac` |
| ostatnie N wierszy w zwykłej kolejności | `tail -n N` |
| odwrócenie znaków w wierszu | `rev` |
| sortowanie malejące po wartości | `sort -r` |

## Najczęstsze wywołania

```bash
tac aplikacja.log | grep -m 1 'ERROR'          # ostatni błąd w logu
tail -n 10000 duzy.log | tac | less            # najnowsze wpisy z ograniczonego fragmentu strumienia
tac -b -s '#' bloki.txt                         # bloki zaczynające się od '#' w odwrotnej kolejności
printf 'x\0y\0' | tac -s ''                     # rekordy rozdzielone NUL (np. z find -print0)
```

## Pułapki

- Ze strumienia (stdin) musi wczytać całość, zanim cokolwiek wypisze — na `tail -f` nie zadziała,
  a duży strumień trzyma w pamięci. Z pliku czyta od końca bez tego kosztu.
- Separator domyślnie stoi po rekordzie; gdy rekord zaczyna się od separatora (nagłówek bloku),
  dodaj `-b`.
- Ostatni wiersz bez `\n` zostanie sklejony z następnym na wyjściu (`printf 'a\nb' | tac` → `ba`).

## Przepisy

```bash przepis
seq 1 5 > log.txt
tac log.txt | head -n 2 | paste -sd,
# oczekiwane: 5,4
```

```bash przepis
printf 'INFO start\nERROR dysk\nINFO dalej\nERROR siec\nINFO koniec\n' > app.log
tac app.log | grep -m 1 ERROR
# oczekiwane: ERROR siec
```

```bash przepis
printf '#1\nx\n#2\ny\n' | tac -b -s '#' | paste -sd' '
# oczekiwane: #2 y #1 x
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tac` · danaco-id-0222 · plik `SKILL.md`
