---
name: glaxnimate
description: "glaxnimate — konwerter i renderer animacji wektorowej 2D bez interfejsu (tryb wiersza poleceń aplikacji Qt): SVG (także animowany SMIL) → Lottie, Lottie ↔ Rive/TGS (naklejka Telegramu)/SVG/Android Vector Drawable, render do MP4, sekwencji PNG i arkusza duszków. Sięgaj po ten skill przy „zamień SVG na animację Lottie\", „naklejka Telegramu z animacji\", „wyrenderuj animację Lottie do wideo/klatek\", „spritesheet do gry\". WAŻNE: eksport do GIF, WebP i dotLottie w tej wersji (0.6.0-git) segfaultuje — obejścia w sekcji 5 (sekwencja PNG + gifski/img2webp, `lottie-pakuj`)."
license: glaxnimate — licencja GNU GPL wersji 3. Kopiowanie/uruchamianie bez ograniczeń; dystrybucja zmodyfikowanej wersji wymaga zachowania GPL v3.
---

# glaxnimate — konwersja i render animacji wektorowej bez okna

## 1. Do czego służy i kiedy sięgać

`glaxnimate` to edytor animacji wektorowej 2D (Qt) z pełnym trybem wiersza poleceń: otwiera plik
(SVG, animowany SVG/SMIL, Lottie, TGS, Rive, natywny `.glaxnimate`) i zapisuje go w innym formacie
albo renderuje klatki. Na serwerze to **najprostsza droga między formatami animacji wektorowej** i
jedyna, która importuje animację SMIL z SVG.

**Podział pracy z sąsiednimi skillami:**

| Zadanie | Narzędzie |
|---|---|
| konwersja formatów (SVG/SMIL → Lottie, Lottie → TGS/Rive/AVD/SVG), spritesheet, szybkie MP4 | **glaxnimate** |
| animowanie logo kodem, audyt i odchudzanie Lottie, naklejka TGS z kontrolą wymagań, WebM/ProRes z alfą | `lottie-narzedzia` (python-lottie) |
| paczka dotLottie z jednej lub wielu animacji | `lottie-pakuj` |
| wektoryzacja zdjęcia/bitmapy | `potrace`/`vtracer` (`--trace` glaxnimate działa tylko na bitmapach osadzonych w pliku) |
| animacja HTML / wideo z kodu | `hyperframes`, `remotion` |

**Kiedy NIE używać:** do projektowania ruchu od zera (to edytor GUI; agent tylko konwertuje gotowe
źródła), do bezpośredniego eksportu GIF/WebP/dotLottie (segfault – sekcja 5).

## 2. Uruchamianie na serwerze Nexusa

```
glaxnimate --version          # glaxnimate 0.6.0-git-565632c
```
`/danaco-nexus/danaco-programs/bin/glaxnimate` → rozpakowany AppImage (`/danaco-nexus/danaco-programs/wideo/glaxnimate/program/AppRun.wrapped`
– ta ścieżka pojawia się w komunikatach `Usage:`). Eksport i render działają **bez** `xvfb-run`
(sprawdzone 02.10.2026: SVG→Lottie, TGS, MP4, sekwencja PNG – wszystko bez `DISPLAY`). `xvfb-run -a`
nie szkodzi i bywa bezpieczniejszy przy plikach z tekstem/czcionkami. Jeden wątek CPU, offline; konwersja
prostego pliku ~0,17 s, render 120 klatek 512×512 do PNG 0,75 s.

**Kolejność argumentów:** plik wejściowy pozycyjny **przed** `--export`. `--export` i `-o` to ta sama
opcja – `--export wejście.svg -o wyjście.json` kończy się „Musisz wskazać plik, do którego wyeksportować”.

## 3. Wiedza potrzebna do dobrej roboty

**Lottie w pigułce.** JSON z polami `fr` (klatki/s), `ip`/`op` (pierwsza/ostatnia klatka), `w`/`h`,
`layers`. Warstwa `ty:4` to kształty (najlepiej obsługiwane wszędzie), `ty:2` obraz rastrowy (ciężki,
psuje skalowanie), `ty:5` tekst (słabo obsługiwany przez odtwarzacze mobilne i Telegram). Parametr
animowany ma `"a":1` i listę kluczy `k`. Czas trwania = `(op − ip) / fr`.

