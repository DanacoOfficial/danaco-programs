---
name: goreleaser
description: "Przygotowuje wydania programów Go (goreleaser 2.18.2): kompilacja na wiele systemów i architektur, archiwa tar.gz i zip, sumy SHA-256, pakiety deb i rpm (nfpms), changelog, wersja z tagu git wstrzykiwana przez ldflags; init tworzy .goreleaser.yaml, check go sprawdza, build --snapshot --single-target daje szybką próbę. Używaj zawsze, gdy trzeba zbudować binarki Go dla Linuksa, Windows i macOS, ustawić wersję w binarce, przygotować archiwa wydania albo zdiagnozować wersję 0.0.0-SNAPSHOT-none. Samo go build na jedną platformę wystarcza bez goreleasera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0725
  program: goreleaser
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.18.2"
---

# goreleaser — wydania programów Go

goreleaser czyta `.goreleaser.yaml`, buduje binarki dla każdej pary GOOS/GOARCH, pakuje je, liczy sumy
i (w pełnym wydaniu) publikuje. Wersję bierze z tagu git na HEAD.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `goreleaser` → `/danaco-nexus/danaco-programs/bin/goreleaser` |
| wersja | `GitVersion: 2.18.2` (zbudowany go1.27.1; buduje projekty Go 1.26.0 z serwera) |
| zgoda na wydanie | hook serwera blokuje podpolecenie `release` i pełną budowę oficjalną bez zgody właściciela (`/wydanie <wersja>`); próby rób przez `goreleaser build --snapshot` |
| czas | 8 binarek domyślnej konfiguracji przy obciążonym serwerze: 43 s; `--single-target`: 5 s |

## Kiedy goreleaser, a kiedy inny program

| Zadanie | Program |
|---|---|
| binarki na wiele platform z archiwami, sumami i wersją | **goreleaser** |
| jedna binarka na bieżącą platformę | `go build -ldflags '-X main.version=…'` |
| paczka aplikacji z GUI Fyne | `fyne package` |
| sam pakiet .deb lub .rpm z gotowych plików | `nfpm` |
| changelog z Conventional Commits | `git-cliff` |
| publikacja wydania na GitHub | `gh release` (na zlecenie) |

## Polecenia

| Polecenie | Działanie |
|---|---|
| `goreleaser init` | tworzy `.goreleaser.yaml` (version: 2) i dopisuje `dist/` do `.gitignore` |
| `goreleaser check` | walidacja konfiguracji; ostrzega o braku remote |
| `goreleaser build --snapshot --clean [--single-target] [--id ID]` | tylko binarki, bez archiwów i publikacji |
| `goreleaser release --snapshot --clean` | pełny przebieg bez publikacji: archiwa, sumy, pakiety (wymaga zgody — patrz wyżej) |
| `goreleaser release --clean` | prawdziwe wydanie: czyste drzewo, tag na HEAD, token |
| `--parallelism N` | liczba równoległych zadań budowy; na serwerze 4 |

`--clean` usuwa cały katalog `dist/` przed budową — nie trzymaj w nim innych plików.

## Przepisy

Skrypt `scripts/projekt-probny.sh` zakłada repozytorium z programem `licz`, konfiguracją z `goreleaser init`,
tagiem `v0.1.0` i zdalnym `origin` (bez sieci).

### Konfiguracja i jej kontrola

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
grep -E '^version: 2$' .goreleaser.yaml
grep -c '^dist/' .gitignore
goreleaser check 2>&1 | grep -o '1 configuration file(s) validated'
# oczekiwane: version: 2
# oczekiwane: 1
# oczekiwane: 1 configuration file(s) validated
```

Domyślna konfiguracja: `CGO_ENABLED=0`, systemy linux, windows, darwin, architektury amd64, arm64 i 386,
archiwa tar.gz (zip dla Windows), `before.hooks` z `go mod tidy` i `go generate ./...`.

### Szybka próba i wersja z tagu

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-probny.sh"
goreleaser build --snapshot --clean --single-target --parallelism 4 > budowa.log 2>&1
ls dist | grep licz_linux_amd64
./dist/licz_linux_amd64_v1/licz --version | cut -d- -f1,2
# oczekiwane: licz_linux_amd64_v1
# oczekiwane: 0.1.0-SNAPSHOT
```

