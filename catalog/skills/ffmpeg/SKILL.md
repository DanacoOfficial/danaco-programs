---
name: ffmpeg
description: "Montaż i wykończenie filmu z wiersza poleceń (FFmpeg 9.0.2: H.264, H.265, AV1/SVT-AV1, VMAF, SSIM, xfade, libass, loudnorm, lut3d). Używaj zawsze, gdy zadanie dotyczy filmu, nagrania, MP4 lub webm: cięcie z rekompresją i bez, sklejanie klipów, przejścia, napisy wypalone i miękkie z polskimi znakami, głośność EBU R128, kolor i LUT, kodowanie do sieci z doborem CRF przez pomiar VMAF (najmniejszy plik przy zadanej jakości), wersje 9:16, 1:1 i 4:5 pod media społecznościowe, miniatury i arkusze klatek do oceny wzrokiem — także gdy użytkownik nie wymienia FFmpeg. Biblioteki FFmpeg dla Node i Bun (node-av) w pięciu celach są w katalogu node-av programu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1130
  program: ffmpeg
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "n9.0.2-3-ga5923073bf-20260923"
---

# ffmpeg — montaż i wykończenie filmu

FFmpeg 9.0.2 (build BtbN) jest jedynym programem serwera, który dekoduje i koduje próbki: każdy film
przechodzi przez niego przed dostawą. Ta paczka uczy kolejności pracy i pętli „zakoduj próbkę, zmierz,
obejrzyj, popraw”, bo agent bez niej zwykle: zgaduje CRF, nie sprawdza klatek, przycina pion na środek
i wypala napisy w rozmiarze, który w pionie zasłania pół ekranu.

## 1. Jak myśleć o zadaniu

1. **Wynik ma odbiorcę.** Strona z `<video>`, Reels, mail do klienta i archiwum to cztery różne zlecenia
   (kodek, rozmiar, GOP). Ustal odbiorcę, zanim wybierzesz CRF.
2. **Kolejność jest stała** i każdy etap kodujesz raz: cięcie → montaż i przejścia → kolor → napisy →
   głośność → kodowanie końcowe. Każde pośrednie kodowanie traci jakość; wynik pośredni trzymaj w FFV1,
   `-c:v libx264 -crf 14` albo ProRes, a końcowe kodowanie robisz jedno (`references/przeplyw-pracy.md`).
3. **Mierz, nie zgaduj.** Rozmiar, czas kodowania i VMAF/SSIM wypisuje `scripts/dobierz-crf.sh`;
   próg jakości wynika z odbiorcy (`references/kodowanie-do-sieci.md`).
4. **Obejrzyj wynik.** Kod wyjścia 0 niczego nie gwarantuje. Arkusz klatek (`scripts/arkusz-klatek.sh`)
   oglądasz narzędziem Read: ucięty napis, czarna klatka, przepalenie, złe proporcje widać od razu.

## 2. Kiedy ffmpeg, a kiedy inny program

| Zadanie | Program | Dlaczego |
|---|---|---|
| cięcie, sklejanie, filtry, kolor, napisy, kodowanie | `ffmpeg` | cały potok w jednym grafie filtrów |
| parametry pliku (kodek, czas, ścieżki, GOP) | `ffprobe` | JSON i filtry `-show_entries` |
| automatyczny dobór CRF AV1 pod próg VMAF na całym filmie | `ab-av1` | własna pętla; do krótkiej próbki wystarcza `scripts/dobierz-crf.sh` |
| długi film AV1 kodowany po scenach na wielu rdzeniach | `av1an` | dzieli na sceny |
| VMAF klatka po klatce, percentyle, CSV | `ffmpeg-quality-metrics` | gotowe statystyki |
| ścieżki, rozdziały, flagi w MKV bez przekodowania | `mkvmerge`, `mkvpropedit` | bezstratnie |
| napisy w MP4 z pełną kontrolą flag, DASH z MP4 | `MP4Box` | ISOBMFF |
| HLS/DASH z wieloma jakościami i szyfrowaniem | `shaka-packager` | pakowanie, manifesty |
| głośność wielu plików wsadowo | `ffmpeg-normalize` | dwuprzebiegowy loudnorm |
| ruchoma grafika, tytuły, zwiastun z kodu | `hyperframes` | to on renderuje kompozycję; ffmpeg kończy potok (`references/integracje.md`) |
| film generowany modelem | `fastwan`, `depthflow` | wynik wchodzi do ffmpeg jako klip źródłowy |
| transkrypcja | `whisperx` | filtr `whisper` jest wyłączony w buildzie |

## 3. Zasady, które oszczędzają błędów

