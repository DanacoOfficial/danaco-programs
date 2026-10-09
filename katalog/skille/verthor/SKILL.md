---
name: verthor
description: "verthor 0.1 (Auto Vertical Reframe, CPU) na serwerze Danaco — zamienia film poziomy 16:9 na pionowy 9:16 (Reels, TikTok, Shorts) albo 4:5 z automatycznym kadrem śledzącym osobę lub obiekt (segmentacja YOLO11, śledzenie ByteTrack, mapa uwagi), z podziałem na sceny, kadrem dla dwóch osób, wygładzaniem ruchu kamery i podglądem diagnostycznym. Presety talking_head, sports, pets, cars, strojenie progu wykrywania (--conf), granic zbliżenia i bezwładności kadru, własny rozmiar wyjścia. Użyj, gdy pada „zrób wersję pionową wywiadu”, „wideo 9:16 z poziomego”, „rolka na Instagram z nagrania”, „kadr śledzący mówcę”, „Shorts z webinaru”, „4:5 do posta”. Stałe kadrowanie bez śledzenia — ffmpeg crop; ręczny montaż — shotcut/melt; napisy do rolki — whisperx + napisy-srt."
license: verthor — licencja projektu (LICENSE w /danaco-nexus/danaco-programs/wideo/verthor/program); model YOLO11 (Ultralytics) — AGPL-3.0 (użycie komercyjne w produkcie wymaga licencji Ultralytics albo udostępnienia kodu); MediaPipe, ByteTrack — Apache-2.0/MIT; FFmpeg — LGPL/GPL.
---

# verthor — automatyczne kadrowanie poziomego filmu do pionu

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`verthor` czyta film poziomy, dzieli go na sceny, w każdej klatce wykrywa obiekty (model segmentacji
YOLO11n-seg), śledzi główny obiekt (ByteTrack), w razie braku obiektu korzysta z mapy uwagi
(saliency), wylicza okno kadru o docelowych proporcjach, wygładza jego ruch (sprężyna z tłumieniem,
limity kroku) i koduje wynik z oryginalnym dźwiękiem. Działa na CPU.

Zmierzone (01.10.2026): klip 1280×720, 6 s (150 klatek) → 1080×1920 H.264 + AAC w **17,7 s**, szczyt
pamięci 1,57 GB. Dłuższe filmy: ok. 3 s pracy na sekundę materiału 720p (rośnie z rozdzielczością).

Kiedy sięgać:
- wywiad, webinar, podcast wideo, wystąpienie → rolki 9:16 z kadrem na mówcy;
- relacja z wydarzenia, sport, zwierzęta, samochody → kadr podąża za akcją;
- wersja 4:5 (posty) i 1:1 z tego samego materiału.

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| Obiekt zawsze w tym samym miejscu (kamera statyczna, prezenter na środku) | `ffmpeg -vf crop=ih*9/16:ih` | stały kadr, sekundy pracy, zero ryzyka „pływania” |
| Prezentacja ekranu, slajdy, tekst na całą szerokość | pionowy szablon: slajd na górze + rozmyte tło (`ffmpeg` overlay) | kadr wycina tekst |
| Ręczny wybór kadru w czasie | `shotcut`/`melt` z kluczowaniem filtra crop | pełna kontrola |
| Wycięcie fragmentów, montaż | `auto-editor`, `melt`, `ffmpeg` | verthor nie tnie |
| Napisy wypalone w rolce | `whisperx` → SRT → `ffmpeg subtitles` (skill `napisy-srt`) | osobny krok po kadrowaniu |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Nakładka | `/danaco-nexus/danaco-programs/bin/verthor` — dokłada domyślnie `--seg-model …/program/yolo11n-seg.pt`, `--saliency-model handcrafted`, `--video-encoder libx264`; `YOLO_CONFIG_DIR` w `$XDG_STATE_HOME/Ultralytics` |
| Program | `/danaco-nexus/danaco-programs/wideo/verthor/program` (model `yolo11n-seg.pt`, `LICENSE`, `README-oryginal.md`) |
| Środowisko | `/danaco-nexus/danaco-programs/wideo/verthor/srodowisko` (Python 3.12, ultralytics, mediapipe, opencv, scenedetect) |
| Kod presetów | `…/site-packages/verthor/auto_reframe.py` (słownik `PRESETS`) |

## 3. Pliki tymczasowe i cache

