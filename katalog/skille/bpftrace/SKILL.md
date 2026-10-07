---
name: bpftrace
description: "Język sond eBPF (`bpftrace` 0.25.0) do śledzenia jądra Linuksa i procesów na żywo: kto otwiera jakie pliki, histogramy czasu odczytów i operacji dyskowych, nowe procesy, sygnały, retransmisje i czas nawiązania połączeń TCP, profil CPU. Wymaga roota: na danaco-nexus konta admin i agent uruchamiają go przez `sudo`, w piaskownicy `run_program` agenta Nexusa nie działa w żadnym trybie (wtedy przygotowujesz skrypt .bt dla Operatora albo sięgasz po `strace`). Sięgaj po ten skill przy „bpftrace”, „eBPF”, „śledzenie jądra”, „co zjada dysk/CPU”, „kto zabija proces”, „dlaczego połączenia są wolne”, „diagnostyka na poziomie syscalli”."
license: "bpftrace — Apache License 2.0 (pakiet systemowy bpftrace 0.25.0-1ubuntu1); bez ograniczeń komercyjnych."
---

# bpftrace — sondy eBPF do diagnozy systemu na żywo

## 1. Do czego służy i kiedy sięgać

`bpftrace` kompiluje krótki program (składnia jak awk/C) do kodu BPF, wpina go w punkty jądra
(tracepointy, funkcje jądra, funkcje programów użytkownika) i agreguje zdarzenia w jądrze — bez
restartu aplikacji, bez rekompilacji, z małym narzutem. Odpowiada na pytania, na które `top`, `ps`
i dzienniki nie odpowiadają: **co się dzieje między procesem a jądrem w tej chwili**.

| Pytanie | Narzędzie pierwszego wyboru | Kiedy bpftrace |
|---|---|---|
| który proces zużywa CPU/pamięć teraz | `top`, `ps aux --sort` | gdy procesy są krótkotrwałe i znikają przed `top` (przepis 8) |
| co robi jeden mój proces | `strace -f -e trace=…` | gdy proces nie jest Twój, działa długo albo `strace` go za bardzo spowalnia |
| czy dysk jest wolny | `iostat`, `df` | rozkład opóźnień operacji blokowych (przepis 9) |
| kto zabija proces | dziennik usługi, `journalctl` | sygnał od nieznanego nadawcy (przepis 10) |
| dlaczego połączenia są wolne | `curl -w`, `mtr` | czas SYN→ESTABLISHED dla wszystkich procesów naraz (przepis 11) |

**Kiedy NIE używać:** pytanie o stan, nie o zdarzenia (wystarczy `/proc`, `ps`, `ss`, `lsof`);
śledzenie własnego, krótkiego polecenia (`strace` jest prostszy i nie wymaga roota); profilowanie
kodu Pythona/Node na poziomie funkcji języka (`py-spy`, profiler Node).

## 2. Kto może uruchomić — stan na danaco-nexus (sprawdzone 01.10.2026)

| Środowisko | bpftrace | Co robić |
|---|---|---|
| sesja na koncie `admin` albo `agent` (Claude Code, terminal) | **działa przez `sudo`** (oba konta mają `NOPASSWD`) | `sudo timeout -s INT N bpftrace …` |
| to samo konto bez `sudo` | każde wywołanie (także `-l`, `--dry-run`, błąd składni): `ERROR: Failed to open kernel function info: Error reading events from /sys/kernel/tracing/available_events (Permission denied)` | dopisz `sudo` |
| piaskownica `run_program` agenta Nexusa | **nie działa** — brak roota i `CAP_BPF`, `sudo` niedostępne | przygotuj skrypt `.bt` dla Operatora (sekcja 6) albo `strace` (sekcja 7) |

`sudo bpftrace --info` potwierdza: jądro 7.0.0-34, LLVM 21, BTF jest (`btf: yes`, `module btf: yes`),
dostępne `kprobe_multi`, `uprobe_multi`. Z BTF bpftrace zna typy pól jądra, więc nie trzeba nagłówków.

## 3. Jak zbudować sondę — przepis ogólny z decyzjami

1. **Nazwij zdarzenie, nie objaw.** „Wolny dysk” → „czas od wysłania żądania blokowego do jego
   zakończenia”. „Coś kasuje pliki” → „wywołania `unlinkat` z nazwą procesu”.
