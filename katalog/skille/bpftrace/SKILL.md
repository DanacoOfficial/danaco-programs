---
name: bpftrace
description: "bpftrace: jednolinijkowe sondy eBPF do śledzenia jądra i procesów na żywo (bpftrace 0.25.0): kto otwiera jakie pliki, histogramy opóźnień odczytów i dysku, nowe procesy, sygnały, kody błędów connect, czas nawiązania i retransmisje TCP, profil CPU. Wymaga roota lub CAP_BPF: na koncie admin nawet -l kończy się Permission denied, skrypt .bt uruchamia Operator lub sesja z sudo. Sięgaj po ten skill przy zleceniach: które procesy obciążają dysk albo otwierają pliki, histogram opóźnień wywołań systemowych, kto zabija proces, dlaczego połączenia są wolne, skrypt .bt dla Operatora do diagnozy jądra. Bez roota do własnych procesów wystarczy strace albo ltrace."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program bpftrace: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie bpftrace, wymaga roota (sudo); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0252
  program: bpftrace
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "0.25.0"
---

# bpftrace — sondy eBPF do diagnozy systemu na żywo

`bpftrace` kompiluje krótki program (składnia zbliżona do awk i C) do kodu BPF, wpina go w punkty jądra
Linuksa (tracepointy, funkcje jądra, funkcje programów) i agreguje zdarzenia w jądrze: bez restartu
aplikacji, bez rekompilacji, z małym narzutem. Odpowiada na pytania, na które `top`, `ps` i dzienniki
nie odpowiadają: co dzieje się między procesem a jądrem w tej chwili.

Najważniejsza wiedza: `bpftrace` wymaga roota. Na koncie `admin` nawet `bpftrace -l` kończy się błędem
`Permission denied`. W sesji z `sudo` uruchamiasz sondy sam, a bez niego przygotowujesz skrypt `.bt` dla
Operatora i sprawdzasz go statycznie skryptem z paczki.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `bpftrace`, kto może go uruchomić, jak zbudować sondę,
jakie skrypty są gotowe i jakie są pułapki. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki
paczki” na końcu.

## 1. Do czego służy `bpftrace`

- Które procesy obciążają dysk albo otwierają pliki.
- Histogram opóźnień wywołań systemowych, odczytów i operacji dyskowych.
- Skrypt `.bt` dla Operatora do diagnozy jądra.
- Nowe procesy (exec) w czasie rzeczywistym, także krótkotrwałe.
- Kto wysyła sygnały do procesu, kto kasuje pliki.
- Czas nawiązania połączeń TCP i retransmisje.
- Profil CPU według procesu.

## 2. Kiedy inny program zamiast `bpftrace`

| Pytanie | Pierwszy wybór | Kiedy `bpftrace` |
|---|---|---|
| który proces zużywa CPU lub pamięć teraz | `top`, `ps aux --sort` | procesy znikają przed `top` (`nowe-procesy.bt`) |
| co robi jeden mój proces | `strace -f -e trace=...` | proces nie jest Twój, działa długo albo `strace` go zbytnio spowalnia |
| czy dysk jest wolny | `iostat`, `df` | rozkład opóźnień operacji blokowych |
| kto zabija proces | dziennik usługi, `journalctl` | sygnał od nieznanego nadawcy |
| dlaczego połączenia są wolne | `curl -w`, `mtr` | czas SYN do ESTABLISHED dla wszystkich procesów naraz |
| stan, nie zdarzenia | `/proc`, `ps`, `ss`, `lsof` | `bpftrace` nie jest potrzebny |
| profil kodu Pythona lub Node | `py-spy`, profiler Node | `bpftrace` widzi syscalle, nie funkcje języka |

Bez roota nie zadziała; do śledzenia własnych procesów wystarczy `strace` albo `ltrace`.

## 3. Kto może uruchomić: stan na danaco-nexus (01.10.2026)