1. W skryptach `-nostdin`, `-v error`, `-y`; baner i postęp tylko przy pracy ręcznej.
2. Próbka 5–10 s ze środka filmu zanim ruszysz całość; liczby z tej paczki są punktem startu, nie wyrokiem
   — zależą od materiału (ziarno i szum potrafią zjeść całą przewagę AV1, tabela w `kodowanie-do-sieci.md`).
3. Długie kodowania: `nice -n 10`, najwyżej 8 wątków (`-threads 8`, SVT `lp=8`, x265 `pools=8`); serwer jest
   współdzielony. Wynik 10-minutowy i dłuższy przez `nohup … -progress postep.txt` (`references/przeplyw-pracy.md`).
4. Do sieci: `-pix_fmt yuv420p` (AV1 i HEVC 10 bit: `yuv420p10le`), `-movflags +faststart`, dźwięk 48 kHz,
   `setsar=1`, klatka kluczowa co 2 s (`-g` = 2 × kl./s).
5. Opcje wejściowe (`-ss`, `-t`) przed `-i` przewijają szybko; po `-i` dekodują do punktu (wolno, ale dokładnie).
6. FFmpeg 9 nie ma opcji `-vsync` (jest `-fps_mode`). Dostępność filtra: `ffmpeg -hide_banner -filters | grep NAZWA`.
7. Obraz, który ocenia człowiek, ma przechodzić przez `references/kryteria-jakosci.md` przed oddaniem.

## 4. Przepisy

Każdy przepis tworzy sobie materiał generatorem `lavfi` i działa w pustym katalogu; `SKILL_DIR` to katalog paczki.

### Przepis 1. Uniwersalny MP4 (H.264 + AAC) na stronę i dla klienta

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:r=25:d=3 -f lavfi -i sine=f=440:d=3 \
  -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -profile:v high -g 50 \
  -c:a aac -b:a 160k -ar 48000 -movflags +faststart wynik.mp4
ffprobe -v error -show_entries stream=codec_name,pix_fmt -of csv=p=0 wynik.mp4
# oczekiwane: h264,yuv420p
# oczekiwane: aac
```

`-g 50` przy 25 kl./s to klatka kluczowa co 2 s. CRF 23 to ustawienie domyślne; progi i koszty: `references/kodowanie-do-sieci.md`.

### Przepis 2. AV1 (SVT-AV1) z dźwiękiem Opus

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:r=25:d=3 -f lavfi -i sine=f=440:d=3 \
  -c:v libsvtav1 -preset 8 -crf 35 -pix_fmt yuv420p10le -svtav1-params lp=4 \
  -c:a libopus -b:a 96k -movflags +faststart av1.mp4 2>/dev/null
ffprobe -v error -show_entries stream=codec_name,pix_fmt -of csv=p=0 av1.mp4
# oczekiwane: av1,yuv420p10le
# oczekiwane: opus
```

SVT-AV1 wypisuje wiersze `Svt[info]` mimo `-v error`; wycisza je zmienna `SVT_LOG=1`.

### Przepis 3. Pomiar VMAF i SSIM względem wzorca

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v ffv1 wzorzec.mkv
ffmpeg -nostdin -v error -y -i wzorzec.mkv -c:v libx264 -crf 30 -pix_fmt yuv420p proba.mp4
ffmpeg -nostdin -hide_banner -nostats -i proba.mp4 -i wzorzec.mkv -lavfi \
 "[0:v]format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]libvmaf=n_threads=4:feature=name=float_ssim" \
 -f null - 2>&1 | grep -E 'VMAF score|SSIM'
# oczekiwane: VMAF score:
```

Pierwsze wejście to plik badany, drugie wzorzec; rozdzielczość i liczba klatek muszą się zgadzać (inaczej
najpierw `scale`). `format=yuv420p` po obu stronach jest konieczne przy AV1 10-bit wobec wzorca 8-bit.

### Przepis 4. Dobór CRF pod próg VMAF (najmniejszy plik przy zadanej jakości)

```bash przepis
# limit: 240
ffmpeg -nostdin -v error -y -f lavfi -i "mandelbrot=s=640x360:r=25:end_scale=0.3" -t 4 -c:v libx264 -crf 14 -pix_fmt yuv420p zrodlo.mp4
"$SKILL_DIR/scripts/dobierz-crf.sh" zrodlo.mp4 x264 94 3 4
# oczekiwane: WYBRANE crf=
```

Skrypt tnie próbkę ze środka, szuka połówkowo najwyższego CRF z VMAF ≥ cel i wypisuje tabelę: rozmiar,
czas, VMAF średni, VMAF najgorszej klatki, SSIM. Na prawdziwy film daj próbkę 6–10 s (`references/kodowanie-do-sieci.md`).

### Przepis 5. Tekst w obrazie z polskimi znakami (drawtext z pliku)

```bash przepis
F=/danaco-nexus/danaco-programs/assets/kroje/IBMPlexMono-Bold.ttf
printf 'Zażółć gęślą jaźń: 50%% taniej!' > napis.txt
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:r=25:d=2 -vf \
 "drawtext=fontfile=$F:textfile=napis.txt:expansion=none:fontsize=h*0.06:fontcolor=white:x=(w-text_w)/2:y=h*0.8:box=1:boxcolor=black@0.4:boxborderw=10:alpha='if(lt(t,0.4),t/0.4,1)'" \
 -c:v libx264 -pix_fmt yuv420p tekst.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 tekst.mp4
