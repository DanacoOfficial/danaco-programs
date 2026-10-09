---
name: darktable-mcp
description: "darktable-mcp — serwer MCP (stdio, domyślnie) udostępniający 54 narzędzia sterujące darktable: eksport wsadowy bez okna przez darktable-cli, ekstrakcja podglądów RAW, oceny/tagi zapisywane bezpośrednio do sidecarów XMP — oraz, dla żywej sesji darktable z wtyczką Lua, pełną kontrolę ciemni (moduły, maski, LUT-y, retusz, viewport). Sięgaj po ten skill przy „wyeksportuj wsadowo zdjęcia z darktable”, „wyciągnij podglądy JPEG z plików RAW”, „oceń/otaguj zdjęcia w bibliotece darktable”. WAŻNE: narzędzia edycji ciemni wymagają łatanego darktable (darktable-agentic), którego na serwerze nie ma; biblioteka (oceny, tagi, style) wymaga żywej sesji darktable z wtyczką Lua — bez niej wywołania kończą się po 15–30 s komunikatem o przekroczeniu czasu."
license: "darktable-mcp 0.3.0 — MIT (metadane pakietu); darktable — GPL-3.0. Wyniki (eksporty, XMP) należą do właściciela zdjęć."
---

# darktable-mcp — selekcja, oceny i eksport RAW przez MCP

## 1. Co działa na tym serwerze (sprawdzone 02.10.2026)

`darktable-mcp` 0.3.0 (`/danaco-nexus/danaco-programs/bin/darktable-mcp`, środowisko
`/danaco-nexus/danaco-programs/grafika/darktable-mcp/srodowisko`) — serwer MCP po stdio (opcjonalnie `--http`),
54 narzędzia. Darktable na serwerze: **5.6.1** (wydanie oficjalne, AppImage). Test na prawdziwym
pliku RAW (Canon EOS 550D, CR2 22 MB, 5184×3456, z raw.pixls.us) w izolowanym `HOME`:

| Klasa | Narzędzia | Wymaga | Stan na serwerze |
|---|---|---|---|
| A. pliki | `extract_previews`, `apply_ratings_batch`, `export_images`, `import_from_camera` | nic (A1: zależności `vision`) | **działa**; `extract_previews` naprawione 02.10 (brakowało `rawpy`, `pyexiv2`) |
| B. biblioteka | `view_photos`, `rate_photos`, `tag_photo`, `set/get_photo_note`, `list_collections`, `list_photos_in_collection`, `import_batch`, `list_styles`, `apply_preset`, `get_contact_sheet` | żywa sesja darktable z wtyczką Lua | **działa** w sesji `xvfb-run` (przepis 4) |
| C. ciemnia | `list_modules`, `get/set_params`, `enable_module`, `*_mask*`, `retouch_*`, `*_viewport`, `get_preview`, LUT-y, `add_instance` … | łatany darktable z API `darktable.develop` (projekt rfordinal/darktable-agentic) | **nie działa**: `Plugin error: This editing tool requires patched darktable with the darktable.develop API` |

Wniosek dla planowania: przez MCP zrobisz **selekcję i dostawę** (podglądy, oceny, tagi, notatki,
style, eksport), ale **nie** precyzyjną obróbkę modułami. Indywidualną korektę zdjęć zrób stylem
(`apply_preset`) albo przygotowanym XMP (przepis 6), a obróbkę pikselową — `rawtherapee-cli`,
`magick`, `gmic`.

## 2. Wiedza dziedzinowa: co jest dobrym wynikiem pracy z RAW

1. **Podgląd ≠ wywołanie.** `extract_previews` wyciąga JPEG osadzony w RAW przez aparat (gotowy
   „wygląd aparatu”, 1024 px, ułamek sekundy). `export_images` wywołuje RAW od zera w darktable.
   Do selekcji używaj podglądów; do dostawy — eksportu.
2. **Eksport bez edycji to punkt wyjścia, nie efekt końcowy.** Domyślny potok darktable (scene-referred)
   daje obraz spokojniejszy od JPEG z aparatu. Zmierzone na tym samym kadrze (motyl na astrach):
   podgląd z aparatu — jasność 91, nasycenie 35,2%; eksport darktable bez edycji — jasność 95,
   nasycenie 34,7%, wyraźnie bardziej płaski wizualnie. Klient porównujący z podglądem w aparacie
   może uznać go za „wyblakły”.
