---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/eksport.md
temat: "Eksport gier Godot: presety, filtry, pliki wynikowe"
---
# Eksport gier Godot: presety, filtry, pliki wynikowe

Kiedy czytać ten plik: gdy eksportujesz grę dla Linuksa, Windows albo przeglądarki, piszesz lub
poprawiasz `export_presets.cfg`, eksport kończy się błędem albo pliki wynikowe są podejrzanie duże.
Gotowy plik presetów z trzema platformami leży w `assets/export_presets.cfg`.

Eksport w trybie bez okna wymaga trzech rzeczy: pliku `export_presets.cfg` w katalogu głównym
projektu, szablonów eksportu (na serwerze zapewnia je nakładka) i istniejącego katalogu docelowego.
Edytora graficznego nie trzeba: plik presetów pisze się ręcznie, a nazwa presetu (`name=`) jest tym,
co podaje się w `--export-release`.

## Struktura `export_presets.cfg`

Każdy preset to para sekcji: `[preset.N]` z ustawieniami ogólnymi i `[preset.N.options]` z opcjami
platformy. Klucze ogólne:

| Klucz | Znaczenie |
|---|---|
| `name` | nazwa presetu podawana w wierszu poleceń |
| `platform` | `Linux`, `Windows Desktop`, `Web` (także macOS, Android, iOS, jeśli są szablony i narzędzia) |
| `runnable` | czy preset może być uruchamiany jednym kliknięciem w edytorze |
| `export_filter` | `all_resources` wysyła wszystkie zasoby z katalogu projektu |
| `include_filter` | dodatkowe wzorce plików spoza zasobów rozpoznawanych przez silnik |
| `exclude_filter` | wzorce plików pomijanych w eksporcie, np. `*.md, doc/*, testy/*` |
| `export_path` | domyślna ścieżka wyniku (w wierszu poleceń podajesz ją jawnie) |

Opcje platformy, które sprawdzono: `binary_format/architecture` (`x86_64`),
`binary_format/embed_pck` (jeden plik zamiast pary program i `.pck`), `variant/thread_support`
(Web), `application/modify_resources` (Windows; `false`, bo zmiana ikony i zasobu wersji w
`.exe` wymaga zewnętrznego narzędzia `rcedit` albo `llvm-rc`).

## Wynik zależy od `embed_pck`

- `embed_pck=true`: jeden plik, np. `gra.x86_64` (Linux, ok. 73,5 MB), `gra.exe` (Windows,
  ok. 109 MB).
- brak `embed_pck` lub `false`: plik programu i obok `gra.pck` z danymi gry. Rozmiar `.pck` zależy
  wyłącznie od zawartości projektu; pliki robocze w katalogu projektu trafiają do `.pck`.

## Web: wątki, nagłówki i rozmiar

Wersja Web składa się z `index.html`, `index.js`, `index.wasm` (ok. 39,5 MB), `index.pck`,
plików `index.audio.worklet.js` i `index.audio.position.worklet.js` oraz ikon. Dwa warianty:

- `variant/thread_support=false`: działa na dowolnym serwerze statycznym; to wariant zalecany
  domyślnie.
- `variant/thread_support=true`: wymaga, by serwer wysyłał nagłówki `Cross-Origin-Opener-Policy:
  same-origin` i `Cross-Origin-Embedder-Policy: require-corp`, inaczej strona nie uruchomi gry.

Do przeglądarki zalecany jest renderer `gl_compatibility` (ustawienie
`renderer/rendering_method` w `project.godot`), bo tylko on jest dostępny w pełni w wersji Web.

## Windows i inne platformy

Eksport do `.exe` przechodzi na serwerze, ale każdą wersję sprawdza się na platformie docelowej:
eksport „udany” bywa grą, która się nie uruchamia. Windows: maszyna `maszyna-windows` (sekcja o Windows w tym pliku).
Web: przeglądarka (`playwright`). Linux: uruchomienie pliku z `--headless --quit-after N` (`--headless --quit-after N`).


## Plik danych `.pck` i uruchomienie z niego

`--export-pack` zapisuje same dane gry. Sam `.pck` można uruchomić silnikiem przez `--main-pack`,
co przydaje się w testach i przy łataniu gry bez ponownego eksportu pliku wykonywalnego.

```bash
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Paczka"
run/main_scene="res://glowna.tscn"
EOF
cat > glowna.gd <<'EOF'
extends Node

func _ready():
	print("start z paczki")
	get_tree().quit()
EOF
cat > glowna.tscn <<'EOF'
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://glowna.gd" id="1"]

[node name="Glowna" type="Node"]
script = ExtResource("1")
EOF
cat > export_presets.cfg <<'EOF'
[preset.0]
name="Linux"
platform="Linux"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="build/linux/gra.x86_64"

[preset.0.options]
binary_format/architecture="x86_64"
EOF
mkdir -p build/pack
timeout -k 3 120 godot --headless --no-header --path . --export-pack Linux build/pack/gra.pck > /dev/null 2>&1
echo "pack: kod=$?"
timeout -k 3 30 godot --headless --no-header --main-pack build/pack/gra.pck
echo "z paczki: kod=$?"
# wynik: pack: kod=0
# wynik: start z paczki
# wynik: z paczki: kod=0
```


