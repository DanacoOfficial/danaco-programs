---
name: darktable
description: "Uruchamia darktable 5.6.1 z oknem — bibliotekę zdjęć i niedestrukcyjne wywoływanie RAW — na serwerze bez monitora na wirtualnym ekranie (xvfb-run): import katalogu do biblioteki, oceny, znaczniki i notatki zapisywane w XMP, skrypty Lua uruchamiane przy starcie (luarc), zrzut okna do kontroli oraz sesja dla serwera darktable-mcp. Używaj zawsze, gdy zadanie wymaga biblioteki darktable (kolekcje, oceny, tagi w sidecarach XMP), automatyzacji przez API Lua darktable, sesji z wtyczką dla darktable-mcp albo podglądu interfejsu, także gdy pada „oceń i otaguj zdjęcia w darktable”, „zaimportuj sesję do biblioteki”, „skrypt Lua dla darktable”. Sam eksport RAW do JPEG lub TIFF bez okna robi darktable-cli, a wsad z profilem .pp3 rawtherapee-cli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie na wirtualnym ekranie (xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0956
  program: darktable
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "5.6.1"
---

# darktable

Program z interfejsem graficznym (GTK). Na serwerze nie ma monitora, więc uruchamiasz go na
wirtualnym ekranie `xvfb-run` i sterujesz nim skryptem Lua wczytywanym przy starcie (`luarc`
w katalogu konfiguracji) albo przez `darktable-mcp`. Interfejs jest po polsku.

## Kiedy `darktable`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| eksport RAW do JPEG, TIFF, WebP bez okna | `darktable-cli` |
| biblioteka: import, oceny, znaczniki, notatki w XMP | `darktable` + skrypt Lua (ten skill) |
| agent oceniający i eksportujący przez narzędzia MCP | `darktable-mcp` z sesją `darktable` |
| wsad z profilem tekstowym `.pp3` | `rawtherapee-cli` |
| oceny w XMP bez uruchamiania darktable | `exiftool -XMP:Rating=4` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `darktable` → `grafika/darktable/program/app/AppRun` (AppImage rozpakowany) |
| wersja | `darktable --version` → `darktable 5.6.1 [linux]`, Lua API 9.7.0 |
| ekran | `xvfb-run -a` (wolny numer ekranu); `-s "-screen 0 1280x800x24"` dla zrzutów |
| konfiguracja | zawsze `--configdir` i `--cachedir` w `$TMPDIR` albo w projekcie; `~` jest tylko do konfiguracji konta |
| start | około 3–10 s; pierwszy start z nowym katalogiem importuje 534 style i pokazuje kreator „Witaj w darktable” |

```bash
xvfb-run -a darktable --configdir KONF --cachedir KONF/cache [-d lua] [ZDJĘCIE | KATALOG]
```

Opcje silnika: `--conf klucz=wartość` (tylko na tę sesję), `--library PLIK` albo `:memory:`,
`-d lua` (komunikaty i błędy Lua w logu), `--luacmd 'polecenie Lua'`.

## Zasady

1. **Program nie kończy się sam.** `dt.control.quit()` wywołane w `luarc` przy starcie nie zamyka
   okna (sprawdzone). Sesję kończ z zewnątrz: `scripts/sesja-lua.sh` czeka na plik wyniku
   zapisany przez skrypt Lua i zabija całą grupę procesów (`setsid`, `kill -- -PID`).
2. **Plik wyniku zapisuj atomowo** (`plik.tmp`, potem `os.rename`), bo skrypt sesji przerywa
   program, gdy tylko plik się pojawi.
3. **Błędy Lua widać tylko z `-d lua`**, w logu jako `LUA ERROR : …`. Przykład z tej wersji:
   `field "write_sidecar" not found for type dt_lua_image_t` — metody nie ma; XMP zapisuje się
   samo po zmianie oceny lub znacznika.
4. **Jedna sesja na katalog konfiguracji.** Pliki `library.db.lock` i `data.db.lock` blokują drugi
   proces (także `darktable-cli`) z tym samym `--configdir`. Po zabiciu programu blokada zostaje,
   ale zawiera PID martwego procesu i nie przeszkadza w następnym starcie.
5. **Import zostawia pliki `.xmp` obok zdjęć** (domyślna ocena 1). Gdy katalog klienta ma zostać
   nietknięty, pracuj na kopii.
6. **Komunikat `ALSA … /dev/snd/seq failed`** jest nieszkodliwy. Mostek dostępności `atk-bridge`
   przy kilku sesjach naraz kończył program błędem ochrony pamięci, więc skrypt sesji wyłącza go
   (`NO_AT_BRIDGE=1`).
7. **Program sporadycznie pada przy starcie** (`Segmentation fault` w logu, tuż po imporcie XMP;
   w próbie 6 sesji naraz 1 na 12). `scripts/sesja-lua.sh` ponawia wtedy start jeden raz i pisze
   `darktable padł przy starcie (Segmentation fault), ponowna próba`; przed ponowieniem usuwa bazę
   przerwanej sesji i tylko te pliki XMP, które ona utworzyła (bez tego druga próba bywa tak samo zła).
