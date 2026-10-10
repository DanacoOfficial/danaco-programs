---
name: staticcheck
description: "Analizuje statycznie kod Go regułami staticcheck 2026.2.1 (149 reguł): błędy logiczne SA (wynik funkcji bez efektów ubocznych wyrzucony, nil jako context, przestarzałe API, nieskończona rekurencja, t.Fatal w gorutynie), uproszczenia S1, styl ST1 i nieużywany kod U1000; -explain opisuje regułę, -fail ustala próg porażki, -matrix łączy konfiguracje budowania. Używaj zawsze przy przeglądzie kodu Go przed scaleniem, gdy go vet nic nie widzi, a kod budzi wątpliwości, przy kodach SA1019 czy U1000, dyrektywach lint:ignore i pliku staticcheck.conf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0890
  program: staticcheck
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2026.2.1"
---

# staticcheck — analiza statyczna Go

staticcheck (`honnef.co/go/tools` 0.8.1) łapie błędy, które się kompilują i przechodzą `go vet`: na próbce
z dziesięcioma usterkami `go vet` zgłosił jedną. Każde zgłoszenie ma kod reguły, a `-explain KOD` mówi,
dlaczego to błąd.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `staticcheck` → `/danaco-nexus/danaco-programs/kod/narzedzia/staticcheck/staticcheck` |
| wersja | `staticcheck 2026.2.1 (0.8.1)`; potrzebuje `go` w PATH (go1.26.0) |
| pamięć | `$XDG_CACHE_HOME/staticcheck` konta; powtórny przebieg `net/http` 0,09 s zamiast 2,6 s |
| kody wyjścia | 1 — zgłoszenie reguły objętej `-fail` (domyślnie wszystkie); 0 — brak albo tylko zgłoszenia spoza `-fail` |

## Kiedy staticcheck, a kiedy inny program

| Zadanie | Program |
|---|---|
| tylko reguły staticcheck, `-explain`, `-matrix`, najprostsza konfiguracja | **staticcheck** |
| projekt z `.golangci.yml`, wiele linterów naraz | `golangci-lint` (ma staticcheck jako linter) |
| martwy kod całego programu, także eksportowany | `deadcode` (U1000 widzi tylko nieeksportowane w pakiecie) |
| dereferencje nil między funkcjami | `nilaway` |
| te same analizy w czasie pisania, poprawki QF | `gopls` |

## Grupy reguł

- **SA** — błędy logiczne (SA1 API, SA2 współbieżność, SA4 bezużyteczny kod, SA5 poprawność, SA6 wydajność).
- **S1** — uproszczenia, **ST1** — styl (część ST domyślnie wyłączona: ST1000, ST1003, ST1016, ST1020–ST1023).
- **U1000** — nieużywane nieeksportowane funkcje, typy, pola i stałe.
- Reguł QF (szybkie poprawki) to polecenie nie ma — są tylko w `gopls`.

## Przepisy

### Przegląd pakietu i opis reguły

```bash przepis
go mod init danaco.pl/sc >/dev/null 2>&1
cp "$SKILL_DIR/assets/usterki.go" .
staticcheck ./... > raport.txt || echo "kod=$?"
grep -oE '\((SA4017|SA1012|U1000|SA6005)\)' raport.txt | sort -u | tr '\n' ' '; echo
staticcheck -explain SA4017 | head -1
# oczekiwane: kod=1
# oczekiwane: (SA1012) (SA4017) (SA6005) (U1000)
# oczekiwane: Discarding the return values of a function without side effects
```

SA4017 to klasyczny błąd: `d.Add(…)` na `time.Time` niczego nie zmienia, bo zwraca nową wartość.

### Najpierw raportuj, potem egzekwuj (-checks, -fail)

```bash przepis
go mod init danaco.pl/sc >/dev/null 2>&1
cp "$SKILL_DIR/assets/usterki.go" .
staticcheck -checks 'ST*,U*' -fail 'SA*' ./... > styl.txt
echo "kod=$?"
wc -l < styl.txt
staticcheck -checks 'SA*' ./... >/dev/null || echo "same SA: kod=$?"
# oczekiwane: kod=0
# oczekiwane: 4
# oczekiwane: same SA: kod=1
```

