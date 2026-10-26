---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/napisy-lektor-muzyka.md
temat: "Napisy słowo po słowie, lektor i muzyka do kompozycji HyperFrames z programów katalogu zamiast brakujących modułów"
---

# Napisy, lektor i muzyka

## Kiedy czytać ten plik

Czytaj, gdy kompozycja ma napisy synchronizowane ze słowami, lektora albo podkład muzyczny. Moduły
HyperFrames `transcribe` (silnik whisper), `tts` (Kokoro) i muzyka lokalna nie są zainstalowane, więc źródłem
są programy katalogu, a HyperFrames tylko importuje wynik.

## 1. Skąd co brać

| Potrzeba | Moduł HyperFrames (brak) | Na serwerze |
|---|---|---|
| lektor po polsku | `hyperframes tts` | `piper` (szybki, głosy pl_PL w `/danaco-nexus/danaco-programs/models/piper`), `python-lektor-voxcpm`, `python-lektor-chatterbox`, `python-lektor-f5`, `python-lektor-openvoice`, `python-lektor-lekkie`, `kokoro` |
| słowa z czasami | `hyperframes transcribe` z nagrania | `whisperx`, potem import JSON (rozdz. 2) |
| muzyka w tle | generowanie lokalne | `acestep-ace-lm` i `acestep-ace-synth`, `python-stable-audio` |
| miks i głośność | — | atrybuty `data-volume`, `data-fade-in`, `data-fade-out` w kompozycji; pomiar `ffmpeg -af ebur128` |

Lektora i muzykę generuj przed budową kompozycji: długość nagrania ustala `data-duration` sceny, a nie
odwrotnie. Dźwięk dodajesz elementem `<audio id="glos" src="glos.wav" data-start="0" data-duration="5.5">`;
`id` jest obowiązkowe.

## 2. Napisy słowo po słowie

```bash
echo 'Dzień dobry. Przestrzeń pracy Danaco Nexus pamięta kontekst.' \
  | piper -q -m /danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx -f glos.wav
OMP_NUM_THREADS=8 nice -n 19 whisperx glos.wav --model turbo --language pl --compute_type int8 \
  --threads 8 --output_dir tr --output_format json
python3 $SKILL_DIR/scripts/napisy-z-whisperx.py tr/glos.json slowa.json --popraw "da na co=Danaco"
hyperframes transcribe slowa.json        # Imported N words from words-json format → transcript.json
```

Pomiar: 5,5 s lektora transkrybowało się 17,5 s (`turbo`, `int8`, 8 wątków). Pułapki:

- JSON z whisperx nie jest rozpoznawany wprost (`Unrecognized JSON transcript format`); oczekiwane są
  `[{text, start, end}]`, whisper.cpp albo OpenAI `words[]`. Konwersję robi `scripts/napisy-z-whisperx.py`; słowa bez
  czasów (liczby, skróty) są pomijane i skrypt podaje ich liczbę — uzupełnij je ręcznie.
- Import SRT gubi czasy słów (całe frazy jako jedno „słowo”). Napisy karaoke i podświetlanie słów buduj zawsze
  z JSON-a ze słowami.
- Rozpoznawanie myli nazwy własne („Danaco” jako „da na co”). Użyj `--popraw` albo przejrzyj `transcript.json`
  i popraw pola `text` bez ruszania czasów.
- `hyperframes transcribe plik.wav` (z nagrania) szuka whisper.cpp i zawodzi; z `--optional` kończy się
  kodem 0 bez napisów — nie bierz tego za sukces.
- Eksport z transkrypcji do SRT lub VTT: `hyperframes transcribe transcript.json --to srt -o napisy.srt`.

## 3. Warstwa napisów w kompozycji

Z `transcript.json` zbuduj jeden element na słowo albo na frazę z `data-start` i `data-duration` równymi czasom
słowa; podświetlenie aktualnego słowa to tween `opacity` albo koloru w osi GSAP na tych samych czasach.
Zasady, które psują napisy najczęściej:

- Napisy leżą w jednej ścieżce, zawsze w polu bezpiecznym (dla 9:16 poza dolnymi ok. 20% kadru, gdzie platformy
  rysują własne elementy).
- Napis musi mieścić się w ramce: `max-width` i `fitTextFontSize`, nigdy `<br>`.
- Kontrast tekstu sprawdza `hyperframes check` (WCAG AA); napis na zmiennym tle dostaje półprzezroczyste tło.
- Zakończ napis chwilę przed końcem lektora; ostatnie słowo znikające razem z dźwiękiem wygląda na ucięte.

## 4. Muzyka i głośność

Podkład ma być cichszy od głosu: `data-volume="0.25"` dla podkładu i `1` dla lektora jako punkt wyjścia, potem
pomiar. Ścieżkę podkładu skróć do długości filmu i dodaj wyjście `data-fade-out="1.5"`. Głośność gotowego filmu
sprawdź po renderze: `ffmpeg -i film.mp4 -af ebur128 -f null -` i odczytaj `Integrated loudness`
(cel dla mowy w sieci ok. −16 LUFS). Obniżanie podkładu pod głos wykonuje się ścieżką głośności `data-automation`
(wzmianka w `hyperframes docs data-attributes`); przed użyciem sprawdź ją lintem i krótką próbą renderu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/napisy-lektor-muzyka.md`
