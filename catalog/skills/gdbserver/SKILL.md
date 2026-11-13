---
name: gdbserver
description: "gdbserver 17.1 uruchamia program pod kontrolą i udostępnia go debuggerowi gdb przez TCP albo stdio (target remote), także w trybie wielu sesji (--multi) i z dołączeniem do procesu (--attach). Sięgaj po ten skill przy zleceniach: debuguj program w kontenerze albo na innym koncie lub maszynie, zdalne debugowanie C i C++, połącz gdb z działającym serwerem debugowania, uruchom program pod gdbserver, gdb przez stdio bez otwierania portu. Nasłuchuj tylko na 127.0.0.1, a symbole musi mieć gdb po stronie klienta. Lokalny program debuguj wprost w gdb, a cel LLDB obsługuje lldb-server."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0709
  program: gdbserver
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "17.1"
---

# gdbserver — zdalne debugowanie programów natywnych

gdbserver uruchamia program (albo dołącza do procesu) i czeka, aż gdb przejmie nad nim kontrolę
przez gniazdo TCP lub strumienie stdio. Sięgasz po niego tylko wtedy, gdy program działa tam, gdzie
nie chcesz uruchamiać całego gdb: w kontenerze, na innym koncie, na innej maszynie. Na tym samym koncie
i serwerze prościej uruchomić program wprost pod `gdb` (skill `gdb`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gdbserver` → `/danaco-nexus/danaco-programs/bin/gdbserver`, GNU gdbserver 17.1 (ta sama wersja co `gdb`) |
| tryby | `gdbserver COMM PROGRAM [ARGUMENTY]`, `--attach COMM PID`, `--multi COMM`, `--once` |
| `COMM` | `HOST:PORT` (TCP), `-` albo `stdio` (przez potok), urządzenie szeregowe |
| `ptrace_scope` | 1: `--attach` do cudzego lub niepotomnego procesu kończy się „Operation not permitted” |
| symbole | muszą być po stronie klienta: `gdb ./program` z `-g`; serwer podaje tylko pamięć i rejestry |

## Zasady pracy

1. **Nasłuchuj na `127.0.0.1:PORT`, nigdy na `:PORT`.** Samo `:PORT` otwiera port debugowania na
   wszystkich interfejsach, a przez niego da się czytać i zapisywać pamięć procesu oraz wykonywać
   dowolne polecenia. Do innej maszyny przekaż port tunelem SSH (`ssh -L`).
2. **Wolny port wybierz programowo** (przepis „serwer TCP na wolnym porcie i zdalny stos”) i trzymaj się zakresu powyżej 20000 przydzielonego zadaniu.
3. **`--once`, gdy sesja ma się skończyć sama.** Bez niego serwer po rozłączeniu zamyka tylko program
   i dalej nasłuchuje; zatrzymaj go po numerze procesu, który sam uruchomiłeś (`kill $!`).
4. **`set sysroot /` w gdb**, gdy kod biblioteczny jest na tej samej maszynie. Bez tego gdb pobiera
   `ld-linux` i `libc` przez gniazdo („Reading … from remote target”), co jest wolne i hałaśliwe.
5. **Zawsze `-batch`, `timeout 60` i `< /dev/null` po stronie gdb**, jak w skillu `gdb`.
6. **Binarka z symbolami musi być identyczna** z uruchomioną przez serwer; inna wersja daje fałszywe
   numery wierszy.

## Wybór trybu

| Potrzeba | Tryb |
|---|---|
| jedno uruchomienie i jedna sesja | `gdbserver --once 127.0.0.1:PORT ./prog arg` |
| bez otwierania portu (potok, SSH, kontener) | `gdb -ex 'target remote \| gdbserver - ./prog arg'` |
| kilka kolejnych uruchomień na jednym serwerze | `gdbserver --multi 127.0.0.1:PORT` + `target extended-remote` |
| proces już działa | `gdbserver --attach 127.0.0.1:PORT PID` (własny potomek albo sudo) |
| wyłączenie losowania adresów dla powtarzalności | `--disable-randomization` (jest domyślne) |

Szczegóły trybów, kontenerów i tuneli: `references/modes-and-connections.md`; diagnoza złych połączeń:
`references/connection-diagnosis.md`.

## Przepisy

Program próbny `assets/awaria.c` kończy się SIGSEGV (dereferencja `NULL` w rekurencji).

### Przepis 1: wersja i opcje

```bash przepis
gdbserver --version > wersja.txt
head -n 1 wersja.txt
gdbserver --help > pomoc.txt 2>&1
for o in --once --multi --attach; do grep -q -e "$o" pomoc.txt && echo "opcja $o"; done
# oczekiwane: GNU gdbserver
# oczekiwane: opcja --once
# oczekiwane: opcja --multi
# oczekiwane: opcja --attach
```

### Przepis 2: serwer TCP na wolnym porcie i zdalny stos

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
gdbserver --once "127.0.0.1:$port" ./awaria 2 > serwer.log 2>&1 &
serwer=$!
sleep 1
timeout 60 gdb -batch -ex 'set sysroot /' -ex "target remote 127.0.0.1:$port" -ex continue -ex 'bt 3' ./awaria < /dev/null > klient.txt 2>&1
wait "$serwer" || true
grep -c 'SIGSEGV' klient.txt
grep -m1 -o 'poziom (n=0, p=0x0)' klient.txt
grep -m1 'Listening on port' serwer.log | cut -c1-19
# oczekiwane: poziom (n=0, p=0x0)
# oczekiwane: Listening on port
```

### Przepis 3: tryb stdio bez otwierania portu

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
timeout 60 gdb -batch -ex 'set sysroot /' -ex 'target remote | gdbserver - ./awaria 2' -ex continue -ex 'bt 2' ./awaria < /dev/null > klient.txt 2>&1
grep -m1 'Remote debugging using stdio' klient.txt
grep -m1 -o 'poziom (n=0, p=0x0)' klient.txt
# oczekiwane: Remote debugging using stdio
# oczekiwane: poziom (n=0, p=0x0)
```

### Przepis 4: bez sysroot gdb pobiera biblioteki przez gniazdo

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
timeout 60 gdb -batch -ex 'target remote | gdbserver - ./awaria 2' -ex continue ./awaria < /dev/null > bez.txt 2>&1
timeout 60 gdb -batch -ex 'set sysroot /' -ex 'target remote | gdbserver - ./awaria 2' -ex continue ./awaria < /dev/null > z.txt 2>&1
echo "bez sysroot: $(grep -c 'from remote target' bez.txt) komunikatów o pobieraniu"
echo "z sysroot: $(grep -c 'from remote target' z.txt) komunikatów o pobieraniu"
# oczekiwane: z sysroot: 0 komunikatów o pobieraniu
```

### Przepis 5: tryb wielosesyjny

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
gdbserver --multi "127.0.0.1:$port" > serwer.log 2>&1 &
serwer=$!
sleep 1
timeout 60 gdb -batch -ex 'set sysroot /' -ex "target extended-remote 127.0.0.1:$port" -ex "set remote exec-file $PWD/awaria" -ex 'file ./awaria' -ex run -ex 'bt 1' < /dev/null > klient.txt 2>&1
kill "$serwer"
grep -m1 -o 'poziom (n=0, p=0x0)' klient.txt
# oczekiwane: poziom (n=0, p=0x0)
```

### Przepis 6: dołączenie do cudzego procesu jest zablokowane

```bash przepis
sleep 20 &
cel=$!
gdbserver --attach 127.0.0.1:0 "$cel" > blad.txt 2>&1 || echo "kod=$?"
kill "$cel"
grep -m1 -o 'Operation not permitted' blad.txt
# oczekiwane: kod=1
# oczekiwane: Operation not permitted
```

### Przepis 7: raport skryptem paczki

```bash przepis
gcc -g -O0 "$SKILL_DIR/assets/awaria.c" -o awaria
bash "$SKILL_DIR/scripts/zdalny-stos.sh" ./awaria 2 > raport.txt
grep -m1 'Program received signal SIGSEGV' raport.txt | cut -c1-31
grep -m1 -o 'main (argc=2' raport.txt
# oczekiwane: Program received signal SIGSEGV
# oczekiwane: main (argc=2
```

### Przepis 8: serwer w kontenerze, klient na hoście

```bash przepis-bez-uruchomienia
# powód: wymaga kontenera z gdbserver i opublikowanego portu 127.0.0.1:PORT na hoście
docker run --rm -p 127.0.0.1:23456:23456 --cap-add=SYS_PTRACE obraz-z-gdbserver gdbserver 0.0.0.0:23456 /app/program
gdb -batch -ex 'target remote 127.0.0.1:23456' -ex continue -ex bt ./program
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| port debugowania widoczny z zewnątrz | `gdbserver :PORT` | `127.0.0.1:PORT`, tunel `ssh -L` |
| stos bez nazw funkcji | gdb bez binarki z symbolami | `gdb ./program` z `-g`, ta sama wersja pliku |
| „Reading … from remote target” i wolny start | brak sysroot | `set sysroot /` albo `set sysroot` na kopię systemu plików celu |
| `Cannot attach to process … Operation not permitted` | `ptrace_scope=1` | uruchom program przez gdbserver albo `sudo` |
| klient wisi na „Remote debugging from host” | program czeka na wejście | `< /dev/null` przy gdbserver, `timeout` po stronie gdb |
| serwer zostaje po sesji | tryb `--multi` albo brak `--once` | `kill` numeru procesu, który uruchomiłeś |
| w kontenerze `ptrace: Operation not permitted` | brak uprawnienia ptrace kontenera | `--cap-add=SYS_PTRACE` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/modes-and-connections.md](references/modes-and-connections.md) | gdy wybierasz tryb (TCP, stdio, multi, attach), tunel SSH albo kontener |
| [references/connection-diagnosis.md](references/connection-diagnosis.md) | gdy gdb nie może się połączyć, wisi albo pokazuje stos bez symboli |
| [scripts/zdalny-stos.sh](scripts/zdalny-stos.sh) | gdy chcesz jednym poleceniem uruchomić program pod gdbserver i dostać stos z sesji zdalnej |
| [assets/awaria.c](assets/awaria.c) | gdy ćwiczysz połączenie na programie, który kończy się SIGSEGV |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gdbserver` · danaco-id-0709 · plik `SKILL.md`
