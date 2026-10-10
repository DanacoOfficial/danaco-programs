---
name: cp
description: "Kopiuje pliki i katalogi (GNU coreutils 9.7 — na serwerze cp jest z GNU, nie z uutils): -a z prawami, czasami, dowiązaniami i ACL, -r sama treść, --update=none bez nadpisywania, -u tylko nowsze, --backup=numbered z kopią zastępowanego pliku, --sparse i --reflink. Używaj przy kopii pliku przed edycją, powieleniu szablonu albo katalogu z zachowaniem dat, wznawianiu kopiowania bez ruszania gotowych plików oraz gdy kopia ląduje w złym miejscu (cel/zrodlo) albo traci daty. Duże drzewa, kopie przyrostowe i sieć to rsync, przeniesienie mv."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0259
  program: cp
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "GNU coreutils 9.7"
---

# cp

Na serwerze `cp` to GNU coreutils 9.7 (`/usr/bin/cp` → `/usr/bin/gnucp`), w odróżnieniu od większości
pozostałych narzędzi coreutils, które pochodzą z uutils.

## Kiedy użyć, a kiedy innego programu

- Kopia pliku lub drzewa na tym samym serwerze: `cp -a`.
- Duże drzewa, wznowienie po przerwaniu, kopie przyrostowe, inny host: `rsync -a`.
- Przeniesienie bez kopii (ten sam dysk = natychmiast): `mv`.
- Kopia z ustawieniem praw (sekrety, skrypty): `install -m`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-a` | prawa, czasy, dowiązania, ACL i xattr (właściciel tylko dla roota) |
| `-r` | rekursywnie, prawa z umask, czas kopiowania |
| `--update=none` | nie nadpisuje istniejących (zamiast `-n`, które ostrzega) |
| `-u` | nadpisuje tylko, gdy źródło nowsze |
| `--backup=numbered` | zastępowany plik zostaje jako `plik.~1~` |
| `-t KATALOG` | katalog docelowy na początku (z `xargs`, `find -exec … +`) |
| `--sparse=always`, `--reflink=auto` | pliki rzadkie, kopia blokowa tam, gdzie system plików pozwala |
| `-v` | wypisuje `'zrodlo' -> 'cel'` |

## Pułapki

- **`cp -r zrodlo cel` przy istniejącym `cel` tworzy `cel/zrodlo`.** Zawartość kopiuj zapisem
  `cp -a zrodlo/. cel/`.
- **`-r` gubi daty** — `make` i `rsync` bez `-c` uznają wszystko za zmienione. Do kopii i przenosin `-a`.
- **Domyślnie nadpisuje bez pytania.** `-n` w 9.7 ostrzega o nieprzenośności i kończy się kodem 0;
  pisz `--update=none` albo `--backup=numbered`.
- **Dowiązania bezwzględne w kopii** dalej wskazują oryginał — sprawdź `find kopia -type l`.
- Kopia w miejsce pliku czytanego przez inny proces nie jest atomowa: kopiuj do pliku tymczasowego
  obok celu i zrób `mv -f`.

## Przepisy

### Zawartość katalogu do istniejącego celu

```bash przepis
mkdir -p zrodlo cel && echo a > zrodlo/a.txt
cp -r zrodlo cel
cp -a zrodlo/. cel/
ls cel | paste -sd' '
# oczekiwane: a.txt zrodlo
```

### -a zachowuje datę, -r nie

```bash przepis
mkdir src && touch -d '2020-01-01 10:00' src/a
cp -r src r && cp -a src a
stat -c '%y' a/a | cut -c1-16
stat -c '%y' r/a | cut -c1-4
# oczekiwane: 2020-01-01 10:00
# oczekiwane: 2026
```

### Bez nadpisywania i z kopią zastępowanego pliku

```bash przepis
echo stary > cel.txt; echo nowy > zrodlo.txt
cp --update=none zrodlo.txt cel.txt && cat cel.txt
cp --backup=numbered zrodlo.txt cel.txt && cat cel.txt cel.txt.~1~
# oczekiwane: stary
# oczekiwane: nowy
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cp` · danaco-id-0259 · plik `SKILL.md`
