---
name: dlv
description: "Debuger Delve 1.27.2 dla Go — pułapki (także warunkowe), krokowanie, podgląd i zmiana zmiennych, stos wywołań i gorutyny w działającym programie lub teście; sterowalny bez terminala (plik poleceń z --allow-non-terminal-interactive, --init) i programowo (tryb headless, JSON-RPC API v2), a dlv trace wypisuje argumenty i wyniki funkcji bez zatrzymywania programu. Użyj, gdy trzeba ustalić, DLACZEGO program lub test Go daje zły wynik w konkretnym miejscu. Na tym serwerze nie działa dlv attach (ptrace_scope=1) ani nagrywanie rr — uruchamiaj program pod dlv od początku. Analiza statyczna — go vet, golangci-lint."
---

# dlv (Delve) — debuger języka Go

## 1. Do czego służy i kiedy sięgać

Delve to natywny debuger Go: uruchamia program pod kontrolą, zatrzymuje go w pułapkach (funkcja,
plik:linia, warunek), pokazuje argumenty, zmienne lokalne, wartości zwracane, stos wywołań i
wszystkie gorutyny, pozwala krokować, zmieniać wartości i wywoływać funkcje. W przeciwieństwie do
`gdb` (jest na serwerze: `/danaco-nexus/danaco-programs/bin/gdb`) rozumie typy Go (slice, mapy, interfejsy, kanały) i model
gorutyn.

Mocne strony sprawdzone na serwerze:
- **działa bez terminala** — sekwencja poleceń z pliku (`< polecenia.txt` z flagą
  `--allow-non-terminal-interactive=true` albo `--init plik`), więc agent może przygotować całą
  sesję z góry;
- **`dlv trace`** — wypisuje każde wywołanie pasujących funkcji z argumentami i wynikami, bez
  pułapek i bez interakcji; najszybsza diagnoza „z jakimi wartościami to się wywołuje”;
- **`dlv test`** — debugowanie wewnątrz nieudanego testu z przekazaniem `-test.run`;
- **headless + JSON-RPC** — sterowanie z Pythona: pułapka, `continue`, odczyt argumentów,
  obliczenie wyrażenia, zakończenie (przepis 9);
- pułapki warunkowe (`condition`) i akcje przy trafieniu (`on N print x`).

### Kiedy NIE używać (alternatywy na serwerze)

| Sytuacja | Lepiej |
|---|---|
| Błąd widoczny bez uruchamiania (format `Printf`, nieużyty import, typy) | `go vet`, `golangci-lint`, `gopls` |
| Który test padł i z jakim komunikatem | `gotestsum` (skill) — często wystarcza bez debugera |
| Gdzie program traci czas/pamięć | `go test -cpuprofile/-memprofile`, `go tool pprof`, `hyperfine` |
| Wyścigi danych | `go test -race` / `gotestsum -- -race` |
| Martwy kod | `deadcode` |
| Proces już działający (usługa) | `dlv attach` **nie działa** na tym serwerze (sekcja 3) — dodaj logowanie albo uruchom kopię pod `dlv exec` |
| Nagranie i odtwarzanie wstecz | `rr` jest (`/danaco-nexus/danaco-programs/bin/rr` 5.9.0), ale nie działa: `perf_event_paranoid` = 4 |

## 2. Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `dlv` → `/danaco-nexus/danaco-programs/bin/dlv` → `/danaco-nexus/danaco-programs/kod/go/narzedzia/dlv` |
| Wersja | `Delve Debugger Version: 1.27.2` (`dlv version`) |
| Go | `/danaco-nexus/danaco-programs/kod/go/go/bin/go`, go1.26.0 (dlv sprawdza zgodność wersji: `--check-go-version`, domyślnie włączone) |
| Rejestr | `jezyk-go.json`, wpis `"polecenie": "dlv"`, wywołanie `dlv debug ./cmd/program` |
| Konfiguracja | `~/.config/dlv/config.yml` (istnieje), historia poleceń `~/.config/dlv/.dbg_history` |
| Sąsiedzi | `gotestsum`, `deadcode`, `gopls`, `goimports` w tym samym katalogu |