- Wynik i podgląd diagnostyczny zapisuj w katalogu projektu albo `$TMPDIR`.
- Ultralytics zapisuje ustawienia do `YOLO_CONFIG_DIR` (nakładka kieruje do katalogu stanu konta).
- Nic nie jest pobierane z sieci: model segmentacji jest lokalny; tryb `--saliency-model deepgazemr`
  wymaga dodatkowego modelu (eksperymentalny, wolny) — zostaw domyślny `handcrafted`.
- W dzienniku pojawiają się komunikaty TensorFlow Lite/MediaPipe (`Created TensorFlow Lite XNNPACK
  delegate`, `GetPrototype() is deprecated`, `Feedback manager requires a model…`) — nieszkodliwe.

## 4. Presety i parametry (wartości z kodu programu)

| Preset | Klasy obiektów | Zbliżenie min–max | Maks. krok kadru x / y (px na klatkę) |
|---|---|---|---|
| `talking_head` (domyślny) | person | 1,05–1,85 | 7 / 5 |
| `sports` | person, car, bicycle, motorcycle | 1,00–1,35 | 12 / 8 |
| `pets` | dog, cat, person | 1,00–1,55 | 10 / 7 |
| `cars` | car, truck, bus, motorcycle, person | 1,00–1,30 | 11 / 7 |

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `--conf` | (wartość modelu) | próg pewności wykrycia — **obniż do 0,15–0,25**, gdy w podsumowaniu `frames_with_subject` jest małe |
| `--classes` | z presetu | własne klasy COCO (np. `person dog`) |
| `--output-width/--output-height` | 1080 / 1920 | rozmiar wyniku (sprawdzone: 720×1280, 1080×1350 = 4:5) |
| `--min-zoom/--max-zoom` | z presetu | granice zbliżenia (1,0 = pełna wysokość kadru) |
| `--max-step-x/--max-step-y` | z presetu | maksymalny ruch kadru na klatkę — mniejszy = spokojniej |
| `--motion-response` / `--motion-damping` | 0,12 / 0,82 | szybkość reakcji i tłumienie ruchu |
| `--zoom-response` / `--zoom-damping` | 0,08 / 0,85 | jw. dla zbliżenia |
| `--zoom-alpha`, `--target-alpha` | 0,035 / 0,12 | wygładzanie wykładnicze |
| `--max-missed-frames` | 40 | ile klatek trzymać kadr po zgubieniu obiektu |
| `--min-subject-hold-frames` | 12 | minimalny czas na jednym obiekcie przed przełączeniem |
| `--switch-score-threshold` | 1,20 | o ile lepszy musi być nowy kandydat do przełączenia |
| `--lock-first-subject` | wył. | trzymaj pierwszy wykryty obiekt (jedna osoba w kadrze) |
| `--two-person-framing` / `--two-person-threshold` | wył. / 0,78 | kadr obejmujący dwie osoby, gdy blisko siebie |
| `--scene-threshold` / `--min-scene-len` | 3,0 / 15 | czułość cięć scen / minimalna długość sceny (klatki) |
| `--post-restore` | wył. | lekkie wyostrzenie i odszumienie przy kodowaniu |
| `--crf`, `--preset-ffmpeg`, `--video-encoder`, `--audio-bitrate` | — | kodowanie wyniku |
| `--save-debug-preview --debug-path plik.mp4` | wył. | film diagnostyczny z ramkami i stanem śledzenia |
| `--speaker-aware-mode`, `--speaker-json` | wył. | eksperymentalne: wybór mówcy z zewnętrznej diaryzacji (w tej wersji tylko przygotowanie) |

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Wywiad do rolki 9:16

```bash
verthor wywiad.mp4 wywiad-9x16.mp4 --preset talking_head --conf 0.2 --crf 20 --log-level INFO 2>&1 | tail -3
```

Na końcu dziennika jest podsumowanie JSON, np. `"frames_processed": 150, "scene_resets": 1,
"frames_with_subject": 150, "subject_switches": 1` — **sprawdzaj `frames_with_subject`**: jeżeli
jest wyraźnie mniejsze od `frames_processed`, kadr był prowadzony mapą uwagi zamiast osoby.

### Przepis 2. Strojenie wykrywania — `--conf`

Test na filmie z grupą osób (zdjęcie przesuwane panoramą, 1280×720): z domyślnym progiem podgląd
diagnostyczny pokazywał `tracked_id=None cls=None` (nikt nie śledzony) i kadr padał między osoby;
z `--conf 0.15` podsumowanie: `"frames_with_subject": 150` z 150, `tracked=2…4`. Zasada: zacznij od
`--conf 0.2`; przy fałszywych wykryciach (kadr skacze na tło, plakaty z ludźmi) podnieś do 0,3–0,4.