3. **Style aparatów działają jak „look”, ale trzeba je sprawdzić.** Styl `EOS 60D` (dla 550D nie ma
   własnego) nałożony przez `apply_preset`: nasycenie 34,7% → **43,3%**, ale jasność 95 → **70** —
   obraz ciemniejszy niż zamierzony (styl dokłada krzywą do już ustawionego potoku). Zawsze porównaj
   eksport ze stylem z podglądem z aparatu i z eksportem bez stylu, zanim zastosujesz styl do serii.
4. **Spójność serii** liczy się bardziej niż pojedyncze zdjęcie: ten sam styl/XMP na całym ujęciu,
   te same wymiary i jakość JPEG, ta sama przestrzeń barw (sRGB do sieci).
5. **Kryteria kontroli eksportu** (sekcja 7): wymiary, przestrzeń barw, odsetek przepalonych
   i zalanych czernią pikseli, średnia jasność i nasycenie względem podglądu, podgląd wizualny.
6. **Oceny i tagi to dane klienta** — trafiają do sidecarów `.xmp` obok RAW-ów. `force: true` w
   `apply_ratings_batch` nadpisuje cały sidecar razem z historią edycji — tylko na wyraźne polecenie.

## 3. Uruchamianie i izolacja

Klient MCP po stdio: `initialize` → `notifications/initialized` → `tools/list`/`tools/call`.
Gotowy skrypt testowy z izolowanym `HOME`: zmienne środowiska jak niżej, wywołanie
`python3 klient.py NARZĘDZIE '{json}'` (wzorzec w `proby/mcp_test_initialize.py`).

Gdzie serwer i wtyczka zapisują stan (z kodu `bridge/client.py`, `cli_wrapper.py`):
- wtyczka Lua: `$HOME/.config/darktable/lua/darktable_mcp.lua` + `require "darktable_mcp"` w `luarc`
  (zapisuje `darktable-mcp install-plugin`);
- most z darktable: pliki `request-*.json`/`response-*.json` w `$XDG_CACHE_HOME/darktable-mcp/`;
- `export_images`: osobny katalog konfiguracji darktable-cli `$XDG_CACHE_HOME/darktable-mcp/cli-config`
  (żeby nie walczyć o blokadę `library.db` z GUI).

Dlatego każde zadanie uruchamiaj z własnym, tymczasowym katalogiem domowym — `~` konta jest zamknięty
do zapisu, a wspólna konfiguracja psuje pracę równoległą:
```bash
D=$TMPDIR/dt-zadanie/dom; mkdir -p "$D"
export HOME=$D XDG_CONFIG_HOME=$D/.config XDG_CACHE_HOME=$D/.cache XDG_DATA_HOME=$D/.local/share
darktable-mcp install-plugin          # tylko dla klasy B
```

## 4. Przepisy

### Przepis 1 — podglądy do selekcji (klasa A)
```json
extract_previews {"source_dir": "/proj/raw", "output_dir": "/proj/podglady", "max_dim": 1024, "thumb_dim": 384, "max_workers": 4}
```
Sprawdzone: 3 CR2 → 3 JPEG 1024×683 + miniatury w `thumb/`, **0,67 s**; ponowne wywołanie
`extracted: 0, skipped: 3` w 0,12 s (bez `overwrite` pomija gotowe). Szczegóły i EXIF każdego
pliku — `.extract_previews.jsonl` w katalogu wyjściowym. Przed naprawą 02.10.2026 narzędzie zwracało
`Vision-rating tools require optional deps … (missing: pyexiv2)` — doinstalowano `rawpy 0.27.1`
i `pyexiv2 2.16.0` do środowiska programu.

### Przepis 2 — oceny wsadowe do XMP bez otwierania darktable (klasa A)
```json
apply_ratings_batch {"source_dir": "/proj/raw", "ratings": {"IMG_4047": 5, "IMG_4048": -1, "IMG_4049": 3}}
```
Sprawdzone: `applied: 3, errors: 0`, powstały `IMG_4047.CR2.xmp` itd. z `<xmp:Rating>` oraz dziennik
`ratings.jsonl`. Darktable uruchomiony później wczytał te oceny przy imporcie (`view_photos` →
5 gwiazdek, 3 gwiazdki, odrzucone). Klucze to **rdzeń nazwy pliku RAW** (`IMG_4047`, nie
`IMG_4047.jpg`); katalog bez RAW → `no raw file found for stem …`. Ten sam rdzeń w kilku podkatalogach
→ podaj ścieżkę względną (`podkatalog/IMG_4047`).

