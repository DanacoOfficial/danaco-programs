---
name: go-jakosc-i-wydania
description: "Jakość i wydania programów Go: nilaway (Uber) — statyczne wykrywanie przepływów nil prowadzących do paniki, z czytaniem ścieżki i decyzją, jak naprawić; goreleaser 2.18 — wydanie na wiele systemów (archiwa, sumy SHA-256, wersja wstrzykiwana ldflags), tryb --snapshot do prób, check, build --single-target. Sięgaj przy „czy ten kod Go może spanikować na nil”, „przygotuj wydanie Go na Linux/Windows/macOS”, „wersja w binarce Go”, „goreleaser snapshot nie widzi tagu”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# nilaway i goreleaser — jakość i wydania Go

## 1. Miejsce w procesie

| Etap | Narzędzie | Pytanie |
|---|---|---|
| Kompilacja, podstawy | `go vet`, `gofmt` (skill `go`) | czy kod jest poprawny i sformatowany |
| Lint szeroki | `golangci-lint` | zapachy, błędy typowe |
| **Panika na nil** | **`nilaway`** | czy jakaś ścieżka prowadzi `nil` do dereferencji |
| Martwy kod | `deadcode` | |
| **Wydanie** | **`goreleaser`** | archiwa, sumy, wersja, wiele platform |

`go vet` nie wykrywa przepływów nil między funkcjami — w próbie przeszedł bez uwag na kodzie, który
nilaway oznaczył, a który rzeczywiście spanikował po uruchomieniu.

Wersje (02.10.2026): `nilaway` (wersja tylko przez `nilaway -V=full`; samo `-V` → „unsupported flag
value”), `goreleaser 2.18.2`, `go1.26.0`. W sesji bez zmiennych Go: `. /etc/profile.d/51-danaco-cache.sh`.

## 2. nilaway — przepływ nil

### 2.1 Przepis (sprawdzone 02.10.2026)

```go
type Konfig struct{ Nazwa string }

func wczytaj(sciezka string) *Konfig {
	if _, err := os.Stat(sciezka); err != nil {
		return nil
	}
	return &Konfig{Nazwa: sciezka}
}

func main() {
	k := wczytaj("brak.toml")
	fmt.Println(version, k.Nazwa)
}
```

```bash
nilaway ./...          # 0,73 s, kod 3
```

```
main.go:21:22: error: Potential nil panic detected. Observed nil flow from source to dereference point:
	- main.go:14:10: literal `nil` returned from `wczytaj()` in position 0
	- main.go:21:22: result 0 of `wczytaj()` accessed field `Nazwa` via the assignment(s):
		- `wczytaj(...)` to `k` at main.go:20:2
```

Zbudowana binarka faktycznie kończy się `panic: runtime error: invalid memory address or nil pointer
dereference`. Po dodaniu `if k == nil { … os.Exit(1) }` nilaway zwraca kod 0.

### 2.2 Jak czytać i naprawiać

Ścieżka czyta się od źródła (`literal nil returned from …`) do miejsca użycia (`accessed field …`).
Decyzja, gdzie poprawić:

1. **W miejscu użycia** — sprawdzenie `nil` z sensowną reakcją (komunikat, kod wyjścia, wartość
   domyślna). Najczęstsza poprawka.
2. **U źródła** — funkcja nie zwraca `nil` bez błędu: idiom Go `func wczytaj(…) (*Konfig, error)`;
   wtedy wywołujący musi obsłużyć `err`. Lepsza, gdy `nil` oznacza błąd.
3. Mapy: `m[klucz]` dla wskaźników zwraca `nil` przy braku klucza — używaj `v, ok := m[klucz]`
   (nilaway zgłasza to jako „deep read … lacking guarding”).

Zasady pracy: uruchamiaj na całym module (`./...` — analiza między pakietami); w dużym projekcie
zacznij od własnych pakietów (`-include-pkgs=przyklad.pl/app`), wyłączaj wygenerowany kod
(`-exclude-errors-in-files=…/gen`). Fałszywe alarmy zdarzają się przy niezmiennikach, których
analizator nie widzi — wtedy jawne sprawdzenie i tak poprawia czytelność; nie wyciszaj hurtem.
W CI: `nilaway ./...` z kodem ≠ 0 jako bramka dla nowych zmian.

## 3. goreleaser — wydanie

### 3.1 Przepis: od zera do archiwów (sprawdzone 02.10.2026)

