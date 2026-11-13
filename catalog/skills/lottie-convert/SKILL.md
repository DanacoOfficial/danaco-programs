---
name: lottie-convert
description: "Konwertuje animacje Lottie (python-lottie 0.7.2) bez okna: Lottie JSON na GIF, WebP, PNG pojedynczej klatki, statyczny SVG, PDF, dotLottie i TGS, a także SVG znaku, dotLottie, Synfig, Krita i projekty After Effects na Lottie JSON; optymalizuje strukturę (--optimize), zmienia rozmiar renderu (--width, --height) i fps. Używaj zawsze, gdy pada: przekonwertuj Lottie na GIF albo WebP, wyciągnij klatkę animacji do PNG, zrób podgląd pliku Lottie, zamień SVG logo na Lottie, spakuj JSON do dotLottie, sprawdź wagę i zgodność pliku Lottie przed oddaniem. Animację kodem, wideo H.264 i naklejki Telegram robi python-lottie, edycję wizualną i animowany SVG glaxnimate, render w prawdziwym odtwarzaczu webowym anim-klatki, wiele animacji w jednym pliku lottie-pakuj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1141
  program: lottie-convert
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "python-lottie 0.7.2"
---

# lottie-convert

Konwerter z biblioteki python-lottie: format wejścia i wyjścia wynika z rozszerzenia (albo `-if`, `-of`).
Renderuje przez cairo na CPU, klatka po klatce w Pythonie — logo 400×100 px i 96 klatek to kilka sekund,
animacja 1080p z wieloma warstwami potrafi trwać minuty.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lottie-convert` → nakładka → `/danaco-nexus/danaco-programs/video/python-lottie/srodowisko/bin/lottie_convert.py` |
| wersja | `lottie-convert --version` → `python-lottie 0.7.2` |
| wejście | lottie (`.json`, `.tgs`), svg, dotlottie, sif (Synfig), tnz (OpenToonz), aep/aepx, kra, obrazy rastrowe, py |
| wyjście | lottie, tgs, html, svg, sif, png, pdf, ps, gif, webp, tiff, dotlottie, video |
| kod wyjścia | 0 sukces; 1 i ślad Pythona przy błędzie (np. `Unknown exporter`, `NameError: glaxnimate`) |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| animacja logo kodem, wideo H.264/WebM z alfą/ProRes, naklejka Telegram wyśrodkowana | `python-lottie` |
| edycja krzywych ruchu, animowany SVG, Lottie ↔ Rive | `glaxnimate` |
| klatki z prawdziwego odtwarzacza (Chromium) do odbioru | `anim-klatki` |
| wiele animacji w jednym `.lottie` z motywami | `lottie-pakuj` |
| szybki GIF z dużej animacji (silnik ThorVG) | `tvg-lottie2gif` |
| montaż, dźwięk, kodowanie wideo | `ffmpeg` |

## Opcje najczęściej potrzebne

| Opcja | Działanie |
|---|---|
| `--frame N` | numer klatki dla formatów jednoobrazowych (png, svg, pdf) |
| `--width W`, `--height H` | rozmiar renderu (ostro, bez skalowania rastra) |
| `--fps F` | zmiana fps wyniku |
| `--optimize {0,1,2}`, `-O` | upraszczanie struktury JSON |
| `--pretty`, `-p` | czytelny JSON (większy plik) |
| `--gif-skip-frames N`, `--webp-skip-frames N` | render co N-tej klatki (lżejszy podgląd) |
| `--webp-lossless`, `--webp-quality Q` | jakość WebP |
| `--dotlottie-author`, `--dotlottie-theme-color`, `--dotlottie-no-loop` | pola manifestu dotLottie |
| `-if FORMAT`, `-of FORMAT` | jawny format, gdy rozszerzenie nie wystarcza |

Pełna tabela formatów, pułapki i wierność renderu: `references/conversions-and-formats.md`.

## Przepisy

Przepisy używają `assets/logo-wejscie.json` (logo 406×104, 96 klatek, 60 fps).

### Klatka do PNG i statyczny SVG

```bash przepis
lottie-convert "$SKILL_DIR/assets/logo-wejscie.json" klatka.png --frame 48 > /dev/null 2>&1
python3 -c "import struct; d=open('klatka.png','rb').read(24); print('png %dx%d' % struct.unpack('>II', d[16:24]))"
lottie-convert "$SKILL_DIR/assets/logo-wejscie.json" klatka.svg --frame 95 > /dev/null 2>&1
grep -c '<svg' klatka.svg
# oczekiwane: png 406x104
# oczekiwane: 1
```

### Podgląd GIF i paczka dotLottie

```bash przepis
lottie-convert "$SKILL_DIR/assets/logo-wejscie.json" podglad.gif --gif-skip-frames 2 > /dev/null 2>&1
ffprobe -v error -show_entries stream=codec_name,width -of csv=p=0 podglad.gif
lottie-convert "$SKILL_DIR/assets/logo-wejscie.json" logo.lottie > /dev/null 2>&1
unzip -Z1 logo.lottie | sort
# oczekiwane: gif,406
# oczekiwane: animations/animation_0.json
# oczekiwane: manifest.json
```

GIF tej animacji waży ok. 160 kB, a JSON w gzip ok. 3,5 kB — na stronę zawsze JSON albo dotLottie, GIF tylko do poczty i komunikatorów.

### SVG znaku na Lottie

```bash przepis
cat > znak.svg <<'KONIEC'
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100" viewBox="0 0 200 100">
  <g id="sygnet"><circle cx="50" cy="50" r="40" fill="#2E7D4F"/></g>
  <g id="logotyp"><rect x="100" y="35" width="90" height="30" fill="#1E2A23"/></g>