W istniejącym projekcie zacznij od `-fail 'SA*'` w haku i CI: wszystko się wypisuje, ale porażkę dają tylko
błędy logiczne. Styl porządkuj stopniowo.

### Konfiguracja projektu i wyciszenie z uzasadnieniem

```bash przepis
go mod init danaco.pl/sc >/dev/null 2>&1
cp "$SKILL_DIR/assets/usterki.go" .
printf 'checks = ["inherit", "-ST1005", "-SA1019"]\n' > staticcheck.conf
sed -i 's|^func Rowne|//lint:ignore SA6005 porównanie tylko dla ASCII\nfunc Rowne|' usterki.go
staticcheck ./... > raport.txt || true
grep -cE 'ST1005|SA1019|SA6005' raport.txt || true
staticcheck -show-ignored ./... > wszystko.txt || true
grep -c SA6005 wszystko.txt
# oczekiwane: 0
# oczekiwane: 1
```

`staticcheck.conf` (TOML) działa w swoim katalogu i podkatalogach. Dyrektywa `//lint:ignore KOD powód`
stoi bezpośrednio nad linią i musi mieć uzasadnienie; `-show-ignored` pokazuje wyciszone zgłoszenia (w próbie nie pokazał wyciszonego U1000). Zbędna dyrektywa jest zgłaszana jako `this linter directive didn't match
anything`, ale literówka w kodzie reguły (np. `SA9999`) przechodzi po cichu.

### Kod za tagami budowania: macierz konfiguracji

```bash przepis
go mod init danaco.pl/mx >/dev/null 2>&1
printf 'package mx\n\nfunc A(b bool) bool { return b == true }\n' > a.go
printf '//go:build prod\n\npackage mx\n\nfunc P(b bool) bool { return b == true }\n' > p.go
staticcheck ./... > raport.txt || true
grep -c 'p.go' raport.txt || true
printf 'zwykly: -tags=\nprod: -tags=prod\n' | staticcheck -matrix ./... > macierz.txt || true
sort macierz.txt
# oczekiwane: 0
# oczekiwane: a.go:3:30: should omit comparison to bool constant, can be simplified to b [prod,zwykly] (S1002)
# oczekiwane: p.go:5:30: should omit comparison to bool constant, can be simplified to b [prod] (S1002)
```

Bez `-tags` plik z `//go:build prod` w ogóle nie jest analizowany. W nawiasie — konfiguracje, w których
wystąpiło zgłoszenie; U1000 w macierzy zgłasza tylko kod nieużywany we wszystkich konfiguracjach.

### JSON do zliczania

```bash przepis
go mod init danaco.pl/sc >/dev/null 2>&1
cp "$SKILL_DIR/assets/usterki.go" .
staticcheck -f json ./... > sc.json || true
jq -sc 'group_by(.code) | map({kod: .[0].code, ile: length}) | .[0]' sc.json
# oczekiwane: {"kod":"SA1012","ile":1}
```

Jeden obiekt na wiersz: `code`, `severity`, `location{file,line,column}`, `end`, `message` (ścieżki bezwzględne).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `directory prefix . does not contain main module` | uruchomione poza modułem | katalog z `go.mod` |
| SA1019 pojawia się albo znika | inna wersja Go (`-go 1.x`, dyrektywa w `go.mod`) | aktualna dyrektywa `go` |
| plik z `//go:build` nie jest sprawdzany | brak tagu | `-tags` albo `-matrix` |
| U1000 dla funkcji używanej w innym pliku | podano pliki zamiast pakietu | ścieżki pakietów (`./...`) |
| inna liczba zgłoszeń niż golangci-lint | inne domyślne wykluczenia | porównuj po kodach reguł |
| błąd kompilacji zamiast zgłoszeń | pakiet się nie buduje | najpierw `go build ./...` |

## Pliki paczki

- `assets/usterki.go` — pakiet z sześcioma celowymi usterkami do prób.
- `references/reguly-i-ci.md` — reguły warte zapamiętania, klasyczne błędy Go wykrywane przez SA, `Deprecated:`, scalanie przebiegów `-merge`, hak lefthook i kolejność wdrażania; czytaj przy wdrażaniu w projekcie albo interpretacji zgłoszeń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `staticcheck` · danaco-id-0890 · plik `SKILL.md`
