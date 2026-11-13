---
name: samply
description: "samply 0.13.1 to próbkujący profiler CPU programów natywnych (Rust, C, C++, Go) oparty na perf_event, z wynikiem w formacie Firefox Profiler; nagrywa całe polecenie albo proces, importuje perf.data i udostępnia zapisany profil lokalnym serwerem. Na tym serwerze nagrywanie wymaga konta root (perf_event_paranoid=4), a analiza zapisanego profilu działa wszędzie — skrypt paczki robi ranking funkcji bez przeglądarki. Używaj, gdy pada „gdzie program Rust/C++ spędza czas”, „profil CPU binarki”, „otwórz profil samply”, „samply nie nagrywa”. JVM to asprof, Python py-spy, bez roota valgrind callgrind."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0864
  program: samply
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.13.1"
---

# samply

Profiler próbkujący: przez `perf_event_open` zbiera stosy programu z częstotliwością 1000 Hz
(`-r`), symbolizuje je i zapisuje profil `profile.json.gz` w formacie Firefox Profiler. Nie wymaga
rekompilacji; czytelne nazwy wymagają symboli (`-g`, w Rust `debug = true` w profilu release).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `samply` → nakładka → `kod/cargo-narzedzia-p2a/program/bin/samply` |
| wersja | `samply 0.13.1` |
| jądro | `kernel.perf_event_paranoid=4`; `record` dla zwykłego konta wymaga ≤ 1 i kończy się błędem |
| konto `danaco-official` | `sudo /danaco-nexus/danaco-programs/bin/samply record …` nagrywa (pełna ścieżka — `sudo` nie widzi nakładek po nazwie); program 2 s dał 1452 próbki |
| analiza bez przeglądarki | `scripts/podsumuj-profil.py` — ranking funkcji z `profile.json.gz` |

Kiedy co innego: profil CPU bez roota — `valgrind --tool=callgrind` (wolniejszy, bez rekompilacji)
albo `gprof` (kompilacja z `-pg`); wykres płomieniowy przez perf — `flamegraph`, `cargo-flamegraph`
(ta sama blokada jądra); JVM — `asprof`; Python — `py-spy`; pamięć — `heaptrack`.

## Zasady pracy

1. Sprawdź najpierw `cat /proc/sys/kernel/perf_event_paranoid`. Przy wartości > 1 zwykłe konto nie
   nagra profilu; zmiana sysctl należy do właściciela serwera, więc nie obniżaj jej sam.
2. Na serwerze zawsze `record --save-only -o plik.json.gz` — bez `--save-only` samply uruchamia
   serwer WWW i próbuje otworzyć przeglądarkę.
3. Dodawaj `--unstable-presymbolicate`: obok profilu powstaje `plik.json.syms.json` z nazwami funkcji,
   z którego korzysta skrypt paczki i Firefox Profiler bez plików debugowych.
4. Nagranie przez `sudo` zapisuje pliki jako root — oddaj je kontu: `sudo chown "$USER": plik*`.
5. Profil otwiera się w Firefox Profiler (`samply load -n`, adres `profiler.firefox.com/from-url/…`
   wskazuje lokalny serwer); bez przeglądarki czytaj go `scripts/podsumuj-profil.py`.
6. Profiluj kod zbudowany z optymalizacją, ale z symbolami — profil wersji debug wskazuje inne
   gorące miejsca niż produkcja.

## Przepisy

### Wersja i diagnoza blokady nagrywania

```bash przepis
samply --version
cat /proc/sys/kernel/perf_event_paranoid
samply record --save-only -o p.json.gz -- true 2>&1 | grep -m1 -o 'needs' || true
samply record --save-only -o p.json.gz -- true > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: samply 0.13.1
# oczekiwane: 4
# oczekiwane: kod=
```

Komunikat: „'/proc/sys/kernel/perf_event_paranoid' is currently set to 4. In order for samply to work
with a non-root user, this level needs to be set to 1 or lower.” Flaga, która by to obeszła, nie istnieje.

### Ranking funkcji z zapisanego profilu

