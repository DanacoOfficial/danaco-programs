---
skill: dust
danaco-id: danaco-id-1217
program: dust
plik: references/duze-drzewa-i-du.md
temat: "Skanowanie dużych drzew bez przeciążania serwera, zgodność wyników dust z du i df, praca na danaco-kvm-gra2 bez dust"
---

# Duże drzewa, porównanie z `du` i `df`, danaco-kvm-gra2

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy skanujesz drzewo z setkami tysięcy plików (`/danaco-nexus`, `/var/lib/docker` na danaco-nexus,
pamięci podręczne modeli), gdy suma z `dust` nie zgadza się z `du` albo `df`, albo gdy to samo pytanie
o miejsce dotyczy danaco-kvm-gra2, gdzie `dust` nie jest zainstalowany.

## Spis treści

1. Koszt skanu i jak go ograniczyć
2. Strategia „od góry w dół”
3. `dust` a `du`
4. `dust` a `df`
5. danaco-kvm-gra2
6. Porównanie stanu w czasie

## 1. Koszt skanu i jak go ograniczyć

`dust` czyta metadane każdego pliku równolegle na wszystkich rdzeniach. Pomiary na danaco-nexus
(09.10.2026, konto `danaco-official`):

| Wywołanie | Czas rzeczywisty | Czas systemowy |
|---|---|---|
| `dust -d 1 -n 5 -x /danaco-nexus/danaco-programs` (32 wątki) | 40 s | 17 min 16 s |
| `nice -n 19 ionice -c3 dust -T 8 -x -r -d 1 /danaco-nexus` | 39 s | 2 min 43 s |
| `dust -d 1 -n 3 /var/log` | poniżej 1 s | pomijalny |

Ograniczenie wątków do 8 dało ten sam czas przy kilkukrotnie mniejszym obciążeniu jądra. Zasady:

- `-T 4` do `-T 8` na serwerach produkcyjnych; więcej nie przyspiesza, gdy wąskim gardłem są metadane.
- `nice -n 19 ionice -c3` — skan ustępuje usługom.
- `timeout 300` w sesji agenta; po przekroczeniu zawęź zakres zamiast zwiększać limit.
- `-x` zawsze przy skanie punktu montowania; bez niego `dust /` wejdzie w `/proc`, `/sys` i inne dyski.
- `-X` dla znanych dużych drzew, których nie oceniasz (bezwzględne ścieżki).
- `-d 1` albo `-d 2` na pierwszym przebiegu; głębiej tylko w wybranym podkatalogu.

## 2. Strategia „od góry w dół”

1. `df -h -x tmpfs -x overlay` — który system plików się zapełnia.
2. `dust -T 8 -c -b -P -x -r -d 1 PUNKT_MONTOWANIA` — największe katalogi pierwszego poziomu.
3. Ten sam zapis w największym podkatalogu, aż do miejsca, gdzie rozmiar „rozprasza się” na wiele
   pozycji.
4. `dust -c -b -P -r -F -n 20 KATALOG` — największe pliki w tym miejscu.
5. `dust -c -b -P -r -F -M -2 KATALOG` — co przybyło ostatnio (gdy partycja rośnie).
6. `dust -t KATALOG` — które typy plików dominują.

## 3. `dust` a `du`

| Pytanie | `dust` | `du` (uutils coreutils 0.10) |
|---|---|---|
| bloki na dysku | domyślnie | domyślnie (`du -s -B1`) |
| rozmiar pozorny | `-s` (liczy także katalogi) | `-b` / `--apparent-size` (same pliki) |
| jeden system plików | `-x` | `-x` |
| głębokość | `-d N` | `-d N` |
| ranking | wbudowany (`-n`, `-r`) | `| sort -h | tail` |
| tylko pliki | `-F` | brak; `find -type f -size` |
| JSON | `-j` | brak |
| wątki | wiele | jeden |

Zmierzone na katalogu testowym (pliki 3 000 000 B, 1 000 000 B, 1000 B, pusty):

| Polecenie | Wynik |
|---|---|
| `dust -o b -d 0 d` | `4026368B` |
| `du -s -B1 d` | `4026368` |
| `dust -s -o b -d 0 d` | `4017384B` |
| `du -s -b d` | `4001000` |