# oczekiwane: 2.0
```

Treść z pliku (`textfile=…:expansion=none`) nie wymaga cytowania `:`, `%` i apostrofów. Rozmiar względem
wysokości (`h*0.06`) działa w każdej rozdzielczości. Zawsze `fontfile=` z `assets/kroje`.

### Przepis 6. Napisy wypalone w pionie 9:16, rozmiar w pikselach

```bash przepis
K=/danaco-nexus/danaco-programs/assets/kroje
printf '1\n00:00:00,200 --> 00:00:01,800\nZażółć gęślą jaźń —\nkażdy znak na miejscu\n' > napisy.srt
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=540x960:r=25:d=2 -vf \
 "subtitles=napisy.srt:fontsdir=$K:force_style='FontName=Figtree,Bold=1,FontSize=29,Outline=2,Shadow=0,MarginV=210,MarginL=45,MarginR=45,PlayResX=540,PlayResY=960'" \
 -c:v libx264 -pix_fmt yuv420p pion-napisy.mp4
ffmpeg -nostdin -v error -y -ss 1 -i pion-napisy.mp4 -frames:v 1 -update 1 klatka.png
ffprobe -v error -show_entries stream=width,height -of csv=p=0 klatka.png
# oczekiwane: 540,960
```

`PlayResX/Y` równe wymiarom filmu zamieniają `FontSize` i marginesy na piksele (bez tego obowiązuje
wysokość wirtualna 288 linii i napis wychodzi kilka razy za duży). Wzór: rozmiar ≈ 3% wysokości, dolny
margines ≈ 22% wysokości w pionie (poniżej zasłania go interfejs aplikacji). Obejrzyj `klatka.png`.

### Przepis 7. Napisy miękkie: MP4 (mov_text) i WebVTT

```bash przepis
printf '1\n00:00:00,200 --> 00:00:01,800\nZażółć gęślą jaźń\n' > napisy.srt
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -pix_fmt yuv420p film.mp4
ffmpeg -nostdin -v error -y -i film.mp4 -i napisy.srt -map 0 -map 1 -c copy -c:s mov_text -metadata:s:s:0 language=pol miekkie.mp4
ffmpeg -nostdin -v error -y -i napisy.srt napisy.vtt
ffprobe -v error -show_entries stream=codec_name -of csv=p=0 miekkie.mp4
head -1 napisy.vtt
# oczekiwane: mov_text
# oczekiwane: WEBVTT
```

Muxer MP4 oznacza napisy `default=1` i `-disposition` tego nie cofa; opcjonalne napisy to osobny `.vtt` albo `MP4Box`.

### Przepis 8. Cięcie: bez rekompresji i dokładne

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=320x240:r=25:d=10 -f lavfi -i sine=d=10 -c:v libx264 -g 100 -pix_fmt yuv420p -c:a aac dlugi.mp4
ffmpeg -nostdin -v error -y -ss 3 -i dlugi.mp4 -t 2 -c copy kopia.mp4
ffmpeg -nostdin -v error -y -ss 3 -i dlugi.mp4 -t 2 -c:v libx264 -pix_fmt yuv420p -c:a aac dokladny.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 dokladny.mp4
ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 dlugi.mp4 | tr '\n' ' '
# oczekiwane: 2.0
# oczekiwane: 4.000000
```

`-c copy` tnie na klatkach kluczowych (tu co 4 s): wynik `kopia.mp4` ma 2,16 s i zaczyna się przed
żądanym punktem. Dokładny początek i koniec wymaga ponownego kodowania. Szczegóły: `references/ciecie-i-laczenie.md`.