**Co glaxnimate robi przy imporcie SVG (sprawdzone 02.10.2026):**
- animacje SMIL (`<animate>`, `<animateTransform>`) zamienia na klucze Lottie – SVG z animowanym
  promieniem koła i obrotem kwadratu (dur 2 s) dał `fr 60, ip 0, op 120`, 4 parametry animowane;
- **tekst zamienia na krzywe** (`<text>` → warstwa `ty:4`, brak tablicy `chars`) – wynik nie zależy od
  czcionek odbiorcy, ale napisu nie da się już edytować jako tekstu, a plik rośnie (napis „Danaco”
  40 px → 10,6 KB JSON). Przy długich napisach zrób z nich osobną warstwę lub grafikę;
- domyślnie przyjmuje 60 fps. Telegram akceptuje 30 lub 60, odtwarzacze web dowolne – 30 fps daje
  połowę kluczy przy wypalaniu do wideo/GIF i zwykle niezauważalną różnicę dla prostych ruchów.

**Kryteria dobrego wyniku konwersji:**

| Kryterium | Jak sprawdzić | Próg |
|---|---|---|
| zgodność z odtwarzaczami | `python3 …/lottie-narzedzia/scripts/kontrola-lottie.py plik.json` | „OK brak funkcji o ograniczonej obsłudze” |
| waga | rozmiar JSON i gzip (to samo narzędzie) | logo/ikona: JSON < 30 KB, gzip < 10 KB |
| wierność | klatka z glaxnimate vs źródło (render PNG obu, `magick compare -metric RMSE`) | < 1 % |
| czas | `fr`, `ip`, `op` w JSON albo `ffprobe` na MP4 | zgodny ze zleceniem |
| pętla | klatka 0 vs ostatnia (`--frame 0`, `--frame op−1`) | RMSE < 1 % dla pętli bez szwu |

Sprawdzone 02.10.2026 na wyniku z SMIL: `kontrola-lottie.py` → `512×512 | 60 fps | klatki 0–120
(2.00 s)`, `rozmiar: 2687 B, gzip -9: 810 B`, `OK brak funkcji o ograniczonej obsłudze`.

## 4. Przegląd opcji

| Opcja | Działanie |
|---|---|
| `PLIK` (pozycyjny) | wejście |
| `--export, -o <PLIK>` | zapis do **jednego** pliku (formaty animacji, wideo, spritesheet) |
| `--export-format, -f <F>` | `glaxnimate`, `lottie`, `tgs`, `rive`, `svg`, `avd`, `video`, `spritesheet` (oraz `gif`, `webp`, `dotlottie` – segfault) |
| `--render, -r <PLIK>` | **sekwencja klatek** jako osobne obrazy statyczne (`k.png` → `k000.png`, `k001.png`…) |
| `--render-format <F>` | png, jpg, svg, avif, jxl, webp (statyczny), bmp… – `--render-format-list` |
| `--frame <N\|all>` | jedna klatka albo wszystkie |
| `--trace` | wektoryzuje bitmapy osadzone w pliku wejściowym (na czystym wektorze bez efektu) |

## 5. Przepisy (sprawdzone na serwerze)

**5.1 SVG / animowany SVG → Lottie**
```bash
glaxnimate anim.svg --export anim.json --export-format lottie
python3 -c "import json;d=json.load(open('anim.json'));print(d['fr'],d['ip'],d['op'],d['w'],d['h'])"
```
Statyczny SVG daje Lottie z jedną klatką bazową (animację trzeba dodać – `lottie-narzedzia`,
`animuj-logo.py`). SVG z SMIL daje gotową animację.

**5.2 Lottie → naklejka Telegramu (TGS)**
```bash
glaxnimate anim.json --export anim.tgs --export-format tgs        # 388 B, gzip Lottie
python-lottie /danaco-nexus/danaco-programs/katalog/skille/lottie-narzedzia/scripts/naklejka-tgs.py anim.json nakl.tgs
```
glaxnimate sam niczego nie sprawdza. Wymagania naklejki animowanej (512×512, 30 lub 60 fps, ≤ 3 s,
≤ 64 KB, bez rastrów i wyrażeń) sprawdza i wymusza `naklejka-tgs.py` (próba: `nakl.tgs: 864 B, 512×512,
60 fps, 2.00 s, skala 0.880 – OK – spełnia wymagania naklejki`). Do naklejek używaj więc glaxnimate do
konwersji formatu wejścia, a ostatni krok rób skryptem z kontrolą.