```bash
goreleaser init                                   # .goreleaser.yaml + wpis dist/ w .gitignore
git add -A && git commit -m "wydanie" && git tag v0.1.0
git remote add origin https://github.com/firma/licz.git     # potrzebne nawet do prób (niżej)
goreleaser check                                  # walidacja konfiguracji
goreleaser release --snapshot --clean             # 1,4 s: 8 archiwów (Linux/Windows/Darwin × amd64/arm64/386) + checksums
cd dist && sha256sum -c *_checksums.txt           # wszystkie OK
./dist/licz_linux_amd64_v1/licz --version         # 0.1.0-SNAPSHOT-c6521c6
goreleaser build --snapshot --clean --single-target   # tylko bieżąca platforma — szybka próba
```

Co sprawdzić w wyniku:

- **Wersja w binarce.** Domyślne `ldflags`: `-s -w -X main.version={{.Version}} -X main.commit=…`.
  Zmienna musi się nazywać **`version`** w pakiecie `main` — sprawdzone: przy `var wersja = "dev"`
  nic się nie wstrzyknęło. Program powinien mieć `--version`.
- **Tag i remote.** Bez skonfigurowanego `origin` goreleaser w trybie snapshot ignoruje stan gita
  („couldn't get remote URL … ignoring errors because this is a snapshot”) i nadaje wersję
  `0.0.0-SNAPSHOT-none`, mimo tagu `v0.1.0`; `goreleaser check` zgłasza wtedy „no remote configured”.
  Z remote: `current=v0.1.0`, wersja `0.1.0-SNAPSHOT-<commit>`.
- **Czyste drzewo.** Prawdziwe wydanie (`goreleaser release` bez `--snapshot`) wymaga czystego
  `git status` i tagu na HEAD; publikacja na GitHub — token, tylko na zlecenie właściciela.
- **CGO.** Domyślnie `CGO_ENABLED=0` (statyczne binarki, krzyżowo bez kompilatora C). Program z cgo
  (np. SQLite przez `mattn/go-sqlite3`) wymaga zmiany sterownika na czysto-Go (`modernc.org/sqlite`)
  albo kompilatorów krzyżowych (zig — skill `cargo-kompilacja-krzyzowa`, sekcja zig).
- Rozmiar: `licz` 1,7 MB po `-s -w`.

### 3.2 Konfiguracja, którą zwykle się zmienia

- `builds[].goos/goarch` — tylko platformy, które klient wspiera (mniej archiwów, szybsze wydanie).
- `archives[].files` — dołącz `LICENSE`, `README`, przykładową konfigurację.
- `nfpms` — pakiety `.deb`/`.rpm` z tego samego wydania; `checksum`, `signs` — podpis sum.
- `changelog` — z historii commitów (z konwencją Conventional Commits; skill `commitlint`,
  `git-cliff` w `automatyzacja-zadan-repo`).
- Edytując YAML skryptem, nie dopisuj sekcji `>>` na koniec — zduplikowany klucz najwyższego poziomu
  `goreleaser check` odrzuca (wcześniejsza próba skilla); edytuj strukturalnie (`yq`).

## 4. Bramka przed wydaniem Go

1. `gofmt -l .` pusty, `go vet ./...`, `golangci-lint run`.
2. `nilaway ./...` — kod 0.
3. `go test -race ./...`.
4. `goreleaser check` i `goreleaser release --snapshot --clean` — archiwa, sumy, `--version` z wersją tagu.
5. Uruchomienie binarki na danych testowych (także ścieżki błędów — brak pliku, zły argument).

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `nilaway -V` → `unsupported flag value: -V=true` | flaga wymaga wartości | `nilaway -V=full` |
| nilaway kod 3 | znaleziono przepływy nil | napraw wg 2.2 |
| wersja `0.0.0-SNAPSHOT-none` mimo tagu | brak `git remote` | `git remote add origin …` |
| `--version` wypisuje `dev` | zmienna nie nazywa się `version` | `var version = "dev"` w `main` |
| `goreleaser release` odmawia: dirty state | niezatwierdzone zmiany | commit albo `--snapshot` |
| błąd linkowania przy budowie Windows/macOS | cgo włączone | czysto-Go zależności albo zig |
| `check` odrzuca konfigurację po dopisaniu `>>` | zduplikowany klucz YAML | edycja strukturalna |

## 6. Łączenie z innymi programami

- `go`, `golangci-lint`, `deadcode`, `gopls`, `dlv` — reszta warsztatu Go.
- `cargo-pakowanie`, `appimage-budowanie` — inne formaty dystrybucji; `nfpms` goreleasera dla `.deb`.
- `gh` — publikacja wydania na GitHub (na zlecenie).

