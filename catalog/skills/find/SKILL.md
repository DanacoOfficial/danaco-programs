---
name: find
description: "Przeszukuje drzewo katalogów według kryteriów: nazwa (-name, -iname), typ, rozmiar, czas zmiany (-mtime, -mmin, -newermt), prawa, właściciel, głębokość, wyrażenie regularne, i wykonuje akcje: -print0 dla xargs, -printf z własnym formatem, -exec, -prune do pomijania katalogów (GNU findutils 4.10). Używaj przy zleceniach: pliki zmienione w ostatniej dobie, pliki większe niż 100 MB, puste pliki, pliki z błędnymi prawami, lista plików do dalszego przetwarzania, pominięcie .git i node_modules, bezpieczne usuwanie zbioru plików przez kosz. Po treści szuka rg, po samej nazwie szybszy jest fd; nie kasuj przez -delete, bo omija kosz."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0269
  program: find
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "GNU findutils 4.10.0"
---

# find

`find` (GNU findutils 4.10.0, `/usr/bin/find`) przechodzi drzewo i wypisuje ścieżki spełniające
wyrażenie albo wykonuje na nich akcję.

## Kiedy użyć, a kiedy innego programu

- Kryteria inne niż nazwa (czas, rozmiar, prawa, typ), akcje na trafieniach: `find`.
- Szybkie szukanie po nazwie w dużym drzewie z poszanowaniem `.gitignore`: `fd`.
- Szukanie po treści: `rg` (albo `grep -r`); zajętość katalogów: `du`.
- Wsad poleceń na liście, równolegle: `find … -print0 | xargs -0 -P N` albo `parallel`.

## Wyrażenia

| Zapis | Znaczenie |
|---|---|
| `-name '*.pdf'`, `-iname` | nazwa (glob), `-iname` bez rozróżniania wielkości liter |
| `-type f`, `d`, `l` | plik, katalog, dowiązanie |
| `-maxdepth N` | głębokość (stawiaj na początku) |
| `-mtime -1`, `+5`; `-mmin -90` | zmienione w ostatniej dobie / ponad 5 dni temu; w ostatnich 90 minutach |
| `-newermt '2026-10-01'`, `-newer PLIK` | zmienione po dacie / po pliku |
| `-size +100M`, `-size -100c`, `-empty` | rozmiar (jednostki `c k M G`), puste |
| `-perm /o+w`, `-user NAZWA` | zapisywalne dla wszystkich, właściciel |
| `\( -name .git -o -name node_modules \) -prune -o … -print` | pominięcie katalogów |
| `-print0`, `-printf '%s\t%p\n'` | wyjście dla `xargs -0`, własny format |
| `-exec polecenie {} +` | jedno uruchomienie na grupę plików (`\;` — na każdy plik) |

## Pułapki

- **`-delete` kasuje trwale, z pominięciem kosza** `/danaco-nexus/danaco-trash` — w projektach usuwaj
  `-exec rm {} +` (nakładka kosza), po wcześniejszym `-print` i obejrzeniu listy.
- **Kolejność:** testy przed akcją; `-exec`/`-delete` postawione przed testami działa na wszystko.
- **`+` i `-` w liczbach:** `-mtime +5` to ponad 5 pełnych dób; `-size -1k` zaokrągla w górę do KiB
  (znajdzie tylko puste pliki) — małe pliki: `-size -100c`.
- **W sesji Danaco Code CLI `find` jest funkcją powłoki wywołującą `bfs`** (zgodny składniowo, inna kolejność
  wyników). Skrypty `bash` uruchamiają GNU `/usr/bin/find`; gdy liczy się dokładnie GNU, pisz pełną ścieżkę.
- `-name` dopasowuje samą nazwę, `-regex` całą ścieżkę (`'.*/raport-[0-9]+\.pdf'`, z
  `-regextype posix-extended`).
- Komunikaty `Permission denied` z katalogów cudzych kont kieruj do `2>/dev/null` albo zawęź start.

## Przepisy

### Czas, rozmiar i puste pliki

```bash przepis
mkdir -p d/a && head -c 200000 /dev/zero > d/duzy.bin && : > d/a/pusty.txt
touch -d '-10 days' d/a/stary.txt && touch d/a/nowy.txt
find d -type f -mtime +5
find d -type f -size +100k
find d -type f -empty
# oczekiwane: d/a/stary.txt
# oczekiwane: d/duzy.bin
# oczekiwane: d/a/pusty.txt
```

### Pominięcie .git i node_modules

```bash przepis
mkdir -p p/.git p/node_modules p/src && touch p/.git/config p/node_modules/m.js p/src/a.js
find p \( -name .git -o -name node_modules \) -prune -o -type f -print
# oczekiwane: p/src/a.js
```

### Nazwy ze spacjami do xargs i wsadowe -exec

```bash przepis
mkdir r && touch "r/raport roczny.txt" r/b.txt
find r -name '*.txt' -print0 | xargs -0 -n1 basename | sort
find r -type f -exec sh -c 'echo "wywolanie z $# plikami"' _ {} +
# oczekiwane: raport roczny.txt
# oczekiwane: wywolanie z 2 plikami
```

### Ranking rozmiarów własnym formatem

```bash przepis
mkdir s && head -c 5000 /dev/zero > s/a && head -c 9000 /dev/zero > s/b
find s -type f -printf '%s\t%p\n' | sort -rn | head -1 | cut -f2
# oczekiwane: s/b
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `find` · danaco-id-0269 · plik `SKILL.md`