| Środowisko | `bpftrace` | Postępowanie |
|---|---|---|
| sesja `admin` lub `agent` (terminal, Claude Code) | działa przez `sudo` (konta mają `NOPASSWD`) | `sudo timeout -s INT N bpftrace ...` |
| to samo konto bez `sudo` | każde wywołanie, także `-l`, `--dry-run` i błąd składni: `Permission denied` | dopisz `sudo` |
| piaskownica `run_program` agenta Nexusa | nie działa w żadnym trybie | skrypt `.bt` dla Operatora lub `strace` |

`sudo bpftrace --info` potwierdza: jądro 7.0.0-34, LLVM 21, BTF jest, dostępne `kprobe_multi` i
`uprobe_multi`. Dzięki BTF bpftrace zna typy pól jądra i nie potrzebuje nagłówków. Szczegóły objawów
braku uprawnień i przekazania skryptu: `references/uprawnienia-i-obejscia.md`.

## 4. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `bpftrace`, plik `/danaco-nexus/danaco-programs/bin/bpftrace` |
| Wersja | 0.25.0 (`bpftrace --version` wypisuje `bpftrace v0.25.0`, bez roota) |
| Dział | devops |
| Wywołanie | `sudo bpftrace -e 'tracepoint:syscalls:sys_enter_openat { printf("%s %s\n", comm, str(args.filename)); }'` |
| Sprawdzenie działania | `bpftrace --version` |
| Powiązane | `strace`, `perf`, `ltrace` |
| Serwer | tylko danaco-nexus |

Skrypty `.bt` i wyniki trzymaj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do
zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 5. Szybki start

```bash
bpftrace --version
python3 $SKILL_DIR/scripts/sprawdz-skrypt-bt.py $SKILL_DIR/scripts/*.bt
```

Pierwsze polecenie działa bez roota. Drugie sprawdza statycznie wszystkie skrypty `.bt` paczki. Uruchomienie
skryptu to zadanie sesji z `sudo`:

```bash
sudo timeout -s INT 30 bpftrace $SKILL_DIR/scripts/pliki-procesu.bt 1234
```

## 6. Jak zbudować sondę: osiem decyzji

1. **Nazwij zdarzenie, nie objaw.** „Wolny dysk” to „czas od wysłania żądania blokowego do jego
   zakończenia”. „Coś kasuje pliki” to „wywołania `unlinkat` z nazwą procesu”.
2. **Znajdź punkt wpięcia: najpierw tracepoint.** `sudo bpftrace -l 'tracepoint:*sciezka*'`. Nazwy funkcji
   jądra (kprobe) zmieniają się między wersjami: `kprobe:blk_account_io_start`, `kprobe:blk_account_io_done`
   i `kprobe:__alloc_pages_slowpath` z przykładów w sieci nie istnieją w jądrze 7.0.
3. **Poznaj argumenty:** `sudo bpftrace -lv tracepoint:syscalls:sys_enter_openat` wypisuje `dfd`, `filename`,
   `flags`, `mode`; w programie `args.filename`.
4. **Zawęź od razu:** `/comm == "nazwa"/`, `/pid == $1/` albo `-c 'polecenie'` z `/pid == cpid/`. Sondy na
   `sys_enter_*` i `vfs_read` zbierają zdarzenia całego serwera (32 wątki, dziesiątki usług).
5. **Agreguj w jądrze:** `count()`, `hist()`, `lhist()`, `sum()`, `avg()`. `printf` na każde zdarzenie tylko
   przy zdarzeniach rzadkich (exec, sygnały, retransmisje).
6. **Ogranicz czas:** `sudo timeout -s INT 10 bpftrace ...`. Sygnał INT działa jak Ctrl+C i pozwala wypisać
   mapy przed wyjściem. Raport okresowy: `interval:s:5 { print(@m, 10); clear(@m); }`.