2. **Znajdź punkt wpięcia — najpierw tracepoint.** `sudo bpftrace -l 'tracepoint:*sciezka*'`
   (734 tracepointy syscalli, ok. 80 tys. kprobe). Tracepointy to stabilne API jądra; nazwy funkcji
   jądra (`kprobe:`) zmieniają się między wersjami — **sprawdzone:** `kprobe:blk_account_io_start`,
   `kprobe:blk_account_io_done` i `kprobe:__alloc_pages_slowpath` z popularnych przykładów w sieci
   NIE istnieją w jądrze 7.0 (`bpftrace -l` zwraca 0 wierszy). `-l` przyjmuje jeden wzorzec naraz.
3. **Poznaj argumenty:** `sudo bpftrace -lv tracepoint:syscalls:sys_enter_openat` wypisuje pola
   (`dfd`, `filename`, `flags`, `mode`) — w programie `args.filename`.
4. **Zawęź od razu:** filtr `/comm == "nazwa"/`, `/pid == $1/` (PID jako argument skryptu), `-c
   'polecenie'` + `/pid == cpid/` (śledzi tylko uruchomione polecenie). Bez filtra sondy na
   `sys_enter_*` czy `vfs_read` zbierają zdarzenia całego serwera (32 wątki, dziesiątki usług).
5. **Agreguj w jądrze, nie drukuj wszystkiego:** `count()`, `hist()`, `lhist()`, `sum()`, `avg()`.
   `printf` na każde zdarzenie tylko przy rzadkich zdarzeniach (exec, sygnały, retransmisje).
6. **Ogranicz czas:** `sudo timeout -s INT 10 bpftrace …` — `SIGINT` sprawia, że bpftrace wypisze
   mapy przed wyjściem (zwykły `timeout` wysyła TERM i też wypisuje, ale `-s INT` jest odpowiednikiem
   Ctrl+C i działa przewidywalnie). Raport okresowy: `interval:s:5 { print(@m, 10); clear(@m); }`.
7. **Sprzątaj mapy pomocnicze** (`@start[tid]`) po użyciu i w `END { clear(@start); }` — inaczej na
   wyjściu wypisują się tysiące nieistotnych wpisów, a przy długiej sesji mapa dochodzi do limitu
   `BPFTRACE_MAX_MAP_KEYS` (4096).
8. **Sprawdź, zanim przekażesz:** `sudo bpftrace --dry-run plik.bt` (kod 0 = wszystkie sondy dają się
   wpiąć), potem krótki przebieg z `timeout` i wywołaniem zdarzenia, które sonda ma złapać.

## 4. Składnia i opcje istotne w praktyce

| Element | Znaczenie |
|---|---|
| `-e 'program'` / `plik.bt` | program w wierszu / w pliku (skrypty dla innych — zawsze plik z komentarzem) |
| `-c 'polecenie'` | uruchamia polecenie; `cpid` = jego PID |
| `-p PID` | włącza sondy USDT dla procesu; **nie** ustawia `$1` — do filtra podaj PID jako argument: `bpftrace s.bt 1234` → `$1` |
| `-f json` | wynik JSON wierszami (`{"type": "map", "data": {"@": {…}}}`) — do `jq` |
| `-o plik`, `-q` | wyjście do pliku, bez komunikatów |
| `--dry-run` | kompiluje i wpina sondy, kończy (test poprawności) |
| `--unsafe` | `system()` i inne akcje zmieniające system — nigdy w skrypcie diagnostycznym |
| `print(@m, N)` | wypisz N największych wpisów mapy |
| `$u = delete(@m, klucz);` | usunięcie klucza; w 0.25 samo `delete(@m[k]);` daje `WARNING: Return value discarded` |
| `str(args.filename)`, `ntop(adres)`, `comm`, `pid`, `tid`, `nsecs`, `kstack`, `ustack` | wbudowane |

## 5. Przepisy sprawdzone na danaco-nexus (01.10.2026, `sudo`, jądro 7.0)

### Przepis 1. Jakie pliki otwiera wskazany program