### Przepis 3. Podgląd diagnostyczny — zanim oddasz wynik

```bash
verthor in.mp4 out.mp4 --preset talking_head --conf 0.2 --save-debug-preview --debug-path debug.mp4
ffmpeg -ss 3 -i debug.mp4 -frames:v 1 -vf scale=480:-1 dbg.png      # klatka kontrolna
```

Film `debug.mp4` (poziomy) pokazuje: numer klatki i sceny, `tracked_id` i klasę śledzonego obiektu,
`lock_id`, zbliżenie, ramkę kandydata (zielona) i okno kadru (żółta). Wyciągnij 3–5 klatek z różnych
momentów i zestaw obok kadrów wyniku (`magick dbg.png out.png +append por.png`) — to szybka kontrola,
czy kadr trzyma właściwą osobę.

### Przepis 4. Dwie osoby (rozmowa, podcast)

```bash
verthor podcast.mp4 podcast-9x16.mp4 --preset talking_head --two-person-framing --conf 0.2
```

Gdy dwie osoby są blisko (powyżej progu `--two-person-threshold`, domyślnie 0,78), kadr obejmuje obie;
gdy daleko — trzyma jedną i przełącza się zgodnie z `--min-subject-hold-frames` i
`--switch-score-threshold`. W 9:16 dwie siedzące naprzeciw osoby rzadko mieszczą się razem — lepszy
bywa montaż na dwie połówki (przepis 9).

### Przepis 5. Spokojniejszy kadr (mniej „pływania”)

```bash
verthor in.mp4 out.mp4 --preset talking_head --conf 0.2 \
  --max-step-x 4 --max-step-y 3 --motion-response 0.08 --motion-damping 0.9 \
  --min-subject-hold-frames 25 --switch-score-threshold 1.5
```

Mniejszy krok i większe tłumienie = kadr jak operator na statywie; większa bezwładność przełączania
= mniej skoków między osobami. Dla sportu odwrotnie (preset `sports` już ma większe kroki).

### Przepis 6. Formaty: 9:16, 4:5, 1:1

```bash
verthor in.mp4 reels.mp4  --conf 0.2                                        # 1080×1920
verthor in.mp4 post45.mp4 --conf 0.2 --output-width 1080 --output-height 1350   # 4:5 (sprawdzone)
verthor in.mp4 kw.mp4     --conf 0.2 --output-width 1080 --output-height 1080   # 1:1
verthor in.mp4 maly.mp4   --conf 0.2 --output-width 720  --output-height 1280   # podgląd (sprawdzone)
```

### Przepis 7. Długi materiał: najpierw wybór fragmentów

Verthor przetwarza całość — dla godzinnego webinaru to kilka godzin CPU. Kolejność:
1. transkrypcja `whisperx` → wybór 3–5 fragmentów po 30–60 s (najlepsze cytaty);
2. wycięcie `ffmpeg -ss 00:12:03 -to 00:12:48 -i webinar.mp4 -c copy klip1.mp4` (albo z
   rekodowaniem dla dokładności klatki: `-c:v libx264 -crf 18`);
3. `verthor` na każdym klipie (można równolegle po 2–3, pilnując obciążenia — każdy proces ok. 1,6 GB RAM);
4. napisy i oprawa (przepis 8).

### Przepis 8. Rolka gotowa do publikacji: napisy, głośność, okładka

```bash
whisperx klip1.mp4 --language pl --model turbo --compute_type int8 --model_cache_only True -o nap -f srt
ffmpeg -y -i klip1-9x16.mp4 -vf "subtitles=nap/klip1.srt:force_style='FontName=DejaVu Sans,FontSize=14,Outline=2,MarginV=60'" \
  -af "loudnorm=I=-14:TP=-1" -c:v libx264 -crf 20 -c:a aac -b:a 160k rolka.mp4
ffmpeg -ss 1.5 -i rolka.mp4 -frames:v 1 okladka.jpg
```

Napisy w pionie: krótkie wiersze (do ok. 32 znaków), wyżej niż dolna krawędź (interfejs aplikacji
zasłania dół — `MarginV` 60–120), krój z polskimi znakami. Głośność platform społecznościowych ok. −14 LUFS.

