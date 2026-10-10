---
name: whisperx
description: "Transkrybuje nagrania na CPU bez sieci (WhisperX 3.8.6: faster-whisper 1.2.1, wyrównanie słów wav2vec2 dla polskiego, diaryzacja pyannote 4) do TXT, SRT, VTT, TSV i JSON z czasami słów i podziałem na mówców, tłumaczy mowę na angielski; skrypty paczki mierzą WER i budują napisy według norm czytelności. Używaj zawsze, gdy trzeba ustalić, kto mówi kiedy, uzyskać dokładne czasy słów do animacji lub synchronizacji ust, podpowiedzieć nazwy własne, zmierzyć jakość transkrypcji albo sprawdzić lektora wobec tekstu. Szybki tekst i napisy bez mówców daje parakeet (kilkadziesiąt razy szybszy), własny kod na faster-whisper python-mowa, synteza mowy piper i python-lektor-*."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0535
  program: whisperx
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "3.8.6"
---

# whisperx — transkrypcja, czasy słów, mówcy

`whisperx` (`/danaco-nexus/danaco-programs/bin/whisperx`, środowisko
`/danaco-nexus/danaco-programs/dzwiek/whisperx/srodowisko`) łączy Whisper (faster-whisper/CTranslate2),
wykrywanie mowy, wyrównanie słów modelem wav2vec2 i diaryzację pyannote. Nakładka ustawia
`HF_HUB_CACHE=/danaco-nexus/danaco-programs/modele/muzyka/hf/hub`; wszystkie modele są na dysku.

## Kiedy `whisperx`, a kiedy `parakeet`

| Zadanie | Program |
|---|---|
| szybki tekst i napisy, wiele plików | `parakeet` (40 s mowy w 13 s wobec 317 s `whisperx` przy obciążonym serwerze) |
| kto mówi kiedy (diaryzacja) | `whisperx --diarize` |
| czasy słów ±20 ms z oceną pewności (`score`) do lip-sync | `whisperx` z wyrównaniem |
| nazwy własne z podpowiedzią | `whisperx --initial_prompt` |
| tłumaczenie mowy na angielski | `whisperx --task translate` |
| własny kod na faster-whisper | `python-mowa` |

## Modele i obowiązkowe opcje

| Element | Wartość |
|---|---|
| modele | `--model turbo` (large-v3-turbo) i `--model medium`; domyślny `small` i `tiny` nie działają |
| wyrównanie PL | `jonatasgrosman/wav2vec2-large-xlsr-53-polish` offline |
| diaryzacja | `--diarize --diarize_model pyannote/speaker-diarization-community-1` (bez tokenu HF) |

Zawsze: `--model turbo --language pl --compute_type int8 --device cpu --threads 4 --model_cache_only True`
oraz `OMP_NUM_THREADS=4 nice -n 10 timeout …`. Ostrzeżenia o `torchcodec`, „Lightning automatically
upgraded”, „No --hf_token provided” są nieszkodliwe. Ładowanie modeli na obciążonym serwerze trwa
minutę i dłużej — partię plików podawaj w jednym wywołaniu.

## Jakość (02.10.2026, tekst 94 słów, ok. 41 s, głosy Pipera)

| Nagranie | medium | turbo |
|---|---|---|
| gosia, czyste | 4,3% / 15,0 s | 4,3% / 13,2 s |
| darkman, czyste | 5,3% / 15,0 s | 6,4% / 12,7 s |
| gosia + szum różowy | 3,2% / 18,3 s | 4,3% / 14,3 s |
| gosia + pogłos, pasmo 3 kHz | 4,3% / 15,9 s | 5,3% / 11,8 s |

Błędy to głównie liczby słownie zapisane cyframi (nie błąd treści), nazwy własne („Danaco” →
„Donaco”) i pojedyncze odmiany. Mowa syntetyczna jest łatwa — na nagraniu klienta zmierz WER
na 1–2 minutach (przepis 2). Próg: poniżej 5% — lekka korekta; 5–15% — korekta człowieka; powyżej
15% — sprawdź nagranie (`deep-filter`), język i model.

## Przepisy

### Przepis 1. Transkrypcja do tekstu

```bash przepis
echo 'Dzień dobry, zapraszamy do biura w Warszawie.' | piper -q -m /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx -f mowa.wav
OMP_NUM_THREADS=4 nice -n 10 whisperx mowa.wav --model turbo --language pl --compute_type int8 --device cpu --threads 4 --model_cache_only True --no_align --output_dir wynik --output_format txt >/dev/null 2>&1
cat wynik/mowa.txt
# oczekiwane: Warszawie
# limit: 900
```

3 s mowy: 80 s przy obciążonym serwerze (prawie cały czas to ładowanie modelu). `--no_align` pomija
wyrównanie słów — szybciej, ale JSON ma wtedy tylko czasy segmentów. Wideo podawaj bezpośrednio.
Pełny wynik: `--output_format all` (txt, srt, vtt, tsv, json; JSON: `segments[].words[]` z `word`,
`start`, `end`, `score`; `score` poniżej 0,5 = słowo niepewne).

### Przepis 2. WER względem wzorca