Wersja `0.1.0-SNAPSHOT-<commit>` pochodzi z tagu. Domyślne `ldflags` to `-s -w -X main.version={{.Version}}
-X main.commit=… -X main.date=…`, więc zmienna musi się nazywać dokładnie `version` w pakiecie `main`
(przy `var wersja` nic się nie wstrzyknie, a program wypisze `dev`).

### Pułapka: brak remote daje wersję 0.0.0

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-probny.sh" bez-remote
goreleaser build --snapshot --clean --single-target --parallelism 4 > budowa.log 2>&1
./dist/licz_linux_amd64_v1/licz --version
# oczekiwane: 0.0.0-SNAPSHOT-none
```

Bez `git remote` goreleaser w trybie snapshot ignoruje stan gita i nadaje `0.0.0-SNAPSHOT-none`, choć tag
`v0.1.0` istnieje. Dodaj `origin` (nawet bez dostępu do sieci).

### Wszystkie platformy bez archiwów

```bash przepis
# limit: 600
bash "$SKILL_DIR/scripts/projekt-probny.sh"
goreleaser build --snapshot --clean --parallelism 4 > budowa.log 2>&1
ls dist | grep -c '^licz_'
file -b dist/licz_windows_amd64_v1/licz.exe | cut -d, -f1
# oczekiwane: 8
# oczekiwane: PE32+ executable
```

### Pełny przebieg z archiwami (wymaga zgody właściciela)

```bash przepis-bez-uruchomienia
# powód: hook serwera blokuje podpolecenie release bez zgody właściciela (/wydanie <wersja>)
goreleaser release --snapshot --clean --parallelism 4
(cd dist && sha256sum -c ./*_checksums.txt)
```

Wynik: archiwa `licz_Linux_x86_64.tar.gz`, `licz_Windows_x86_64.zip` itd. oraz `licz_<wersja>_checksums.txt`.

## Konfiguracja, którą zwykle się zmienia

- `builds[].goos`, `goarch` — tylko wspierane platformy (mniej archiwów, krótsza budowa).
- `builds[].ldflags` — własne zmienne wersji; `-trimpath` w `flags` dla powtarzalności.
- `archives[].files` — `LICENSE`, `README.md`, przykładowa konfiguracja.
- `nfpms` — pakiety `.deb`/`.rpm` z tego samego wydania; `signs` — podpis sum.
- `changelog.filters.exclude` — pomija commity `docs:`, `test:`.
- Edytuj YAML strukturalnie (`yq`), nie dopisuj sekcji `>>` na koniec — zduplikowany klucz odrzuca `check`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wersja `0.0.0-SNAPSHOT-none` mimo tagu | brak `git remote` | `git remote add origin …` |
| `--version` wypisuje `dev` | zmienna nie nazywa się `version` | `var version = "dev"` w `main` |
| `git is in a dirty state` | niezatwierdzone zmiany przy pełnym wydaniu | commit albo `--snapshot` |
| błąd linkowania dla Windows/macOS | cgo włączone | zależności czysto-Go albo `CC="zig cc -target …"` |
| znikają pliki w `dist/` | `--clean` | trzymaj je poza `dist/` |
| budowa trwa minutami | 9 celów, obciążony serwer | `--single-target`, ograniczone `goos`/`goarch`, `--parallelism 4` |

## Pliki paczki

- `scripts/projekt-probny.sh` — repozytorium próbne z programem, konfiguracją i tagiem; argument `bez-remote` pomija `origin`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `goreleaser` · danaco-id-0725 · plik `SKILL.md`
