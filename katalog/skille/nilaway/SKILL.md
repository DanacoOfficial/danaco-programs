---
name: nilaway
description: "Wykrywa statycznie przepływy nil prowadzące do paniki w kodzie Go (Uber NilAway): śledzi nil od źródła (zwrócony literał, brak klucza w mapie, niezainicjowane pole) do dereferencji także między funkcjami i pakietami, z czytelną ścieżką w raporcie i kodem wyjścia 3 przy znaleziskach; -include-pkgs zawęża raport do własnego modułu, -json daje wynik maszynowy. Używaj zawsze, gdy pada pytanie, czy kod Go może spanikować na nil pointer dereference, przy przeglądzie przed wydaniem, po panice invalid memory address w produkcji i w kontroli CI dla nowego kodu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0795
  program: nilaway
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "go.uber.org/nilaway v0.0.0-20260918162853"
---

# nilaway — przepływy nil w Go

`go vet` i większość linterów patrzą na pojedynczą funkcję. nilaway wnioskuje o „czy to może być nil”
w całym programie, więc znajduje panikę typu: funkcja w pakiecie A zwraca `nil` w gałęzi błędu, a pakiet B
używa wyniku bez sprawdzenia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `nilaway` → nakładka dopisująca Go do PATH → `/danaco-nexus/danaco-programs/kod/go-narzedzia-p2a/program/bin/nilaway` |
| wersja | moduł `go.uber.org/nilaway v0.0.0-20260918162853-acb8859b9031`; `nilaway -V=full` (samo `-V` daje błąd flagi) |
| kody wyjścia | 0 — brak znalezisk; **3 — znaleziska**; 1 — błąd ładowania pakietów |
| wyjście | domyślnie kolory ANSI; w logach i skryptach `-pretty-print=false` |
| czas | moduł z jednym plikiem 3,4 s (analiza obejmuje zależności) |

## Kiedy nilaway, a kiedy inny program

| Zadanie | Program |
|---|---|
| nil między funkcjami i pakietami | **nilaway** |
| ogólny lint, błędy logiczne | `golangci-lint`, `staticcheck` (SA5011 tylko w obrębie funkcji) |
| przyczyna paniki w działającym programie | `dlv` (zatrzymuje się na `unrecovered-panic`) |
| podatności w zależnościach | `govulncheck` |

## Przepisy

`assets/main.go` ma dwa przepływy: `wczytaj()` zwraca `nil`, gdy pliku nie ma, a `main` czyta `k.Nazwa`;
odczyt `m["x"].Nazwa` z mapy wskaźników.

### Znaleziska i ścieżka nil

```bash przepis
# limit: 300
go mod init przyklad.pl/app >/dev/null 2>&1
cp "$SKILL_DIR/assets/main.go" .
nilaway -pretty-print=false ./... > raport.txt 2>&1 || echo "kod=$?"
grep -c 'Potential nil panic detected' raport.txt
grep -o 'literal `nil` returned from `wczytaj()` in position 0' raport.txt
grep -o 'deep read from local variable `m` lacking guarding' raport.txt
# oczekiwane: kod=3
# oczekiwane: 2
# oczekiwane: literal `nil` returned from `wczytaj()` in position 0
# oczekiwane: deep read from local variable `m` lacking guarding
```

Ścieżkę czytaj od źródła (`literal nil returned from …`) do miejsca użycia (`accessed field …`), z
przypisaniami po drodze.

### Poprawka i czysty przebieg

```bash przepis
# limit: 300
go mod init przyklad.pl/app >/dev/null 2>&1
cp "$SKILL_DIR/assets/main.go" .
sed -i 's|^\tfmt.Println(k.Nazwa)|\tif k == nil {\n\t\tfmt.Println("brak konfiguracji")\n\t\treturn\n\t}\n\tfmt.Println(k.Nazwa)|' main.go
sed -i 's|^\tfmt.Println(m\["x"\].Nazwa)|\tif v, ok := m["x"]; ok \&\& v != nil {\n\t\tfmt.Println(v.Nazwa)\n\t}|' main.go
nilaway -pretty-print=false ./... && echo "kod=0"
go run . 
# oczekiwane: kod=0
# oczekiwane: brak konfiguracji
```

Gdzie poprawiać: w miejscu użycia (sprawdzenie z sensowną reakcją) albo u źródła — funkcja zwraca
`(*Konfig, error)` zamiast gołego `nil`, wtedy wywołujący musi obsłużyć błąd. Dla map: `v, ok := m[k]`.

### Wynik JSON i zawężenie do własnego modułu

```bash przepis
# limit: 300
go mod init przyklad.pl/app >/dev/null 2>&1
cp "$SKILL_DIR/assets/main.go" .
nilaway -json -pretty-print=false -include-pkgs=przyklad.pl/app ./... > wynik.json 2>/dev/null || true
jq -r '."przyklad.pl/app".nilaway | length' wynik.json
jq -r '."przyklad.pl/app".nilaway[0].posn' wynik.json | grep -o 'main.go:[0-9]*:[0-9]*'
# oczekiwane: 2
# oczekiwane: main.go:21:14
```

`-include-pkgs` (lista po przecinku) ogranicza raport do własnych pakietów; `-exclude-pkgs`,
`-exclude-errors-in-files` i `-exclude-test-files` wyłączają kod generowany i testy.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `nilaway -V` → `unsupported flag value` | flaga wymaga wartości | `nilaway -V=full` |
| kody `[31m` w logu CI | kolorowe wyjście | `-pretty-print=false` |
| kod 3 traktowany jak awaria narzędzia | 3 oznacza znaleziska | w kontroli: ≠ 0 to porażka, 3 to „popraw kod” |
| zgłoszenia w zależnościach | domyślnie analizuje wszystko | `-include-pkgs=moduł` |
| fałszywe zgłoszenie przy niezmienniku | analizator nie widzi gwarancji spoza kodu | jawne sprawdzenie (czytelniejsze); nie wyciszaj hurtem |
| błąd ładowania pakietów | poza modułem albo kod się nie kompiluje | katalog z `go.mod`, `go build ./...` |

## Pliki paczki

- `assets/main.go` — program z dwoma przepływami nil do prób i ćwiczenia poprawek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nilaway` · danaco-id-0795 · plik `SKILL.md`