```bash przepis
printf 'Dzień dobry, zapraszamy do biura firmy Danaco w Warszawie.\n' > wzorzec.txt
printf 'Dzień dobry. Zapraszamy do biura firmy Donaco w Warszawie.\n' > transkrypcja.txt
python3 "$SKILL_DIR/scripts/wer.py" wzorzec.txt transkrypcja.txt
# oczekiwane: WER 11.1% (1 błędów / 9 słów)
```

Normalizacja: małe litery, bez interpunkcji. Tak samo sprawdzisz lektora z syntezy: transkrypcja
nagrania porównana z tekstem źródłowym wykrywa pominięte i przekręcone słowa.

### Przepis 3. Napisy według norm z czasów słów

```bash przepis
cat > wynik.json <<'EOF'
{"segments":[{"words":[{"word":"Dzień","start":0.0,"end":0.3},{"word":"dobry,","start":0.3,"end":0.6},{"word":"zapraszamy","start":0.6,"end":1.2},{"word":"do","start":1.2,"end":1.3},{"word":"biura","start":1.3,"end":1.6},{"word":"w","start":1.6,"end":1.7},{"word":"Warszawie.","start":1.7,"end":2.4},{"word":"Prosimy","start":3.0,"end":3.5},{"word":"o","start":3.5,"end":3.6},{"word":"kontakt.","start":3.6,"end":4.1}]}]}
EOF
python3 "$SKILL_DIR/scripts/srt_ze_slow.py" wynik.json napisy.srt
sed -n '2,4p' napisy.srt
# oczekiwane: plansz 2, najdłuższa linia 23 zn
# oczekiwane: do biura w Warszawie.
```

`--max_line_width 42 --max_line_count 2` w tej wersji nie trzyma limitu (linie 46–51 znaków) i tnie
plansze w środku zdań. Skrypt buduje napisy z czasów słów: do 42 znaków w linii (`--znaki`, pion 9:16
`--znaki 32`), do 2 linii (`--linie`), do 7 s (`--max-s`), do 17 znaków/s (`--cps`), łamie po
interpunkcji, nie zostawia jednoliterowych wyrazów na końcu linii i nie łączy wypowiedzi różnych
mówców. Wymaga JSON z wyrównaniem (bez `--no_align`).

## Nazwy własne, mówcy, tłumaczenie

```bash
OMP_NUM_THREADS=4 nice -n 10 timeout 3600 whisperx rozmowa.wav --model turbo --language pl \
  --compute_type int8 --device cpu --threads 4 --model_cache_only True \
  --initial_prompt "Rozmowa o usługach firmy Danaco." \
  --diarize --diarize_model pyannote/speaker-diarization-community-1 --min_speakers 2 --max_speakers 2 \
  --output_dir wynik --output_format json
```

- `--initial_prompt` zamienił „Donaco” na „Danaco”; `--hotwords` nie pomógł. Pisz podpowiedź jak
  krótkie zdanie w stylu nagrania, z poprawną pisownią.
- Dialog 82 s, dwa głosy: granica mówców bezbłędna (41,5 s), całość z wyrównaniem i diaryzacją 54 s.
  Etykiety `SPEAKER_00/01` przypisz osobom ręcznie; pojedynczy mówca też dostaje `SPEAKER_00`.
  Znana liczba osób → `--min_speakers/--max_speakers`. Wtrącenia („mhm”) bywają przypisane źle.
- `--task translate` daje tekst wyłącznie po angielsku; inne języki — transkrypcja i tłumaczenie tekstu.
- Godzina nagrania to ok. 20 min (turbo, bez diaryzacji); uruchamiaj w tle z `timeout`.

## Kontrola przed oddaniem

1. WER na próbce albo lektura całości z poprawą nazw własnych.
2. Napisy: statystyka `srt_ze_slow.py` bez „za szybkich”; `ffmpeg -i film.mp4 -vf subtitles=napisy.srt
   -f null -` sprawdza, czy plik się parsuje.
3. Koniec ostatniego segmentu nie przekracza długości pliku (`ffprobe`).
4. Diaryzacja: liczba mówców zgodna z rzeczywistością, odsłuch kilku zmian mówcy.
5. Transkrypcje nagrań klientów trzymaj w katalogu projektu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `LocalEntryNotFoundError` | interpreter środowiska bez nakładki albo inny model | `whisperx` z `bin/`, `--model turbo` |
| nazwy własne przekręcone | brak kontekstu | `--initial_prompt` |
| linie napisów ponad 42 znaki | `--max_line_width` nie działa | `scripts/srt_ze_slow.py` |
| „brak czasów słów” w skrypcie napisów | `--no_align` | uruchom z wyrównaniem |
| zmyślone zdania („Dziękuję za uwagę”) | halucynacja na ciszy, muzyce, bełkocie | odsłuch fragmentu; popraw nagranie |
| tekst po angielsku | `--task translate` albo brak `--language pl` | `--language pl` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/wer.py` | gdy trzeba zmierzyć jakość transkrypcji albo sprawdzić lektora wobec tekstu (przepis 2) |
| `scripts/srt_ze_slow.py` | gdy napisy mają spełniać normy czytelności (przepis 3) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `whisperx` · danaco-id-0535 · plik `SKILL.md`
