---
name: expand
description: "Zamienia tabulatory na spacje z zadanym krokiem albo listą pozycji (-t 4, -t 2,6), w całym wierszu albo tylko we wcięciach (-i); szerokość liczy w znakach UTF-8 (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba zamienić tabulatory na spacje w kodzie, YAML albo Pythonie, wyrównać kolumny TSV do czytelnego podglądu, ujednolicić wcięcia dwóch plików przed diff, i gdy YAML odrzuca plik przez tabulatory we wcięciach. Odwrotną zamianę robi unexpand."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0132
  program: expand
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# expand

`expand` zastępuje każdy tabulator taką liczbą spacji, by tekst doszedł do najbliższej pozycji
tabulacji (domyślnie co 8 kolumn). Na serwerze to uutils coreutils 0.10.0; wersja GNU: `gnuexpand`.

## Kiedy `expand`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| tabulatory → spacje we wcięciach albo całym wierszu | `expand` |
| spacje → tabulatory (Makefile, Go) | `unexpand` |
| formatowanie całego kodu | formater języka: `ruff format`, `prettier`, `gofmt` |
| czytelna tabela z TSV/CSV | `column -t -s$'\t'`, `qsv table`, `tabulate` |

## Najczęstsze wywołania

```bash
expand -i -t 4 skrypt.py > skrypt-spacje.py    # tylko wcięcia, krok 4
expand -t 2 konfiguracja.yaml > poprawiona.yaml # YAML nie dopuszcza tabulatorów we wcięciach
expand -t 16 dane.tsv | head                    # podgląd TSV jako kolumn
expand -t 2,6 plik.txt                          # własne pozycje tabulacji
```

## Pułapki

- Bez `-i` zamienia też tabulatory w środku wiersza — w TSV niszczy separator kolumn. Do wcięć
  kodu dodawaj `-i`, a TSV rozwijaj tylko do podglądu.
- Domyślny krok to 8; Python i YAML zwykle potrzebują `-t 4` albo `-t 2`.
- Tabulator nie zamienia się na stałą liczbę spacji, tylko dopełnia do pozycji: `ab<TAB>c` daje
  `ab` + 6 spacji. Wynik zależy od tekstu przed tabulatorem.
- `expand plik > plik` czyści plik przed odczytem — zapisuj do nowego pliku.

## Przepisy

```bash przepis
printf '\tx\ty\n' | expand -t 4 | cat -A
printf '\tx\ty\n' | expand -i -t 4 | cat -A
# oczekiwane:     x   y$
# oczekiwane:     x^Iy$
```

```bash przepis
printf 'ab\tc\n' | expand | cat -A
# oczekiwane: ab      c$
```

```bash przepis
printf 'klucz:\n\twartosc: 1\n' > a.yaml
expand -i -t 2 a.yaml > b.yaml
grep -c "$(printf '\t')" b.yaml || echo bez-tabulatorow
# oczekiwane: bez-tabulatorow
```

```bash przepis
printf '\tżółw\tx\n' | expand -t 8 | cat -ET
# oczekiwane:         żółw    x$
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expand` · danaco-id-0132 · plik `SKILL.md`
