---
name: sort
description: "Sortuje wiersze tekstu: po kolumnie (-t, -k), liczbowo (-n), po rozmiarach z jednostkami (-h), wersjach (-V), malejąco, stabilnie, bez powtórzeń; pod pl_PL.UTF-8 w polskim porządku alfabetu (uutils coreutils 0.10 na danaco-nexus, GNU jako gnusort). Sięgaj po ten skill przy każdym sortowaniu w potoku: ranking top N, przygotowanie wejścia dla uniq, comm i join, sortowanie listy nazwisk po polsku, sortowanie rozmiarów 10K/2M albo wersji, sprawdzenie, czy plik jest posortowany, i przy dziwnej kolejności polskich liter lub kropek dziesiętnych."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0215
  program: sort
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# sort

`sort` porządkuje wiersze plików albo stdin. Na serwerze to uutils coreutils 0.10.0
(`/usr/lib/cargo/bin/coreutils/sort`); GNU coreutils jest dostępne jako `gnusort`. Domyślne locale
konta to `pl_PL.UTF-8` i od niego zależy kolejność liter oraz interpretacja liczb.

## Kiedy `sort`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| sortowanie wierszy, TSV, wyjścia poleceń | `sort` |
| CSV z polami w cudzysłowach, sortowanie po nazwie kolumny | `qsv sort -s kolumna`, `mlr sort` |
| sortowanie z agregacją | `duckdb` (`ORDER BY` po `GROUP BY`) |
| usunięcie duplikatów bez zmiany kolejności | `awk '!s[$0]++'` |

## Locale: dla człowieka czy dla maszyny

Zmierzone na liście `Żory Zabrze Łódź Lublin ząbki Ania ala Ćmielów`:

| Wywołanie | Kolejność |
|---|---|
| `sort` (pl_PL) | ala Ania Ćmielów Lublin Łódź Zabrze ząbki Żory — po polsku |
| `LC_ALL=C sort` | Ania Lublin Zabrze ala ząbki Ćmielów Łódź Żory — bajtowo |
| `sort -f` (uutils) | ala Ania Lublin Zabrze ząbki Ćmielów Łódź Żory — ignoruje kolację |
| `gnusort -f` | jak `sort` w pl_PL |

Lista dla człowieka: `sort` bez `-f` (gdy potrzebne `-f`, użyj `gnusort -f`). Przetwarzanie
maszynowe (`uniq`, `comm`, `join`, porównania list): `LC_ALL=C` w każdym kroku potoku — kolejność
jest powtarzalna, a `comm` i `join` sprawdzają ją bajtowo. `LC_ALL=C` jest też kilkukrotnie szybsze.

## Najczęstsze wywołania

```bash
tail -n +2 sprzedaz.csv | sort -t';' -k4,4nr | head -10   # top 10 po 4. kolumnie, malejąco
sort -t$'\t' -k1,1 -k3,3n dane.tsv                        # klucz główny tekstowy, pomocniczy liczbowy
LC_ALL=C sort -u lista.txt > unikalne.txt                  # deduplikacja do porównań
du -sh * | LC_ALL=C sort -h                                # rozmiary z jednostkami
sort -V wersje.txt                                         # v1.2 < v1.9 < v1.10
LC_ALL=C sort -S 50% --parallel=8 -T "$TMPDIR" duzy.txt -o duzy.sorted
sort -c plik.txt                                           # kod 1, jeśli plik nie jest posortowany
```

## Pułapki

- `-k2` znaczy „od pola 2 do końca wiersza”; tylko pole 2 to `-k2,2`. Typ sortowania dopisz do klucza
  (`-k2,2n`), a separator inny niż białe znaki podaj `-t`.
- `sort -h` pod pl_PL oczekuje przecinka: `1.5M 900K 2G` zostaje w złej kolejności; z `LC_ALL=C`
  wychodzi `900K 1.5M 2G`. Ustaw locale zgodne z formatem danych.
- Rozstrzyganie remisów: bez `-s` wiersze o równym kluczu są porządkowane po całym wierszu
  (`x 2`, `x 1` → `x 1`, `x 2`); `-s` zachowuje kolejność wejścia.
- Nagłówek CSV sortuje się razem z danymi — zdejmij go `tail -n +2` i dopisz osobno.
- Duże pliki: pliki tymczasowe idą do `$TMPDIR` (czyszczony automatycznie); podaj `-T`, gdy
  potrzeba innego dysku. Wynik do tego samego pliku zapisuj przez `-o plik`, nie `> plik`.

## Przepisy

```bash przepis
printf 'Żory\nZabrze\nŁódź\nLublin\nala\nĆmielów\n' > miasta.txt
LC_ALL=pl_PL.UTF-8 sort miasta.txt | paste -sd' '
LC_ALL=C sort miasta.txt | paste -sd' '
# oczekiwane: ala Ćmielów Lublin Łódź Zabrze Żory
# oczekiwane: Lublin Zabrze ala Ćmielów Łódź Żory
```

```bash przepis
printf 'a;3\nb;10\nc;2\n' | sort -t';' -k2,2nr | head -n 1
# oczekiwane: b;10
```

```bash przepis
printf '1.5M\n900K\n2G\n' | LC_ALL=C sort -h | paste -sd' '
printf 'v1.10\nv1.9\nv1.2\n' | sort -V | paste -sd' '
# oczekiwane: 900K 1.5M 2G
# oczekiwane: v1.2 v1.9 v1.10
```

```bash przepis
if printf 'b\na\n' | sort -c 2>/dev/null; then echo posortowany; else echo nieposortowany; fi
# oczekiwane: nieposortowany
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sort` · danaco-id-0215 · plik `SKILL.md`