7. **Sprzątaj mapy pomocnicze** po użyciu i w `END { clear(@start); }`, inaczej na wyjściu wypisują się
   tysiące wpisów, a mapa dochodzi do limitu 4096 kluczy.
8. **Sprawdź, zanim przekażesz:** `sudo bpftrace --dry-run plik.bt` (kod 0 oznacza, że sondy dają się wpiąć),
   potem krótki przebieg z wywołanym zdarzeniem.

Dobór sond i tabela sprawdzonych sond: `references/punkty-wpiecia.md`.

## 7. Składnia i opcje w skrócie

| Element | Znaczenie |
|---|---|
| `-e 'program'` / `plik.bt` | program w wierszu / w pliku |
| `-c 'polecenie'` | uruchamia polecenie; `cpid` to jego PID |
| `-p PID` | sondy USDT dla procesu; nie ustawia `$1` |
| `-f json` | wynik JSON do `jq`; filtruj po `.type == "map"` |
| `-o plik`, `-q` | wyjście do pliku, bez komunikatów |
| `--dry-run` | kompiluje i wpina sondy, kończy |
| `--unsafe` | pozwala na `system()`; nigdy w skrypcie diagnostycznym |
| `print(@m, N)` | N największych wpisów mapy |
| `$u = delete(@m, klucz);` | usunięcie klucza (samo `delete(@m[k]);` daje ostrzeżenie w 0.25) |
| `str(args.filename)`, `ntop(adres)`, `comm`, `pid`, `tid`, `nsecs` | wbudowane |

Pełna składnia, mapy, funkcje agregujące i pułapki wersji: `references/skladnia-i-opcje.md`.

## 8. Skrypty paczki: gotowe sondy dla sesji z sudo

| Skrypt | Pytanie | Uruchomienie |
|---|---|---|
| `scripts/pliki-procesu.bt` | jakie pliki otwiera proces | `... pliki-procesu.bt PID` |
| `scripts/raport-okresowy.bt` | kto najczęściej otwiera pliki, ile nowych procesów | `... raport-okresowy.bt` |
| `scripts/histogram-vfs-read.bt` | ile trwają odczyty VFS | `... histogram-vfs-read.bt` |
| `scripts/profil-cpu.bt` | kto zużywa procesor | `... profil-cpu.bt` |
| `scripts/bledy-connect.bt` | jakie kody błędów zwraca `connect()` | `... bledy-connect.bt` |
| `scripts/nowe-procesy.bt` | jakie procesy powstają | `... nowe-procesy.bt` |
| `scripts/opoznienia-dysku-us.bt` | opóźnienia dysku w mikrosekundach | `... opoznienia-dysku-us.bt` |
| `scripts/opoznienia-dysku-ms.bt` | opóźnienia wolniejszego dysku w milisekundach | `... opoznienia-dysku-ms.bt` |
| `scripts/sygnaly-do-procesu.bt` | kto wysyła sygnały do procesu | `... sygnaly-do-procesu.bt PID` |
| `scripts/czas-polaczen-tcp.bt` | czas nawiązania TCP z nazwą procesu | `... czas-polaczen-tcp.bt` |
| `scripts/retransmisje-tcp.bt` | które połączenia mają retransmisje | `... retransmisje-tcp.bt` |
| `scripts/presja-pamieci.bt` | direct reclaim i ofiary OOM | `... presja-pamieci.bt` |
| `scripts/czas-syscalli-procesu.bt` | ile trwają syscalle procesu | `... czas-syscalli-procesu.bt PID` |
| `scripts/kasowanie-plikow.bt` | kto kasuje pliki | `... kasowanie-plikow.bt` |

Skrót `...` oznacza `sudo timeout -s INT 30 bpftrace $SKILL_DIR/scripts/`. Wiersz `Uruchom:` w nagłówku
każdego skryptu ma dokładne polecenie i zalecany czas. Znaczenie wyników: `references/interpretacja-wynikow.md`.

### 8.1. Narzędzia pomocnicze

