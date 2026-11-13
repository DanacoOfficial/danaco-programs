---
skill: audiocpp-audiocpp-cli
danaco-id: danaco-id-0484
program: audiocpp-audiocpp_cli
plik: references/minimax-music3-music.md
temat: "Generowanie muzyki modelem MiniMax Music 3 na CPU: polecenie, tekst z sekcjami, czas według RTF, obróbka wyniku sox ffmpeg, kontrola jakości"
---

# Generowanie muzyki modelem MiniMax Music 3 na CPU

## Kiedy czytać ten plik

Czytaj go, gdy generujesz muzykę zadaniem `gen` z rodziną `minimax_music3`, gdy planujesz czas i zasoby według RTF, gdy układasz tekst piosenki z sekcjami albo
gdy obrabiasz i kontrolujesz wygenerowany utwór. Zadania i opcje ogólne opisuje `references/tasks-and-options.md`.

## Polecenie

Pakiet leży w `/danaco-nexus/danaco-programs/models/muzyka/minimax-music3-gguf`. Tekst piosenki jest obowiązkowy; podkład bez śpiewu uzyskasz z `--lyrics '[Instrumental]'`.

```bash
M=/danaco-nexus/danaco-programs/models/muzyka/minimax-music3-gguf
nohup nice -n 10 timeout 3600 audiocpp-audiocpp_cli --task gen --family minimax_music3 --model $M \
  --backend cpu --threads 12 \
  --text 'spokojny fortepian, wolne tempo' --lyrics '[Instrumental]' \
  --request-option duration_sec=5 --seed 7 \
  --session-option minimax_music3.language_model_gguf=language_model_q4_k.gguf \
  --session-option minimax_music3.rvq_depth_decoder_gguf=rvq_depth_decoder_q4_k.gguf \
  --session-option minimax_music3.flow_transformer_gguf=transformer_q4_k.gguf \
  --metrics --out muzyka.wav > gen.log 2>&1 &
```

To samo robi skrypt `scripts/generuj-muzyke-w-tle.sh "OPIS" SEKUNDY ZIARNO PLIK`. Zawsze: tło, limit czasu, niski priorytet, krótki fragment na próbę, dopiero potem
długość docelowa.

## Tekst z sekcjami

Tekst z sekcjami podajesz w jednym argumencie:

```bash
--lyrics $'[Verse]\nPierwsza zwrotka\n[Chorus]\nRefren'
```

Język śpiewu zależy od modelu. Polskie teksty śpiewa poprawniej ACE-Step (`acestep-cpp`), więc przy zleceniu z polskim tekstem wybierz ten program, a model
MiniMax Music 3 zostaw na podkłady i muzykę, w której liczy się barwa.

## Pomiar i planowanie czasu

Pomiar z 01.10.2026 (obciążenie serwera około 5, 12 wątków, `nice 10`): 4,99 s muzyki (stereo, 44,1 kHz) w 163,8 s, czyli RTF 32,8. Szczyt pamięci wyniósł 8,76 GB,
a średnio zajęte było 11,6 rdzenia. Wiersze `--metrics` w dzienniku to `metrics.wall_ms`, `metrics.audio_duration_ms`, `metrics.rtf`, `metrics.x_realtime`,
`metrics.sample_rate` i `metrics.channels`.

Czas docelowy oszacuj mnożeniem RTF z próby przez długość utworu i dodaniem czasu ładowania:

| Długość utworu | Szacowany czas przy RTF 33 |
|---|---|
| 5 s | około 3 minuty |
| 30 s | około 16–17 minut |
| 2 minuty | ponad godzina |

Pierwsze uruchomienie czyta z dysku około 9 GB wag; kolejne korzystają z pamięci podręcznej systemu plików i startują szybciej. Przy utworach dłuższych niż
kilkadziesiąt sekund zwiększ limit `timeout` i sprawdź obciążenie serwera.

## Zasoby serwera

```bash
uptime
free -g | head -2
nproc
ps -eo pid,ni,pcpu,rss,etime,cmd --sort=-pcpu | head -5
```

Gdy obciążenie przekracza 20, odłóż zadanie albo zmniejsz liczbę wątków. Gdy w `ps` widać już `audiocpp_cli` lub `acestep`, nie uruchamiaj drugiego dużego modelu
równolegle, bo oba zwolnią więcej niż dwukrotnie i mogą wyczerpać pamięć. Postęp śledzisz przez `tail -f gen.log`.

## Obróbka wyniku

Wynik modelu bywa cichy i ma ostre początki oraz końce. Łańcuch po generowaniu:

```bash
sox muzyka.wav przyciete.wav silence 1 0.05 0.1% reverse silence 1 0.05 0.1% reverse
sox przyciete.wav fade.wav fade t 0.05 -0 1.5
ffmpeg -y -i fade.wav -af loudnorm=I=-14:TP=-1:LRA=11 -ar 48000 glosnosc.wav
ffmpeg -y -i glosnosc.wav -c:a libmp3lame -q:a 2 utwor.mp3
```

Próba z 01.10.2026 (seed 7, 5 s): plik 881 KB, stereo 44,1 kHz, 4,99 s, głośność średnia -16,0 dB, szczyt -4,4 dB, bez przesterowania, ale ciszej niż typowe
utwory. Normalizacja do -14 LUFS jest odpowiednia dla serwisów muzycznych.

## Kontrola przed oddaniem

```bash
sox --i muzyka.wav
ffmpeg -hide_banner -i muzyka.wav -af volumedetect -f null - 2>&1 | grep -E 'mean_volume|max_volume'
ffmpeg -hide_banner -i muzyka.wav -af silencedetect=n=-50dB:d=1 -f null - 2>&1 | grep silence_
sox muzyka.wav -n spectrogram -o spektrogram.png
```

Wynik z `max_volume: 0.0 dB` oznacza przesterowanie, więc znormalizuj go z limitem szczytu. Jeśli śpiew ma zawierać zamówiony tekst, sprawdź go transkrypcją
`whisperx`; gdy transkrypcja nie przypomina tekstu, zmień seed, skróć tekst albo przejdź na `acestep-cpp`.

## Zapis parametrów

Dla porównania wersji z różnymi ziarnami zapisuj parametry w nazwie pliku (na przykład `muzyka_s7_t30.wav`) i w osobnym pliku `parametry.txt`: opis, tekst, seed,
długość, kwantyzacja, liczba wątków. Wynik bez zapisanych parametrów jest nieodtwarzalny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-cli` · danaco-id-0484 · plik `references/minimax-music3-music.md`