```bash
sudo timeout -s INT 10 bpftrace -e 'tracepoint:syscalls:sys_enter_openat /comm == "cat"/ {
  printf("%s(%d) otwiera: %s\n", comm, pid, str(args.filename)); }'
```
Wynik: `cat(3219187) otwiera: /etc/ld.so.cache`, potem biblioteki `libc.so.6`… i plik docelowy.
`comm` ma najwyżej 15 znaków — długie nazwy procesów są ucięte, filtruj po ucięciu.

### Przepis 2. Tylko jedno uruchomione polecenie (`-c`)

```bash
sudo bpftrace -c '/usr/bin/ls /etc' -e 'tracepoint:syscalls:sys_enter_openat /pid == cpid/ { @pliki = count(); }'
```
Wynik: na końcu `@pliki: 14`. Wyjście śledzonego polecenia miesza się z wynikiem bpftrace —
przekieruj je w poleceniu (`-c 'ls /etc >/dev/null'`).

### Przepis 3. Histogram czasu odczytów VFS (cache czy dysk)

```c
kprobe:vfs_read { @start[tid] = nsecs; }
kretprobe:vfs_read /@start[tid]/ { @czas_ns = hist(nsecs - @start[tid]); $u = delete(@start, tid); }
END { clear(@start); }
```
Wynik (2 s, cały serwer): szczyt w `[256, 512)` ns (10 547 odczytów), ogon do `[16M, 32M)`.
Interpretacja: większość odczytów z pamięci podręcznej (setki ns); garb w milisekundach = odczyty z
dysku albo z potoków/gniazd czekających na dane (vfs_read obejmuje też potoki — zawęź `comm`, jeśli
pytanie dotyczy plików jednego programu).

### Przepis 4. Profil CPU wg procesu (co zjada procesor)

```bash
sudo timeout -s INT 10 bpftrace -e 'profile:hz:99 /pid != 0/ { @[comm] = count(); } END { print(@, 10); clear(@); }'
```
Wynik (3 s): `audio-separator 326`, `CPU 0/KVM 154`, `node-MainThread 151`… Bez `/pid != 0/` listę
zdominują wątki bezczynności `swapper/N` (po ok. 180 próbek na rdzeń) — to nie obciążenie, tylko
bezczynny procesor. Liczba próbek / (99 × sekundy) ≈ zajęte rdzenie.

### Przepis 5. Raport okresowy (top 3 co 5 s)

```c
tracepoint:syscalls:sys_enter_openat { @pliki[comm] = count(); }
tracepoint:sched:sched_process_exec { @nowe_procesy = count(); }
interval:s:5 { print(@pliki, 3); print(@nowe_procesy); clear(@pliki); }
```
Wynik: `@pliki[resvg]: 884`, `@pliki[krita]: 661`, `@pliki[python3]: 577`, `@nowe_procesy: 64`.
`@nowe_procesy` nie jest czyszczone — rośnie narastająco; zdecyduj świadomie, które mapy zerujesz.

### Przepis 6. Wynik JSON do dalszej obróbki

```bash
sudo timeout -s INT 5 bpftrace -f json -e 'tracepoint:syscalls:sys_enter_openat { @[comm] = count(); }
  END { print(@, 5); clear(@); }' | jq -c 'select(.type == "map") | .data["@"]'
```
Wiersz mapy: `{"type": "map", "data": {"@": {"python3": 373, …}}}`. Pierwsze wiersze to
`attached_probes` — filtruj po `.type`.

### Przepis 7. Kody błędów nieudanych `connect()`

```c
tracepoint:syscalls:sys_exit_connect /args.ret < 0/ { @bledy[- args.ret] = count(); }
interval:s:10 { print(@bledy); }
```
Wynik: `@bledy[2]: 20` (ENOENT — gniazda uniksowe, których nie ma, np. nscd), `@bledy[115]: 2`
(EINPROGRESS). **Pułapka:** EINPROGRESS to NIE błąd — tak kończy się każdy nieblokujący `connect`
(curl, przeglądarki). Prawdziwe błędy sieci to 111 (ECONNREFUSED), 110 (ETIMEDOUT), 113 (EHOSTUNREACH).

### Przepis 8. Nowe procesy (krótkotrwałe, niewidoczne w `top`)