### Przepis 9. Sklejenie klipów z przejściami xfade i płynnym dźwiękiem

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=1280x720:r=30:d=4 -f lavfi -i sine=f=330:d=4 -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
ffmpeg -nostdin -v error -y -f lavfi -i smptebars=s=640x480:r=25:d=4 -c:v libx264 -pix_fmt yuv420p b.mp4
"$SKILL_DIR/scripts/zlacz-z-przejsciami.sh" sklejone.mp4 slideleft 0.8 a.mp4 b.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 sklejone.mp4
# oczekiwane: 7.2
```

Skrypt wyrównuje rozdzielczość, kl./s i format, dorabia ciszę klipom bez dźwięku i liczy przesunięcia
(`offset` = suma długości − suma przejść). Dwa klipy po 4 s i przejście 0,8 s dają 7,2 s.

### Przepis 10. Głośność EBU R128 w dwóch przebiegach

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i "sine=f=440:d=3,volume=0.1" -f lavfi -i testsrc2=s=320x240:r=25:d=3 \
  -c:v libx264 -pix_fmt yuv420p -c:a aac cichy.mp4
"$SKILL_DIR/scripts/loudnorm-dwuprzebiegowy.sh" cichy.mp4 glosny.mp4 -16 -1.5 11
ffmpeg -nostdin -hide_banner -i glosny.mp4 -af ebur128 -f null - 2>&1 | grep -A1 'Integrated loudness' | tail -1
# oczekiwane: -16.0 LUFS
```

Ton −41,8 LUFS → −16,0 LUFS w 0,9 s. Cele i pułapki (jeden przebieg zmienia dynamikę): `references/glosnosc-i-kolor.md`.

### Przepis 11. Kolor: tablica LUT i porównanie przed/po

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i "mandelbrot=s=640x360:r=25:end_scale=0.3" -t 2 -c:v libx264 -pix_fmt yuv420p zrodlo.mp4
"$SKILL_DIR/scripts/generuj-lut.py" cieple cieple.cube
ffmpeg -nostdin -v error -y -i zrodlo.mp4 -vf "split[a][b];[b]lut3d=cieple.cube:interp=tetrahedral[c];[a][c]hstack" -frames:v 1 -update 1 przed-po.png
ffprobe -v error -show_entries stream=width,height -of csv=p=0 przed-po.png
# oczekiwane: 1280,360
```

Obejrzyj `przed-po.png`. Własną tablicę `.cube` z kolorysty wczytuje ten sam filtr `lut3d`.

### Przepis 12. Wersje pod media społecznościowe i arkusz klatek

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=1280x720:r=25:d=3 -f lavfi -i sine=d=3 -c:v libx264 -pix_fmt yuv420p -c:a aac zrodlo.mp4
"$SKILL_DIR/scripts/format-spolecznosciowy.sh" zrodlo.mp4 pion.mp4 9x16 tlo
"$SKILL_DIR/scripts/format-spolecznosciowy.sh" zrodlo.mp4 kwadrat.mp4 1x1 kadr
"$SKILL_DIR/scripts/arkusz-klatek.sh" pion.mp4 arkusz.png 4 4 270
for f in pion.mp4 kwadrat.mp4; do ffprobe -v error -show_entries stream=width,height -of csv=p=0 "$f"; done
# oczekiwane: 1080,1920
# oczekiwane: 1080,1080
```

### Przepis 13. Biblioteki FFmpeg dla Node i Bun (node-av)

Danaco Code CLI dekoduje media biblioteką node-av-lgpl 7.1.0 (powiązania FFmpeg dla Node; biblioteki FFmpeg
są wkompilowane w plik `node-av.node`). Pakiety dla pięciu celów (linux-x64, linux-arm64,
darwin-x64, darwin-arm64, windows-x64) leżą w `/danaco-nexus/danaco-programs/video/ffmpeg-9/node-av/<cel>/node_modules`
(`node-av-lgpl` i pakiet systemowy `@seydx/node-av-lgpl-<system>-<architektura>`; sumy SHA-512 w pliku `INTEGRITY`).
Na tym serwerze działa cel linux-x64; polecenia `ffmpeg` i `ffprobe` nie zmieniają się.

```bash przepis
cat > ton.py <<'EOF'
import math, struct, wave
w = wave.open("ton.wav", "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(2 * math.pi * 440 * i / 16000))) for i in range(16000)))
w.close()
EOF
python3 ton.py
printf 'const av = await import("/danaco-nexus/danaco-programs/video/ffmpeg-9/node-av/linux-x64/node_modules/node-av-lgpl/dist/api/index.js");\nconst wejscie = await av.Demuxer.open("ton.wav");\nconsole.log("node-av", typeof av.Decoder, wejscie.audio().codecpar.sampleRate, "Hz");\nawait wejscie.close();\n' > av.mjs
bun av.mjs
wc -l < /danaco-nexus/danaco-programs/video/ffmpeg-9/node-av/INTEGRITY
# oczekiwane: node-av function 16000 Hz
# oczekiwane: 6
```