### Przepis 9. Gdy kadr automatyczny nie pasuje: dzielony ekran

Dwie osoby daleko od siebie — zamiast śledzenia dwa stałe wycinki ułożone jeden nad drugim:

```bash
ffmpeg -y -i rozmowa.mp4 -filter_complex \
 "[0]crop=ih*9/8:ih:0:0,scale=1080:960[g];[0]crop=ih*9/8:ih:iw-ih*9/8:0,scale=1080:960[d];[g][d]vstack" \
 -c:a copy dzielony-9x16.mp4
```

Każda połówka ma proporcje 9:8, razem 9:16. Pozycje wycinków dobierz do miejsc, gdzie siedzą osoby
(klatka kontrolna `ffmpeg -ss 5 -frames:v 1`).

### Przepis 10. Plik testowy do prób bez materiału klienta

```bash
I=/danaco-nexus/danaco-programs/wideo/awatary/latentsync/srodowisko/insightface/data/images/t1.jpg   # zdjęcie grupowe z pakietu insightface
ffmpeg -y -loop 1 -i $I -f lavfi -i "sine=frequency=300:duration=6" -filter_complex \
 "[0]scale=2560:-2,crop=1280:720:'(in_w-1280)*t/6':(in_h-720)/2,fps=25,format=yuv420p[v]" \
 -map "[v]" -map 1:a -t 6 -c:v libx264 -crf 22 -c:a aac wejscie.mp4
```

Panorama po zdjęciu grupowym — dobra do sprawdzenia, czy śledzenie i przełączanie działa, zanim
uruchomisz program na długim materiale klienta.

### Przepis 11. Alternatywa bez kadrowania: cały obraz na rozmytym tle

Gdy w kadrze ważne jest wszystko (slajd, plansza, produkt na stole) — zamiast przycinać, wstaw cały
poziomy obraz w środek pionu na rozmytym, przyciemnionym tle z tego samego filmu:

```bash
ffmpeg -y -i in.mp4 -filter_complex \
 "[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.08[tlo];\
  [0]scale=1080:-2[fg];[tlo][fg]overlay=(W-w)/2:(H-h)/2" \
 -c:v libx264 -crf 21 -c:a copy rozmyte-9x16.mp4
```

Sprawdzone: 6 s 720p → 1080×1920 w 1,6 s (dziesięć razy szybciej niż śledzenie). Puste pasy nad i pod
obrazem to miejsce na tytuł i napisy (`drawtext`, `subtitles`). Dobre dla webinarów ze slajdami,
prezentacji produktu, wykresów.

### Przepis 12. Wsad wielu klipów z raportem jakości śledzenia

```bash
for f in klipy/*.mp4; do
  verthor "$f" "${f%.mp4}-9x16.mp4" --conf 0.2 --log-level INFO 2>&1 \
    | grep -o 'Summary: .*' | sed 's/Summary: //' > "${f%.mp4}.json"
done
python3 -c "
import json, glob
for f in sorted(glob.glob('klipy/*.json')):
    d = json.load(open(f)); p = d['frames_with_subject'] / d['frames_processed']
    print(f, f'{p:.0%} z obiektem', 'przełączeń', d['subject_switches'], '<- SPRAWDŹ' if p < 0.8 or d['subject_switches'] > 5 else '')"
```

Sprawdzone: dwa klipy, `150 / 150` klatek z obiektem, 1 przełączenie. Klipy oznaczone „SPRAWDŹ”
(mało klatek z obiektem albo dużo przełączeń) obejrzyj z podglądem diagnostycznym (przepis 3)
i przelicz z innymi ustawieniami (przepisy 2 i 5); resztę możesz oddać bez oglądania każdej klatki.

### Przepis 13. Dobór ustawień do materiału — wiedza praktyczna

| Materiał | Ustawienia startowe | Na co uważać |
|---|---|---|
| Wywiad 1 osoba, kamera statyczna | `talking_head`, `--conf 0.2`, `--lock-first-subject` | rozważ stały kadr ffmpeg — szybciej i stabilniej |
| Rozmowa 2 osób przy stole | `talking_head --two-person-framing` albo dzielony ekran (przepis 9) | osoby daleko — kadr skacze |
| Scena, prelegent chodzi | `talking_head`, `--max-step-x 9`, `--max-zoom 1.5` | przy szybkim ruchu zwiększ krok, inaczej kadr „gubi” mówcę |
| Sport, taniec | `sports` | wiele osób — rozważ `--classes person` i wyższy `--switch-score-threshold` |
| Zwierzęta | `pets` | małe zwierzę w szerokim planie — `--max-zoom 1.8` |
| Samochody, moto | `cars` | odbicia i tablice z ludźmi — wyższy `--conf` |
| Ekran komputera, slajdy | nie verthor — przepis 11 | śledzenie wytnie tekst |