```bash przepis
python3 "$SKILL_DIR/scripts/podsumuj-profil.py" "$SKILL_DIR/assets/profil-probny.json.gz" \
  --syms "$SKILL_DIR/assets/profil-probny.syms.json.gz" --watek p --top 6
# oczekiwane: 1452 próbek
# oczekiwane: main
# oczekiwane: 50.1       50.1  b
```

Profil wzorcowy nagrano z `assets/obciazenie.c`: funkcje `a` i `b` dzielą czas po połowie.
„Własne %” to próbki z funkcją na szczycie stosu (gdzie naprawdę liczy procesor), „łącznie %” —
z funkcją gdziekolwiek w stosie (ile kosztuje wywołanie z całym poddrzewem).

### Udostępnienie profilu dla Firefox Profiler

```bash przepis
cp "$SKILL_DIR/assets/profil-probny.json.gz" .
timeout 6 samply load -n -P 39123 profil-probny.json.gz > serwer.log 2>&1 &
sleep 3
grep -o 'Local server listening at http://127.0.0.1:39123' serwer.log
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:39123/
wait
# oczekiwane: Local server listening at http://127.0.0.1:39123
# oczekiwane: 200
```

`-n` nie otwiera przeglądarki, `-P` ustala port. Drugi wiersz dziennika to adres Firefox Profiler
do otwarcia na komputerze z tunelem SSH do tego portu (`ssh -L 39123:127.0.0.1:39123 …`).

### Nagranie przez konto `danaco-official`

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (perf_event_paranoid=4); sprawdzone ręcznie 10.10.2026 — 1452 próbki z programu 2 s
gcc -O1 -g -fno-inline -o obciazenie "$SKILL_DIR/assets/obciazenie.c"
sudo /danaco-nexus/danaco-programs/bin/samply record --save-only --unstable-presymbolicate -o profil.json.gz -- ./obciazenie
sudo chown "$USER": profil.json.gz profil.json.syms.json
python3 "$SKILL_DIR/scripts/podsumuj-profil.py" profil.json.gz --watek obciazenie
```

### Import pliku perf.data

```bash przepis-bez-uruchomienia
# powód: plik perf.data powstaje tylko przy perf_event_paranoid ≤ 1 albo jako root (albo na innym komputerze)
samply import perf.data --save-only -o profil.json.gz
```

## Opcje `record` warte znajomości

| Opcja | Znaczenie |
|---|---|
| `-r Hz` | częstotliwość próbkowania (domyślnie 1000) |
| `-d s` | limit czasu nagrania |
| `-p PID` | dołączenie do działającego procesu (też wymaga uprawnień perf) |
| `--iteration-count N` | uruchom polecenie N razy w jednym profilu |
| `--reuse-threads`, `--fold-recursive-prefix` | scalanie wątków o tej samej nazwie, zwijanie rekurencji |
| `--symbol-dir katalog` | dodatkowe pliki symboli |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `perf_event_paranoid' is currently set to 4` | ustawienie jądra | konto `danaco-official` przez `sudo` z pełną ścieżką albo `valgrind --tool=callgrind` |
| `sudo: samply: command not found` | `sudo` nie ma `bin/` w `PATH` | `sudo /danaco-nexus/danaco-programs/bin/samply` |
| proces czeka, port 3000 zajęty | brak `--save-only` | `record --save-only -o …` |
| w rankingu same adresy | brak `.syms.json` albo symboli | `--unstable-presymbolicate`, kompilacja z `-g` |
| `Permission denied` przy odczycie profilu | pliki roota po `sudo` | `sudo chown "$USER": plik*` |
| kilka próbek z programu | program kończy się w milisekundach albo pętla wycięta przez optymalizator | dłuższe obciążenie, `--iteration-count` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/podsumuj-profil.py` | gdy trzeba przeczytać profil samply bez przeglądarki: ranking funkcji z czasem własnym i łącznym dla wątku |
| `assets/profil-probny.json.gz`, `assets/profil-probny.syms.json.gz` | gdy chcesz sprawdzić skrypt albo pokazać format profilu na znanym wyniku (a i b po 50%) |
| `assets/obciazenie.c` | gdy potrzebujesz programu z dwiema gorącymi funkcjami do próby nagrania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `samply` · danaco-id-0864 · plik `SKILL.md`