## Komunikaty nieudanego eksportu

Dwie najczęstsze przyczyny nieudanego eksportu dają czytelne komunikaty i kod 1. Przepis
potwierdza ich treść, żeby automatyzacja potrafiła je rozpoznać.

```bash
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Presety"
EOF
timeout -k 3 60 godot --headless --no-header --path . --export-release Linux x 2>&1 | grep "export_presets.cfg"
cat > export_presets.cfg <<'EOF'
[preset.0]
name="Linux"
platform="Linux"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="build/gra.x86_64"

[preset.0.options]
binary_format/architecture="x86_64"
EOF
timeout -k 3 60 godot --headless --no-header --path . --export-release Brak x 2>&1 | grep "Invalid export preset name"
timeout -k 3 60 godot --headless --no-header --path . --export-release Linux build/gra.x86_64 2>&1 | grep -c "ścieżka eksportu nie istnieje"
echo "koniec"
# wynik: This project doesn't have an `export_presets.cfg` file
# wynik: Invalid export preset name: Brak
# wynik: koniec
```

Trzeci komunikat (brak katalogu docelowego) jest po polsku, bo silnik używa ustawień językowych
konta; w automatyzacji rozpoznawaj go po kodzie 1, nie po treści.


## Windows: eksport i uruchomienie .exe

Eksport do `.exe` działa na serwerze (preset `Windows` w `assets/export_presets.cfg`; 2026-10-10:
5 s, plik 109 MB), ale eksport „udany” bywa grą, która się nie uruchamia — sprawdź wynik na maszynie
Windows (strefa `windows`, przed wejściem przeczytaj jej skill narzędziem `maszyna`).

```bash
mkdir -p build/windows
godot --headless --path . --export-release Windows build/windows/gra.exe
danaco-srodowisko windows przeslij build/windows/gra.exe
danaco-srodowisko windows ssh "gra.exe --headless --quit-after 30"
```


## Wariant Web: serwowanie, nagłówki, kontrola w przeglądarce

Dwa presety Web w `assets/gra-szablon/export_presets.cfg`: `Web` (`variant/thread_support=false`, działa na każdym
hostingu statycznym) i `Web-watki` (`variant/thread_support=true`, wymaga nagłówków). Opcje `html/canvas_resize_policy=2`
(płótno dopasowuje się do okna) i `html/focus_canvas_on_start=true` (klawiatura działa od razu).

Bez nagłówków `Cross-Origin-Opener-Policy: same-origin` i `Cross-Origin-Embedder-Policy: require-corp` wariant z wątkami
nie startuje: ekran pokazuje logo silnika i napis o braku `Cross-Origin Isolation` oraz `SharedArrayBuffer`
(zweryfikowano zrzutem z Chromium 10.10.2026). Rozwiązania:

1. próba lokalna: `python3 $SKILL_DIR/scripts/serwer-web.py build/web-watki 8080` (nagłówki, typ `application/wasm`,
   nasłuch tylko na 127.0.0.1; zatrzymaj po PID);
2. wdrożenie: `assets/Caddyfile.web` (`file_server` z nagłówkami i kompresją `zstd`/`gzip`; plik `index.wasm` ma 39 MB,
   więc kompresja ma znaczenie); sprawdź `caddy validate --config Caddyfile --adapter caddyfile`;
3. kontrola: `bash $SKILL_DIR/scripts/kontrola-web.sh build/web-watki zrzut.png`, potem Read na zrzucie.

Katalog wyniku wewnątrz projektu (`build/`) ma mieć pusty plik `.gdignore`, bo inaczej silnik traktuje wynik eksportu jak
zasoby projektu i zostawia obok pliki `.import`. W `exclude_filter` wpisz `build/*, testy/*, zrzuty/*, *.md`.

Pełną grę (cztery presety) eksportujesz w pętli po nazwach presetów; katalogi docelowe utwórz przed eksportem:

```bash
mkdir -p build/linux build/web build/web-watki build/windows
for preset in "Linux build/linux/latarnik.x86_64" "Web build/web/index.html" "Web-watki build/web-watki/index.html" "Windows build/windows/latarnik.exe"; do
  set -- $preset
  timeout -k 3 180 godot --headless --no-header --path . --export-release "$1" "$2" > /dev/null 2>&1 || echo "eksport $1 nieudany"
done
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/eksport.md`