```bash
sudo timeout -s INT 10 bpftrace -e 'tracepoint:sched:sched_process_exec { printf("%s uruchomił: %s\n", comm, str(args.filename)); }'
```
Wynik: `runc uruchomił: /usr/sbin/runc`, `valkey-cli uruchomił: /usr/local/bin/valkey-cli` — w
chwili exec `comm` jest już nazwą nowego programu albo rodzica (zależnie od momentu), ścieżka z
`args.filename` jest pewna.

### Przepis 9. Opóźnienie operacji dyskowych per urządzenie (tracepointy blokowe)

```c
tracepoint:block:block_rq_issue { @start[args.dev, args.sector] = nsecs; }
tracepoint:block:block_rq_complete /@start[args.dev, args.sector]/ {
  @us[args.dev >> 20, args.dev & 0xfffff] = hist((nsecs - @start[args.dev, args.sector]) / 1000);
  $u = delete(@start, (args.dev, args.sector));
}
END { clear(@start); }
```
Wynik przy zapisie 50 MB z `oflag=direct`: `@us[259, 0]` (urządzenie 259:0 = NVMe, sprawdź
`lsblk -o NAME,MAJ:MIN`), szczyt `[16, 32)` µs (2491 operacji), pojedyncze do 2–4 ms. Kryterium:
NVMe — dziesiątki µs to norma, setki ms to problem; dysk obrotowy — kilka ms to norma.

### Przepis 10. Kto wysyła sygnał do procesu

```bash
sudo timeout -s INT 60 bpftrace -e 'tracepoint:signal:signal_generate /args.pid == $1/ {
  printf("%s(%d) wysłał sygnał %d do PID %d\n", comm, pid, args.sig, args.pid); }' 3235541
```
Wynik: `bash(3235543) wysłał sygnał 10 do PID 3235541` (SIGUSR1). Numery: 9 KILL, 15 TERM, 2 INT,
6 ABRT, 11 SEGV (z jądra — nadawcą będzie sam proces). Sygnał od OOM-killera widać jako 9 z
`comm` procesu, który akurat alokował — sprawdź też `journalctl -k | grep -i oom`.

### Przepis 11. Czas nawiązania połączeń TCP z nazwą procesu

```c
// stany TCP: 1 = ESTABLISHED, 2 = SYN_SENT; protokół 6 = TCP; rodzina 2 = IPv4, 10 = IPv6
tracepoint:sock:inet_sock_set_state /args.protocol == 6 && args.newstate == 2/ {
  @s[args.skaddr] = nsecs; @kto[args.skaddr] = comm;
}
tracepoint:sock:inet_sock_set_state /args.newstate == 1 && @s[args.skaddr]/ {
  if (args.family == 2) { printf("%-16s -> %s:%d  %d ms\n", @kto[args.skaddr], ntop(args.daddr), args.dport, (nsecs - @s[args.skaddr]) / 1000000); }
  else { printf("%-16s -> [%s]:%d  %d ms\n", @kto[args.skaddr], ntop(args.daddr_v6), args.dport, (nsecs - @s[args.skaddr]) / 1000000); }
  $a = delete(@s, args.skaddr); $b = delete(@kto, args.skaddr);
}
END { clear(@s); clear(@kto); }
```
Wynik: `curl -> [2606:4700:10::ac42:93f3]:443  6 ms`, `curl -> [2001:678:1238::1]:443  28 ms`.
Trzy pułapki znalezione przy budowie tego przepisu: (a) `comm` w chwili ESTABLISHED to proces
przerwania programowego (pokazywało `cc1plus` dla połączenia curla) — nazwę zapamiętuj przy SYN_SENT;
(b) dla IPv6 `args.daddr` daje `0.0.0.0` — wybierz `daddr_v6` po `args.family`; (c) porównanie z
nazwami `TCP_SYN_SENT`/`IPPROTO_TCP` daje ostrzeżenia o znakach typów — liczby są czytelniejsze
z komentarzem. Czas `connect()` z przepisu 7 NIE mierzy połączenia (nieblokujący connect wraca od razu).

### Przepis 12. Retransmisje TCP

```bash
sudo timeout -s INT 30 bpftrace -e 'tracepoint:tcp:tcp_retransmit_skb { printf("%s:%d -> %s:%d\n",
  ntop(args.saddr), args.sport, ntop(args.daddr), args.dport); }'
```
Wynik: kilka retransmisji z portu 22 serwera do jednego adresu klienta w 3 s — pojedyncze
retransmisje są normalne; dziesiątki na sekundę do jednego celu = problem łącza albo przeciążony cel.