| Skrypt | Działanie |
|---|---|
| `scripts/sprawdz-skrypt-bt.py PLIK...` | statyczna kontrola skryptów `.bt`, bez roota |
| `scripts/szkielet-bt.sh PLIK SONDA FILTR CEL` | szkielet skryptu z nagłówkiem, filtrem i agregacją `count()` |

## 9. Przepisy

Przepisy uruchamiane nie używają `sudo`, więc nie uruchamiają sond: sprawdzają wersję, skrypty statycznie,
generator szkieletu i narzędzia bez roota. Przepisy z sondami są oznaczone jako bez uruchomienia. Wszystkie
działają w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja programu

```bash przepis
bpftrace --version
# oczekiwane: bpftrace v0.25.0
```

### Przepis 2: kontrola statyczna wszystkich skryptów paczki

Czternaście skryptów bez błędów (jedno ostrzeżenie dotyczy `kasowanie-plikow.bt`: sonda bez filtra, ale
zdarzenia rzadkie).

```bash przepis
python3 $SKILL_DIR/scripts/sprawdz-skrypt-bt.py $SKILL_DIR/scripts/*.bt
# oczekiwane: pliki-procesu.bt: poprawny
# oczekiwane: pliki: 14, błędy: 0
```

### Przepis 3: skrypt z brakami jest wykrywany

Skrypt bez nagłówka, z `delete()` bez przypisania i niewyczyszczoną mapą czasu dostaje błędy i kod 1.

```bash przepis
cat > zly.bt <<'BT'
kprobe:vfs_read { @start[tid] = nsecs; }
kretprobe:vfs_read /@start[tid]/ { delete(@start, tid); }
BT
python3 $SKILL_DIR/scripts/sprawdz-skrypt-bt.py zly.bt || echo "kod-$?"
# oczekiwane: brak komentarza '// Cel:'
# oczekiwane: delete() bez przypisania wyniku
# oczekiwane: nie jest czyszczona w END
# oczekiwane: kod-1
```

### Przepis 4: szkielet skryptu dla Operatora

Generator tworzy plik z nagłówkiem i agregacją, a kontrola statyczna go akceptuje.

```bash przepis
bash $SKILL_DIR/scripts/szkielet-bt.sh otwarcia.bt tracepoint:syscalls:sys_enter_openat '/comm == "cat"/' 'jakie pliki otwiera cat'
python3 $SKILL_DIR/scripts/sprawdz-skrypt-bt.py otwarcia.bt
# oczekiwane: utworzono: otwarcia.bt
# oczekiwane: otwarcia.bt: poprawny
```

### Przepis 5: szkielet bez nadpisywania istniejącego pliku

```bash przepis
bash $SKILL_DIR/scripts/szkielet-bt.sh profil.bt 'profile:hz:99' '/pid != 0/' 'kto zużywa procesor'
bash $SKILL_DIR/scripts/szkielet-bt.sh profil.bt 'profile:hz:99' '/pid != 0/' 'kto zużywa procesor' || echo "kod-$?"
# oczekiwane: utworzono: profil.bt
# oczekiwane: już istnieje
# oczekiwane: kod-1
```

### Przepis 6: pliki otwierane przez własny proces (strace bez roota)

Śledzenie `ls /tmp` pokazuje otwarcie katalogu `/tmp`.

```bash przepis
strace -f -e trace=openat -o wynik.txt -- ls /tmp > /dev/null
grep -q 'AT_FDCWD, "/tmp"' wynik.txt && echo sciezka-w-sladzie
# oczekiwane: sciezka-w-sladzie
```

### Przepis 7: tabela syscalli procesu (strace -c)

```bash przepis
strace -c -f -o podsumowanie.txt -- ls /tmp > /dev/null
head -1 podsumowanie.txt
# oczekiwane: syscall
```

### Przepis 8: stan procesu z /proc

