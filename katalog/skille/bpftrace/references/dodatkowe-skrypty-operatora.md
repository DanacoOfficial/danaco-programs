# Dodatkowe skrypty .bt i znaczenie komunikatów błędów

Uzupełnienie SKILL.md. Skrypty A–E sprawdzono 01.10.2026 na danaco-nexus (jądro 7.0.0-34, bpftrace
0.25.0, `sudo`). Wersja sprzed weryfikacji używała `kprobe:blk_account_io_start`,
`kprobe:blk_account_io_done` i `kprobe:__alloc_pages_slowpath` — tych funkcji nie ma w jądrze 7.0
(`sudo bpftrace -l` zwraca 0 wierszy), więc zostały zastąpione tracepointami.

## A. Presja pamięci: bezpośrednie odzyskiwanie stron i ofiary OOM

```c
// Cel: czy procesy czekają na odzyskanie pamięci (direct reclaim) i czy OOM-killer kogoś wybrał
// Uruchom: sudo timeout -s INT 60 bpftrace presja-pamieci.bt
// Wynik: co 10 s liczba wejść w direct reclaim wg procesu; linia przy każdej ofierze OOM
// Normalnie: puste mapy. Setki wejść/10 s = serwer brakuje pamięci (sprawdź free -h, buf/cache)
tracepoint:vmscan:mm_vmscan_direct_reclaim_begin { @reclaim[comm] = count(); }
tracepoint:oom:mark_victim { printf("OOM: ofiara PID %d\n", args.pid); }
interval:s:10 { print(@reclaim, 10); clear(@reclaim); }
```

Oba tracepointy istnieją na tym jądrze (`bpftrace -l` — po 1 wierszu). W teście 01.10.2026 przy
109 GB dostępnej pamięci mapa była pusta — to oczekiwany wynik zdrowego systemu.

## B. Opóźnienie operacji dyskowych — wersja z liniowym histogramem w ms

```c
// Cel: ile trwają operacje blokowe na wolniejszym dysku (ms, liniowo 0–100 co 5)
// Uruchom: sudo timeout -s INT 30 bpftrace dysk-ms.bt
tracepoint:block:block_rq_issue { @start[args.dev, args.sector] = nsecs; }
tracepoint:block:block_rq_complete /@start[args.dev, args.sector]/ {
  @ms[args.dev >> 20, args.dev & 0xfffff] = lhist((nsecs - @start[args.dev, args.sector]) / 1000000, 0, 100, 5);
  $u = delete(@start, (args.dev, args.sector));
}
END { clear(@start); }
```

Wersja µs/`hist` — SKILL.md przepis 9. Numer urządzenia `[259, 0]` zamień na nazwę przez
`lsblk -o NAME,MAJ:MIN`.

## C. Sygnały do procesu z nazwą sygnału

```c
// Uruchom: sudo timeout -s INT 120 bpftrace sygnaly.bt <PID>
tracepoint:signal:signal_generate /args.pid == $1/ {
  printf("%s(%d) -> PID %d: sygnał %d, wynik %d\n", comm, pid, args.pid, args.sig, args.result);
}
```

`$1` to argument po nazwie pliku, nie wartość `-p`. Sprawdzone: `kill -USR1` z powłoki dało
`bash(3235543) … sygnał 10`.

## D. Czas wywołań systemowych jednego procesu (najwolniejsze syscalle)

```c
// Uruchom: sudo timeout -s INT 30 bpftrace syscalle-czas.bt <PID>
tracepoint:raw_syscalls:sys_enter /pid == $1/ { @s[tid] = nsecs; }
tracepoint:raw_syscalls:sys_exit /pid == $1 && @s[tid]/ {
  @us[args.id] = hist((nsecs - @s[tid]) / 1000);
  $u = delete(@s, tid);
}
END { clear(@s); }
```

Numer syscalla (`args.id`) zamień na nazwę: `grep -w <numer> /usr/include/x86_64-linux-gnu/asm/unistd_64.h`
(`ausyscall` nie jest zainstalowany na serwerze).
Wywołania czekające z natury (`epoll_wait`, `futex`, `read` z gniazda) będą długie — to oczekiwanie,
nie praca; szukaj długich `openat`, `fsync`, `write` na plikach.

## E. Kasowanie plików — kto i co kasuje

```c
// Cel: wykryć proces, który kasuje pliki (np. „znikają mi pliki w katalogu X”)
// Uruchom: sudo timeout -s INT 300 bpftrace kasowanie.bt
tracepoint:syscalls:sys_enter_unlinkat { printf("%s(%d) kasuje: %s\n", comm, pid, str(args.pathname)); }
```

Ścieżka bywa względna (względem katalogu roboczego procesu albo `dfd`) — katalog procesu odczytasz z
`ls -l /proc/<PID>/cwd`, dopóki proces żyje. Zestaw z koszem serwera: `rm` przenosi do kosza przez
`rename`, więc nie zobaczysz go w tej sondzie — zobaczysz `find -delete`, `os.remove`, `/usr/bin/rm`.

## Komunikaty błędów przy uruchamianiu i ich znaczenie

- `Permission denied` przy `/sys/kernel/tracing/available_events`, `Missing CAP_DAC_READ_SEARCH
  capability` — brak roota. Uruchom przez `sudo`.
- `Failed to attach kprobe` / `bpftrace -l` nic nie zwraca — funkcji nie ma w tej wersji jądra.
  Szukaj tracepointu (`bpftrace -l 'tracepoint:*słowo*'`) albo aktualnej nazwy w
  `sudo grep słowo /proc/kallsyms`.
- `ERROR: syntax error, unexpected …` — z `sudo` błędy składni są zgłaszane normalnie; bez roota
  zamiast nich widać błąd uprawnień (bpftrace najpierw czyta listę zdarzeń jądra).
- `WARNING: Return value discarded` — `delete()` w 0.25 zwraca wartość; zapisz `$u = delete(@m, k);`.
- `WARNING: comparison of integers of different signs` — porównanie pola `int` ze stałą typu enum
  (`TCP_SYN_SENT`); użyj liczby z komentarzem.
- `No such file or directory` przy `uprobe:<ścieżka>:<funkcja>` — zła ścieżka albo symbol nieeksportowany
  (`nm -D <binarka> | grep funkcja`).
- Brak wyniku — zdarzenie nie wystąpiło w oknie obserwacji; wywołaj je ręcznie w trakcie albo poszerz filtr.

## Lista kontrolna skryptu przekazywanego dalej

1. Komentarz: cel, dokładne polecenie (`sudo timeout -s INT N bpftrace plik.bt [PID]`), jak czytać wynik.
2. Tracepoint zamiast kprobe, gdy istnieje; sprawdzone `bpftrace -l` na docelowym jądrze.
3. Filtr procesu/PID przy częstych zdarzeniach; agregacja zamiast `printf`.
4. Mapy pomocnicze usuwane (`$u = delete(...)`) i czyszczone w `END`.
5. `sudo bpftrace --dry-run plik.bt` → kod 0, potem krótki przebieg z wywołanym zdarzeniem.
