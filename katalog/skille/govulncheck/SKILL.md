---
name: govulncheck
description: "Sprawdza moduł Go pod kątem znanych podatności (CVE z bazy vuln.go.dev) i analizuje dosięgalność: zgłasza przede wszystkim te podatności, których podatny kod program naprawdę WYWOŁUJE, więc nie zalewa fałszywymi alarmami o zależnościach, których luka nigdy nie jest użyta (govulncheck 1.8.0, zespół Go). Skan źródeł albo gotowej binarki, wynik tekst, JSON, SARIF, OpenVEX. Używaj zawsze przed wydaniem projektu Go, po zmianie go.mod lub go.sum oraz gdy pada: czy nasze zależności Go mają luki, czy podatna funkcja z CVE jest wywoływana, przeskanuj zbudowaną binarkę Go. Dla projektów spoza Go służy osv-scanner."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie govulncheck; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0063
  program: govulncheck
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.8.0"
---

# govulncheck — podatności zależności Go z analizą dosięgalności

`govulncheck` to oficjalne narzędzie zespołu Go (`golang.org/x/vuln`). Odróżnia je od zwykłych
skanerów CVE analiza dosięgalności: buduje graf wywołań programu i sprawdza, czy kod faktycznie
wywołuje podatną funkcję, a nie tylko czy `go.mod` wymienia podatną wersję. Projekt może zależeć od
dziesiątek modułów ze zgłoszonymi CVE, a jeśli żadna podatna funkcja nie jest wołana, raport będzie
pusty — skupiasz się na podatnościach naprawdę istotnych.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| podatności zależności projektu Go | `govulncheck` |
| projekt w wielu językach naraz (npm, PyPI, cargo) | `osv-scanner` |
| pakiety systemowe i obrazy kontenerów | `trivy` |
| sekrety w kodzie | `trufflehog`, `gitleaks` |
| analiza statyczna własnego kodu (nie CVE) | `semgrep`, `golangci-lint` |

## 2. Wymagania i uruchamianie

- Sieć wymagana: narzędzie pobiera bazę z `https://vuln.go.dev` (sprawdzone: DB aktualne na dzień
  uruchomienia). Bez sieci nie zadziała nawet dla projektu bez zależności — przy objawie „wisi lub
  nic nie zwraca” sprawdź najpierw dostęp do sieci.
- Tryb źródłowy wymaga poprawnego modułu Go (`go.mod`); `govulncheck` sam woła wewnętrznie `go
  build`/`go list`, więc kompilator Go musi być w PATH.
- Wspólna pamięć modułów `/danaco-nexus/danaco-cache/packages/go-mod` jest tylko do odczytu — nowe moduły
  pobierz z własnym `GOMODCACHE` ustawionym na katalog zapisywalny (projekt lub `$TMPDIR`).
- Kod wyjścia: 0 — brak wywoływanych podatności; 3 — są podatności wywoływane z kodu (kontrola w CI ma
  odpadać na 3); inny — błąd (sieć, moduł się nie buduje).

## 3. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-mode source` (domyślne) | analiza źródeł z pełnym grafem wywołań |
| `-mode binary PLIK` | analiza skompilowanej binarki (bez numerów linii) |
| `-scan symbol` (domyślne) | dosięgalność na poziomie funkcji (najdokładniej) |
| `-scan package` | czy podatny pakiet jest importowany (szybsze, mniej precyzyjne) |
| `-format text\|json\|sarif\|openvex` | postać wyniku |
| `-show verbose` | pokaż też podatności importowane/wymagane, lecz niewywoływane |
| `-test` | uwzględnij pliki `_test.go` |
| `-tags lista` | tagi budowania (kod za `//go:build`) |
| `-C katalog` | uruchom z innego katalogu niż bieżący |

## 4. Wynik JSON

`-format json` daje strumień niezależnych obiektów (nie jedną tablicę): jeden `config`, jeden `SBOM`
z listą modułów oraz po jednym `finding` na trafienie. Parsuj strumieniowo (w Pythonie
`json.JSONDecoder().raw_decode()` w pętli), bo `json.loads()` na całości rzuci błąd. Podatność
wywoływana ma w pierwszej klatce `trace` pole `function`; pozostałe mają tylko `package`/`module`.

## 5. Od raportu do naprawy