```bash przepis
echo "wiersze Name: $(grep -c '^Name:' /proc/self/status)"
# oczekiwane: wiersze Name: 1
```

### Przepis 9: lista skryptów paczki ma komplet czterech nagłówków

```bash przepis
for plik in $SKILL_DIR/scripts/*.bt; do
  grep -c -E '^// (Cel|Uruchom|Wynik|Narzut):' "$plik"
done | sort -u
# oczekiwane: 4
```

### Przepis 10: jakie pliki otwiera proces

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); bez niego bpftrace kończy się Permission denied
sudo timeout -s INT 30 bpftrace $SKILL_DIR/scripts/pliki-procesu.bt 1234
```

### Przepis 11: profil CPU

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo timeout -s INT 10 bpftrace $SKILL_DIR/scripts/profil-cpu.bt
```

### Przepis 12: tylko jedno uruchomione polecenie

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); wyjście polecenia przekierowane, żeby nie mieszało się z wynikiem
sudo bpftrace -c '/usr/bin/ls /etc > /dev/null' -e 'tracepoint:syscalls:sys_enter_openat /pid == cpid/ { @pliki = count(); }'
```

## 10. Przykłady jednowierszowe (ilustracje, wymagają sudo)

Wynik JSON do dalszej obróbki:

```bash
sudo timeout -s INT 5 bpftrace -f json -e 'tracepoint:syscalls:sys_enter_openat { @[comm] = count(); }
  END { print(@, 5); clear(@); }' | jq -c 'select(.type == "map") | .data["@"]'
```

Filtr po nazwie procesu (`comm` ma najwyżej 15 znaków):

```bash
sudo timeout -s INT 10 bpftrace -e 'tracepoint:syscalls:sys_enter_openat /comm == "cat"/ {
  printf("%s(%d) otwiera: %s\n", comm, pid, str(args.filename)); }'
```

Znaczenie wyników, pułapki odczytu i weryfikacja niezależnym źródłem: `references/interpretacja-wynikow.md`.

## 11. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Permission denied` przy `available_events`, `Missing CAP_DAC_READ_SEARCH` | brak roota | `sudo`; w `run_program` skrypt dla Operatora |
| `bpftrace -l` nic nie zwraca, `Failed to attach kprobe` | funkcja jądra przemianowana lub wkompilowana | tracepoint albo `grep` w `/proc/kallsyms` |
| `WARNING: Return value discarded` | `delete()` w 0.25 zwraca wartość | `$u = delete(@m, klucz);` |
| na końcu tysiące wierszy `@start[...]` | mapa pomocnicza niewyczyszczona | `END { clear(@start); }` |
| profil CPU pełen `swapper/N` | próbki bezczynności | filtr `/pid != 0/` |
| zły proces w wyniku sondy sieciowej | zdarzenie w kontekście przerwania | zapamiętaj `comm` przy sondzie wejściowej |
| `0.0.0.0` jako adres | połączenie IPv6 | `ntop(args.daddr_v6)` gdy `args.family == 10` |
| `$1` puste mimo `-p PID` | `-p` nie ustawia argumentów | PID po nazwie skryptu |
| sonda nic nie wypisuje | zdarzenie nie wystąpiło albo filtr za wąski | wywołaj zdarzenie ręcznie, poszerz filtr |
| EINPROGRESS (115) jako „błąd” | nieblokujący `connect` | prawdziwe błędy to 111, 110, 113 |
| `bpftrace -l` zwraca kod 0 mimo błędu | `-l` zwraca 0 zawsze | sprawdzaj wyjście |
| przebieg zabity i brak map | sygnał KILL zamiast INT | `timeout -s INT` |

Pełna tabela komunikatów i lista kontrolna skryptu: `references/bledy-i-komunikaty.md`.

## 12. Weryfikacja wyniku