### Przepis 3 — eksport do dostawy (klasa A)
```json
export_images {"photo_ids": ["/proj/raw/IMG_4047.CR2", "/proj/raw/IMG_4048.CR2"],
               "output_path": "/proj/eksport", "format": "jpeg", "quality": 90, "max_width": 2048}
```
Sprawdzone: 2 pliki w **5,3 s** (≈ 2,7 s/RAW 18 Mpx), TIFF pełnej rozdzielczości 4,2 s. Ustalenia:
- `output_path` to **katalog**; plik zachowuje nazwę RAW (`IMG_4047.jpg`). Inną nazwę nadaj `mv`.
- `max_width: 2048` dało **2047×1364** — darktable zaokrągla w dół; jeśli klient wymaga dokładnie
  2048 px, dopisz `magick … -resize 2048x` albo eksportuj większy i zmniejsz.
- Pełny rozmiar to **5196×3462** (więcej niż 5184×3456 z EXIF — darktable bierze cały użyteczny sensor).
- TIFF i PNG z `export_images` są zawsze **8-bitowe** (narzędzie wymusza `bpp=8`); do druku/dalszej
  obróbki użyj `darktable-cli` wprost: `darktable-cli RAW wyj.tif --hq true --core --configdir
  $D/cli16 --conf plugins/imageio/format/tiff/bpp=16` (sprawdzone: 5196×3462, 16 bit, 4 s).
- Eksport **nie filtruje ocen** — zdjęcie odrzucone (-1) też się wyeksportuje. Listę plików do
  eksportu zbuduj z ocen (`view_photos` albo odczyt `<xmp:Rating>` z sidecarów).
- Edycje są brane **wyłącznie z sidecarów XMP** (osobna, pusta biblioteka darktable-cli). Gdy zdjęcie
  ma kilka wersji (duplikaty), podaj `xmp_paths` w tej samej kolejności co `photo_ids`.

### Przepis 4 — żywa sesja darktable dla klasy B
```bash
# HOME/XDG_* jak w sekcji 3, wtyczka zainstalowana
nohup nice -n 19 timeout 900 xvfb-run -a darktable --configdir "$D/.config/darktable" \
  --cachedir "$D/.cache/darktable" /proj/raw > gui.log 2>&1 &
sleep 25        # import stylów aparatów i folderu trwa kilkanaście sekund
```
Sprawdzone: po 25 s `list_styles` (0,3 s, **534 style**, lista obcięta do 50 + „… and 484 more”),
`view_photos` (0,15 s, 3 zdjęcia z ocenami z przepisu 2), `get_contact_sheet` (4 s, obraz JPEG
w odpowiedzi), `rate_photos`, `tag_photo` (tag hierarchiczny `klient|wybor` utworzony), 
`set_photo_note` — wszystkie zmiany od razu zapisane w XMP. Identyfikatory zdjęć to ID biblioteki
z `view_photos` (`"1"`, `"2"`), nie ścieżki. Ostrzeżenie `ALSA … /dev/snd/seq failed` — nieszkodliwe.
Zatrzymanie: `kill` PID procesu `timeout` (z `ps -eo pid,cmd`), nigdy `pkill`.

### Przepis 5 — styl na serię i kontrola efektu
```json
apply_preset {"photo_ids": ["3"], "preset_name": "_l10n_darktable|_l10n_camera styles|Canon|EOS...|EOS 60D"}
```
Nazwa musi być dokładna (z `list_styles`; pliki stylów:
`/danaco-nexus/danaco-programs/grafika/darktable/program/app/usr/share/darktable/styles/darktable_<Marka>_<Model>.dtstyle`).
Sprawdzone: sidecar urósł z 1,6 KB do 10,2 KB (historia: `basecurve`, `colorbalancergb`, `sigmoid`,
`filmicrgb`, `exposure`…); po eksporcie nasycenie 43,3% zamiast 34,7%, jasność 70 zamiast 95.
Decyzja: styl stosuj do całej serii dopiero po akceptacji jednego zdjęcia testowego (eksport +
porównanie z podglądem). Lista stylów w odpowiedzi jest obcięta — szukaj nazwy w plikach `.dtstyle`.

### Przepis 6 — ta sama edycja na wielu zdjęciach bez ciemni
Darktable czyta edycję z XMP. Gdy fotograf przygotował jedno zdjęcie w GUI na swoim komputerze,
skopiuj jego sidecar jako wzorzec i podaj go w `xmp_paths` dla wszystkich zdjęć z tego samego ujęcia
(te same warunki światła). Zdjęcia z innym światłem wymagają innego wzorca — balans bieli i
ekspozycja w XMP są bezwzględne.