8. **`darktable --version` kończy się kodem 1**, choć wypisuje wersję — w skryptach z `set -e`
   dopisz `|| true` i sprawdzaj treść, nie kod.

## Przepisy

Przepisy tworzą próbne pliki DNG z mozaiką Bayera (`scripts/dng-z-obrazu.py`), bo zasoby serwera
nie zawierają plików RAW.

### 1. Wersja i obsługa Lua

```bash przepis
darktable --version > wersja.txt || echo "kod wyjscia --version: $?"
head -n 1 wersja.txt
darktable --help > pomoc.txt 2>&1 || true
grep -E '^--(configdir|cachedir|library|luacmd)' pomoc.txt
# oczekiwane: kod wyjscia --version: 1
# oczekiwane: darktable 5.6.1
# oczekiwane: --configdir DIR
# oczekiwane: --luacmd
```

### 2. Import katalogu i spis biblioteki przez Lua

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
mkdir -p sesja
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm sesja/a.dng >/dev/null
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm sesja/b.dng --ev -2 >/dev/null
DT_WYNIK="$PWD/spis.txt" bash "$SKILL_DIR/scripts/sesja-lua.sh" konf "$SKILL_DIR/assets/spis-biblioteki.lua" spis.txt 240 "$PWD/sesja"
cat spis.txt
python3 -c "import sqlite3; print('w bazie:', sqlite3.connect('konf/library.db').execute('select count(*) from images').fetchone()[0])"
# oczekiwane: sesja zakonczona
# oczekiwane: zdjecia 2
# oczekiwane: a.dng 640x426 ocena 1
# oczekiwane: w bazie: 2
# limit: 300
```

### 3. Oceny i znacznik hierarchiczny zapisane w XMP

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
mkdir -p sesja
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm sesja/a.dng >/dev/null
DT_OCENA=4 DT_TAG='klient|wybor' DT_WYNIK="$PWD/oceny.txt" \
  bash "$SKILL_DIR/scripts/sesja-lua.sh" konf "$SKILL_DIR/assets/ocen-i-otaguj.lua" oceny.txt 240 "$PWD/sesja"
cat oceny.txt
sleep 1
grep -o 'xmp:Rating="[0-9]"\|klient|wybor' sesja/a.dng.xmp | sort -u
# oczekiwane: a.dng ocena 4 tag klient|wybor
# oczekiwane: xmp:Rating="4"
# oczekiwane: klient|wybor
# limit: 300
```

Oceny i znaczniki z XMP odczyta potem `darktable-cli`, `darktable-mcp` albo `exiftool -XMP:Rating`.

### 4. Zrzut okna do kontroli

```bash przepis
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
mkdir -p sesja
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm sesja/a.dng >/dev/null
bash "$SKILL_DIR/scripts/zrzut-okna.sh" konf okno.png 20 "$PWD/sesja"
magick okno.png -resize 640x -format 'srednia %[fx:round(mean*255)]\n' info:
# oczekiwane: zrzut 1280x800
# oczekiwane: srednia
# limit: 300
```

Zrzut pokazuje stół podświetlany z miniaturami; przy pierwszym starcie zasłania go kreator
„Witaj w darktable”. Obejrzyj plik narzędziem do odczytu obrazów, zanim uznasz sesję za gotową.

## Sesja dla darktable-mcp

`darktable-mcp install-plugin` zapisuje wtyczkę Lua do `$HOME/.config/darktable/lua` — uruchamiaj
ją z tymczasowym `HOME` i tym samym katalogiem jako `--configdir`, potem
`nohup timeout 900 xvfb-run -a darktable --configdir "$HOME/.config/darktable" … &` i odczekaj
około 25 s. Szczegóły narzędzi: skill `darktable-mcp`.

## Pliki paczki

- `scripts/sesja-lua.sh` — sesja na wirtualnym ekranie z własnym `luarc`, zakończona po zapisaniu
  pliku wyniku; podstawa każdej automatyzacji przez Lua.
- `scripts/zrzut-okna.sh` — zrzut ekranu okna; do kontroli wizualnej sesji.
- `scripts/dng-z-obrazu.py` — próbny DNG z obrazu PPM; do przepisów i testów bez prawdziwego RAW.
- `assets/spis-biblioteki.lua` — wzór skryptu odczytu biblioteki (wersja, liczba zdjęć, wymiary, oceny).
- `assets/ocen-i-otaguj.lua` — wzór skryptu zmieniającego oceny i znaczniki (zapis do XMP).

## Powiązane programy

`darktable-cli` (eksport bez okna), `darktable-mcp` (narzędzia MCP), `rawtherapee-cli`, `exiftool`
(XMP bez darktable), `magick` (zrzut, kontrola).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `darktable` · danaco-id-0956 · plik `SKILL.md`