</svg>
KONIEC
lottie-convert znak.svg znak.json > /dev/null 2>&1
jq -r '[.w, .h] | @tsv' znak.json
jq -r '[.. | objects | select(.ty? == "gr") | .nm] | join(",")' znak.json
# oczekiwane: 200	100
# oczekiwane: sygnet
```

Identyfikatory `<g id>` stają się nazwami grup — to uchwyty, po które sięga animacja kodem w `python-lottie`.
Tekst w SVG zamień na krzywe przed importem.

### Audyt wagi i zgodności z zaokrągleniem liczb

`scripts/kontrola-lottie.py` sprawdza funkcje nieobsługiwane przez część odtwarzaczy (wyrażenia, efekty,
merge paths, tekst, rastry), wagę przed i po gzip, a z `--zaokraglij N` zapisuje lżejszą kopię i porównuje
render przed/po na 3 klatkach.

```bash przepis
python3 "$SKILL_DIR/scripts/kontrola-lottie.py" "$SKILL_DIR/assets/logo-wejscie.json"
k=0; python3 "$SKILL_DIR/scripts/kontrola-lottie.py" "$SKILL_DIR/assets/logo-wejscie.json" --zaokraglij 1 -o lzejszy.json > wynik.txt || k=$?
tail -1 wynik.txt; echo "kod=$k"
# oczekiwane: OK     brak funkcji o ograniczonej obsłudze
# oczekiwane: ZA DUŻO – zwiększ liczbę miejsc
# oczekiwane: kod=1
```

Plik wzorcowy jest już zaokrąglony do 2 miejsc (z 32 666 B do 17 940 B, RMSE 0,14%); zaokrąglenie do 1 miejsca
zmienia render o ponad 1% i skrypt kończy się kodem 1 — wtedy zostań przy większej liczbie miejsc.
Kod 0: wszystko w normie, 1: zaokrąglenie zmieniło render, 2: renderer python-lottie nie obsługuje pliku (np. warstwy tekstowej) — odbiór wtedy przez `anim-klatki`.

### Pasek klatek, pętla i porównanie formatów

```bash przepis
# limit: 240
bash "$SKILL_DIR/scripts/podglad-lottie.sh" "$SKILL_DIR/assets/logo-wejscie.json" podglad 4
# oczekiwane: klatki 0–96 @ 60 fps = 1.60 s
# oczekiwane: pierwsza vs ostatnia klatka: RMSE
# oczekiwane: dotLottie:
```

Skrypt składa pasek klatek (`podglad/…-pasek.png`), mierzy RMSE pierwszej i ostatniej klatki (pętla bez szwu:
poniżej 1%), robi GIF i dotLottie i podaje wagę JSON w gzip. Czwarty argument `--web` dodaje porównanie
z odtwarzaczem webowym przez `anim-klatki`.

### Błędy, które trzeba rozpoznać

```bash przepis
k=0; lottie-convert "$SKILL_DIR/assets/logo-wejscie.json" x.xyz > /dev/null 2> e1.txt || k=$?; echo "rozszerzenie=$k"; tail -1 e1.txt
k=0; lottie-convert "$SKILL_DIR/assets/logo-wejscie.json" x.svg --svg-animated > /dev/null 2> e2.txt || k=$?; echo "svg-animowany=$k"
grep -o "name 'glaxnimate' is not defined" e2.txt
# oczekiwane: rozszerzenie=1
# oczekiwane: Unknown exporter
# oczekiwane: svg-animowany=1
# oczekiwane: name 'glaxnimate' is not defined
```

## Pułapki

- `lottie-convert x.json x.mp4` koduje MPEG-4 part 2 (`mpeg4`), którego przeglądarki nie odtwarzają, i renderuje o jedną klatkę za dużo — wideo rób przez `python-lottie`.
- `--svg-animated` nie działa (brak modułu glaxnimate w środowisku) — animowany SVG eksportuj aplikacją `glaxnimate`.
- `--optimize 2 --pretty` razem daje większy plik; do wagi zaokrąglenie liczb skryptem kontroli.
- Wyjście `.tgs` ma płótno 512×512, ale treść jest przy górnej krawędzi bez marginesu — naklejkę wyśrodkuj w `python-lottie`.
- Warstwa tekstowa w PNG kończy się `AttributeError: 'TextDocument' object has no attribute 'color'` — render w `anim-klatki`.
- Ostrzeżenia OpenCV i FFmpeg na stderr przy wideo są nieszkodliwe; oceniaj plik `ffprobe`.

## Pliki paczki

- `references/conversions-and-formats.md` — sięgnij przy doborze formatu i opcji, przy złym wyniku konwersji i przy porównaniu renderu z przeglądarką.
- `scripts/kontrola-lottie.py` — audyt zgodności i wagi pliku Lottie, z `--zaokraglij N -o PLIK` zapis lżejszej kopii z kontrolą renderu.
- `scripts/podglad-lottie.sh` — pasek klatek, test pętli, GIF, dotLottie i waga gzip; z `--web` porównanie z odtwarzaczem webowym.
- `assets/logo-wejscie.json` — wzorcowa animacja logo (96 klatek, 60 fps) do prób konwersji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lottie-convert` · danaco-id-1141 · plik `SKILL.md`
