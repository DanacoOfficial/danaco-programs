---
name: uniq
description: "Scala powtórzone sąsiednie wiersze, zlicza wystąpienia (-c) albo zostawia tylko duplikaty (-d, -D) lub tylko unikaty (-u); zwykle stoi po sort (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba zrobić ranking najczęstszych wartości (sort | uniq -c | sort -rn), znaleźć zduplikowane wiersze, usunąć powtórzenia z posortowanej listy, porównać wiersze z pominięciem pierwszych pól albo wielkości liter, i gdy uniq nie usuwa duplikatów, bo wejście nie jest posortowane."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0230
  program: uniq
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# uniq

`uniq` porównuje każdy wiersz z poprzednim i scala powtórzenia. Na serwerze to uutils coreutils
0.10.0 (`/usr/lib/cargo/bin/coreutils/uniq`); wersja GNU: `gnuuniq`.

## Kiedy `uniq`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zliczenia wartości w strumieniu tekstu | `sort \| uniq -c \| sort -rn` |
| unikalne wiersze, kolejność obojętna | `sort -u` (jeden proces) |
| unikalne wiersze z zachowaniem kolejności wejścia | `awk '!s[$0]++'` |
| częstości kolumny CSV | `qsv frequency -s kolumna`, `duckdb` (`GROUP BY`) |

## Opcje w praktyce

| Opcja | Działanie |
|---|---|
| `-c` | liczba wystąpień przed wierszem (wyrównana spacjami) |
| `-d` / `-D` | tylko powtarzające się: raz / wszystkie egzemplarze |
| `-u` | tylko wiersze bez powtórzeń |
| `-i` | bez rozróżniania wielkości liter tylko w ASCII; zostaje pierwsza postać z grupy |
| `-f N` / `-s N` / `-w N` | pomiń N pól / pomiń N znaków / porównuj tylko N pierwszych znaków |

## Pułapki

- Porównuje tylko sąsiednie wiersze: `b a b` zostaje `b a b`. Zawsze sortuj przed `uniq`, i to
  w tym samym locale (`LC_ALL=C sort | LC_ALL=C uniq`), inaczej grupy się rozjadą.
- Wynik `-c` ma wiodące spacje — przed `cut` albo `join` wyrównaj go
  `awk '{print $1"\t"$2}'` albo użyj `sort -k1,1nr`, który spacje ignoruje.
- `\r` z plików Windows i spacje na końcu wiersza robią z identycznych z wyglądu wierszy różne;
  oczyść wejście `tr -d '\r'`.
- `-i` składa wielkość liter tylko w ASCII (także `gnuuniq`): `Łódź` i `łódź` to dla niego różne
  wiersze. Przy polskich danych najpierw sprowadź litery do małych `sed 's/.*/\L&/'`, potem `sort | uniq`.
- `-f N` pomija pola rozdzielone białymi znakami — nie ma opcji separatora; dla TSV/CSV użyj `awk`.

## Przepisy

```bash przepis
printf '10.0.0.1 GET\n10.0.0.2 GET\n10.0.0.1 POST\n10.0.0.1 GET\n' > access.log
LC_ALL=C cut -d' ' -f1 access.log | LC_ALL=C sort | uniq -c | sort -k1,1nr | head -n 1
# oczekiwane: 3 10.0.0.1
```

```bash przepis
printf 'b\na\nb\n' | uniq | paste -sd,
printf 'b\na\nb\n' | sort | uniq | paste -sd,
# oczekiwane: b,a,b
# oczekiwane: a,b
```

```bash przepis
printf 'a\nb\nb\nc\n' | uniq -d
printf 'a\nb\nb\nc\n' | uniq -u | paste -sd,
# oczekiwane: b
# oczekiwane: a,c
```

```bash przepis
printf 'Łódź\nłódź\nŁÓDŹ\n' | uniq -i -c | wc -l
printf 'Łódź\nłódź\nŁÓDŹ\n' | sed 's/.*/\L&/' | uniq -c
# oczekiwane: 3
# oczekiwane: 3 łódź
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uniq` · danaco-id-0230 · plik `SKILL.md`
