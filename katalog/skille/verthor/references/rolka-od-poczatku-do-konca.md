---
skill: verthor
danaco-id: danaco-id-1174
program: verthor
plik: references/rolka-od-poczatku-do-konca.md
temat: "Rolka od początku do końca: wybór fragmentów, formaty, dzielony ekran, napisy, głośność, tytuł, sklejanie, wymagania platform"
---

# Rolka od początku do końca

## Kiedy czytać ten plik

Czytaj, gdy z długiego nagrania ma powstać gotowa rolka z napisami, tytułem i właściwą głośnością.

## Kolejność

1. **Wybór fragmentów.** Transkrypcja `whisperx` wskazuje 3–5 fragmentów po 30–60 s. Przetwarzanie całej godziny kosztuje godziny CPU.
2. **Wycięcie** (dokładne do klatki z ponownym kodowaniem):
   `ffmpeg -nostdin -ss 00:12:03 -to 00:12:48 -i webinar.mp4 -c:v libx264 -crf 18 -c:a aac klip1.mp4`.
   Materiał 4K zmniejsz do 1080p: `-vf scale=-2:1080`.
3. **Kadr:** `rolka.sh klip1.mp4 klip1-9x16.mp4` (albo droga bez śledzenia z `SKILL.md`). Kilka klipów równolegle, najwyżej 2–3 procesy.
4. **Napisy i oprawa** (poniżej), potem `kontrola-rolki.sh`.

## Formaty

```bash
bash scripts/rolka.sh in.mp4 reels.mp4                                       # 1080x1920
bash scripts/rolka.sh in.mp4 post45.mp4 --output-width 1080 --output-height 1350   # 4:5
bash scripts/rolka.sh in.mp4 kw.mp4 --output-width 1080 --output-height 1080       # 1:1
```

## Dzielony ekran dla dwóch osób daleko od siebie

```bash
ffmpeg -nostdin -y -i rozmowa.mp4 -filter_complex \
 "[0]crop=ih*9/8:ih:0:0,scale=1080:960[g];[0]crop=ih*9/8:ih:iw-ih*9/8:0,scale=1080:960[d];[g][d]vstack,scale=out_range=tv,format=yuv420p" \
 -c:v libx264 -crf 20 -c:a copy dzielony-9x16.mp4
```

Każda połówka ma proporcje 9:8. Pozycje wycinków dobierz do miejsc, gdzie siedzą osoby (klatka kontrolna `ffmpeg -ss 5 -frames:v 1`).

## Napisy

```bash
whisperx klip1.mp4 --language pl --model turbo --compute_type int8 --model_cache_only True -o nap -f srt
ffmpeg -nostdin -y -i klip1-9x16.mp4 -vf "subtitles=nap/klip1.srt:force_style='FontName=DejaVu Sans,FontSize=14,Outline=2,MarginV=60'" \
  -af "loudnorm=I=-14:TP=-1" -c:v libx264 -crf 20 -c:a aac -b:a 160k rolka.mp4
```

Wiersze do ok. 32 znaków, `MarginV` 60–120 (interfejs aplikacji zasłania dół), krój z polskimi znakami. Głośność platform to ok. −14 LUFS;
normalizuj raz po sklejeniu klipów, nie każdy klip osobno, inaczej poziomy skaczą na złączeniach.

## Tytuł (belka tekstu)

```bash
F=/danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexMono-Bold.ttf
printf 'Jak zbudować stronę w 7 dni' > tytul.txt
ffmpeg -nostdin -y -i rolka.mp4 -vf "drawtext=fontfile=$F:textfile=tytul.txt:expansion=none:fontcolor=white:fontsize=58:x=(w-text_w)/2:y=220:box=1:boxcolor=black@0.45:boxborderw=24" \
  -c:v libx264 -crf 21 -c:a copy tytul.mp4
```

`drawtext` nie łamie wierszy; dłuższy tekst to dwa filtry z różnym `y`.

## Sklejanie

```bash
printf "file '%s'\n" klip1-9x16.mp4 klip2-9x16.mp4 > lista.txt
ffmpeg -nostdin -y -f concat -safe 0 -i lista.txt -c copy rolka-sklejona.mp4
```

Klipy z `verthor` mają jednakowe parametry, więc wystarcza `-c copy`; przy różnych parametrach przekoduj (`-c:v libx264 -crf 20 -c:a aac`).

## Wymagania platform (stan 2026)

H.264 lub H.265, `yuv420p`, 25–30 kl./s (jak źródło), dźwięk AAC 44,1 lub 48 kHz; Reels do 90 s, Shorts do 3 min, TikTok do 10 min.
Bitrate 3–8 Mb/s dla 1080×1920 wystarcza, platformy i tak przekodowują. Oczy mówcy w górnej jednej trzeciej kadru,
dół wolny na napisy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `verthor` · danaco-id-1174 · plik `references/rolka-od-poczatku-do-konca.md`
