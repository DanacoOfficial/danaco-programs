---
name: pprof
description: "Analizuje profile CPU, pamięci, blokad i gorutyn programów Go (google/pprof): ranking funkcji -top, koszt wiersz po wierszu -list, wykres SVG z Graphviza, porównanie dwóch profili -diff_base, wybór próbki -sample_index (alloc_space, inuse_space), interfejs WWW -http. Używaj zawsze, gdy program albo benchmark Go jest wolny lub zużywa za dużo pamięci, gdy masz plik cpu.out, mem.out albo profil z net/http/pprof, przy porównaniu wydajności przed i po zmianie oraz przy pytaniu „gdzie program traci czas”. Profile innych języków to perf, samply, py-spy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0820
  program: pprof
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "github.com/google/pprof v0.0.0-20260926063103"
---

# pprof — analiza profili Go

Samodzielny `pprof` (github.com/google/pprof) czyta te same profile co `go tool pprof`, ale jest zwykłym
poleceniem w PATH. Profil powstaje w programie (`go test -cpuprofile`, `runtime/pprof`, `net/http/pprof`),
pprof tylko go analizuje.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pprof` → nakładka dopisująca Go do PATH → `/danaco-nexus/danaco-programs/kod/go-narzedzia-p2a/program/bin/pprof` |
| wersja | moduł `github.com/google/pprof v0.0.0-20260926063103-aaccee046517`, zbudowany go1.26.0 |
| wykresy | `dot` (Graphviz) jest w PATH — `-svg`, `-png`, `-pdf` działają |
| tryb WWW | `-http=127.0.0.1:PORT` — tylko lokalnie, port powyżej 20000, zatrzymaj po pracy |

## Kiedy pprof, a kiedy inny program

| Zadanie | Program |
|---|---|
| profil CPU, pamięci, blokad programu Go | **pprof** |
| statystyczne porównanie benchmarków przed i po | `benchstat` |
| wartości zmiennych w miejscu błędu | `dlv` |
| profil procesu Rust, C, C++ | `samply`, `cargo-flamegraph`, `valgrind` |
| profil Pythona, JVM | `py-spy`, `asprof` |

## Skąd wziąć profil

| Źródło | Polecenie |
|---|---|
| benchmark | `go test -run '^$' -bench . -cpuprofile cpu.out -memprofile mem.out -o pakiet.test` |
| test | `go test -cpuprofile cpu.out -run TestX` |
| program | `pprof.StartCPUProfile(f)` … `pprof.StopCPUProfile()` z `runtime/pprof` |
| usługa | `import _ "net/http/pprof"`, potem `pprof -top http://127.0.0.1:6060/debug/pprof/profile?seconds=30` |
| gorutyny, blokady | `/debug/pprof/goroutine`, `go test -blockprofile`, `-mutexprofile` |

Zawsze podawaj binarkę obok profilu (`pprof -top pakiet.test cpu.out`) — bez niej starsze profile pokazują
adresy zamiast nazw funkcji. `-o pakiet.test` zostawia binarkę testu po `go test`.

## Przepisy

### Ranking funkcji CPU

```bash przepis
# limit: 300
go mod init pp >/dev/null 2>&1
cp "$SKILL_DIR/assets/sklejanie_test.go" .
GOMAXPROCS=4 go test -run '^$' -bench . -benchtime 200ms -cpuprofile cpu.out -memprofile mem.out -o pp.test > /dev/null
pprof -top -nodecount 20 pp.test cpu.out > top.txt
sed -n '1,6p' top.txt | grep -E '^(Type|Duration)'
grep -c 'flat%' top.txt
# oczekiwane: Type: cpu
# oczekiwane: Duration:
# oczekiwane: 1
```

`flat` to czas w samej funkcji, `cum` — z wywołanymi. Sortuj po `cum` (`-cum`), gdy szukasz, która funkcja
programu odpowiada za koszt, a po `flat`, gdy szukasz gorącego miejsca.

### Kto alokuje pamięć

```bash przepis
# limit: 300
go mod init pp >/dev/null 2>&1
cp "$SKILL_DIR/assets/sklejanie_test.go" .
GOMAXPROCS=4 go test -run '^$' -bench . -benchtime 200ms -memprofile mem.out -o pp.test > /dev/null
pprof -top -sample_index=alloc_space -nodecount 3 pp.test mem.out | grep -E 'pp.Skladaj|Builder'
# oczekiwane: pp.Skladaj
# oczekiwane: strings.(*Builder).WriteString
```

`alloc_space` to wszystko, co zaalokowano (presja na GC), `inuse_space` — co żyło w chwili zrzutu (wycieki).
Sklejanie napisów przez `+=` alokuje więcej niż `strings.Builder`.

### Koszt wiersz po wierszu i wykres SVG

```bash przepis
# limit: 300
go mod init pp >/dev/null 2>&1
cp "$SKILL_DIR/assets/sklejanie_test.go" .
GOMAXPROCS=4 go test -run '^$' -bench Skladaj -benchtime 200ms -cpuprofile cpu.out -o pp.test > /dev/null
pprof -list '^pp.Skladaj$' pp.test cpu.out | grep -E 'ROUTINE|s \+= "x"' | sed 's/ in .*//'
pprof -svg -output wykres.svg pp.test cpu.out 2>&1
head -c 200 wykres.svg | grep -o '<svg' || grep -o '<svg' wykres.svg | head -1
# oczekiwane: ROUTINE ======================== pp.Skladaj
# oczekiwane: s += "x"
# oczekiwane: Generating report in wykres.svg
# oczekiwane: <svg
```

`-list` przyjmuje wyrażenie regularne nazwy funkcji. `-focus=wzorzec` i `-ignore=wzorzec` zawężają wykres.

### Porównanie profili przed i po zmianie

```bash przepis
# limit: 300
go mod init pp >/dev/null 2>&1
cp "$SKILL_DIR/assets/sklejanie_test.go" .
GOMAXPROCS=4 go test -run '^$' -bench Skladaj -benchtime 200ms -memprofile przed.out -o pp.test > /dev/null
GOMAXPROCS=4 go test -run '^$' -bench Buduj -benchtime 200ms -memprofile po.out -o pp.test > /dev/null
pprof -top -sample_index=alloc_space -diff_base przed.out pp.test po.out | grep -E 'pp.Skladaj' | grep -o -- '-[0-9.]*[MG]B' | head -1 | cut -c1
# oczekiwane: -
```

Z `-diff_base` wartości ujemne oznaczają spadek względem profilu bazowego. Do liczb z benchmarków (czas,
alokacje na operację, istotność) użyj `benchstat`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| adresy zamiast nazw funkcji | brak binarki | `pprof -top binarka profil` |
| `Total samples` bardzo małe | za krótki benchmark | `-benchtime 2s`, `-count` |
| `-http` zajmuje port i działa dalej | serwer WWW pprof | `-http=127.0.0.1:2xxxx` i zatrzymanie procesu; na serwerze wolę `-top`, `-svg` |
| wynik zdominowany przez `runtime.*` | GC i planista | `-sample_index=alloc_space` dla alokacji, `-focus` na kod programu |
| profil usługi pusty | `net/http/pprof` nie zaimportowany albo port niedostępny | `import _ "net/http/pprof"`, `curl` na `/debug/pprof/` |

## Pliki paczki

- `assets/sklejanie_test.go` — benchmarki dwóch sposobów sklejania napisów do prób profilowania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pprof` · danaco-id-0820 · plik `SKILL.md`
