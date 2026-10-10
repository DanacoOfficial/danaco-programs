---
skill: demucs
danaco-id: danaco-id-0493
program: demucs
plik: references/zastosowania.md
temat: "Łańcuchy z demucs: mowa spod muzyki, nowy podkład, karaoke, rytm z perkusji, wersja językowa filmu, API Pythona"
---

# demucs — zastosowania w łańcuchach z innymi programami

## Kiedy czytać ten plik

Gdy separacja jest jednym krokiem większego zadania: film z wywiadem nagranym przy muzyce, remiks
z nowym podkładem, karaoke z napisami, montaż w rytm perkusji, nowy lektor pod oryginalną muzykę
albo wsad wielu utworów w jednym procesie Pythona. Przepisy sprawdzono 01.10.2026; `ffmpeg` to
polecenie `ffmpeg` z katalogu programów.

## Muzyka spod mowy (wywiad, film z podkładem)

```bash
ffmpeg -y -i film.mp4 -vn -ac 2 -ar 44100 dzwiek.wav
demucs -n htdemucs_ft --two-stems vocals -o sep dzwiek.wav
deep-filter sep/htdemucs_ft/dzwiek/vocals.wav -o czyste/
ffmpeg -y -i film.mp4 -i czyste/vocals.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k film-bez-muzyki.mp4
```

Mowa trafia do `vocals`, gdy muzyka jest wyraźnie muzyką. Efekty (oklaski, ulica) częściowo zostają
w `vocals` — wtedy `deep-filter`. Ten łańcuch poprawia też transkrypcję nagrań z głośną muzyką.

## Nowy podkład pod oryginalny wokal

```bash
demucs -n htdemucs_ft --two-stems vocals -o sep piosenka.mp3
ffmpeg -y -i sep/htdemucs_ft/piosenka/vocals.wav -i nowy_podklad.wav -filter_complex \
  "[1]volume=0.7[p];[0][p]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1" -ar 44100 remiks.wav
```

Tempo podkładu zmierz `aubio tempo`, wyrównaj `rubberband-r3 -T`; ściszanie podkładu pod wokalem —
`sidechaincompress` w `ffmpeg`.

## Karaoke: podkład i tekst

```bash
demucs -n htdemucs_ft --two-stems vocals -o sep piosenka.mp3
parakeet -o tekst -f srt sep/htdemucs_ft/piosenka/vocals.wav
ffmpeg -y -f lavfi -i color=c=black:s=1280x720:r=25 -i sep/htdemucs_ft/piosenka/no_vocals.wav \
  -vf "subtitles=tekst/vocals.srt:force_style='FontName=DejaVu Sans,FontSize=36,Alignment=10'" \
  -shortest -c:v libx264 -crf 23 -c:a aac karaoke.mp4
```

Transkrypcja z wydzielonego wokalu jest wyraźnie lepsza niż z miksu. Tekst śpiewu sprawdź ręcznie.

## Rytm z wydzielonej perkusji

```bash
demucs -n htdemucs --two-stems drums -o sep utwor.wav
aubio tempo sep/htdemucs/utwor/drums.wav
aubio onset sep/htdemucs/utwor/drums.wav > uderzenia.txt
```

Na samej perkusji detektor daje mniej fałszywych uderzeń — przydatne przy montażu wideo w rytm muzyki.

## Wersja językowa filmu

`--two-stems vocals` daje `no_vocals` = muzyka i efekty, pod które podkładasz nowego lektora
(`python-lektor-voxcpm`, `python-lektor-chatterbox`, `piper`). Podcast z dżinglem nie wymaga
separacji — dżingiel jest osobnym plikiem.

## API Pythona (wiele plików w jednym procesie)

```python
import os
os.environ["HF_HUB_CACHE"] = "/danaco-nexus/danaco-programs/modele/muzyka/hf/hub"
import demucs.api
separator = demucs.api.Separator(model="htdemucs", segment=7, shifts=0, jobs=4)
oryginal, sciezki = separator.separate_audio_file("miks.wav")
for nazwa, dzwiek in sciezki.items():
    demucs.api.save_audio(dzwiek, f"wyn_{nazwa}.wav", samplerate=separator.samplerate)
```

Interpreter: `/danaco-nexus/danaco-programs/dzwiek/whisperx/srodowisko/bin/python`. 4 ścieżki w 2,5 s
łącznie z ładowaniem modelu. `HF_HUB_CACHE` ustaw przed importem — nakładka `demucs` ustawia ją tylko
dla polecenia.

## Długie nagrania

Demucs dzieli wejście na fragmenty (`--segment`), więc pamięć nie rośnie z długością, ale czas tak:
godzinny koncert to kilkanaście minut `htdemucs` i ok. trzy razy dłużej `htdemucs_ft`. Uruchamiaj
w tle z `nice -n 10` i dziennikiem; sprawdź pierwsze wyniki, zanim zostawisz całość.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `demucs` · danaco-id-0493 · plik `references/zastosowania.md`