Zasada kompozycji w pionie: oczy mówcy w górnej jednej trzeciej kadru, nad głową niewielki zapas,
dół kadru zostaw na napisy i interfejs aplikacji (ok. 15–20% wysokości).

### Przepis 14. Tytuł na rolce (belka tekstu)

```bash
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
ffmpeg9 -y -i rozmyte-9x16.mp4 -vf "drawtext=fontfile=$F:text='Jak zbudować stronę w 7 dni':fontcolor=white:\
fontsize=58:x=(w-text_w)/2:y=220:box=1:boxcolor=black@0.45:boxborderw=24" -c:v libx264 -crf 21 -c:a copy tytul.mp4
```

Sprawdzone: działa w `ffmpeg` (od 02.10.2026 to 9.0.2, ten sam co `ffmpeg9`); `drawtext` wymaga
`fontfile=` (bez niego „impossible to find font information”). Krój z polskimi
znakami podawaj plikiem (`fc-match -f '%{file}' 'DejaVu Sans:bold'` zwraca ścieżkę). Dłuższy tekst
dziel na dwa wiersze dwoma filtrami `drawtext` (inne `y`) — `drawtext` nie łamie wierszy sam.

### Przepis 15. Kontrola techniczna wyniku

```bash
ffprobe -v error -show_entries format=duration,bit_rate:stream=codec_name,width,height,r_frame_rate,pix_fmt -of compact=p=0 out.mp4
# codec_name=h264|width=1080|height=1920|pix_fmt=yuv420p|r_frame_rate=25/1 … duration=6.000000|bit_rate=3576976
ffmpeg -i out.mp4 -vf "freezedetect=n=0.003:d=1" -f null - 2>&1 | grep -c freeze_start   # 0 = brak zamrożeń
```

Wymagania platform (stan 2026): H.264 lub H.265, `yuv420p`, 25–30 kl./s (jak źródło), dźwięk AAC
44,1/48 kHz, długość: Reels do 90 s (dłuższe jako zwykłe wideo), Shorts do 3 min, TikTok — do 10 min.
Bitrate 3–8 Mb/s dla 1080×1920 w zupełności wystarcza (platformy i tak przekodowują).

### Przepis 16. Jedna rolka z kilku klipów

```bash
printf "file '%s'\n" klip1-9x16.mp4 klip2-9x16.mp4 klip3-9x16.mp4 > lista.txt
ffmpeg -y -f concat -safe 0 -i lista.txt -c copy rolka-sklejona.mp4          # bez rekodowania, gdy parametry identyczne
ffmpeg -y -f concat -safe 0 -i lista.txt -c:v libx264 -crf 20 -c:a aac -b:a 160k rolka-sklejona.mp4   # gdy różne
```

Klipy z verthor mają jednakowe parametry (ten sam rozmiar, koder i liczba klatek), więc zwykle
wystarcza `-c copy`. Przejścia między klipami (krótkie przenikanie) — filtr `xfade` w `ffmpeg9`
(wymaga rekodowania). Na końcu jedna normalizacja głośności całości (`loudnorm`), nie każdego klipu
osobno — inaczej poziomy skaczą na złączeniach.

## 6. Integracja z innymi programami serwera

- `ffmpeg` / `ffmpeg9` — wycinanie fragmentów, stały kadr, dzielony ekran, napisy, głośność, okładka.
- `whisperx` — transkrypcja do wyboru fragmentów i napisów; `napisy-srt` (skill) — obróbka SRT.
- `auto-editor` — usuwanie ciszy przed kadrowaniem (krótsza rolka, mniej pracy CPU); po nim zawsze sprawdź, czy cięcia nie wypadają w środku zdania.
- `scena-wideo`, `hyperframes`, `remotion` — oprawa graficzna rolek (plansze, animowane napisy) z kodu.
- `ab-av1`, `svt-av1` — kodowanie archiwalne; do publikacji wystarcza H.264 z verthor.
- `shotcut`/`melt` — ręczne poprawki kadru w trudnych scenach.
- `magick` — zestawienia klatek kontrolnych (debug vs wynik).
- `audiowaveform`, `kokoro`/`piper` — fala dźwięku i lektor do rolek z grafiki.