Bloki są zgodne co do bajta. Rozmiar pozorny różni się o długość wpisów katalogów (`dust -s` liczy 4096
B na katalog, uutils `du -b` nie). Do raportów „ile zajmuje” używaj bloków; dla „ile danych
przeniosę” `-s` albo `du -b`.

Pliki z twardymi dowiązaniami liczone są raz w obrębie jednego skanu (tak jak w `du`).

## 4. `dust` a `df`

Suma z `dust` jest zwykle mniejsza niż „Used” z `df`:

| Przyczyna | Jak sprawdzić |
|---|---|
| katalogi bez uprawnień | komunikat „Did not have permissions”, `--print-errors`, `sudo dust` |
| pliki usunięte, ale otwarte przez procesy | `sudo lsof +L1` |
| inne systemy plików zamontowane w drzewie (z `-x` pominięte) | `findmnt -R PUNKT` |
| metadane i dziennik systemu plików | `df -i`, `tune2fs -l` (root) |
| rezerwa dla roota (ext4, 5%) | różnica między „Size” a „Used + Avail” |

Przykład z 09.10.2026: `dust -x -d 1 /danaco-nexus` bez roota policzył 980 GiB, a `df` pokazał 1,3 TB
zajętych na `/dev/md5`. Wniosek „brakuje 300 GB” jest fałszywy, dopóki nie sprawdzisz katalogów bez
dostępu przez `sudo dust`.

## 5. danaco-kvm-gra2

`dust` nie jest zainstalowany na danaco-kvm-gra2 (sprawdzone `command -v dust`). Odpowiedniki przez SSH:

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'df -h -x tmpfs -x overlay'
ssh -o BatchMode=yes danaco-kvm-gra2 'du -x -h -d 1 / 2>/dev/null | sort -h | tail -15'
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo du -x -h -d 1 /var/lib 2>/dev/null | sort -h | tail -15'
ssh -o BatchMode=yes danaco-kvm-gra2 'find /var/log -xdev -type f -size +100M -printf "%s\t%p\n" 2>/dev/null | sort -nr | head'
```

`du` na danaco-kvm-gra2 to także uutils coreutils 0.10 (`/usr/bin/du` → `/usr/lib/cargo/bin/coreutils/du`), więc
wyniki są porównywalne z danaco-nexus; ranking robi `sort -h`. Zmierzone 13.11.2026: `/var` 1007 MB, z
czego `/var/log` 444 MB i `/var/lib` 396 MB; system plików `/` (`/dev/md3`, 30 GB) zajęty w 16%. Dane kontenerów
Incus leżą w puli ZFS `danaco-kvm` (904 GB, zajęte 41%), którą opisuje `zpool list`, a nie `df -x tmpfs`. Dla dużych
drzew dodaj `nice -n 19 ionice -c3` także tam. Kopiowanie programu `dust` na danaco-kvm-gra2 wymaga polecenia
właściciela.

## 6. Porównanie stanu w czasie

```bash
dust -j -o b -x -d 2 /danaco-nexus/danaco-cache > "$TMPDIR/cache-$(date +%F).json"
jq -r '.. | objects | select(.name?) | [.name, (.size|rtrimstr("B")|tonumber)] | @tsv' \
  "$TMPDIR/cache-2026-10-08.json" | sort > "$TMPDIR/a.tsv"
jq -r '.. | objects | select(.name?) | [.name, (.size|rtrimstr("B")|tonumber)] | @tsv' \
  "$TMPDIR/cache-2026-10-09.json" | sort > "$TMPDIR/b.tsv"
join -t $'\t' "$TMPDIR/a.tsv" "$TMPDIR/b.tsv" | awk -F'\t' '{d=$3-$2; if (d > 1e9) print d"\t"$1}' | sort -nr
```

Wynik: katalogi, które urosły o ponad 1 GB między pomiarami. Pliki pomiarów trzymaj w `$TMPDIR` albo w
katalogu projektu, nie w `~`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dust` · danaco-id-1217 · plik `references/duze-drzewa-i-du.md`
