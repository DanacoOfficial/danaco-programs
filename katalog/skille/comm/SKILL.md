---
name: comm
description: "Porównuje dwie posortowane listy i dzieli wiersze na trzy kolumny: tylko w pierwszej, tylko w drugiej, w obu; -12, -23 i -13 zostawiają wybraną część (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba ustalić, co doszło, a co zniknęło między dwiema listami (e-maile, SKU, identyfikatory, pliki w dwóch katalogach), wyznaczyć część wspólną albo różnicę zbiorów, i gdy comm zgłasza, że plik nie jest posortowany, mimo że był sortowany."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0113
  program: comm
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# comm

`comm PLIK1 PLIK2` czyta dwa posortowane pliki równolegle i wypisuje trzy kolumny rozdzielone
tabulatorem: wiersze tylko w pierwszym, tylko w drugim, wspólne. Opcje `-1`, `-2`, `-3` ukrywają
kolumny. Na serwerze to uutils coreutils 0.10.0; wersja GNU: `gnucomm`.

## Kiedy `comm`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| różnica i część wspólna dwóch list wierszy | `comm` |
| zestawienie dwóch plików po kluczu z dołączeniem kolumn | `join` |
| różnice treści dwóch plików do przeglądu | `diff -u`, `difft` |
| porównanie kolumn CSV z nagłówkiem | `duckdb` (`EXCEPT`, `INTERSECT`), `qsv` |

## Wywołania

```bash
LC_ALL=C comm -13 <(LC_ALL=C sort -u stare.txt) <(LC_ALL=C sort -u nowe.txt)   # doszło
LC_ALL=C comm -23 <(LC_ALL=C sort -u stare.txt) <(LC_ALL=C sort -u nowe.txt)   # zniknęło
LC_ALL=C comm -12 <(LC_ALL=C sort -u a.txt) <(LC_ALL=C sort -u b.txt)          # wspólne
comm --total -3 s.txt n.txt     # na końcu wiersz z liczbami w każdej kolumnie
```

## Pułapki

- `comm` sprawdza kolejność bajtowo, a `sort` pod pl_PL układa polskie litery według kolacji.
  Listy z `ł`, `ż` posortowane bez `LC_ALL=C` dają komunikat `file 1 is not in sorted order`
  i kod 1, choć wynik się wypisze. Sortuj i porównuj z `LC_ALL=C`.
- Duplikaty liczone są osobno: wiersz dwa razy w pliku 1 i raz w pliku 2 wyjdzie raz jako wspólny
  i raz jako „tylko w 1”. Do porównania zbiorów używaj `sort -u`.
- `\r` z plików Windows i spacje na końcu robią z równych wpisów różne — oczyść `tr -d '\r'`.
- W skrypcie z `set -eo pipefail` błąd kolejności przerwie potok — to zaleta: niepełny wynik nie
  przejdzie dalej.

## Przepisy

```bash przepis
printf 'ala\nbolek\ncela\n' > stare.txt
printf 'bolek\ncela\ndarek\n' > nowe.txt
LC_ALL=C comm -13 stare.txt nowe.txt
LC_ALL=C comm -23 stare.txt nowe.txt
# oczekiwane: darek
# oczekiwane: ala
```

```bash przepis
printf 'zebra\nŁódź\nłoś\nAla\n' > l1; printf 'łoś\nAla\nżaba\n' > l2
LC_ALL=C comm -12 <(LC_ALL=C sort l1) <(LC_ALL=C sort l2) | paste -sd,
# oczekiwane: Ala,łoś
```

```bash przepis
printf 'zebra\nŁódź\n' > l1; printf 'Łódź\nzebra\n' > l2
if LC_ALL=pl_PL.UTF-8 comm -12 <(LC_ALL=pl_PL.UTF-8 sort l1) <(LC_ALL=pl_PL.UTF-8 sort l2) 2>&1; then echo kod=0; else echo "kod=$?"; fi
# oczekiwane: kod=1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comm` · danaco-id-0113 · plik `SKILL.md`
