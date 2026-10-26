---
name: du
description: "Zajętość dysku przez katalogi i pliki (uutils coreutils 0.10.0, zgodne z GNU du): suma katalogu (-sh), podkatalogi do zadanej głębokości (-d 1) do rankingu z sort -h, rozmiar logiczny zamiast bloków (--apparent-size), pozostanie na jednym systemie plików (-x), wykluczenia (--exclude) i próg (-t). Używaj zawsze, gdy pytanie brzmi: ile zajmuje katalog, które podkatalogi zajmują najwięcej, co usunąć przy porządkach, dlaczego kopia zajmuje więcej albo mniej niż oryginał (pliki rzadkie, dowiązania twarde). Wolne miejsce pokazuje df, szybki ranking w drzewie dust."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (uutils du z /usr/lib/cargo/bin/coreutils); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0268
  program: du
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# du — zajętość katalogów i plików

`du` na danaco-nexus to implementacja uutils (Rust), zgodna z GNU w opcjach używanych poniżej. Pomoc
(`du --help`) jest po angielsku.

## Kiedy `du`, a kiedy inny program

| Pytanie | Program |
|---|---|
| ile zajmuje katalog | `du -sh katalog` |
| ranking podkatalogów do skryptu | `du -h -d 1 katalog \| sort -h` |
| szybki, czytelny ranking drzewa | `dust` |
| ile miejsca zostało | `df -h` |
| duże pojedyncze pliki | `find katalog -size +500M`, `fd -S +500m` |
| duplikaty | `czkawka_cli` |

## Zasady

1. Na dużych drzewach (`/danaco-nexus`) liczenie trwa minutami. Zawężaj głębokość (`-d 1`), zostań na
   jednym systemie plików (`-x`) i ogranicz czas (`timeout 120`).
2. Katalogów innych kont `du` nie przeczyta i wypisze „Permission denied” na stderr. Suma jest wtedy
   zaniżona; nie ukrywaj tych błędów bezwiednie, policz je (`2> bledy.txt`).
3. `du` liczy zajęte bloki. Plik rzadki (obraz maszyny, baza) ma rozmiar logiczny większy niż
   zajętość; `--apparent-size` pokazuje rozmiar logiczny.
4. Dowiązania twarde do tego samego pliku liczy raz w jednym wywołaniu.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-s` | tylko suma dla każdego argumentu |
| `-h` | czytelne jednostki (do sortowania `sort -h`) |
| `-d N` | głębokość wypisywania (`--max-depth`) |
| `-x` | bez przechodzenia do innych systemów plików |
| `-c` | wiersz sumy wszystkich argumentów |
| `--apparent-size`, `-b` | rozmiar logiczny, w bajtach |
| `--exclude=WZORZEC` | pominięcie plików pasujących do wzorca |
| `-t ROZMIAR` | pominięcie wpisów mniejszych niż próg (`-t 100M`) |
| `-a` | także pliki, nie tylko katalogi |

## Przepisy

### Przepis 1. Suma katalogu

```bash przepis
mkdir -p dane/a dane/b
head -c 3000000 /dev/zero > dane/a/plik.bin; head -c 1000000 /dev/zero > dane/b/plik.bin
du -sh dane
# oczekiwane: dane
```

### Przepis 2. Ranking podkatalogów

```bash przepis
mkdir -p dane/a dane/b
head -c 3000000 /dev/zero > dane/a/plik.bin; head -c 1000000 /dev/zero > dane/b/plik.bin
du -h -d 1 dane | sort -h | tail -2 | head -1
# oczekiwane: dane/a
```

Największy jest ostatni wiersz (cały katalog), przedostatni to największy podkatalog.

### Przepis 3. Plik rzadki: bloki a rozmiar logiczny

```bash przepis
python3 -c "open('rzadki.bin', 'wb').truncate(2**30)"
echo "bloki=$(du -k rzadki.bin | cut -f1) logiczny=$(du -b rzadki.bin | cut -f1)"
# oczekiwane: bloki=0 logiczny=1073741824
```

### Przepis 4. Wykluczenia i próg

```bash przepis
mkdir -p proj/node_modules proj/src
head -c 2000000 /dev/zero > proj/node_modules/x.bin; head -c 10000 /dev/zero > proj/src/kod.js
echo "z-node=$(du -sb proj | cut -f1) bez-node=$(du -sb --exclude=node_modules proj | cut -f1)"
du -h -a -t 1M proj | grep -c node_modules
# oczekiwane: bez-node=
# oczekiwane: 2
```

### Przepis 5. Dowiązanie twarde liczone raz

```bash przepis
head -c 4000000 /dev/zero > oryginal.bin; ln oryginal.bin twarde.bin
du -cb oryginal.bin twarde.bin | tail -1
# oczekiwane: 4000000
```

### Przepis 6. Duże drzewo bezpiecznie: limit czasu i jeden system plików

```bash przepis-bez-uruchomienia
# powód: liczenie całego /danaco-nexus trwa minutami i obciąża dyski serwera
timeout 300 du -x -h -d 1 /danaco-nexus 2> du-bledy.txt | sort -h | tail -15
wc -l < du-bledy.txt
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| liczenie trwa bardzo długo | całe drzewo, inne systemy plików | `-d 1`, `-x`, `timeout` |
| suma mniejsza niż `df` | brak odczytu katalogów innych kont, skasowane otwarte pliki | `sudo du`, `lsof +L1` |
| kopia większa od oryginału | utracona rzadkość przy kopiowaniu | `cp` bez `--sparse=never`, `rsync -S` |
| `sort -h` źle sortuje | brak `-h` w `du` albo inne jednostki | `du -h` z `sort -h` albo `du -b` z `sort -n` |

## Powiązane programy

`dust` (ranking drzewa), `df` (wolne miejsce), `lsof` (skasowane otwarte pliki), `find` i `fd` (duże
pliki), `danaco-trash-list` (miejsce w koszu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `du` · danaco-id-0268 · plik `SKILL.md`
