---
name: darktable-mcp
description: "Serwer MCP darktable-mcp 0.3.0 (stdio, 54 narzędzia) dla agenta pracującego na zdjęciach RAW: bez okna działają tylko wyciąganie osadzonych podglądów JPEG, oceny zapisywane wsadowo do sidecarów XMP i eksport przez darktable-cli z edycją z XMP. Używaj, gdy agent ma przez MCP zrobić selekcję i dostawę serii RAW: „wyciągnij podglądy z plików RAW”, „oceń zdjęcia i zapisz oceny w XMP”, „wyeksportuj wybrane RAW-y do JPEG”. Narzędzia biblioteki (tagi, notatki, style, arkusz) wymagają żywej sesji darktable z wtyczką Lua, a około 40 narzędzi edycji modułami wymaga łatanego darktable-agentic, którego na serwerze nie ma — nie obiecuj korekt modułami. Eksport wsadowy bez MCP, 16 bit i style robi darktable-cli, precyzyjną obróbkę RAW z profilem rawtherapee-cli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: serwer MCP po stdio (polecenie darktable-mcp) dla klienta MCP; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0958
  program: darktable-mcp
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "0.3.0 (darktable 5.6.1)"
---

# darktable-mcp — podglądy, oceny i eksport RAW przez MCP

Przez MCP zrobisz **selekcję i dostawę** serii RAW: podglądy do przeglądu, oceny w XMP, eksport
wybranych. Nie zrobisz precyzyjnej obróbki modułami — narzędzia ciemni wymagają łatanego darktable,
którego tu nie ma (audyt R3:15).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `darktable-mcp` (środowisko `/danaco-nexus/danaco-programs/graphics/darktable-mcp/srodowisko`) |
| wersje | darktable-mcp 0.3.0, darktable 5.6.1 (oficjalny, bez API `darktable.develop`) |
| transport | stdio (domyślnie); `--http` na `127.0.0.1:8787` |
| narzędzia | 54; bez sesji działają `extract_previews`, `apply_ratings_batch`, `export_images`, `import_from_camera` |
| izolacja | każde zadanie z własnym `HOME` i `XDG_*` — `~` konta jest zamknięty do zapisu |

| Zadanie | Program |
|---|---|
| podglądy, oceny w XMP, eksport serii przez agenta MCP | `darktable-mcp` |
| eksport wsadowy bez MCP, 16 bit, style | `darktable-cli` |
| tagi, notatki, arkusz, style w bibliotece | `darktable-mcp` z sesją (`references/session-and-library.md`) |
| obróbka RAW profilem `.pp3` | `rawtherapee-cli` |
| odczyt i zapis metadanych XMP poza darktable | `exiftool` |

## Przepisy

Klient `scripts/mcp-wywolaj.py KATALOG_DOMOWY NARZĘDZIE 'JSON'` uruchamia serwer z izolowanym `HOME`,
wykonuje `initialize`, wywołuje narzędzie i kończy się kodem 1, gdy w treści jest wzorzec błędu —
serwer zwraca `isError: false` także przy niepowodzeniu.

### Przepis 1. Serwer i lista narzędzi

```bash przepis
python3 "$SKILL_DIR/scripts/mcp-wywolaj.py" dom lista
# oczekiwane: narzędzi: 54
```

### Przepis 2. Oceny wsadowo do XMP bez okna

```bash przepis
mkdir raw
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm raw/IMG_0001.dng > /dev/null
cp raw/IMG_0001.dng raw/IMG_0002.dng
python3 "$SKILL_DIR/scripts/mcp-wywolaj.py" dom apply_ratings_batch \
  "{\"source_dir\": \"$PWD/raw\", \"ratings\": {\"IMG_0001\": 5, \"IMG_0002\": -1}}"
grep -h -o '<xmp:Rating>[^<]*' raw/IMG_0001.dng.xmp raw/IMG_0002.dng.xmp
# oczekiwane: applied: 2, errors: 0
# oczekiwane: <xmp:Rating>5
# oczekiwane: <xmp:Rating>-1
```

Klucze to **rdzeń nazwy RAW** (`IMG_0001`, nie `IMG_0001.jpg`); dziennik `ratings.jsonl` powstaje obok.
`force: true` nadpisuje cały sidecar razem z historią edycji — tylko na wyraźne polecenie. darktable
uruchomiony później wczytuje te oceny przy imporcie.

### Przepis 3. Eksport do dostawy

```bash przepis
mkdir raw
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm raw/IMG_0001.dng > /dev/null
OMP_NUM_THREADS=4 nice -n 10 python3 "$SKILL_DIR/scripts/mcp-wywolaj.py" dom export_images \
  "{\"photo_ids\": [\"$PWD/raw/IMG_0001.dng\"], \"output_path\": \"$PWD/eksport\", \"format\": \"jpeg\", \"quality\": 90, \"max_width\": 400}"
vipsheader eksport/IMG_0001.jpg
# oczekiwane: exported: 1, failed: 0
# oczekiwane: eksport/IMG_0001.jpg: 400x266
```