1. Skrypt przeszedł kontrolę statyczną (`sprawdz-skrypt-bt.py`), a w sesji z `sudo` także `--dry-run` z kodem 0.
2. Wynik sondy zestawiono z niezależnym źródłem: liczbę plików z `strace -c`, opóźnienia dysku z
   `iostat -x 1`, połączenia z `ss -tni`, sygnały z dziennikiem usługi.
3. Przebieg miał ograniczony czas (`timeout -s INT`) i filtr procesu lub PID.
4. Zdarzenie, które sonda ma złapać, zostało wywołane ręcznie w trakcie przebiegu.
5. W raporcie jest opis, co oznacza wynik normalny, a co problem.
6. Pliki wynikowe leżą w katalogu projektu lub w `$TMPDIR`.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Co zjada dysk?” | `opoznienia-dysku-us.bt`, `histogram-vfs-read.bt`, `raport-okresowy.bt` w sesji z `sudo`; porównaj z `iostat` |
| „Kto zabija mój proces?” | `sygnaly-do-procesu.bt PID`, potem dziennik usługi i `journalctl -k` dla OOM |
| „Połączenia są wolne” | `czas-polaczen-tcp.bt`, `retransmisje-tcp.bt`, `bledy-connect.bt` |
| „Co kasuje pliki w katalogu?” | `kasowanie-plikow.bt`; pamiętaj, że `rm` serwera przenosi do kosza przez `rename` |
| „Jakie krótkotrwałe procesy powstają?” | `nowe-procesy.bt` |
| „Przygotuj skrypt dla Operatora” | `szkielet-bt.sh`, edycja, `sprawdz-skrypt-bt.py`, przekazanie z opisem wyniku |
| „Nie mam roota” | `strace`, `/proc`, `ss`, `lsof` |
| „Czy serwer ma presję pamięci?” | `presja-pamieci.bt` oraz `free -h` |

## 14. Raport z diagnozy

Raport dla właściciela zawiera: pytanie diagnostyczne, wybrany skrypt i polecenie, czas obserwacji i filtr,
wynik (zacytowane wiersze), interpretację z kryterium normy, zestawienie z niezależnym źródłem, zastrzeżenia
(narzut, krótki czas, dane serwera współdzielonego) i następny krok.

## 15. Diagnoza krok po kroku: trzy przykłady

### 15.1. „Serwer jest wolny, nie wiadomo dlaczego”

1. `top` i `ps aux --sort=-%cpu`: czy widać winowajcę. Jeśli tak, `bpftrace` nie jest potrzebny.
2. Jeśli procesy znikają przed `top`: `sudo timeout -s INT 10 bpftrace nowe-procesy.bt`.
3. Jeśli procesor jest zajęty, a `top` nie wskazuje powodu: `profil-cpu.bt` (liczba próbek podzielona przez
   99 i czas to zajęte rdzenie).
4. Jeśli podejrzewasz dysk: `opoznienia-dysku-us.bt` i porównanie z `iostat -x 1`.
5. Zapisz wynik normalny i nienormalny w raporcie, nie tylko surowe liczby.

### 15.2. „Co kasuje pliki w katalogu?”

1. Ustal, czy pliki znikają przez `rm` (przenosi do kosza) czy przez inne narzędzie.
2. `sudo timeout -s INT 300 bpftrace kasowanie-plikow.bt`, w czasie obserwacji wywołaj zdarzenie (usuń plik
   testowy `find ... -delete` i sprawdź, że sonda je widzi).
3. Ścieżka bywa względna: katalog procesu odczytasz z `ls -l /proc/<PID>/cwd`, dopóki proces żyje.
4. `rm` serwera przenosi do kosza przez `rename`, więc nie zobaczysz go w tej sondzie; zobaczysz
   `find -delete`, `os.remove` i `/usr/bin/rm`.

### 15.3. „Połączenia wychodzące są wolne”

