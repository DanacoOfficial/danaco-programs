---
name: dlv
description: "Debuguje programy i testy Go debugerem Delve 1.27.2: pułapki (także warunkowe), krokowanie, podgląd i zmiana zmiennych, stos, gorutyny, wartości zwracane, zatrzymanie na panice; dlv trace wypisuje argumenty i wyniki funkcji bez zatrzymywania, a sesję da się sterować bez terminala plikiem poleceń albo przez JSON-RPC (headless). Używaj zawsze, gdy trzeba ustalić, dlaczego program albo test Go daje zły wynik w konkretnym miejscu, gdy panika nie wyjaśnia przyczyny, przy pytaniu „z jakimi wartościami to się wywołuje”. Na tym serwerze dlv attach i nagrywanie rr nie działają — uruchamiaj program pod dlv od początku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0692
  program: dlv
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.27.2"
---

# dlv (Delve) — debuger Go

Delve rozumie typy Go (slice, mapy, interfejsy, kanały) i model gorutyn, czego `gdb` nie potrafi dobrze.
Agent nie ma terminala, więc całą sesję przygotowuje z góry: plik poleceń zakończony `quit`, albo jedno
polecenie `dlv trace`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `dlv` → `/danaco-nexus/danaco-programs/kod/go/narzedzia/dlv` |
| wersja | `Delve Debugger Version: 1.27.2`, Go go1.26.0 (zgodność wersji sprawdzana przy starcie) |
| `ptrace_scope` | 1 — `dlv attach PID` na procesie, który nie jest potomkiem, kończy się błędem; uruchamiaj program pod dlv (`debug`, `exec`, `test`) |
| `perf_event_paranoid` | 4 — `dlv replay` i `--backend=rr` niedostępne |
| konfiguracja | `~/.config/dlv/config.yml` konta |

## Kiedy dlv, a kiedy inny program

| Zadanie | Program |
|---|---|
| wartości w czasie wykonania programu lub testu Go | **dlv** |
| błąd widoczny bez uruchamiania | `go vet`, `staticcheck`, `golangci-lint` |
| gdzie program traci czas lub pamięć | `pprof` (profil z `go test -cpuprofile`) |
| wyścigi danych | `go test -race` |
| kod C/C++ i Rust, cgo po stronie C | `gdb`, `lldb` |

## Zasady sesji bez terminala

- `--allow-non-terminal-interactive=true` i polecenia z `< plik`; bez flagi: `Stdin is not a terminal`.
- `TERM=dumb` wyłącza kolory ANSI w listingu (`NO_COLOR` nie działa).
- Plik poleceń kończ `quit`, inaczej sesja czeka. Wejście programu podawaj przez `-r stdin:plik`,
  wyjście oddzielaj `-r stdout:plik`.
- `dlv debug`/`test` kompilują `__debug_bin…` w bieżącym katalogu; przerwana sesja zostawia plik — dopisz
  `__debug_bin*` do `.gitignore` albo podaj `--output "$TMPDIR/app-dbg"`.

## Przepisy

Skrypt `scripts/program-probny.sh` zakłada moduł z pakietem `rabat` (rabat ograniczony do 50%, w
`rabat/rabat.go` wiersz 8 to `return …`) z nieudanym testem i programem `main` z funkcją `suma`.

### Śledzenie wywołań bez zatrzymywania (dlv trace)

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/program-probny.sh"
TERM=dumb dlv trace --output "$PWD/slad-bin" . 'rabat.PoRabacie' 2> slad.txt
grep -m2 PoRabacie slad.txt
# oczekiwane: Suma: 811000
# oczekiwane: > goroutine(1): danaco.pl/probadlv/rabat.PoRabacie(150000, 10)
# oczekiwane: >> goroutine(1): danaco.pl/probadlv/rabat.PoRabacie => (135000)
```

Pierwszy wybór dla agenta: jedno polecenie, zero interakcji. Ślad idzie na stderr, wyjście programu na
stdout. `--stack 2` pokazuje, skąd wołano; `-t` śledzi w testach. Na funkcji wołanej miliony razy spowalnia
program drastycznie — zawęź wyrażenie.

### Sesja z pliku: pułapka warunkowa, argumenty, stos

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/program-probny.sh"
printf '%s\n' 'break main.suma' continue 'print p[1]' 'break rabat.go:8' \
  'condition 2 rabat == 20' continue args 'stack 2' quit > polecenia.txt
TERM=dumb dlv debug --output "$PWD/dbg" --allow-non-terminal-interactive=true . < polecenia.txt > sesja.txt 2>&1
grep -E 'Pozycja \{|rabat = |main.suma$' sesja.txt
# oczekiwane: main.Pozycja {Nazwa: "Strona", Cena: 800000, Rabat: 20}
# oczekiwane: rabat = 20
# oczekiwane: in main.suma
```

