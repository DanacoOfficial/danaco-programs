---
name: df
description: "Wolne i zajęte miejsce oraz i-węzły na systemach plików (GNU coreutils 9.7): -h czytelne jednostki, --output wybór kolumn, -x pominięcie typów (tmpfs, overlay), ścieżka zawęża wynik do jej systemu plików. Używaj zawsze, gdy pytanie brzmi: ile miejsca zostało na dysku, czy zmieści się wynik zadania, dlaczego zapis kończy się „No space left on device”, czy nie kończą się i-węzły, na którym dysku leży katalog. Rozmiar katalogów liczy du albo dust, układ dysków lsblk, skasowane otwarte pliki lsof +L1."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (GNU df, /usr/bin/gnudf); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0264
  program: df
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "GNU coreutils 9.7"
---

# df — wolne miejsce na systemach plików

## Systemy plików danaco-nexus (sprawdzone 10.10.2026)

| Montowanie | Rozmiar | Uwagi |
|---|---|---|
| `/` (`/dev/md3`) | 30 GiB, około 13 GiB wolne | tylko system; straż dysku odrzuca zapisy spoza `/etc` |
| `/danaco-nexus`, `/danaco` (`/dev/md5`) | 1,7 TiB, około 440 GiB wolne | dane, projekty, `$TMPDIR`, pamięci podręczne |
| `/tmp` | tmpfs w pamięci | znika po restarcie |

Bez ścieżki `df` wypisuje dziesiątki montowań kontenerów i bind mountów. Zawsze podawaj ścieżkę albo
odfiltruj typy (`-x tmpfs -x overlay -x squashfs`).

## Kiedy `df`, a kiedy inny program

| Pytanie | Program |
|---|---|
| ile miejsca zostało, czy zmieści się wynik | `df -h ścieżka` |
| co zajmuje miejsce w katalogu | `du -h -d 1`, `dust` |
| `df` pokazuje więcej zajętego niż suma `du` | `lsof -nPw +L1` (skasowane, otwarte pliki) |
| dyski, partycje, RAID | `lsblk` |
| na którym systemie plików leży katalog | `df ścieżka` albo `findmnt -T ścieżka` |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-h` | jednostki potęg 1024 (`-H` potęg 1000) |
| `-i` | i-węzły zamiast bloków (bez `--output`; z `--output` kolumny `itotal,iused,iavail,ipcent`) |
| `--output=source,fstype,size,used,avail,pcent,target` | wybrane kolumny (stała kolejność do skryptów) |
| `-x TYP`, `-t TYP` | pomiń typ / tylko typ |
| `-B 1`, `-B G` | jednostka bloku (bajty, GiB) |
| `-l` | tylko lokalne systemy plików |
| `--total` | wiersz sumy |

## Przepisy

### Przepis 1. Wolne miejsce na dysku katalogu roboczego

```bash przepis
LC_ALL=C df -h --output=target,size,avail,pcent "$PWD"
# oczekiwane: Avail
# oczekiwane: /danaco-nexus
```

### Przepis 2. Bajty dostępne do decyzji w skrypcie

```bash przepis
wolne=$(df -B1 --output=avail "$PWD" | tail -1 | tr -d ' ')
potrzeba=$((50 * 1024 * 1024))
[ "$wolne" -gt "$((2 * potrzeba))" ] && echo "miejsce-wystarczy"
# oczekiwane: miejsce-wystarczy
```

Zostawiaj zapas co najmniej dwukrotności wyniku: zadania często piszą pliki pośrednie.

### Przepis 3. I-węzły (pełny dysk przy wolnych gigabajtach)

```bash przepis
LC_ALL=C df --output=target,itotal,iused,ipcent / "$PWD"
# oczekiwane: IUse%
```

Miliony małych plików (`node_modules`, pamięci podręczne) potrafią wyczerpać i-węzły przy wolnych
gigabajtach; objaw ten sam: „No space left on device”.

### Przepis 4. Lokalne systemy plików bez montowań pomocniczych

```bash przepis
LC_ALL=C df -h -x tmpfs -x overlay -x squashfs -x devtmpfs -x efivarfs --output=source,fstype,avail,target | sort -u | head -12
# oczekiwane: ext4
```

### Przepis 5. System plików i źródło dla dwóch ścieżek (czy mv będzie przeniesieniem)

```bash przepis
a=$(df --output=source "$PWD" | tail -1); b=$(df --output=source /tmp | tail -1)
[ "$a" = "$b" ] && echo ten-sam-system || echo rozne-systemy
# oczekiwane: rozne-systemy
```

Między różnymi systemami plików `mv` kopiuje dane i kasuje źródło, co przy dużych plikach trwa
i wymaga miejsca na obie kopie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dziesiątki wierszy overlay i tmpfs | montowania Dockera i bind mounty | ścieżka albo `-x` |
| skrypt nie znajduje kolumny | nagłówki po polsku (`Rozm.`, `Dost.`) | `--output`, `LC_ALL=C` |
| `df` zajęte więcej niż suma `du` | skasowane pliki trzymane otwarte | `lsof -nPw +L1` |
| „No space left” przy wolnym miejscu | brak i-węzłów albo rezerwa 5% dla roota | `df -i`, zapis na innym dysku |
| `/` się zapełnia | zapis poza `/etc` na dysku systemowym | przenieś dane do `/danaco-nexus` |

## Powiązane programy

`du` i `dust` (zajętość katalogów), `lsblk` (dyski), `lsof` (skasowane otwarte pliki), `danaco-trash-list`
(miejsce zajęte przez kosz), `ncdu` nie jest zainstalowany — ranking daje `dust`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `df` · danaco-id-0264 · plik `SKILL.md`