Przed pracą: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh`; gdy sesja nie ma zmiennych Go —
`. /etc/profile.d/51-danaco-cache.sh`.

## 3. Ograniczenia jądra na tym serwerze (sprawdzone)

| Ustawienie | Wartość | Skutek |
|---|---|---|
| `/proc/sys/kernel/yama/ptrace_scope` | `1` | `dlv attach PID` na procesie, który nie jest potomkiem dlv, kończy się: `Could not attach to pid …: this could be caused by a kernel security setting, try writing "0" to /proc/sys/kernel/yama/ptrace_scope`. Nie zmieniaj tego (wymaga roota). Uruchamiaj program **pod** dlv (`debug`, `exec`, `test`). |
| `/proc/sys/kernel/perf_event_paranoid` | `4` | `rr record` → `rr needs /proc/sys/kernel/perf_event_paranoid <= 3, but it is 4`; `dlv replay` i `--backend=rr` bezużyteczne |
| `core_pattern` | potok do `apport`, `ulimit -c` = 0 | zrzuty pamięci praktycznie niedostępne — `dlv core` tylko na zrzutach przyniesionych z innej maszyny |

## 4. Pliki tymczasowe i cache

- `dlv debug`/`test`/`trace` kompilują binarkę `__debug_bin…` w bieżącym katalogu i usuwają ją po
  sesji (po testach w katalogu próbnym nic nie zostało). Gdy sesja zostanie zabita, plik może zostać —
  dopisz `__debug_bin*` do `.gitignore`; własną ścieżkę daje `--output "$TMPDIR/app-dbg"`.
- Własne binarki do `dlv exec` buduj do `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`
  (`go build -gcflags='all=-N -l' -o "$TMPDIR/app-dbg" .`), nie do `~`.
- Logi serwera headless: `--log --log-output=rpc,debugger --log-dest="$TMPDIR/dlv.log"`.
- Kompilacja korzysta z `GOCACHE=/danaco-nexus/danaco-cache/go-build` i `GOMODCACHE=/danaco-nexus/danaco-cache/go-mod`
  (od 01.10.2026 zapisywalny dla grupy `programy-zapis`, więc brakujące moduły pobierają się same).

## 5. Przegląd podkomend i flag

| Podkomenda | Działanie |
|---|---|
| `dlv debug [pakiet] [-- argumenty]` | kompiluje z `-gcflags='all=-N -l'` (bez optymalizacji) i startuje sesję |
| `dlv test [pakiet] [-- -test.run WZORZEC]` | kompiluje binarkę testową i debuguje w niej |
| `dlv exec BINARKA [-- argumenty]` | debuguje gotową binarkę (najlepiej zbudowaną z `-gcflags='all=-N -l'`) |
| `dlv trace [pakiet] REGEX` | punkty śledzenia na funkcjach pasujących do wyrażenia; wypisuje wywołania i wyniki na stderr |
| `dlv attach PID` | podłączenie do procesu — na tym serwerze zablokowane (sekcja 3) |
| `dlv connect HOST:PORT` | klient terminalowy do serwera headless |
| `dlv dap` | serwer Debug Adapter Protocol (VS Code i inne edytory) |
| `dlv core BINARKA ZRZUT` | analiza zrzutu pamięci |
| `dlv replay KATALOG` | odtwarzanie nagrania `rr` — tu niedostępne |
| `dlv version`, `dlv help backend/log/redirect` | wersja i tematy pomocy |

Ważne flagi globalne:

| Flaga | Znaczenie |
|---|---|
| `--allow-non-terminal-interactive=true` | pozwala czytać polecenia z przekierowanego stdin (bez niej: `Stdin is not a terminal, use '-r' …`) |
| `--init PLIK` | polecenia wykonywane na starcie sesji (jak skrypt) |
| `-r stdin:PLIK`, `-r stdout:PLIK`, `-r stderr:PLIK` | przekierowania wejścia/wyjścia **debugowanego programu** |
| `--headless`, `--listen=127.0.0.1:PORT`, `--api-version=2`, `--accept-multiclient` | serwer do sterowania zdalnego |
| `--build-flags="-tags=integration"` | flagi przekazywane do `go build` |
| `--output PLIK` | gdzie zapisać kompilowaną binarkę |
| `--wd KATALOG` | katalog roboczy programu |
| `--log`, `--log-output=…`, `--log-dest=PLIK` | logi samego Delve |
| `dlv trace`: `-s N` (stos), `-v N` (szczegółowość wartości), `--timestamp`, `-t` (test), `-e BINARKA`, `--follow-calls N` | |

Polecenia wewnątrz sesji `(dlv)`:

| Polecenie | Działanie |
|---|---|
| `break main.suma`, `break rabat.go:8`, `b` | pułapka na funkcji / w linii |
| `condition N WYRAŻENIE` | pułapka N działa tylko, gdy wyrażenie jest prawdziwe |
| `on N print x` | przy trafieniu pułapki N wypisz `x` automatycznie |
| `trace …` | punkt śledzenia bez zatrzymania |
| `continue`/`c`, `next`/`n`, `step`/`s`, `stepout`/`so` | wznów, krok nad, krok w głąb, wyjście z funkcji (pokazuje `Values returned`) |
| `print`/`p WYR`, `args`, `locals`, `display -a WYR` | wartości (bez wywołań funkcji) |
| `call FUNKCJA(…)` | wywołanie funkcji w zatrzymanym programie |
| `set zmienna = wartość` | zmiana wartości |
| `stack`/`bt`, `frame N`, `up`, `down` | stos i przełączanie ramek |
| `goroutines`, `goroutine N`, `threads` | gorutyny i wątki |
| `list`, `breakpoints`, `clear N`, `clearall`, `restart`, `config -list` | pomocnicze |
| `exit`/`quit`/`q` | koniec (w trybie z pliku kończ zawsze tym poleceniem) |

## 6. Przepisy krok po kroku (sprawdzone 29.09.2026, dlv 1.27.2, go1.26.0)

Program próbny w `$TMPDIR/proba-dlv` (`go mod init danaco.pl/probadlv`): pakiet `rabat` z funkcją
`PoRabacie(cena, rabat int) int` (rabat ograniczony do 50%) i nieudanym testem tabelarycznym,
`main.go` z typem `Pozycja{Nazwa, Cena, Rabat}`, funkcją `suma([]Pozycja) int` i trzema gorutynami.
We wszystkich przepisach `export TERM=dumb` — wyłącza kolory ANSI w listingu źródła (inaczej
wynik jest pełen sekwencji `^[[33m`; `NO_COLOR=1` nie działa).

### Przepis 1. Sesja z pliku poleceń: pułapki, warunek, wartości, stos, gorutyny
```text
# polecenia.txt
break main.suma
continue
args
print p[1]
print len(p)
break rabat.go:8
condition 2 rabat == 20
continue
args
locals
stack
goroutines
quit
```
```bash
TERM=dumb dlv debug --allow-non-terminal-interactive=true . -- x y < polecenia.txt
```
Fragmenty wyniku:
```
(dlv) Breakpoint 1 set at 0x4bd773 for main.suma() ./main.go:18
(dlv) p = []main.Pozycja len: 3, cap: 3, [...]
(dlv) main.Pozycja {Nazwa: "Strona", Cena: 800000, Rabat: 20}
(dlv) 3
> [Breakpoint 2] danaco.pl/probadlv/rabat.PoRabacie() ./rabat/rabat.go:8 (hits goroutine(1):1 total:1)
(dlv) cena = 800000 / rabat = 20 / ~r0 = 0
0  … rabat.PoRabacie at ./rabat/rabat.go:8
1  … main.suma at ./main.go:21
2  … main.main at ./main.go:35
[6 goroutines]
```
`~r0` to (jeszcze niepoliczona) wartość zwracana. Bez flagi `--allow-non-terminal-interactive=true`:
`Stdin is not a terminal, use '-r' to specify redirects for the target process or
--allow-non-terminal-interactive=true if you really want to specify a redirect for Delve`.

### Przepis 2. Śledzenie wywołań bez zatrzymywania — `dlv trace`
```bash
TERM=dumb dlv trace . 'rabat.PoRabacie'
```
```
> goroutine(1): danaco.pl/probadlv/rabat.PoRabacie(150000, 10)
>> goroutine(1): danaco.pl/probadlv/rabat.PoRabacie => (135000)
> goroutine(1): danaco.pl/probadlv/rabat.PoRabacie(800000, 20)
>> goroutine(1): danaco.pl/probadlv/rabat.PoRabacie => (640000)
…
Process 874795 has exited with status 0
```
Ze stosem: `dlv trace --stack 2 . 'main.suma'` (pokazuje, skąd wołano). Ślad idzie na stderr,
wyjście programu na stdout — `2> slad.txt` oddziela je. Dla testów: `dlv trace -t ./rabat 'PoRabacie'`.
To pierwszy wybór dla agenta: jedno polecenie, zero interakcji.

### Przepis 3. Nieudany test — pułapka warunkowa i akcja przy trafieniu
```text
break rabat.PoRabacie
condition 1 rabat > 50
on 1 print cena
continue
print cena*rabat/100
next
next
print rabat
stepout
quit
```
```bash
TERM=dumb dlv test --allow-non-terminal-interactive=true ./rabat -- -test.run TestPoRabacie < polecenia.txt
```
Wynik: zatrzymanie tylko dla przypadku z rabatem 70 (`cena: 10000` wypisane przez `on`), `print
cena*rabat/100` → `7000`, po dwóch `next` jesteśmy w linii `rabat = 50`, a `stepout` pokazuje
`Values returned: ~r0: 5000` — test oczekiwał 3000. Przyczyna widoczna od razu: limit 50% w kodzie
kontra oczekiwanie testu. Argumenty po `--` trafiają do binarki testowej (`-test.run`, `-test.v`).

### Przepis 4. Zmiana wartości i wywołanie funkcji
```text
break rabat.go:8
continue
print fmt.Sprintf("%d", cena)        # Command failed: function calls not allowed without using 'call'
set rabat = 5
print rabat                          # 5
call rabat.PoRabacie(100, 5)
exit
```
Pułapka sprawdzona na serwerze: `call` funkcji, w której stoi pułapka, **zatrzymuje się na tej
pułapce** (tu w nowej gorutynie 17), a `stepout` ląduje w `runtime.debugCallWrap2`. Przed `call`
usuń pułapki w wołanej funkcji (`clear N`). `call` wykonuje prawdziwy kod — z efektami ubocznymi
(zapis plików, sieć).

### Przepis 5. Skrypt startowy `--init` zamiast przekierowania stdin
```bash
printf 'break main.suma\ncontinue\nprint len(p)\nexit\n' > init.txt
TERM=dumb dlv debug --init init.txt --allow-non-terminal-interactive=true . < /dev/null
```
Wynik kończy się `3`. Wygodne, gdy stdin ma trafić do programu (wtedy `-r stdin:dane.txt`).

### Przepis 6. Wejście i wyjście programu oddzielone od sesji
```bash
dlv debug --allow-non-terminal-interactive=true -r stdout:"$TMPDIR/wyjscie.txt" . -- a1 a2 < polecenia.txt
cat "$TMPDIR/wyjscie.txt"       # Suma: 811000 arg: [a1 a2]
```

### Przepis 7. Gotowa binarka — z symbolami i bez optymalizacji
```bash
go build -gcflags='all=-N -l' -o "$TMPDIR/app-dbg" .      # do debugowania
dlv exec --allow-non-terminal-interactive=true "$TMPDIR/app-dbg" < polecenia.txt
```
Porównanie (sprawdzone):
- binarka zwykła (`go build`): `main.suma` została wpleciona w `main.main` (pułapka ustawia się w
  `./main.go:20` funkcji `main.main`), `Warning: debugging optimized function`, zmienne
  `p = (unreadable empty OP stack)`, `s = (unreadable could not find loclist entry …)`;
- binarka z `-ldflags='-s -w'`: `Warning: no debug info found…`, `Command failed: location
  "main.suma" not found` — bez symboli debugowanie jest niemożliwe.

### Przepis 8. Serwer headless i klient terminalowy
```bash
dlv exec "$TMPDIR/app-dbg" --headless --listen=127.0.0.1:40123 --api-version=2 \
  --accept-multiclient --log-dest="$TMPDIR/dlv-serwer.log" &
dlv connect 127.0.0.1:40123          # w innym terminalu; sesja jak w przepisie 1
```
Słuchaj tylko na `127.0.0.1` — serwer Delve nie ma uwierzytelnienia i pozwala wykonać dowolny kod
w procesie (`call`).

### Przepis 9. Sterowanie programowe przez JSON-RPC (Python)
```python
import json, socket, itertools
s = socket.create_connection(("127.0.0.1", 40123)); f = s.makefile("rw"); ids = itertools.count(1)
def rpc(metoda, arg):
    f.write(json.dumps({"method": "RPCServer." + metoda, "params": [arg], "id": next(ids)}) + "\n"); f.flush()
    o = json.loads(f.readline())
    if o.get("error"): raise RuntimeError(o["error"])
    return o["result"]

rpc("CreateBreakpoint", {"Breakpoint": {"file": "/pełna/ścieżka/rabat/rabat.go", "line": 8, "Cond": "rabat == 20"}})
st = rpc("Command", {"name": "continue"})["State"]
print(st["currentThread"]["function"]["name"], st["currentThread"]["line"])   # …rabat.PoRabacie 8
scope = {"GoroutineID": -1, "Frame": 0}
cfg = {"FollowPointers": True, "MaxVariableRecurse": 1, "MaxStringLen": 64, "MaxArrayValues": 64, "MaxStructFields": -1}
print({a["name"]: a["value"] for a in rpc("ListFunctionArgs", {"Scope": scope, "Cfg": cfg})["Args"]})
# {'cena': '800000', 'rabat': '20', '~r0': '0'}
print(rpc("Eval", {"Scope": scope, "Expr": "cena*rabat/100", "Cfg": cfg})["Variable"]["value"])   # 160000
rpc("Detach", {"Kill": True})
```
Uruchom skrypt `python-narzedzia rpc.py`. Zasady (sprawdzone):
- `params` to **jednoelementowa tablica** z obiektem argumentów (konwencja `net/rpc`);
- wznowienie to `RPCServer.Command` z `{"name": "continue"}` (także `next`, `step`, `stepOut`,
  `halt`); metody `RPCServer.Continue` nie ma (`unknown method`);
- `file` w pułapce musi być **ścieżką bezwzględną** — względna daje `could not find file rabat/rabat.go`;
- inne przydatne: `GetVersion`, `ListLocalVars`, `Stacktrace`, `ListGoroutines`, `ListBreakpoints`,
  `ClearBreakpoint`, `Restart`;
- `Detach` z `Kill: true` kończy program i serwer — sprawdź `ps aux | grep '[d]lv exec'`, że nic nie zostało.

### Przepis 10. Panika — dlv zatrzymuje się sam
Program liczy średnią miesięcznych kwot z mapy `{"styczen": {10, 20}, "luty": {}}` i pada przy
pustym miesiącu. Delve ma dwie pułapki ustawione z góry (`breakpoints` je pokazuje):
`runtime-fatal-throw` i `unrecovered-panic` (z akcją `print runtime.curg._panic.arg`).
```text
continue
stack
frame 3 args
frame 4 locals
exit
```
Wynik (sprawdzony):
```
styczen 15
> [unrecovered-panic] runtime.fatalpanic() …/runtime/panic.go:1456
	runtime.curg._panic.arg: interface {}(string) "runtime error: integer divide by zero"
3  … in main.srednia at ./main.go:10
4  … in main.main at ./main.go:16
(dlv) x = []int len: 0, cap: 0, []
(dlv) dane = map[string][]int [...]  m = "luty"  x = []int len: 0, cap: 0, []
```
Numery ramek bierz ze `stack` — ramki 0–2 to funkcje runtime, kod programu zaczyna się niżej. Od razu
widać przyczynę (pusty slice dla „luty”) i miejsce (`main.go:10`), bez dopisywania logów.

### Przepis 11. Ustawienia sesji i pliku konfiguracyjnego
```text
config -list                         # m.in. aliases, substitute-path, max-string-len, max-array-values
config max-string-len 200            # dłuższe napisy w print (domyślnie 64 — komentarz w config.yml)
config source-list-line-count 1      # krótszy listing przy zatrzymaniu
config substitute-path /build/src /sciezka/lokalna   # binarka zbudowana w innym katalogu
```
Ustawienia z sesji obowiązują do jej końca; trwale — w `~/.config/dlv/config.yml` (plik istnieje,
wartości domyślne są w nim zakomentowane). Przy plikach poleceń prościej wpisać `config …` na
początku pliku niż zmieniać konfigurację konta.

## 7. Integracja z innymi programami serwera

- **`gotestsum`** wskazuje test → **`dlv test ./pakiet -- -test.run '^TestX$'`** bada przyczynę.
- **`go vet`, `golangci-lint`** — przed debugowaniem: tanio wykluczają błędy statyczne.
- **`gopls`** — w edytorze (VS Code, Neovim) debugowanie idzie przez `dlv dap`.
- **`python-narzedzia`** — automatyzacja przez JSON-RPC (przepis 9).
- **`gdb`** — tylko dla kodu cgo/C; do Go używaj dlv.
- **`jq`** — obróbka zapisanych odpowiedzi JSON-RPC.

## 8. Wydajność

- `dlv debug` = kompilacja bez optymalizacji + start; na małym module sekunda–dwie. Program
  działa pod debugerem wolniej, a bez optymalizacji (`-N -l`) także wolniej niż wersja produkcyjna.
- `dlv trace` na funkcji wołanej miliony razy spowalnia program drastycznie (każde wywołanie to
  zatrzymanie i wznowienie) — zawęź wyrażenie regularne, zmniejsz dane wejściowe.
- Pułapki warunkowe są oceniane przy każdym trafieniu — w gorących pętlach też spowalniają.
- `MaxArrayValues`, `MaxStringLen`, `MaxVariableRecurse` w API (i `config max-array-values` w sesji)
  ograniczają ilość danych przy dużych strukturach.

## 9. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Stdin is not a terminal, use '-r' …` | polecenia z przekierowanego stdin | `--allow-non-terminal-interactive=true` lub `--init` |
| Wynik pełen `^[[33m`, `^[[0m` | kolory listingu | `TERM=dumb` |
| `Could not attach to pid …: kernel security setting … ptrace_scope` | Yama `ptrace_scope=1` | uruchom program pod `dlv exec`/`debug` |
| `rr needs /proc/sys/kernel/perf_event_paranoid <= 3, but it is 4` | ustawienie jądra | nagrywanie niedostępne; zwykłe `dlv debug` |
| `function calls not allowed without using 'call'` | `print` z wywołaniem funkcji | `call …` (świadomie) |
| `call` zatrzymuje się w dziwnym miejscu | pułapka wewnątrz wołanej funkcji | `clear N` przed `call` |
| `(unreadable …)`, `debugging optimized function` | binarka z optymalizacjami, funkcje wplecione | `go build -gcflags='all=-N -l'` albo `dlv debug` |
| `no debug info found`, `location … not found` | binarka z `-ldflags '-s -w'` | zbuduj bez `-s -w` |
| `could not find file rabat/rabat.go` (API) | ścieżka względna | ścieżka bezwzględna |
| `unknown method: RPCServer.Continue` | złe API | `RPCServer.Command` z `{"name":"continue"}` |
| `cannot unmarshal object into Go value of type [1]interface {}` | `params` jako obiekt | `params: [ {...} ]` |
| Sesja wisi na końcu pliku poleceń | brak `quit`/`exit`, program czeka na wejście | kończ plik `exit`, stdin programu przez `-r stdin:` |
| `__debug_bin…` w repozytorium | przerwana sesja | usuń, dopisz do `.gitignore` |
| Błąd pobierania modułów przy `dlv debug` (`permission denied` w `/danaco-nexus/danaco-cache/go-mod`) | konto spoza grupy `programy-zapis` | `id`; awaryjnie `GOMODCACHE="$TMPDIR/go-mod"` |

## 10. Checklista

- [ ] Najpierw `go vet`/testy — debuger dopiero, gdy trzeba zobaczyć wartości w czasie wykonania.
- [ ] Najprostsze narzędzie: `dlv trace` → plik poleceń → headless/API.
- [ ] `TERM=dumb`, `--allow-non-terminal-interactive=true`, plik poleceń zakończony `exit`.
- [ ] Program uruchamiany pod dlv (attach i rr tu nie działają).
- [ ] Binarki do `dlv exec` bez optymalizacji i z symbolami; budowane do `$TMPDIR`.
- [ ] Serwer headless tylko na `127.0.0.1`; po pracy `Detach` z `Kill` i kontrola procesów.
- [ ] `call` tylko świadomie (efekty uboczne), bez pułapek w wołanej funkcji.
- [ ] Brak pozostałości `__debug_bin…` w projekcie.

## 11. Ścieżka nauki

1. **Start:** przepis 2 (`dlv trace`) — bez żadnych poleceń sesji.
2. **Sesja z pliku:** przepis 1 — `break`, `continue`, `print`, `args`, `locals`, `stack`, `goroutines`.
3. **Testy:** przepis 3 — `dlv test`, pułapki warunkowe, `on`, `stepout` z wartościami zwracanymi.
4. **Ingerencja:** przepis 4 — `set`, `call` i ich pułapki.
5. **Binarki:** przepis 7 — optymalizacje, symbole, `-gcflags='all=-N -l'`.
6. **Automatyzacja:** przepisy 5, 6, 8, 9 — `--init`, przekierowania, headless, JSON-RPC.
7. **Zaawansowane:** `dlv dap` z edytorem, `--follow-calls` w `trace`, `display`, analiza gorutyn
   przy zakleszczeniach (`goroutines -t` pokazuje stosy wszystkich gorutyn).

## 12. Licencja

Delve — licencja **MIT**; swobodne użycie komercyjne.