`~r0` w `args` to jeszcze niepoliczona wartość zwracana. Pułapka warunkowa jest oceniana przy każdym trafieniu —
w gorących pętlach też spowalnia.

### Nieudany test: zatrzymanie w przypadku z błędem i wartość zwracana

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/program-probny.sh"
printf 'break rabat.PoRabacie\ncondition 1 rabat > 50\ncontinue\nargs\nstepout\nquit\n' > t.txt
TERM=dumb dlv test --output "$PWD/tbin" --allow-non-terminal-interactive=true ./rabat -- -test.run TestPoRabacie < t.txt > test.txt 2>&1
grep -oE 'cena = [0-9]+|~r0: [0-9]+' test.txt
# oczekiwane: cena = 10000
# oczekiwane: ~r0: 5000
```

Test oczekiwał 3000, funkcja zwraca 5000 — przyczyną jest limit 50% w kodzie. Argumenty po `--` trafiają do
binarki testowej (`-test.run`, `-test.v`).

### Binarka bez symboli nie nadaje się do debugowania

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/program-probny.sh"
go build -ldflags='-s -w' -o bez-symboli .
printf 'break main.suma\nquit\n' | TERM=dumb dlv exec --allow-non-terminal-interactive=true ./bez-symboli 2>&1 | grep -E 'no debug info|not found'
go build -gcflags='all=-N -l' -o do-debugowania .
printf 'break main.suma\nquit\n' | TERM=dumb dlv exec --allow-non-terminal-interactive=true ./do-debugowania 2>&1 | grep -o 'Breakpoint 1 set'
# oczekiwane: Warning: no debug info found
# oczekiwane: location "main.suma" not found
# oczekiwane: Breakpoint 1 set
```

Zwykły `go build` też działa, ale optymalizacje wplatają funkcje i dają `(unreadable …)` — do `dlv exec`
buduj z `-gcflags='all=-N -l'`.

## Polecenia sesji

| Polecenie | Działanie |
|---|---|
| `break main.suma`, `break plik.go:8` | pułapka na funkcji albo w wierszu |
| `condition N WYRAŻENIE`, `on N print x` | warunek pułapki; automatyczny wydruk przy trafieniu |
| `continue`, `next`, `step`, `stepout` | wznów, krok nad, w głąb, wyjście z funkcji (`Values returned`) |
| `print WYR`, `args`, `locals`, `display -a WYR` | wartości (bez wywołań funkcji) |
| `set x = 5`, `call f(1)` | zmiana wartości; wywołanie funkcji z efektami ubocznymi |
| `stack`, `frame N locals`, `goroutines`, `goroutines -t` | stos, ramka, gorutyny (z `-t` ich stosy) |
| `breakpoints`, `clear N`, `config max-string-len 200` | pomocnicze |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Could not attach to pid … ptrace_scope` | Yama `ptrace_scope=1` | uruchom program pod `dlv exec` lub `debug` |
| `rr needs /proc/sys/kernel/perf_event_paranoid <= 3` | ustawienie jądra | zwykłe `dlv debug` |
| `function calls not allowed without using 'call'` | wywołanie w `print` | `call …` świadomie |
| `call` zatrzymuje się w dziwnym miejscu | pułapka w wołanej funkcji | `clear N` przed `call` |
| `(unreadable …)`, `debugging optimized function` | binarka z optymalizacjami | `-gcflags='all=-N -l'` albo `dlv debug` |
| sesja wisi | brak `quit` albo program czeka na stdin | `quit` na końcu, `-r stdin:plik` |

## Pliki paczki

- `scripts/program-probny.sh` — moduł próbny z pakietem `rabat`, nieudanym testem i programem `main`.
- `references/headless-i-panika.md` — serwer headless, sterowanie JSON-RPC z Pythona, zatrzymanie na panice, `set` i `call`, `--init`; czytaj przy automatyzacji debugowania albo analizie paniki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dlv` · danaco-id-0692 · plik `SKILL.md`
