---
name: strace
description: "Śledzenie wywołań systemowych procesu (strace 6.19): pliki, sieć, sygnały i procesy potomne (-f), czasy wywołań (-T, -tt), podsumowanie liczby i czasu (-c), tylko nieudane wywołania (--status=failed), deskryptory zamienione na ścieżki (-y). Używaj zawsze, gdy program wisi, nie znajduje pliku albo konfiguracji (ENOENT, EACCES), działa wolno na zapisie lub odczycie, zawiesza się przy połączeniu, albo trzeba ustalić, jakie pliki i gniazda otwiera, bez czytania kodu. Na danaco-nexus ptrace_scope=1: uruchamiaj program pod strace, dołączenie -p do cudzego procesu wymaga sudo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sudo dla procesów uruchamianych pod strace; -p PID tylko z sudo (ptrace_scope=1); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0891
  program: strace
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "6.19"
---

# strace — wywołania systemowe procesu

`strace` pokazuje każde wywołanie jądra wykonane przez program: otwarcie pliku, zapis, połączenie,
sygnał, utworzenie procesu. Odpowiada na pytanie „co program faktycznie robi na styku z systemem”.

## Kiedy `strace`, a kiedy inny program

| Pytanie | Program |
|---|---|
| jakie pliki i gniazda otwiera program, gdzie szuka konfiguracji | `strace -f -e trace=%file` |
| wywołania funkcji bibliotek (`malloc`, `getenv`) | `ltrace` |
| profil czasu CPU | `perf` (sudo), `valgrind --tool=callgrind` |
| zdarzenia w całym systemie (wszystkie procesy) | `bpftrace`, `execsnoop-bpfcc`, `opensnoop.bt` |
| zatrzymanie w miejscu błędu | `gdb` |
| profil Pythona | `py-spy` |

## Zasady

1. Na danaco-nexus `ptrace_scope=1`: bez sudo `strace -p PID` nie dołączy się do działającego procesu.
   Uruchamiaj program pod `strace`. Dołączenie do usługi: `sudo strace -p PID`.
2. Zapisuj ślad do pliku (`-o plik`); bez tego miesza się z wyjściem diagnostycznym programu.
3. `-f` jest konieczne dla skryptów i programów tworzących procesy potomne; bez niego praca dziecka
   jest niewidoczna.
4. Zawężaj ślad kategoriami: `%file`, `%network`, `%process`, `%signal`, `%memory` albo nazwami
   wywołań (`-e trace=openat,connect`).
5. Narzut na programy z milionami wywołań bywa wielokrotny. Pomiar czasu programu pod `strace` nie
   jest pomiarem jego normalnej wydajności.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-f` | procesy potomne |
| `-o plik` | ślad do pliku |
| `-e trace=…` | wybór wywołań lub kategorii |
| `--status=failed` | tylko wywołania zakończone błędem |
| `-c`, `-C` | podsumowanie (zamiast śladu / razem ze śladem) |
| `-T` | czas spędzony w wywołaniu |
| `-tt`, `-r` | znacznik czasu z mikrosekundami / czas względny |
| `-y`, `-yy` | ścieżki deskryptorów / także adresy gniazd |
| `-s N` | długość wypisywanych napisów (domyślnie 32) |
| `-k` | stos wywołań przy każdym wywołaniu |
| `-p PID` | dołączenie do procesu (sudo) |

## Przepisy

### Przepis 1. Jakie pliki otwiera program

```bash przepis
strace -f -e trace=openat -o slad.txt cat /etc/hostname >/dev/null
grep -c openat slad.txt
grep -o '"/etc/hostname"' slad.txt
# oczekiwane: "/etc/hostname"
```

### Przepis 2. Gdzie program szuka plików, których nie ma

```bash przepis
strace -f -e trace=%file --status=failed -o brak.txt ls /nie/istnieje 2>/dev/null || true
grep -m1 -o '"/nie/istnieje".*ENOENT' brak.txt
# oczekiwane: ENOENT
```

Ta sama metoda pokazuje wszystkie miejsca, w których program szuka konfiguracji, bez czytania
dokumentacji: `strace -f -e trace=%file --status=failed -o f.txt git config --list`.

### Przepis 3. Podsumowanie: tysiące drobnych zapisów bez bufora

```bash przepis
strace -c -o podsumowanie.txt python3 -c 'f = open("a.bin", "wb", buffering=0)
for i in range(2000): f.write(b"x")'
awk '$NF == "write" {print "zapisow=" $4}' podsumowanie.txt
# oczekiwane: zapisow=2000
```

Tysiące `write` po kilka bajtów to brak bufora w programie (Python `buffering=0`, C `setvbuf(_IONBF)`).
Ten sam program z buforem robi kilkanaście zapisów.

### Przepis 4. Do którego pliku pisze deskryptor

```bash przepis
strace -y -e trace=write -o y.txt python3 -c 'open("dziennik.log", "w").write("x")'
grep -o 'dziennik.log>' y.txt
# oczekiwane: dziennik.log>
```

### Przepis 5. Procesy potomne skryptu

```bash przepis
strace -f -e trace=execve -o exec.txt bash -c 'true; /bin/echo potomny >/dev/null'
grep -c 'execve(' exec.txt
grep -o 'execve("/bin/echo"' exec.txt
# oczekiwane: execve("/bin/echo"
```

### Przepis 6. Zawieszenie przy połączeniu: sieć czy serwer

```bash przepis
strace -f -T -e trace=connect -o polaczenie.txt python3 -c 'import socket
s = socket.socket()
try: s.connect(("127.0.0.1", 1))
except OSError as e: print(type(e).__name__)'
grep -o 'ECONNREFUSED' polaczenie.txt | head -1
# oczekiwane: ECONNREFUSED
```

Zawieszenie na `connect` albo `poll(POLLOUT)` z `= 0 (Timeout)` oznacza sieć lub zaporę (połączenie się
nie zestawia). Zawieszenie na `read` po udanym `connect` oznacza wolny serwer.

### Przepis 7. Dołączenie do działającej usługi

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (ptrace_scope=1) i działającego procesu usługi
sudo strace -f -p PID -tt -T -e trace=%network,%file -o usluga.txt
```

Przerwij `Ctrl+C` albo ogranicz `timeout 30 sudo strace …`. Ślad z usługi może zawierać dane
klientów i hasła: zapisuj go w `$TMPDIR` z prawami 600 i usuń po analizie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `attach: ptrace(PTRACE_SEIZE, …): Operation not permitted` | `ptrace_scope=1` | uruchom program pod `strace` albo `sudo` |
| ślad pusty, a program pracował | praca w procesie potomnym | `-f` |
| napisy obcięte do 32 znaków | domyślne `-s 32` | `-s 256` |
| program pod strace działa inaczej | narzut i zmienione czasy | ogranicz `-e trace=`, porównuj tylko w obrębie strace |
| ogromny plik śladu | wszystkie wywołania | kategorie, `--status=failed`, `-c` |

## Powiązane programy

`ltrace` (funkcje bibliotek), `perf` (profil CPU), `bpftrace` i `execsnoop-bpfcc` (cały system),
`gdb` (debugowanie), `lsof` (otwarte pliki teraz).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `strace` · danaco-id-0891 · plik `SKILL.md`
