---
skill: python-awatar-musetalk
danaco-id: danaco-id-1160
program: python-awatar-musetalk
plik: references/dlugie-materialy.md
temat: "MuseTalk na dłuższych materiałach: szacowanie czasu, podział na ujęcia, łączenie, potok dubbingu od transkrypcji do wyniku"
---

# Dłuższe materiały i potok dubbingu

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy materiał ma więcej niż kilka sekund, gdy trzeba policzyć czas i podzielić pracę albo gdy
zlecenie to pełny dubbing: od transkrypcji oryginału po gotowy film z nowym lektorem.

## Szacowanie czasu

Film: ok. 31 s pracy na sekundę materiału (landmarki 13 s, UNet 16 s, wklejanie 2 s) plus start. Zdjęcie: ok. 19 s
na sekundę nagrania. 10 s filmu to 5–6 minut, 60 s to 30–35 minut. Timeout ustaw na 1,5 × szacunek.

## Podział na ujęcia

```bash
ffmpeg -v error -i film.mp4 -f segment -segment_time 10 -force_key_frames "expr:gte(t,n_forced*10)" \
  -reset_timestamps 1 -c:v libx264 -an odc_%02d.mp4
ffmpeg -v error -i lektor.wav -f segment -segment_time 10 -ar 16000 -ac 1 lek_%02d.wav
```

Bez `-force_key_frames` ffmpeg tnie tylko na klatkach kluczowych i odcinki wychodzą nierówne. Tnij w pauzach
mowy, inaczej na granicy słychać i widać szew. Odcinki i nagrania ułóż w liście dla `wsad.sh`:

```bash
for f in odc_*.mp4; do n=${f#odc_}; printf '%s\t%s\t%s\n' "$f" "lek_${n%.mp4}.wav" "$f"; done > lista.tsv
bash $SKILL_DIR/scripts/wsad.sh lista.tsv wyniki
printf "file '%s'\n" $(ls wyniki/odc_*.mp4) > spis.txt
ffmpeg -v error -f concat -safe 0 -i spis.txt -c copy calosc.mp4
```

Wsad ładuje modele raz (oszczędność ok. 40 s na zadanie). Błąd jednego zadania nie przerywa pozostałych; skrypt
zgłasza liczbę błędów w dzienniku.

## Potok dubbingu na inny język

1. Transkrypcja oryginału: `whisperx film.mp4 --model turbo --language pl --output_format srt`.
2. Tłumaczenie i dopasowanie długości: tekst docelowy mieści się w czasie ujęcia (tempo 130–170 słów na minutę).
3. Lektor: `piper` (roboczo) albo `python-lektor-chatterbox`, `python-lektor-voxcpm` (naturalniejszy); każde ujęcie
   do osobnego WAV.
4. Dopasowanie tempa do długości ujęcia: `rubberband` zmienia tempo bez zmiany wysokości.
5. Usta pod lektora: `wsad.sh`.
6. Kontrola: długość każdego odcinka zgodna z nagraniem, obejrzenie całości na rozmiarze docelowym, napisy w
   języku docelowym.

## Miejsce na dysku

Klatki PNG pełnej rozdzielczości zajmują ok. 20 MB na sekundę filmu 704×1216 w trakcie pracy; materiał 4K zmniejsz
przed przebiegiem: `ffmpeg -i film.mp4 -vf scale=-2:1080 -c:v libx264 film-1080.mp4`. Skrypty paczki sprzątają
katalog roboczy po przebiegu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-musetalk` · danaco-id-1160 · plik `references/dlugie-materialy.md`