**5.3 Lottie → Rive, SVG (pierwsza klatka), Android Vector Drawable**
```bash
glaxnimate anim.json --export anim.riv --export-format rive
glaxnimate anim.json --export klatka0.svg --export-format svg   # stan klatki 0 jako statyczny wektor
glaxnimate anim.json --export anim.xml --export-format avd      # AnimatedVectorDrawable dla Androida
```
Rive i AVD obsługują węższy zestaw funkcji niż Lottie (AVD: brak masek z efektami, ograniczone
gradienty). **Własnego eksportu Rive glaxnimate nie odczytuje poprawnie** (sprawdzone 02.10.2026:
`anim.riv` → `--render` daje prawie pusty obraz, RMSE 22–40 % wobec Lottie; ponowny eksport do Lottie
ma `op -1`). Kontroli `.riv` nie rób więc tym programem – sprawdź plik w odtwarzaczu Rive (runtime
web `@rive-app/canvas` w przeglądarce przez `playwright`) albo oddaj z adnotacją „niesprawdzony
wizualnie”. Plik Rive z glaxnimate traktuj jako punkt startu do dopracowania w edytorze Rive.

**5.4 Wideo MP4 – `--export`, nie `--render`**
```bash
glaxnimate anim.json --export anim.mp4 --export-format video
ffprobe -v error -show_entries stream=codec_name,pix_fmt,width,height,nb_frames,r_frame_rate -of compact anim.mp4
# stream|codec_name=h264|width=512|height=512|pix_fmt=yuv420p|r_frame_rate=60/1|nb_frames=120
```
Wynik od razu nadaje się do publikacji (h264, yuv420p). Przezroczyste tło staje się **czarne**
(sprawdzone: piksel tła `srgb(0,0,0)`). Potrzebne inne tło → dodaj prostokąt w źródle albo złóż sekwencję
PNG na tle w ffmpeg; potrzebna alfa → WebM VP9/ProRes 4444 przez `lottie-do-wideo.py` (`lottie-narzedzia`).

Pułapka: `--render anim.mp4 --render-format video --frame all` kończy się **kodem 0**, ale tworzy próby
zapisu `anim000.mp4`, `anim001.mp4`… i 180 komunikatów `Nie można zapisać` – kod wyjścia nie wystarcza,
sprawdzaj plik.

**5.5 Sekwencja PNG z alfą**
```bash
mkdir kl && glaxnimate anim.json --render kl/k.png --frame all     # 120 plików k000…k119.png, RGBA
```
Uwaga na limit plików w środowiskach z limitem wyników (np. `run_program` – 40 plików): renderuj do
katalogu i oddawaj archiwum albo wideo.

**5.6 GIF – obejście segfaultu, z poprawnym klatkażem**
```bash
mkdir k30; i=0; for f in $(ls kl/k*.png | awk 'NR%2==1'); do cp "$f" k30/$(printf %03d $i).png; i=$((i+1)); done
gifski --fps 30 -W 512 -o anim.gif k30/*.png
exiftool -s -s -s -FrameCount -Duration anim.gif        # 60 / 2.00 s
```
**Dlaczego 30, a nie 60 fps:** opóźnienie klatki GIF zapisuje się w setnych sekundy, a przeglądarki
traktują opóźnienia < 2 cs jako 10 cs. Pomiar 02.10.2026: te same 120 klatek przez `gifski --fps 60` →
GIF trwa **2,40 s zamiast 2,00 s** i waży 212 KB; co druga klatka przy `--fps 30` → **2,00 s, 103 KB**.
Dla GIF wybieraj 25, 30 albo 50 fps (dzielniki 100 cs).

**5.7 Animowany WebP**
```bash
img2webp -loop 0 -d 33 -lossless k30/*.png -o anim.webp      # -d = ms na klatkę (33 ≈ 30 fps)
```
Dla płaskich kolorów wektorowych **bezstratny wygrywa** (pomiar 02.10.2026, 60 klatek 512×512:
`-lossless` 179 KB, `-mixed` 260 KB, `-lossy -q 80` 291 KB). Stratny ma sens dopiero przy gradientach
i fakturach.

