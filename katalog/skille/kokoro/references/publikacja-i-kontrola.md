---
skill: kokoro
danaco-id: danaco-id-0502
program: kokoro
plik: references/publikacja-i-kontrola.md
temat: "Głośność i formaty do publikacji, lektor pod film, kontrola transkrypcją, planowanie długości, pisanie tekstu pod lektora"
---

# Publikacja i kontrola nagrania

Kiedy czytać ten plik: gdy nagranie ma trafić do filmu, podcastu albo na stronę, gdy trzeba
sprawdzić, czy model przeczytał cały tekst, i gdy tekst pisze się pod konkretną długość ujęcia.

## Głośność i formaty

```bash
ffmpeg -y -i lektor.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 lektor-48k.wav   # mowa: -16 LUFS
ffmpeg -y -i lektor-48k.wav -c:a libmp3lame -q:a 2 lektor.mp3
ffmpeg -y -i lektor-48k.wav -c:a libopus -b:a 48k lektor.opus
```

Wynik Kokoro to mono 24 kHz — do wideo 48 kHz i zwykle stereo (`-ac 2`).

## Lektor pod film

```bash
ffmpeg -y -i film.mp4 -i lektor-48k.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest film-lektor.mp4
```

Długość dopasowuj tempem `-s` (0,9–1,1); gdy brakuje kilku procent, `rubberband -T 1.05` zachowa
wysokość głosu. Powyżej tempa 1,15 spada zrozumiałość — skróć tekst.

## Kontrola

```bash
whisperx lektor.wav --language en --model turbo --compute_type int8 -o kontrola -f txt
diff <(tr -s ' \n' ' ' < skrypt.txt) <(tr -s ' \n' ' ' < kontrola/lektor.txt)
ffmpeg -hide_banner -i lektor.wav -af silencedetect=n=-45dB:d=0.8 -f null - 2>&1 | grep silence_
```

Transkrypcja pokazuje pominięte i przekręcone słowa, `silencedetect` — zbyt długie pauzy.

## Planowanie długości

Tempo ok. 2,4–2,7 słowa na sekundę (145–160 słów na minutę) przy `-s 1.0`. Szacunek:
`czas ≈ słowa / 2,5 + 0,4 × akapity`. Spot 30 s mieści ok. 70–75 słów, 15 s — ok. 35. Tekst angielski
jest zwykle o 10–20% krótszy od polskiego oryginału — przelicz przed nagraniem pod gotowy film.

## Pisanie tekstu pod lektora

- Zdania do 20 słów, jedna myśl na zdanie, ważna informacja na końcu.
- Liczby, daty, ceny i adresy zapisuj tak, jak mają zabrzmieć („twenty percent off”, „danaco dot com”).
- Interpunkcja steruje pauzami; pusty wiersz to pauza akapitowa (`scripts/lektor.py --pauza`).
- Jeden wykrzyknik na komunikat; bez nawiasów, ukośników i list wypunktowanych.
- Nazwy marek sprawdź `scripts/przeglad-wymowy.py` i zapisz poprawki (słowo w nawiasie kwadratowym
  z fonemami IPA w nawiasie okrągłym) w słowniku projektu.
- Tłumaczenie tekstu na angielski przed nagraniem: `translateLocally` (szkic) albo `madlad`, zawsze
  z redakcją człowieka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kokoro` · danaco-id-0502 · plik `references/publikacja-i-kontrola.md`
