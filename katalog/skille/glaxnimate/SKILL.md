---
name: glaxnimate
description: "Konwertuje i renderuje animację wektorową 2D bez okna (Glaxnimate 0.6.0, tryb wiersza poleceń aplikacji Qt): SVG, także animowany SMIL, na Lottie; Lottie na TGS (Telegram), Rive, statyczny SVG, Android Vector Drawable; render do MP4 H.264, sekwencji PNG z alfą i arkusza duszków dla gier. Używaj zawsze, gdy pada: zamień animowany SVG na Lottie, wyeksportuj animację do Rive albo AnimatedVectorDrawable dla Androida, wyrenderuj Lottie do wideo albo klatek PNG, zrób spritesheet do gry, naklejka Telegram z gotowej animacji. Eksport GIF, WebP i dotLottie kończy się w tej wersji błędem ochrony pamięci: GIF przez sekwencję PNG i gifski, dotLottie przez lottie-pakuj. Animację kodem robi python-lottie, konwersje i audyt wagi lottie-convert."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (bez ekranu, nakładka ustawia QT_QPA_PLATFORM=offscreen); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1136
  program: glaxnimate
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "0.6.0-git-565632c"
---

# glaxnimate

Edytor animacji wektorowej 2D z pełnym trybem wiersza poleceń: otwiera plik (SVG, SVG z animacją SMIL,
Lottie, TGS, Rive, natywny `.glaxnimate`) i zapisuje go w innym formacie albo renderuje klatki. Na serwerze
to najprostsza droga między formatami animacji wektorowej i jedyna, która importuje animację SMIL z SVG.
Projektowanie ruchu od zera to praca w oknie — agent konwertuje gotowe źródła.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `glaxnimate` → nakładka → rozpakowany AppImage `/danaco-nexus/danaco-programs/wideo/glaxnimate/program/AppRun.wrapped` |
| wersja | `glaxnimate --version` → `glaxnimate 0.6.0-git-565632c` |
| ekran | niepotrzebny: eksport i render działają bez `DISPLAY` |
| język | komunikaty i `--help` po polsku |
| szybkość | konwersja prostego pliku ok. 0,2 s; 120 klatek 512×512 do MP4 ok. 1 s; jeden wątek |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| animacja logo kodem, wideo z alfą (WebM, ProRes), naklejka z kontrolą wymagań Telegrama | `python-lottie` |
| GIF, WebP, PNG klatki, dotLottie z Lottie; audyt wagi i zgodności | `lottie-convert` |
| paczka dotLottie z jednej lub wielu animacji | `lottie-pakuj` |
| GIF z sekwencji PNG | `gifski` |
| wektoryzacja zdjęcia lub bitmapy | `potrace` (`--trace` działa tylko na bitmapach osadzonych w pliku) |
| animacja HTML albo React do wideo | `hyperframes`, `remotion` |

## Opcje

| Opcja | Działanie |
|---|---|
| `PLIK` (pozycyjny, pierwszy) | wejście |
| `--export`, `-o PLIK` | zapis do jednego pliku: formaty animacji, wideo, arkusz duszków |
| `--export-format`, `-f F` | `glaxnimate`, `lottie`, `tgs`, `rive`, `svg`, `avd`, `video`, `spritesheet` (format zwykle wynika z rozszerzenia) |
| `--render`, `-r PLIK` | sekwencja obrazów statycznych (`k.png` → `k000.png`, `k001.png`…) |
| `--render-format F` | png, jpg, svg, avif, jxl, webp, bmp (lista: `--render-format-list`) |
| `--frame N\|all` | jedna klatka albo wszystkie |
| `--export-format-list` | lista formatów eksportu |
| `--trace` | wektoryzacja bitmap osadzonych w pliku wejściowym |

Plik wejściowy stoi przed `--export`; `--export wejście.svg -o wyjście.json` kończy się komunikatem
„Musisz wskazać plik, do którego wyeksportować” i kodem 1.

## Przepisy

### Animowany SVG (SMIL) na Lottie