Powiązania obsługują demuksowanie, dekodowanie, filtry, kodowanie i muksowanie z poziomu JavaScriptu bez procesu
potomnego. Do montażu i kodowania wsadowego na serwerze używaj programu `ffmpeg` z przepisów powyżej.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pętla `while read` kończy się po pierwszym pliku | ffmpeg czyta stdin | `-nostdin` |
| plik nie gra w przeglądarce lub telefonie | 4:2:2/4:4:4 albo RGB | `-pix_fmt yuv420p` |
| odtwarzanie startuje dopiero po pobraniu całości | `moov` na końcu | `-movflags +faststart` |
| `No option name near …` w drawtext | `:` `'` `%` w `text=` | `textfile=…:expansion=none` |
| prostokąty zamiast polskich liter | krój bez glifów | `fontfile=` z `assets/kroje`, kontrola klatką |
| napisy kilka razy za duże w pionie | wysokość wirtualna 288 linii | `PlayResX/Y` = wymiary filmu (przepis 6) |
| `libvmaf` bez wyniku | różne formaty lub rozdzielczości | `format=yuv420p`, `scale` (przepis 3) |
| `error code: -22` przy `xfade`, `vstack` | różne wymiary, kl./s albo SAR strumieni | wyrównaj `scale`, `fps`, `setsar=1` (skrypt montażu) |
| `xfade`: przejście „ucina” film | `offset` liczony w czasie klipu zamiast w czasie wyniku poprzedniego etapu | `offset` = długość poprzedniego wyniku − czas przejścia |
| dźwięk 192 kHz po loudnorm | tryb dynamiczny | `aresample=48000` |
| fragment zaczyna się za wcześnie po `-c copy` | cięcie na klatce kluczowej | ponowne kodowanie (przepis 8) |
| AV1 wychodzi większy niż H.264 | ziarno i szum nie kompresują się | zmierz (przepis 4), przy szumie zostań przy H.264 |
| dziesiątki wierszy `Svt[info]` | dziennik biblioteki | `SVT_LOG=1` |
| `No such filter: 'whisper'` | build bez whisper | `whisperx` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | od zlecenia do pliku: kolejność etapów, formaty pośrednie, kodowanie w tle, lista decyzji |
| `references/ciecie-i-laczenie.md` | cięcie z rekompresją i bez, klatki kluczowe, concat, przejścia xfade (lista nazw, czasy, dźwięk) |
| `references/napisy.md` | napisy wypalone i miękkie, polskie znaki, krój, styl ASS, rozmiary w pionie i poziomie, WebVTT |
| `references/glosnosc-i-kolor.md` | loudnorm i cele platform, pomiar ebur128; korekta barw, LUT, waveform i vectorscope |
| `references/kodowanie-do-sieci.md` | wybór kodeka i CRF pomiarem VMAF/SSIM: zmierzone tabele, progi jakości, ciąg `codecs`, GOP pod HLS |
| `references/formaty-spolecznosciowe.md` | 9:16, 1:1, 4:5: pola bezpieczne, tło, kadr, napisy, limity |
| `references/kryteria-jakosci.md` | po czym poznać film dobry i słaby; progi liczbowe; lista kontrolna przed oddaniem |
| `references/bledy-typowe-agenta.md` | czego agent nie robi albo robi źle, złe → dobre |
| `references/integracje.md` | współpraca z hyperframes, fastwan, depthflow, shaka-packager, python-ocena, ab-av1 |
| `scripts/dobierz-crf.sh` | najwyższy CRF spełniający VMAF; tabela rozmiar/czas/VMAF/SSIM (przepis 4) |
| `scripts/arkusz-klatek.sh` | siatka klatek z czasami do oceny wzrokiem (przepis 12) |
| `scripts/zlacz-z-przejsciami.sh` | klipy → jeden film z przejściami xfade i acrossfade (przepis 9) |
| `scripts/format-spolecznosciowy.sh` | wersje 9x16, 1x1, 4x5 z tłem rozmytym albo kadrem (przepis 12) |
| `scripts/generuj-lut.py` | tablice `.cube` cieple, chlodne, kontrast, wyblakle (przepis 11) |
| `scripts/loudnorm-dwuprzebiegowy.sh` | normalizacja pliku do LUFS i szczytu (przepis 10) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `SKILL.md`