- `output_path` to katalog; plik zachowuje nazwę RAW.
- Edycje pochodzą **wyłącznie z sidecarów XMP** (osobna, pusta biblioteka darktable-cli); kilka wersji
  zdjęcia — `xmp_paths` w kolejności `photo_ids`.
- Eksport **nie filtruje ocen** — listę plików zbuduj z `<xmp:Rating>`.
- `max_width` bywa zaokrąglone w dół (2048 → 2047 na CR2); TIFF i PNG z narzędzia są zawsze 8-bit —
  16 bit robi `darktable-cli … --conf plugins/imageio/format/tiff/bpp=16`.
- Czas: ok. 2,7 s na RAW 18 Mpx.

### Przepis 4. Podglądy: RAW bez osadzonego JPEG

```bash przepis
mkdir raw
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm raw/IMG_0001.dng > /dev/null
kod=0; python3 "$SKILL_DIR/scripts/mcp-wywolaj.py" dom extract_previews \
  "{\"source_dir\": \"$PWD/raw\", \"output_dir\": \"$PWD/podglady\", \"max_dim\": 512}" > wynik.txt || kod=$?
grep -o 'extracted: 0, skipped: 0, errors: 1' wynik.txt; echo "kod=$kod"
jq -r .error podglady/.extract_previews.jsonl
# oczekiwane: extracted: 0, skipped: 0, errors: 1
# oczekiwane: kod=1
# oczekiwane: LibRawNoThumbnailError
```

`extract_previews` wyciąga JPEG osadzony przez aparat (na CR2: 3 pliki 1024×683 w 0,67 s, ponowne
wywołanie pomija gotowe). DNG z konwertera albo generatora nie ma podglądu — wtedy wywołaj RAW
eksportem (przepis 3). Szczegóły i EXIF każdego pliku: `.extract_previews.jsonl` w katalogu wyjściowym.

### Przepis 5. Narzędzie biblioteki bez sesji

```bash przepis
kod=0; timeout 120 python3 "$SKILL_DIR/scripts/mcp-wywolaj.py" dom list_styles '{}' > wynik.txt || kod=$?
cat wynik.txt; echo "kod=$kod"
# oczekiwane: darktable-mcp plugin not installed
# oczekiwane: kod=1
```

Z zainstalowaną wtyczką, ale bez działającej sesji, odpowiedź przychodzi dopiero po 15–120 s
(`darktable not running, or plugin not loaded`). Sesję opisuje `references/session-and-library.md`.

## Zlecenie „200 RAW-ów: selekcja i dostawa”

1. `extract_previews` → przegląd podglądów, lista ocen.
2. `apply_ratings_batch` → oceny w XMP.
3. Lista plików z oceną ≥ próg (z `<xmp:Rating>`) → `export_images` partiami po kilkadziesiąt.
4. Kontrola: wymiary i sRGB (`magick identify -format "%f %wx%h %[colorspace]\n" eksport/*.jpg`),
   przepalone piksele, jasność względem podglądu; raport z `.export_images.jsonl`.

Eksport bez edycji jest spokojniejszy niż JPEG z aparatu (na CR2 nasycenie 34,7% wobec 35,2% i
płaskszy kontrast) — klient porównujący z podglądem może uznać go za wyblakły; uprzedź albo zastosuj
zaakceptowany styl w XMP.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Plugin error: … requires patched darktable` | narzędzie klasy ciemni | styl, XMP, `rawtherapee-cli` |
| `plugin not installed` | brak wtyczki Lua | `darktable-mcp install-plugin` w izolowanym `HOME` |
| odpowiedź po 15–120 s | brak sesji darktable | sesja `xvfb-run` albo narzędzia klasy plików |
| `isError: false` przy błędzie | właściwość serwera | szukaj `Error:`, `errors: [1-9]`, `failed: [1-9]` |
| `LibRawNoThumbnailError` | RAW bez osadzonego JPEG | eksport zamiast podglądu |
| `no raw file found for stem` | klucz oceny z rozszerzeniem | rdzeń nazwy pliku |
| wtyczka i baza w `~` | brak izolacji | `HOME` i `XDG_*` zadania |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/mcp-wywolaj.py` | każde wywołanie narzędzia z powłoki lub skryptu z izolowanym `HOME` i wykrywaniem błędów |
| `scripts/dng-z-obrazu.py` | próbny DNG z mozaiką Bayera z obrazu PPM do testu potoku bez prawdziwego RAW |
| `references/session-and-library.md` | tagi, notatki, style, arkusz kontaktowy — sesja darktable z wtyczką Lua i podział narzędzi na klasy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `darktable-mcp` · danaco-id-0958 · plik `SKILL.md`