Podatność wywoływaną naprawiasz w tym wydaniu: podnieś moduł do wersji z pola „Fixed in” i sprawdź
ponownie. Podatności importowane, lecz niewywoływane (`-show verbose`) trafiają do planu aktualizacji
i nie blokują wydania. Podatności `stdlib` naprawia się wersją kompilatora Go (`GOTOOLCHAIN`), nie
przez `go get`.

## 6. Przepisy

Uruchamiaj w pustym katalogu. Przepisy pobierają moduł `golang.org/x/text` z sieci i budują graf
wywołań, dlatego ustawiają własny `GOMODCACHE` i mają limit czasu.

### Przepis 1: wersja i baza

```bash przepis
govulncheck -version
# oczekiwane: govulncheck@v1.8.0
# limit: 120
```

### Przepis 2: realna podatność faktycznie wywoływana

```bash przepis
export GOMODCACHE="$PWD/gomod" GOFLAGS=-mod=mod GOTOOLCHAIN=local
sh $SKILL_DIR/scripts/przyklad-modul.sh v0.3.0
govulncheck ./... > wynik.txt 2>&1 || true
grep -q 'GO-2021-0113' wynik.txt && grep -q 'affected by 1 vulnerability' wynik.txt && echo podatnosc-wywolywana
# oczekiwane: podatnosc-wywolywana
# limit: 300
```

Ślad wywołania (`main.go:...: przyklad.main calls language.Parse`) wskazuje dokładną linię do
poprawy — to przewaga nad skanerami, które mówią tylko „masz starą wersję pakietu”.

### Przepis 3: wersja załatana — brak wywoływanych podatności

```bash przepis
export GOMODCACHE="$PWD/gomod" GOFLAGS=-mod=mod GOTOOLCHAIN=local
sh $SKILL_DIR/scripts/przyklad-modul.sh v0.3.7
govulncheck ./... > wynik.txt 2>&1
grep -q 'No vulnerabilities found' wynik.txt && echo brak-wywolywanych
# oczekiwane: brak-wywolywanych
# limit: 300
```

### Przepis 4: wynik JSON i zliczenie trafień

```bash przepis
export GOMODCACHE="$PWD/gomod" GOFLAGS=-mod=mod GOTOOLCHAIN=local
sh $SKILL_DIR/scripts/przyklad-modul.sh v0.3.0
govulncheck -format json ./... > wynik.json 2>/dev/null || true
grep -q '"finding"' wynik.json && grep -q 'GO-2021-0113' wynik.json && echo finding-obecny
# oczekiwane: finding-obecny
# limit: 300
```

Strumień JSON zawiera osobny obiekt `{"finding": ...}` na każde trafienie; w automatyzacji licz je,
dekodując strumień obiekt po obiekcie (w Pythonie `json.JSONDecoder().raw_decode()`), bo
`json.loads()` na całości rzuci błąd.

## 7. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| narzędzie nic nie zwraca lub wisi | brak dostępu do `vuln.go.dev` | sprawdź sieć, nie kod projektu |
| błąd zapisu modułów | `GOMODCACHE` wskazuje katalog tylko do odczytu | ustaw `GOMODCACHE` na katalog zapisywalny |
| `-scan module ./...` zwraca błąd | ten tryb nie przyjmuje wzorców pakietów | podaj sam moduł albo `-C` |
| „0 vulnerabilities”, a kod wydaje się podatny | to skaner znanych CVE, nie analiza statyczna | uzupełnij o `semgrep` |
| zostają podatności `stdlib` | stara wersja kompilatora Go | zbuduj łatanym `GOTOOLCHAIN` |

## 8. Weryfikacja wyniku

1. `govulncheck -version` wypisuje `govulncheck@v1.8.0` i datę bazy.
2. Dla realnej podatności raport podaje identyfikator `GO-YYYY-NNNN`, „Fixed in” i ślad wywołania,
   a kod wyjścia to 3.
3. W automatyzacji licz obiekty `finding` w strumieniu JSON, nie frazy w tekście.

## 9. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/przyklad-modul.sh` | gdy potrzebujesz małego modułu Go zależnego od `golang.org/x/text` w zadanej wersji do próby skanu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `govulncheck` · danaco-id-0063 · plik `SKILL.md`