### Przepis 7 — typowe zlecenie „200 RAW-ów: selekcja i dostawa”
1. `extract_previews` (przepis 1) → przegląd podglądów (agent lub klient), lista ocen.
2. `apply_ratings_batch` → oceny w XMP (bez GUI).
3. Opcjonalnie: sesja z przepisu 4 → `get_contact_sheet {"filter": "rated"}` jako arkusz dla klienta,
   `tag_photo`, `set_photo_note`, styl z przepisu 5 na zdjęciu testowym.
4. Lista plików z oceną ≥ próg → `export_images` (przepis 3), partiami po kilkadziesiąt (≈ 3 s/RAW).
5. Kontrola jakości (sekcja 7), raport: ile wybrano, ile wyeksportowano, ile błędów (`.export_images.jsonl`).

## 5. Pułapki

- **Klasa C nie działa** na zwykłym darktable 5.6.1 — nie obiecuj klientowi korekt modułami przez MCP.
- **Brak sesji = 15–30 s czekania**, nie zawieszenie: most czeka na plik odpowiedzi (`list_styles`
  15 s, `view_photos`/`rate_photos` 30 s, `import_batch`/`apply_preset` 120 s), potem zwraca
  `… exceeded its 15s bridge timeout …` albo `darktable not running, or plugin not loaded`. Zewnętrzny
  `timeout` ustawiaj powyżej tych wartości.
- **Bez wtyczki** od razu: `darktable-mcp plugin not installed. Run: darktable-mcp install-plugin`.
- **`isError: false` przy każdym niepowodzeniu** — błędy są w treści tekstu. Wykrywaj wzorce:
  `Error:`, `Plugin error`, `not installed`, `not running`, `timeout`, `failed: [1-9]`, `errors: [1-9]`.
- **Polski interfejs**: `open_image_in_darkroom` zgłasza `Failed to enter darkroom … still in view
  'ciemnia'` — wtyczka porównuje nazwę widoku z angielską. Przy potrzebie tego narzędzia uruchamiaj
  darktable z `LANGUAGE=en LANG=C.UTF-8`.
- **`--http` bez tokenu** loguje `HTTP endpoint is UNAUTHENTICATED. Anyone who can reach it controls
  darktable and the local disk.` — zawsze `DTMCP_BEARER_TOKEN` i `127.0.0.1`; domyślny port 8787
  (używaj portu z puli zadania).
- **`install-plugin` bez izolacji** pisze do `~/.config/darktable` konta — współdzielone przez wszystkie
  sesje konta (na koncie admin wtyczka jest tam już od 28.09.2026).

## 6. Łączenie z innymi programami katalogu

- `darktable-cli` — eksport 16-bit, `--hq true`, `--style NAZWA` bez warstwy MCP.
- `rawtherapee-cli` — alternatywne wywołanie RAW z profilem `.pp3`, gdy potrzebna precyzyjna korekta
  bez GUI.
- `magick` — kontrola jakości eksportu (sekcja 7), dokładne wymiary, znak wodny, arkusz `montage`.
- `exiftool` — odczyt/zapis ocen i tagów w XMP poza darktable, weryfikacja metadanych dostawy.

## 7. Kontrola jakości wyniku

```bash
magick identify -format "%f %wx%h %[colorspace] %z-bit\n" eksport/*.jpg
for f in eksport/*.jpg; do
  magick "$f" -resize 1024x -colorspace gray -format "$f jasność=%[fx:mean*255] kontrast=%[fx:standard_deviation*255] " info:
  magick "$f" -resize 1024x -colorspace gray -threshold 99% -format "przepalone=%[fx:mean*100]%% " info:
  magick "$f" -resize 1024x -colorspace HSL -channel G -separate +channel -format "nasycenie=%[fx:mean*100]%%\n" info:
done
```
Progi orientacyjne: przepalone > 1% kadru — sprawdź światła; jasność poza 70–150 lub różnica > 20
względem podglądu z aparatu — sprawdź ekspozycję/styl; rozrzut jasności w serii z tego samego ujęcia
> 10 — niespójna seria. Wymiary i `sRGB` zgodne z zamówieniem. Na koniec porównanie wizualne:
`magick podglad.jpg eksport.jpg -resize 640x +append por.jpg`.

## 8. Licencja

darktable — GPL-3.0; darktable-mcp — **MIT** (`License: MIT` w `darktable_mcp-0.3.0.dist-info/METADATA`).
Licencje narzędzi nie dotyczą wyników — eksporty i XMP należą do właściciela zdjęć.
