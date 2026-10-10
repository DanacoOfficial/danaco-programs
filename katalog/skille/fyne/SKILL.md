---
name: fyne
description: "Narzędzie wiersza poleceń Fyne (fyne 1.7.2, biblioteka fyne.io/fyne/v2 2.7.0) do aplikacji okienkowych w czystym Go: package (archiwum Linuksa z plikiem .desktop i ikoną, Windows, Android), build, bundle (osadzenie ikon i plików w kodzie Go), env, init, translate; do tego testy widżetów bez ekranu przez fyne.io/fyne/v2/test. Używaj zawsze, gdy trzeba zbudować, przetestować albo spakować aplikację desktopową napisaną w Go z Fyne, osadzić zasoby w binarce albo uruchomić okno pod Xvfb do zrzutu. Aplikację z interfejsem HTML w Go buduje wails."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0706
  program: fyne
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.7.2"
---

# fyne — narzędzia aplikacji Fyne w Go

Fyne to biblioteka GUI w czystym Go, ale renderuje przez OpenGL i GLFW, więc buduje się z cgo. Pierwsza
kompilacja trwa minuty; kolejne korzystają ze wspólnej pamięci `GOCACHE` i trwają sekundy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fyne` → `/danaco-nexus/danaco-programs/bin/fyne`; `fyne version` → `fyne cli version: v1.7.2` |
| biblioteka | `fyne.io/fyne/v2 v2.7.0` z zależnościami we wspólnej pamięci modułów (działa z `GOPROXY=off`) |
| koszty | zimna budowa testów z cgo 2 min 40 s; `fyne package -os linux` 3,5 min; binarka 31,5 MB, archiwum 14,7 MB |
| ekran | brak; okno uruchamiaj przez `xvfb-run -a` (jest w `/usr/bin`) |
| platformy | pakowanie tylko dla Linuksa; Windows, macOS i Android wymagają kompilatorów C dla celu |

## Kiedy fyne, a kiedy inny program

| Zadanie | Program |
|---|---|
| aplikacja okienkowa w czystym Go, pakowanie, zasoby | **fyne** |
| aplikacja desktop z interfejsem HTML i backendem Go | `wails` |
| zwykła binarka Go bez GUI na wiele platform | `goreleaser` |
| AppImage z gotowej binarki | `linuxdeploy`, `appimagetool` |

## Polecenia

| Polecenie | Działanie |
|---|---|
| `fyne version`, `fyne env` | wersja narzędzia i biblioteki (biblioteka widoczna tylko w katalogu modułu) |
| `fyne bundle -o zasoby.go --package main plik` | osadza plik przez `//go:embed` jako `fyne.StaticResource` |
| `fyne build` | `go build` z ustawieniami Fyne (metadane z `FyneApp.toml`) |
| `fyne package -os linux -icon Icon.png -name Nazwa --app-id pl.firma.app` | archiwum `Nazwa.tar.xz` z binarką, `.desktop`, ikoną i `Makefile` |
| `fyne release` | pakiet do sklepu (podpis, certyfikaty) |
| `fyne translate` | wyszukuje napisy do tłumaczenia |

## Przepisy

Skrypt `scripts/projekt-probny.sh` zakłada moduł z aplikacją (`assets/ui.go`), testem (`assets/ui_test.go`)
i ikoną, bez sieci.

### Test widżetu bez ekranu

```bash przepis
# limit: 600
bash "$SKILL_DIR/scripts/projekt-probny.sh"
GOPROXY=off nice -n 10 go test -p 4 -count=1 ./... | cut -c1-2
fyne version | tail -1
# oczekiwane: ok
# oczekiwane: fyne library version: v2.7.0
```

`test.NewApp()` z `fyne.io/fyne/v2/test` daje sterownik bez okna; `test.Tap`, `test.Type` symulują
użytkownika. Logikę interfejsu testuj tak — bez Xvfb i zrzutów. Pierwsze uruchomienie na zimnej pamięci
kompiluje cgo (minuty), kolejne trwają sekundy.

### Osadzenie zasobu w kodzie

```bash przepis
# limit: 600
bash "$SKILL_DIR/scripts/projekt-probny.sh"
fyne bundle -o zasoby.go --package main Icon.png
grep -E '^//go:embed|^var resourceIconPng' zasoby.go
GOPROXY=off go vet ./... && echo poprawne
# oczekiwane: //go:embed Icon.png
# oczekiwane: var resourceIconPng = &fyne.StaticResource{
# oczekiwane: poprawne
```

Zasób trafia do binarki, więc aplikacja nie zależy od plików obok. `--append` dopisuje kolejne pliki do tego samego `zasoby.go`.

### Środowisko projektu

```bash przepis
# limit: 600
bash "$SKILL_DIR/scripts/projekt-probny.sh"
fyne env | grep -E '^(cli_version|version|go_mod)='
# oczekiwane: cli_version="v1.7.2"
# oczekiwane: version="v2.7.0"
# oczekiwane: go_mod="true"
```

### Pakowanie na Linuksa

```bash przepis-bez-uruchomienia
# powód: kompilacja cgo i kompresja archiwum zajmują 3–4 minuty CPU współdzielonego serwera
nice -n 19 fyne package -os linux -icon Icon.png -name Okno --app-id pl.danaco.okno
tar -tJf Okno.tar.xz     # okno/Makefile, …/applications/pl.danaco.okno.desktop, …/pixmaps/pl.danaco.okno.png, …/bin/okno
timeout 8 xvfb-run -a ./okno     # okno działa do zamknięcia; kod 124 od timeout
```

`fyne package` buduje binarkę od nowa i usuwa tę z katalogu projektu. Ikona: kwadratowy PNG, co najmniej
256 px. Wynik ma glibc hosta — na starsze systemy pakuj na starszym systemie albo przez AppImage.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pierwsza budowa lub test trwa minuty | kompilacja C (GLFW, OpenGL) przez cgo | normalne; `nice -n 10`, jedna budowa naraz |
| `fyne library version: (not found)` | uruchomione poza modułem z Fyne | katalog projektu |
| `missing go.sum entry … fyne.io/fyne/v2/…` | samo `go get` bez `go mod tidy` | `go mod tidy` |
| `./okno: not found` po pakowaniu | `fyne package` usuwa binarkę roboczą | `go build` albo rozpakuj archiwum |
| `-os windows` / `-os android` kończy się błędem | brak mingw-w64 lub Android NDK | pakuj na Linuksa albo w środowisku z kompilatorem celu |
| okno się nie otwiera | brak ekranu | `xvfb-run -a` |

## Pliki paczki

- `scripts/projekt-probny.sh` — zakłada moduł z aplikacją, testem i ikoną (bez sieci).
- `assets/ui.go` — minimalna aplikacja z licznikiem; logika w `zbuduj()` do testów.
- `assets/ui_test.go` — test przycisku przez `fyne.io/fyne/v2/test` bez ekranu.
- `assets/ikona.png` — kwadratowa ikona 256 px do `fyne package` i `fyne bundle`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fyne` · danaco-id-0706 · plik `SKILL.md`
