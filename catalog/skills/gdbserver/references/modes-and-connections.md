---
skill: gdbserver
danaco-id: danaco-id-0709
program: gdbserver
plik: references/modes-and-connections.md
temat: "Tryby gdbserver (TCP, stdio, multi, attach), tunel SSH, kontenery i opcje uruchamiania"
---

# Tryby i połączenia gdbserver

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz sposób połączenia gdb z gdbserver albo debugujesz program w kontenerze, na innym koncie lub przez SSH.

## Spis treści

1. TCP na pętli zwrotnej
2. Stdio bez portu
3. Tryb wielosesyjny
4. Dołączenie do procesu
5. Tunel SSH
6. Kontenery
7. Opcje uruchamiania programu

## 1. TCP na pętli zwrotnej

```
gdbserver --once 127.0.0.1:PORT ./prog arg1 arg2 &
gdb -batch -ex 'set sysroot /' -ex 'target remote 127.0.0.1:PORT' -ex continue -ex bt ./prog
```

Program zostaje zatrzymany przy pierwszej instrukcji i czeka na polecenie klienta. `continue` w
gdb wznawia go, a przy sygnale (SIGSEGV) wraca z zatrzymaniem. Serwer pisze `Listening on port
PORT` i `Remote debugging from host 127.0.0.1` do własnego strumienia błędów — przekieruj go do pliku,
by nie mieszał się z wyjściem programu.

## 2. Stdio bez portu

```
gdb -batch -ex 'target remote | gdbserver - ./prog arg' -ex continue -ex bt ./prog
```

Gdb uruchamia gdbserver jako proces potomny i rozmawia przez potok, więc żaden port nie zostaje
otwarty i nie ma wyścigu o numer portu. To najbezpieczniejszy i najprostszy wariant. Do innej maszyny
potok prowadzi SSH: `target remote | ssh host gdbserver - /ścieżka/prog` (symbole nadal po stronie klienta).

## 3. Tryb wielosesyjny

```
gdbserver --multi 127.0.0.1:PORT &
gdb -batch -ex 'target extended-remote 127.0.0.1:PORT' -ex 'set remote exec-file /pełna/ścieżka/prog' \
  -ex 'file ./prog' -ex run -ex bt
```

Serwer nie kończy się po sesji i może uruchamiać kolejne programy; `exec-file` jest ścieżką po stronie
serwera. Po pracy zatrzymaj serwer po numerze procesu, który uruchomiłeś (`kill $!`); nie używaj
`pkill -f` ze wzorcem, bo trafisz w cudze serwery.

## 4. Dołączenie do procesu

`gdbserver --attach 127.0.0.1:PORT PID` wymaga prawa ptrace do procesu. Przy `ptrace_scope=1` działa
tylko dla własnych potomków; dla innych procesów kończy się „Cannot attach to process … Operation not
permitted (1)” i kodem 1. Obejście to uruchomienie gdbserver przez `sudo "$(command -v gdbserver)"`.
Dołączenie zatrzymuje proces do rozłączenia klienta.

## 5. Tunel SSH

Gdy gdbserver działa na innej maszynie, nie wystawiaj jego portu: na maszynie celu nasłuchuj na
`127.0.0.1:PORT`, a u siebie otwórz tunel `ssh -N -L 23456:127.0.0.1:23456 host`, po czym
`target remote 127.0.0.1:23456`. Tunel zamknij po sesji (numer procesu ssh, który uruchomiłeś).

## 6. Kontenery

- Kontener potrzebuje uprawnienia ptrace: `docker run --cap-add=SYS_PTRACE …` (bez niego
  `ptrace: Operation not permitted`).
- W kontenerze nasłuchuj na `0.0.0.0:PORT`, ale port publikuj tylko na pętli zwrotnej hosta:
  `-p 127.0.0.1:23456:23456`.
- Binarka z symbolami musi leżeć po stronie gdb na hoście; `set sysroot` wskaż na rozpakowany system
  plików obrazu, jeśli biblioteki różnią się od hosta.

## 7. Opcje uruchamiania programu

| Opcja | Działanie |
|---|---|
| `--once` | zakończ po pierwszym połączeniu |
| `--disable-randomization` | wyłącz losowanie adresów (domyślne), adresy powtarzalne |
| `--no-disable-randomization` | zostaw losowanie, gdy błąd zależy od układu pamięci |
| `--wrapper OPCJE --` | uruchom program przez opakowanie (np. `env`, `setarch`) |
| `--startup-with-shell` | uruchom program przez powłokę (domyślne); wyłącz opcją `--no-startup-with-shell` |
| `--debug` | szczegółowy dziennik protokołu serwera |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gdbserver` · danaco-id-0709 · plik `references/modes-and-connections.md`