1. `curl -w` i `mtr` dla jednego celu: czy problem jest w sieci, czy w serwerze.
2. `czas-polaczen-tcp.bt` pokazuje czas SYN do ESTABLISHED dla wszystkich procesów naraz, z nazwą procesu.
3. `bledy-connect.bt`: czy są kody 111, 110 lub 113 (prawdziwe błędy); 115 nie jest błędem.
4. `retransmisje-tcp.bt`: pojedyncze retransmisje są normalne, dziesiątki na sekundę do jednego celu oznaczają
   problem łącza lub przeciążony cel.

## 16. Zasady bezpieczeństwa śledzenia

- Śledzenie jądra daje wgląd w pliki i połączenia wszystkich procesów serwera, także cudzych projektów.
  Wyniki traktuj jako poufne i zapisuj w katalogu projektu.
- Nie uruchamiaj skryptów z `--unsafe` ani `system()`; kontrola statyczna je odrzuca.
- Zawsze ograniczaj czas i filtr; sonda bez filtra na gorącej funkcji obciąża cały serwer.
- Nie przekazuj skryptu, którego nie sprawdziłeś (`sprawdz-skrypt-bt.py`, a w sesji z `sudo` `--dry-run`).
- Po przebiegu sprawdź, że proces `bpftrace` się zakończył (zatrzymuj po PID, nie przez `pkill -f`).

## 17. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| eBPF, BPF | bezpieczny mechanizm uruchamiania małych programów w jądrze |
| sonda | miejsce, w które wpina się program: tracepoint, kprobe, uprobe, `profile`, `interval` |
| tracepoint | stabilny punkt zdarzenia w jądrze |
| kprobe | wpięcie w funkcję jądra; nazwy zmieniają się między wersjami |
| mapa (`@m`) | struktura agregująca dane w jądrze |
| BTF | informacje o typach jądra, dzięki którym bpftrace zna pola struktur |
| `comm` | nazwa procesu, do 15 znaków |
| direct reclaim | odzyskiwanie pamięci przez proces, który jej potrzebuje |
| EINPROGRESS (115) | zwykły wynik nieblokującego `connect`, nie błąd |
| CAP_BPF | uprawnienie do ładowania programów BPF |

## 18. Pytania i odpowiedzi

**Czy mogę uruchomić `bpftrace` jako `admin` bez `sudo`?** Nie. Każde wywołanie, także `-l`, kończy się
`Permission denied`. Konta `admin` i `agent` używają `sudo`.

**Czy `bpftrace --version` działa bez roota?** Tak, i kończy się kodem 0.

**Dlaczego `bpftrace -l` ma kod 0 mimo błędu?** Tak zachowuje się program; sprawdzaj wyjście.

**Czy sonda zmienia działanie procesów?** Nie zmienia ich logiki; narzut zależy od częstości zdarzeń.
Zmierzono, że sonda liczącą wszystkie `openat` nie dała mierzalnego narzutu na 2000 uruchomień `cat`.

**Jak przekazać skrypt Operatorowi?** Skrypt z nagłówkiem `Cel`, `Uruchom`, `Wynik`, `Narzut`,
sprawdzony `sprawdz-skrypt-bt.py`, z opisem wyniku normalnego.

**Czy `strace` może zastąpić `bpftrace`?** Dla własnych procesów i krótkich poleceń tak, bez roota. Dla
cudzych, długo działających procesów i zdarzeń całego serwera nie.

**Ile trwa start sondy?** Zwykle ułamek sekundy; `--dry-run` sprawdza, że sondy dają się wpiąć, zanim
zaczniesz obserwację.

**Czy wynik sondy jest dokładny?** Jest dokładny dla zdarzeń, które sonda złapała. Okno obserwacji
bywa krótkie, więc opisz je w raporcie i powtórz pomiar w innym momencie, jeśli wynik jest graniczny.

## 19. Licencja programu