**5.8 dotLottie**
```bash
lottie-pakuj anim.json -o anim.lottie      # zip: manifest.json + a/anim.json, 1103 B
```

**5.9 Arkusz duszków do silnika gier**
```bash
glaxnimate anim.json --export sprite.png --export-format spritesheet
magick identify sprite.png
```
Animacja 200×200, 180 klatek → 2800×2600 (siatka 14×13, dwa pola puste). Dla silników gier zwykle
lepiej zmniejszyć liczbę klatek do 12–24 fps przed eksportem (mniejsza tekstura); silniki ograniczają
rozmiar tekstury (często 4096 lub 8192 px na bok) – sprawdź wymiar przed oddaniem.

**5.10 Klatka kontrolna i porównanie**
```bash
glaxnimate anim.json --render k.png --frame 60
glaxnimate anim.json --export-format-list ; glaxnimate anim.json --render-format-list
```

## 6. Mapa sprawności formatów (stan 02.10.2026, wersja 0.6.0-git)

| Format | Wynik | Obejście |
|---|---|---|
| `lottie`, `tgs`, `rive`, `svg`, `avd`, `video`, `spritesheet`, `--render` PNG | działa | – |
| `gif` | **segfault, kod 139** (ponownie potwierdzone 02.10.2026) | 5.6 |
| `webp` | **segfault, kod 139** | 5.7 |
| `dotlottie` | **segfault, kod 139** | 5.8 |

Segfault zostawia zrzut pamięci i plik 0 B – nie próbuj tych formatów „na wszelki wypadek”. Po
aktualizacji programu sprawdź je ponownie jednym poleceniem z `timeout 30`.

## 7. Typowe błędy i jak je rozpoznać

- **Plik 0 B lub brak pliku przy kodzie 0** – pomylone `--render` z `--export` (5.4). Sprawdzaj
  `ls -l` i `ffprobe`, nie tylko kod wyjścia.
- **Animacja trwa za długo/za krótko** – GIF z 60 fps (5.6) albo `op` źle przeliczone przy zmianie fps.
- **Czarne tło w MP4** – brak alfy w h264 (5.4).
- **Rozmyte krawędzie w spritesheecie/PNG** – render w rozmiarze kompozycji; do większych wymiarów
  zmień `w`/`h` w źródle (wektor skaluje się bez strat), nie powiększaj PNG.
- **Naklejka odrzucona przez Telegram** – nie 512×512, > 3 s, > 64 KB albo raster/tekst w środku;
  przepuść przez `naklejka-tgs.py` (5.2).
- **Różnice po konwersji do Rive/AVD** – niepełne odwzorowanie efektów; porównanie klatek z 5.3.

## 8. Łączenie z innymi programami i weryfikacja

- **Logo statyczne → animacja na stronę:** `inkscape` (krzywe) → `lottie-narzedzia/animuj-logo.py` →
  `kontrola-lottie.py` → (opcjonalnie) glaxnimate do Rive/AVD dla aplikacji mobilnych.
- **Animowany SVG od projektanta → Lottie dla aplikacji:** 5.1 → `kontrola-lottie.py` → `lottie-pakuj`.
- **Naklejki Telegramu:** 5.1/5.2 → `naklejka-tgs.py`.
- **Social media:** 5.4 (MP4) lub 5.6 (GIF 30 fps); długość i proporcje sprawdź `ffprobe9`.
- **Weryfikacja końcowa:** `ffprobe` (kodek, `pix_fmt`, liczba klatek = fps × czas), `exiftool` dla
  GIF (FrameCount, Duration), `kontrola-lottie.py` dla JSON, arkusz kontaktowy
  `magick montage kl/k0[0-9]0.png -tile 6x -geometry 128x128+2+2 arkusz.png` do oceny ruchu.

## 9. Licencja

GNU GPL v3 dotyczy samego programu; pliki wynikowe (Lottie, TGS, wideo) należą do autora treści
wejściowej. Uruchamianie w zleceniach komercyjnych bez opłat.
