---
name: unexpand
description: "Zamienia ciągi spacji na tabulatory: domyślnie tylko we wcięciach przy kroku 8, -a w całym wierszu, -t N ustala krok (i włącza -a), --first-only wraca do samych wcięć (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy make zgłasza missing separator, bo edytor zamienił tabulatory na spacje, gdy trzeba zamienić wcięcia spacjami na tabulatory w Makefile albo kodzie Go, ujednolicić wcięcia przed porównaniem plików, i gdy unexpand nic nie zmienia. Odwrotną zamianę robi expand."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0229
  program: unexpand
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# unexpand

`unexpand` zastępuje ciągi spacji tabulatorami tam, gdzie ciąg sięga pozycji tabulacji. Na
serwerze to uutils coreutils 0.10.0; wersja GNU: `gnuunexpand`.

## Kiedy `unexpand`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| wcięcia spacjami → tabulatory (Makefile, Go) | `unexpand --first-only -t N` |
| tabulatory → spacje | `expand` |
| formatowanie kodu Go | `gofmt`, `goimports` |
| YAML, Python | nie zamieniaj na tabulatory (YAML ich nie dopuszcza, w Pythonie mieszanie łamie wcięcia) |

## Opcje i zachowanie (zmierzone, `^I` = tabulator w `cat -A`)

| Wejście | Wywołanie | Wynik |
|---|---|---|
| 8 spacji, `a`, 7 spacji, `b` | `unexpand` | `^Ia       b` — tylko wcięcie |
| to samo | `unexpand -a` | `^Ia^Ib` |
| 4 spacje, `a`, 4 spacje, `b` | `unexpand -t 4` | `^Ia^I b` — `-t` działa w całym wierszu |
| to samo | `unexpand --first-only -t 4` | `^Ia    b` |
| 4 spacje, `a` | `unexpand` | bez zmian — 4 spacje nie sięgają pozycji 8 |

## Pułapki

- Domyślny krok to 8: wcięcia czterospacjowe zostają spacjami, dopóki nie podasz `-t 4`.
  Szerokość wcięć w pliku zmierzysz `grep -o '^ *' plik | awk '{print length}' | sort -n | uniq -c`.
- `-t` włącza zamianę w całym wierszu; do samych wcięć dodaj `--first-only`.
- Wcięcia niebędące wielokrotnością kroku zostawiają po tabulatorach pojedyncze spacje.
- `unexpand plik > plik` czyści plik — zapisuj do nowego pliku i sprawdź `cat -A`.

## Przepisy

```bash przepis
printf 'all:\n    echo gotowe\n' > Makefile.spacje
unexpand --first-only -t 4 Makefile.spacje > Makefile
cat -A Makefile | tail -n 1
# oczekiwane: ^Iecho gotowe$
```

```bash przepis
printf '    a\n' | unexpand | cat -A
printf '    a\n' | unexpand -t 4 | cat -A
# oczekiwane:     a$
# oczekiwane: ^Ia$
```

```bash przepis
printf '    a    b\n' | unexpand --first-only -t 4 | cat -A
printf '    a    b\n' | unexpand -t 4 | cat -A
# oczekiwane: ^Ia    b$
# oczekiwane: ^Ia^I b$
```

```bash przepis
printf '\ta\n' | expand -t 4 | unexpand --first-only -t 4 | cat -A
# oczekiwane: ^Ia$
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unexpand` · danaco-id-0229 · plik `SKILL.md`