- `bpftrace`: Apache License 2.0 (pakiet systemowy `bpftrace`); bez ograniczeń komercyjnych.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 20. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/uprawnienia-i-obejscia.md](references/uprawnienia-i-obejscia.md) | gdy `bpftrace` zgłasza brak uprawnień, przekazujesz skrypt Operatorowi albo szukasz narzędzia bez roota |
| [references/punkty-wpiecia.md](references/punkty-wpiecia.md) | gdy wybierasz sondę, szukasz argumentów tracepointu albo kprobe nie wpina się w jądro |
| [references/skladnia-i-opcje.md](references/skladnia-i-opcje.md) | gdy piszesz własny skrypt `.bt` i potrzebujesz opcji, map i funkcji agregujących |
| [references/interpretacja-wynikow.md](references/interpretacja-wynikow.md) | gdy masz wynik sondy i oceniasz, czy to norma, czy problem |
| [references/bledy-i-komunikaty.md](references/bledy-i-komunikaty.md) | gdy widzisz błąd lub ostrzeżenie, sonda milczy albo sprawdzasz skrypt listą kontrolną |
| [references/narzedzia-pakietu-bt.md](references/narzedzia-pakietu-bt.md) | gdy wystarczy gotowe narzędzie `.bt` z pakietu (`execsnoop.bt`, `biolatency.bt`, `tcplife.bt` i inne) albo narzędzie bcc `*-bpfcc` kończy się błędem kompilacji |
| [scripts/pliki-procesu.bt](scripts/pliki-procesu.bt) | gdy chcesz zobaczyć pliki otwierane przez proces |
| [scripts/raport-okresowy.bt](scripts/raport-okresowy.bt) | gdy chcesz co 5 s zobaczyć najaktywniejsze procesy i liczbę nowych procesów |
| [scripts/histogram-vfs-read.bt](scripts/histogram-vfs-read.bt) | gdy oceniasz czas odczytów (pamięć podręczna czy dysk) |
| [scripts/profil-cpu.bt](scripts/profil-cpu.bt) | gdy szukasz procesów zużywających procesor |
| [scripts/bledy-connect.bt](scripts/bledy-connect.bt) | gdy badasz błędy nawiązywania połączeń |
| [scripts/nowe-procesy.bt](scripts/nowe-procesy.bt) | gdy szukasz krótkotrwałych procesów |
| [scripts/opoznienia-dysku-us.bt](scripts/opoznienia-dysku-us.bt) | gdy mierzysz opóźnienia dysku w mikrosekundach |
| [scripts/opoznienia-dysku-ms.bt](scripts/opoznienia-dysku-ms.bt) | gdy mierzysz opóźnienia wolniejszego dysku w milisekundach |
| [scripts/sygnaly-do-procesu.bt](scripts/sygnaly-do-procesu.bt) | gdy ustalasz, kto wysyła sygnały do procesu |
| [scripts/czas-polaczen-tcp.bt](scripts/czas-polaczen-tcp.bt) | gdy mierzysz czas nawiązania połączeń TCP |
| [scripts/retransmisje-tcp.bt](scripts/retransmisje-tcp.bt) | gdy podejrzewasz problem łącza lub przeciążony cel |
| [scripts/presja-pamieci.bt](scripts/presja-pamieci.bt) | gdy podejrzewasz brak pamięci lub ofiarę OOM |
| [scripts/czas-syscalli-procesu.bt](scripts/czas-syscalli-procesu.bt) | gdy badasz, na czym proces traci czas w wywołaniach systemowych |
| [scripts/kasowanie-plikow.bt](scripts/kasowanie-plikow.bt) | gdy ustalasz, kto kasuje pliki |
| [scripts/sprawdz-skrypt-bt.py](scripts/sprawdz-skrypt-bt.py) | gdy sprawdzasz skrypt `.bt` bez roota przed przekazaniem |
| [scripts/szkielet-bt.sh](scripts/szkielet-bt.sh) | gdy zaczynasz nowy skrypt `.bt` z poprawnym nagłówkiem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bpftrace` · danaco-id-0252 · plik `SKILL.md`