## 6. Skrypt dla Operatora (gdy pracujesz w `run_program`)

W piaskownicy nie sprawdzisz skryptu, więc dawaj tylko skrypty z sekcji 5 (sprawdzone na tym jądrze)
albo ich bezpośrednie przeróbki. Każdy plik `.bt` dla Operatora:

```c
// Cel: <pytanie, na które odpowiada>
// Uruchom: sudo timeout -s INT 30 bpftrace plik.bt [PID]
// Wynik: <co wypisze i jak go czytać; jaki wynik jest normalny>
// Narzut: <filtr, częstotliwość zdarzeń>
```

Kryteria jakości skryptu: odpowiada na jedno pytanie; tracepoint zamiast kprobe, gdy istnieje; filtr
po procesie albo PID; agregacja zamiast `printf` dla częstych zdarzeń; ograniczony czas; mapy
pomocnicze czyszczone; bez `--unsafe`. Dodatkowe gotowe skrypty i znaczenie komunikatów błędów:
`references/dodatkowe-skrypty-operatora.md`.

## 7. Bez roota: `strace`, `/proc`, `ss`

```bash
strace -f -e trace=openat -o wynik.txt -- ls /tmp     # pliki otwierane przez Twój proces
strace -c -f -- python3 -c "import time; time.sleep(0.1)"   # tabela: liczba i czas syscalli
cat /proc/<PID>/status; ls -l /proc/<PID>/fd; ss -tnp      # stan, deskryptory, połączenia
```
`strace` działa bez roota dla własnych procesów, ale spowalnia śledzony proces wielokrotnie przy
gęstych syscallach — do pomiarów czasu na produkcji nie nadaje się, do ustalenia „co robi” tak.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Permission denied` przy `available_events`, `Missing CAP_DAC_READ_SEARCH` | brak roota | `sudo`; w `run_program` — skrypt dla Operatora |
| `bpftrace -l 'kprobe:nazwa'` nic nie zwraca, `Failed to attach kprobe` | funkcja jądra przemianowana/wkompilowana w tej wersji | tracepoint (`bpftrace -l 'tracepoint:*słowo*'`) albo `sudo grep słowo /proc/kallsyms` |
| `WARNING: Return value discarded` przy `delete` | składnia 0.25 | `$u = delete(@m, klucz);` |
| na końcu tysiące linii `@start[…]` | nieczyszczona mapa pomocnicza | `END { clear(@start); }` |
| profil CPU pełen `swapper/N` | próbki bezczynności | filtr `/pid != 0/` |
| zły proces w wyniku sondy sieciowej | zdarzenie w kontekście przerwania | zapamiętaj `comm` w sondzie wejściowej |
| `0.0.0.0` jako adres | połączenie IPv6 | `ntop(args.daddr_v6)` gdy `args.family == 10` |
| `$1` puste mimo `-p PID` | `-p` nie ustawia argumentów | podaj PID po nazwie skryptu |
| sonda nic nie wypisuje | zdarzenie nie wystąpiło albo filtr za wąski | wywołaj zdarzenie ręcznie w trakcie; usuń filtr na próbę |

## 9. Weryfikacja wyniku i łączenie z innymi programami

- Wynik sondy zestaw z niezależnym źródłem: liczba plików z przepisu 2 z `strace -c`, opóźnienia
  dysku z `iostat -x 1`, połączenia z `ss -tni`, sygnały z dziennikiem usługi.
- Narzut sprawdzony 01.10.2026: 2000 uruchomień `cat` trwało 3,04 s bez sondy i 2,23 s z sondą
  `sys_enter_openat` liczącą wszystkie procesy — różnica ginie w szumie obciążonego serwera; narzut
  zaczyna się liczyć przy `printf` na każde częste zdarzenie i przy `kprobe` na gorących funkcjach.
- `-f json` → `jq` (przepis 6); długie logi `-o plik` → `lnav`; wykres z histogramów — skille
  `dataviz`/`grafana`.

## 10. Licencja

Apache License 2.0 (pakiet systemowy `bpftrace` 0.25.0-1ubuntu1) — bez ograniczeń komercyjnych.