```bash przepis
glaxnimate "$SKILL_DIR/assets/smil-anim.svg" --export anim.json --export-format lottie
jq -c '[.fr, .ip, .op, .w, .h]' anim.json
jq '[.. | objects | select(.a? == 1)] | length' anim.json
# oczekiwane: [60,0,120,512,512]
# oczekiwane: 4
```

Animacje `<animate>` i `<animateTransform>` stają się kluczami Lottie (`"a":1`); import przyjmuje 60 fps.
Statyczny SVG daje Lottie z jedną klatką — ruch dodaje się wtedy kodem (`python-lottie`). Tekst zamieniany jest
na krzywe: wynik nie zależy od czcionek odbiorcy, ale napisu nie da się już edytować, a plik rośnie.

### Wideo MP4 do publikacji

```bash przepis
glaxnimate "$SKILL_DIR/assets/smil-anim.svg" -o anim.json
glaxnimate anim.json --export anim.mp4 --export-format video
ffprobe -v error -show_entries stream=codec_name,pix_fmt,width,height,nb_frames -of csv=p=0 anim.mp4
magick 'anim.mp4[0]' -format '%[pixel:p{5,5}]' info:
# oczekiwane: h264,512,512,yuv420p,120
# oczekiwane: srgb(0,0,0)
```

Przezroczyste tło w MP4 jest czarne. Inne tło: prostokąt w źródle albo złożenie sekwencji PNG na tle w `ffmpeg`;
alfa w wideo: `python-lottie`. Do MP4 używaj `--export`, nie `--render`: `--render x.mp4 --frame all` kończy się
kodem 0, ale zamiast filmu próbuje pisać `x000.mp4`, `x001.mp4`… — oceniaj plik, nie kod wyjścia.

### Sekwencja PNG z alfą i GIF przez gifski

```bash przepis
glaxnimate "$SKILL_DIR/assets/smil-anim.svg" -o anim.json
mkdir kl k30
glaxnimate anim.json --render kl/k.png --frame all
echo "klatek=$(ls kl | wc -l) kanaly=$(magick identify -format '%[channels]' kl/k000.png)"
i=0; for f in $(ls kl/k*.png | awk 'NR%2==1'); do cp "$f" k30/$(printf %03d $i).png; i=$((i+1)); done
gifski --quiet --fps 30 -W 512 -o anim.gif k30/*.png
exiftool -s -s -s -FrameCount -Duration anim.gif
# oczekiwane: klatek=120 kanaly=srgba
# oczekiwane: 60
# oczekiwane: 2.00 s
```

Do GIF bierz co drugą klatkę i 30 fps: opóźnienie klatki GIF zapisuje się w setnych sekundy, a przeglądarki
traktują opóźnienia poniżej 2 cs jak 10 cs — te same 120 klatek przy `--fps 60` dają 2,40 s zamiast 2,00 s.
Dla GIF wybieraj 25, 30 albo 50 fps.

### Naklejka TGS, Rive, Android Vector Drawable i statyczny SVG

```bash przepis
glaxnimate "$SKILL_DIR/assets/smil-anim.svg" -o anim.json
glaxnimate anim.json -o anim.tgs
zcat anim.tgs | jq -c '[.w, .h, .fr]'
glaxnimate anim.json -o anim.riv
glaxnimate anim.json -o anim.xml --export-format avd
glaxnimate anim.json -o klatka0.svg --export-format svg
grep -o '<animated-vector' anim.xml
test -s anim.riv && test -s klatka0.svg && echo riv-i-svg
# oczekiwane: [512,512,60]
# oczekiwane: <animated-vector
# oczekiwane: riv-i-svg
```