## 7. Wydajność

- ok. 3 s pracy na 1 s materiału 720p (17,7 s dla 6 s); szczyt pamięci ok. 1,6 GB na proces.
- Czas rośnie z rozdzielczością wejścia — materiał 4K najpierw zmniejsz do 1080p (`ffmpeg -vf scale=-2:1080`).
- Dominują wykrywanie i mapa uwagi; `--saliency-model deepgazemr` jest wielokrotnie wolniejszy.
- Równolegle uruchamiaj najwyżej kilka procesów (serwer współdzielony; sprawdź `uptime`).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Kadr między osobami, `tracked_id=None` w podglądzie | za wysoki próg wykrywania | `--conf 0.15–0.25` (przepis 2) |
| Kadr skacze między osobami | zbyt łatwe przełączanie | `--min-subject-hold-frames 25`, `--switch-score-threshold 1.5`, `--lock-first-subject` |
| Kadr „pływa” | szybka reakcja | przepis 5 |
| Skacze na plakat/telewizor z ludźmi | fałszywe wykrycia | wyższy `--conf`, `--lock-first-subject` |
| Ucięte głowy przy zbliżeniu | za duże `--max-zoom` | `--max-zoom 1.4` |
| Za długo trwa | długi lub 4K materiał | przepis 7, zmniejszenie rozdzielczości |
| Tekst/slajd ucięty | to nie materiał do kadru śledzącego | szablon ze slajdem i tłem (p. 1, tabela) |
| Dziennik pełen ostrzeżeń TensorFlow/MediaPipe | biblioteki pomocnicze | ignoruj; `--log-level WARNING` |
| `No such filter: 'drawtext'` | stary `ffmpeg` 7.0.2 (usunięty 02.10.2026) z innego PATH | `ffmpeg` z `/danaco-nexus/danaco-programs/bin` (9.0.2) |
| Napisy zasłonięte przez przyciski aplikacji | za nisko | `MarginV` 60–120 w `force_style` |
| Skoki głośności na złączeniach rolki | normalizacja każdego klipu osobno | jedna normalizacja po sklejeniu (przepis 16) |

## 9. Checklista

- [ ] Materiał nadaje się do śledzenia (osoba/obiekt jest głównym tematem).
- [ ] Fragmenty wybrane przed kadrowaniem (długie materiały).
- [ ] `--conf` dobrany; podsumowanie `frames_with_subject` ≈ `frames_processed`.
- [ ] Podgląd diagnostyczny i 3–5 klatek kontrolnych obejrzane (osoba w kadrze, oczy w górnej jednej trzeciej).
- [ ] Parametry techniczne sprawdzone `ffprobe` (H.264, yuv420p, AAC), brak zamrożeń obrazu (`freezedetect`).
- [ ] Tekst na obrazie przez `ffmpeg9` z krojem z polskimi znakami.
- [ ] Format wyjścia zgodny z kanałem (9:16 rolki, 4:5 posty, 1:1).
- [ ] Napisy (wysoko, krótkie wiersze), głośność −14 LUFS, okładka.
- [ ] Licencja YOLO (AGPL) uwzględniona przy komercyjnym produkcie (usługa dla klienta — w porządku;
      wbudowanie w sprzedawany program — wymaga licencji Ultralytics).

## 10. Ścieżka nauki

Zasada: najpierw zdecyduj, czy materiał w ogóle wymaga śledzenia (tabela w przepisie 13) — stały kadr
albo rozmyte tło (przepis 11) bywają lepsze i dziesięć razy szybsze. Śledzenie stosuj tam, gdzie
obiekt się porusza, a wynik zawsze weryfikuj podsumowaniem JSON i podglądem diagnostycznym.

1. Przepis 10 (plik testowy) → przepis 1 i 3 (wynik + podgląd diagnostyczny) — pierwsza godzina pracy.
2. Przepis 2 i 5 — strojenie wykrywania i ruchu kadru.
3. Przepisy 4, 6, 9 — dwie osoby, formaty, dzielony ekran.
4. Przepisy 7–8 — pełny proces rolki z długiego materiału.

## 11. Licencja

verthor — licencja w katalogu programu; model YOLO11 (Ultralytics) — AGPL-3.0. Materiał wideo klienta
i wizerunek osób: przetwarzaj tylko za zgodą (wizerunek), nie publikuj klatek kontrolnych poza projektem.
