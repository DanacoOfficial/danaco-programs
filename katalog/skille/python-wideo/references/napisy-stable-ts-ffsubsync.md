---
skill: python-wideo
danaco-id: danaco-id-1164
program: python-wideo
plik: references/napisy-stable-ts-ffsubsync.md
temat: "Napisy w środowisku wideo: stable-ts (transkrypcja z czasami słów, lokalny model) i ffsubsync (dopasowanie napisów do mowy)"
---

# Napisy: stable-ts i ffsubsync

## Kiedy czytać ten plik

Czytaj, gdy potrzebne są napisy z dokładnymi czasami słów albo gdy gotowe napisy „uciekają” względem mowy po
zmianie montażu. Sama transkrypcja bez dopasowania do montażu to zadanie dla `whisperx`.

## 1. stable-ts (Whisper z czasami słów)

```bash
bash $SKILL_DIR/scripts/slowa-stable-ts.sh nagranie.wav napisy.srt pl segmenty
bash $SKILL_DIR/scripts/slowa-stable-ts.sh nagranie.wav slowa.srt pl slowa
```

Model leży lokalnie (`/danaco-nexus/danaco-programs/modele/mowa/openai-whisper`, wyłącznie `turbo`). stable-ts szuka go
w `$XDG_CACHE_HOME/whisper`, więc skrypt tworzy tymczasowy katalog podręczny z dowiązaniem; bez tego program próbuje
pobrać model z sieci. Inne nazwy modeli (`small`, `medium`) nie są pobrane.

- Wynik `segmenty`: jedna ramka na zdanie. Wynik `slowa`: jedna ramka na słowo z podświetleniem słowa w znaczniku
  `<font color>` (styl karaoke); wypal go `ffmpeg` (filtr `subtitles`) albo użyj w programie `pycaps`.
- Pomiar: 6,9 s mowy to ok. 60 s całości (ładowanie modelu i rozpoznawanie ok. 5,5 s na sekundę nagrania na obciążonym serwerze).
- Rozpoznawanie myli nazwy własne („Danaco”); poprawiaj tekst, nie czasy.
- Opcje CLI (`python-wideo -m stable_whisper --help`): `--output`, `--output_format` (srt, vtt, ass, json, tsv, txt),
  `--word_level`, `--segment_level`, `--language`, `--device`, `--model_dir`.
- Przy importowaniu modułu pojawia się podpowiedź `custom_operation` w wyjściu: to informacja, nie błąd.

## 2. ffsubsync (dopasowanie gotowych napisów)

```bash
python-wideo -m ffsubsync.ffsubsync film.mp4 -i napisy.srt -o napisy-zsync.srt
```

Wywołanie `python-wideo -m ffsubsync` (bez `.ffsubsync`) kończy się błędem „is a package and cannot be directly
executed”. Program porównuje aktywność mowy w ścieżce dźwiękowej z czasami napisów i dobiera przesunięcie oraz
rozciągnięcie; treści napisów nie czyta. Ramki, które po przesunięciu wypadają przed początek filmu, są pomijane
(komunikat „Skipped subtitle … Start time < 0”). Próba z 3 ramkami zajęła 0,6 s.

Ocena wyniku: porównaj początek pierwszego zdania w napisach z początkiem mowy (np. fala w `ffmpeg … showwavespic` albo
odsłuch fragmentu); ffsubsync nie jest nieomylny przy krótkich napisach i długich ciszach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-wideo` · danaco-id-1164 · plik `references/napisy-stable-ts-ffsubsync.md`