TGS nie jest sprawdzany pod kątem wymagań Telegrama (512×512, 30 lub 60 fps, do 3 s, do 64 KB, bez rastrów);
przy innym rozmiarze kadru eksport wypisuje `Error: Nieprawidłowa szerokość: 200, a powinna być 512`, ale mimo to
zapisuje plik i kończy się kodem 0 — czytaj stderr. Naklejkę z kontrolą
limitów i wyśrodkowaniem zrób w `python-lottie`. Własnego eksportu Rive glaxnimate nie odczytuje poprawnie
(render prawie pusty) — plik `.riv` sprawdź w odtwarzaczu Rive w przeglądarce albo oddaj z adnotacją
„niesprawdzony wizualnie”. Rive i AVD obsługują węższy zestaw funkcji niż Lottie.

### Arkusz duszków i klatka kontrolna

```bash przepis
glaxnimate "$SKILL_DIR/assets/smil-anim.svg" -o anim.json
glaxnimate anim.json --export sprite.png --export-format spritesheet
magick identify -format '%w %h\n' sprite.png
glaxnimate anim.json --render k.png --frame 60
magick identify -format '%w %h\n' k.png
# oczekiwane: 5632 5632
# oczekiwane: 512 512
```

120 klatek 512×512 daje teksturę 5632×5632 (siatka 11×11). Silniki gier ograniczają rozmiar tekstury (często
4096 albo 8192 px na bok) — przed eksportem zmniejsz fps animacji do 12–24 albo wymiary kompozycji.

### Formaty, które padają

```bash przepis
glaxnimate "$SKILL_DIR/assets/smil-anim.svg" -o anim.json
for f in gif webp lottie; do
  k=0; (timeout 30 glaxnimate anim.json -o "x.$f") > /dev/null 2>&1 || k=$?
  echo "$f kod=$k rozmiar=$(stat -c %s "x.$f" 2>/dev/null || echo brak)"
done
# oczekiwane: gif kod=139 rozmiar=0
# oczekiwane: webp kod=139 rozmiar=0
# oczekiwane: lottie kod=139 rozmiar=0
```

Eksport GIF, WebP i dotLottie (`.lottie`) kończy się błędem ochrony pamięci i plikiem 0 B. Obejścia: GIF —
przepis z gifski; WebP — `img2webp -loop 0 -d 33 -lossless k30/*.png -o anim.webp` (dla płaskich kolorów
bezstratny jest mniejszy od stratnego); dotLottie — `lottie-pakuj anim.json -o anim.lottie`. Po aktualizacji
programu sprawdź te formaty ponownie tym przepisem.

## Kryteria dobrego wyniku

| Kryterium | Jak sprawdzić |
|---|---|
| czas i klatkaż | `fr`, `ip`, `op` w JSON (`(op − ip) / fr` sekund) albo `ffprobe` na MP4 |
| zgodność z odtwarzaczami i waga | audyt `lottie-convert` (logo i ikona: JSON poniżej 30 KB, gzip poniżej 10 KB) |
| wierność | klatka glaxnimate i źródła do PNG, `magick compare -metric RMSE` poniżej 1% |
| pętla | `--frame 0` i `--frame op−1`, RMSE poniżej 1% dla pętli bez szwu |
| wideo | `ffprobe`: h264, yuv420p, liczba klatek = fps × czas |

## Pułapki

- Kod 0 nie oznacza pliku: przy pomylonym `--render` i `--export` sprawdzaj `ls -l` i `ffprobe`.
- Czarne tło w MP4 zamiast przezroczystości.
- Rozmyte krawędzie w PNG i arkuszu: render jest w rozmiarze kompozycji — zmień `w` i `h` w źródle, nie powiększaj PNG.
- Warstwy tekstowe (`ty:5`) w Lottie słabo działają w odtwarzaczach mobilnych i w Telegramie; po imporcie z SVG tekst jest już krzywymi.
- Segfault formatów GIF, WebP i dotLottie zostawia zrzut pamięci — nie próbuj ich „na wszelki wypadek”.

## Pliki paczki

- `assets/smil-anim.svg` — wzorcowy SVG 512×512 z animacją SMIL (promień koła i obrót kwadratu, 2 s) do prób konwersji i renderu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glaxnimate` · danaco-id-1136 · plik `SKILL.md`
