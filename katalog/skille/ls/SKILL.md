---
name: ls
description: "Wypisuje zawartość katalogu: -l szczegóły (prawa, właściciel, rozmiar, data), -a pliki ukryte, -h czytelne rozmiary, -t według czasu, -S według rozmiaru, -d sam katalog, --time-style=long-iso daty ISO (uutils coreutils 0.10). Używaj, gdy trzeba obejrzeć, co leży w katalogu, znaleźć najnowsze albo największe pliki w jednym katalogu, sprawdzić prawa i cel dowiązania. Do skryptów i drzew z filtrowaniem służy find, metadane jednego pliku pokazuje stat, zajętość du."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0298
  program: ls
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# ls

`ls` (uutils coreutils 0.10.0, `/usr/bin/ls` → `/usr/lib/cargo/bin/coreutils/ls`) wypisuje zawartość
katalogu dla człowieka.

## Kiedy użyć, a kiedy innego programu

- Podgląd katalogu, prawa, najnowsze i największe pliki jednego katalogu: `ls`.
- Skrypty, pętle, drzewa z warunkami (rozmiar, data, typ): `find … -print0` albo glob bash.
- Metadane jednego pliku w stałym formacie: `stat -c`.
- Zajętość katalogów: `du -sh`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-l`, `-a`, `-A` | szczegóły; wszystkie pliki z `.` i `..`; ukryte bez `.` i `..` |
| `-h` | rozmiary `4,5K` (separator zależy od języka) |
| `-t`, `-S`, `-r` | sortowanie po czasie modyfikacji, po rozmiarze; odwrotnie |
| `-d` | sam katalog zamiast zawartości (`ls -d */` — podkatalogi) |
| `-1` | jedna nazwa w wierszu |
| `--time-style=long-iso` | daty `2026-10-10 03:02` |
| `--zero` | nazwy zakończone bajtem zerowym |

## Pułapki

- **Nie parsuj `ls` w skryptach** (spacje i nowe wiersze w nazwach). Używaj globów
  (`for f in ./*.pdf`) albo `find -print0 | xargs -0`.
- **Format zależy od języka.** W sesji `LANG=pl_PL.UTF-8` `-h` daje `4,5K`, z `LC_ALL=C` — `4.5K`;
  miesiące w datach uutils są po angielsku (`Oct`). Do porównań `--time-style=long-iso`.
- **Znak `+` po prawach** (`-rw-r-----+`) oznacza ACL — pełne prawa pokaże `getfacl -p`.
- **Katalog domowy** jest `root:<konto> 0750` — widać go, ale nic w nim nie założysz.

## Przepisy

### Największe i najnowsze pliki katalogu

```bash przepis
head -c 5000 /dev/zero > duzy.bin; touch -d '2020-01-01' maly.txt
ls -S | head -1
ls -t | head -1
# oczekiwane: duzy.bin
```

### Daty ISO i rozmiar niezależny od języka

```bash przepis
head -c 4600 /dev/zero > b.bin
LC_ALL=C ls -lh --time-style=long-iso b.bin | awk '{print $5}'
# oczekiwane: 4.5K
```

### Pliki ukryte i same podkatalogi

```bash przepis
mkdir -p wyniki .ukryty && touch .env
ls -A | wc -l
ls -d */
# oczekiwane: 3
# oczekiwane: wyniki/
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ls` · danaco-id-0298 · plik `SKILL.md`
