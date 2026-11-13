---
skill: lldb
danaco-id: danaco-id-0775
program: lldb
plik: references/remote-core-and-dap.md
temat: "lldb-server (zdalny cel), pliki core, rust-lldb, lldb-dap i ograniczenia ptrace"
---

# Zdalne debugowanie, core, rust-lldb i lldb-dap

## Kiedy czytać ten plik

Czytaj go, gdy debugujesz program w kontenerze lub na innym koncie, analizujesz plik core, pracujesz z
Rustem albo konfigurujesz edytor do współpracy z lldb.

## Spis treści

1. lldb-server
2. Pliki core
3. rust-lldb
4. lldb-dap
5. Dołączanie do procesu

## 1. lldb-server

```
lldb-server gdbserver 127.0.0.1:PORT -- ./prog arg &
lldb -b -o 'target create ./prog' -o 'gdb-remote 127.0.0.1:PORT' -o continue -k 'bt 5' -k quit
```

Serwer rozmawia protokołem gdb-remote, więc klientem może być też `gdb` (`target remote`). Zasady z
gdbserver obowiązują tu też: nasłuch tylko na `127.0.0.1`, binarka z symbolami po stronie klienta,
serwer zatrzymany po numerze procesu, który uruchomiłeś. Tryb `lldb-server platform --listen
127.0.0.1:PORT --server` obsługuje wiele sesji i transfer plików.

## 2. Pliki core

`ulimit -c unlimited` w tej samej powłoce, potem uruchomienie programu: apport zapisuje zrzut w
`/var/lib/apport/coredump/`. Odczyt: `lldb -b -c PLIK -o 'bt 5' -o quit ./prog`. Wiersz `Core file … was
loaded` potwierdza dopasowanie, a `stop reason = SIGSEGV` pokazuje sygnał. Binarka musi być tą, która się
wywróciła. Zrzut zawiera całą pamięć procesu: trzymaj go w `$TMPDIR` i usuń po analizie.

## 3. rust-lldb

`rust-lldb` uruchamia lldb z wizualizatorami typów Rusta (`Vec`, `String`, `Option`). Składnia i opcje
`-b`, `-o`, `-k` są takie same: `rust-lldb -b -o run -k bt -k quit -- target/debug/program`. Buduj
`cargo build` (profil dev ma symbole).

## 4. lldb-dap

`lldb-dap` to serwer protokołu DAP: edytor lub klient DAP łączy się przez stdio i steruje sesją. W pracy
agenta bez edytora nie jest potrzebny; wersję sprawdza `lldb-dap --version`. Do automatyzacji bez
interfejsu lepsze są skrypty Pythona (`references/python-lldb-scripts.md`).

## 5. Dołączanie do procesu

Przy `ptrace_scope=1` `lldb -p PID` kończy się błędem „attach failed: The current value of ptrace_scope
is 1”. Wykonaj `sudo "$(command -v lldb)" -b -p PID -o 'thread backtrace all' -o detach -o quit`. Dołączenie
zatrzymuje proces do `detach`; uprzedź Właściciela przy usługach produkcyjnych. Nie zmieniaj
`kernel.yama.ptrace_scope` — to ustawienie systemu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lldb` · danaco-id-0775 · plik `references/remote-core-and-dap.md`
