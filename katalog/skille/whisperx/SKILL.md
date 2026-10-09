---
name: whisperx
description: "WhisperX 3.8.6 (faster-whisper 1.2.1 + wyrównanie wav2vec2 PL + diaryzacja pyannote 4) na CPU serwera Danaco: transkrypcja polskich nagrań do TXT/SRT/VTT/JSON z czasami słów (±20 ms) i podziałem na mówców, offline. Skill uczy pomiaru jakości (WER – references/wer.py; turbo i medium 3–6% na czystej mowie, odporne na szum i pogłos), wyboru modelu (turbo szybszy o 15–30%), podpowiadania nazw własnych (--initial_prompt naprawił „Donaco”→„Danaco”, --hotwords nie), poprawnych napisów (--max_line_width nie trzyma 42 znaków – references/srt_ze_slow.py buduje napisy z czasów słów: 42 zn./linia, 2 linie, ≤17 zn./s), diaryzacji i kontroli wyniku. Sięgaj przy „transkrypcja”, „napisy z nagrania”, „kto mówi kiedy”, „czasy słów do animacji/lip-sync”, „sprawdź, czy lektor przeczytał tekst”. Synteza mowy → piper/python-lektor-*; własny kod na faster-whisper → python-mowa."
---

# whisperx — transkrypcja, czasy słów, mówcy

WhisperX = Whisper (implementacja faster-whisper/CTranslate2) + detekcja mowy (VAD) + wyrównanie
słów modelem wav2vec2 + diaryzacja pyannote. Działa w pełni lokalnie na CPU.

Wszystkie liczby sprawdzono 02.10.2026 na danaco-nexus: tekst 94 słów (ok. 41 s) przeczytany
głosami Pipera `gosia` i `darkman`, wersje z szumem różowym, z pogłosem/echem i dialog dwóch
głosów (82 s). Mowa syntetyczna jest łatwiejsza niż nagranie z telefonu — traktuj WER poniżej jako
dolną granicę; na nagraniach klienta zmierz własny fragment (przepis 2).

## 1. Polecenie i modele

| Element | Wartość |
|---|---|
| Polecenie | `whisperx` — nakładka ustawia `HF_HUB_CACHE=/danaco-nexus/danaco-programs/modele/muzyka/hf/hub` (wcześniejsza pułapka z `HF_HOME` jest naprawiona) |
| Środowisko | `/danaco-nexus/danaco-programs/dzwiek/whisperx/srodowisko` (whisperx 3.8.6, faster-whisper 1.2.1, pyannote.audio 4.0.7) |
| Modele | `--model turbo` (faster-whisper-large-v3-turbo), `--model medium`; `tiny` nie działa (w pamięci jest inne repozytorium) |
| Wyrównanie PL | `jonatasgrosman/wav2vec2-large-xlsr-53-polish` — działa offline (186/186 słów z czasami) |
| Diaryzacja | `--diarize --diarize_model pyannote/speaker-diarization-community-1` (bez tokenu HF) |
| Skrypty | `references/wer.py` (miara błędów), `references/srt_ze_slow.py` (napisy według norm) |

Zawsze: `--language pl --compute_type int8 --device cpu --threads 8`, `OMP_NUM_THREADS=8 nice -n 19
timeout …`. Ostrzeżenia o `torchcodec`, `std(): degrees of freedom` i „No --hf_token provided” są
nieszkodliwe.

## 2. Jakość: modele i warunki (WER = odsetek błędnych słów)

| Nagranie | medium | turbo |
|---|---|---|
| gosia, czyste | 4,3% / 15,0 s | 4,3% / 13,2 s |
| darkman, czyste | 5,3% / 15,0 s | 6,4% / 12,7 s |
| gosia + szum różowy | 3,2% / 18,3 s | 4,3% / 14,3 s |
| gosia + pogłos i echo, pasmo 3 kHz | 4,3% / 15,9 s | 5,3% / 11,8 s |

Czasy dla 41 s nagrania bez wyrównania (ok. 0,3–0,4× czasu nagrania). Charakter błędów:
- **liczby słownie → cyfry** („dwudziestu czterech” → „24”) — to nie błąd treści; w porównaniach
  normalizuj albo pisz wzorzec cyframi;
- **nazwy własne** („Danaco” → „Donaco”) — naprawia podpowiedź (przepis 3);
- pojedyncze odmiany („usłudze” → „usłudzie”), drobne literówki.

Decyzja: **turbo** jako domyślny (szybszy, porównywalny); **medium** gdy turbo myli nazwy lub pomija
fragmenty — na obu zmierz WER na 1–2 minutach nagrania klienta z ręcznie poprawionym wzorcem.
Próg praktyczny: WER < 5% — napisy po lekkiej korekcie; 5–15% — potrzebna korekta człowieka;
> 15% — sprawdź jakość nagrania (odszumianie `deep-filter`), język, model.

### Przepis 1. Transkrypcja z czasami słów

```bash
OMP_NUM_THREADS=8 nice -n 19 timeout 3600 whisperx nagranie.wav --model turbo --language pl \
  --compute_type int8 --device cpu --threads 8 --initial_prompt "Rozmowa o usługach firmy Danaco." \
  --output_dir wynik --output_format all
# wynik/nagranie.{txt,srt,vtt,tsv,json}; json: segments[].words[] = {word, start, end, score}
```

Wideo podaje się bezpośrednio (dźwięk wyciąga ffmpeg). Czasy słów są dokładne: w dialogu
sklejonym na 41,50 s pierwsze słowo drugiego głosu miało `start` 41,52 s. `score` < 0,5 = słowo
niepewne (ręczna kontrola przy lip-sync i napisach prawnych). `--no_align` pomija wyrównanie
(szybciej, czasy tylko segmentów) — wtedy `srt_ze_slow.py` nie zadziała.

### Przepis 2. Zmierz WER na własnym materiale

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/whisperx/references/wer.py wzorzec.txt wynik/nagranie.txt
# WER 4.3% (4 błędów / 94 słów)
```

Wzorzec: ręcznie poprawiona transkrypcja 1–2 min nagrania. Normalizacja: małe litery, bez
interpunkcji. Tym samym sprawdzisz lektora z TTS: transkrypcja syntezy porównana z tekstem
źródłowym wykrywa pominięte i przekręcone słowa (skille `chatterbox`, `python-lektor-f5`).

### Przepis 3. Nazwy własne i słownictwo

```bash
whisperx nagranie.wav --model turbo --language pl --compute_type int8 --threads 8 \
  --initial_prompt "Rozmowa o usługach firmy Danaco. Produkty: Nexus, Qdrant, PostgreSQL." …
```

Sprawdzone: `--initial_prompt "Rozmowa o usługach firmy Danaco."` zamienił „Donaco” na „Danaco”;
`--hotwords "Danaco"` nie pomógł. Podpowiedź pisz jak krótkie zdanie w stylu nagrania, z poprawną pisownią i polskimi znakami;
sprawdź efekt na fragmencie z daną nazwą.

### Przepis 4. Napisy zgodne z normami czytelności

`--max_line_width 42 --max_line_count 2` w tej wersji **nie trzyma limitu** (linie 46–51 znaków)
i tnie plansze w środku zdań. Napisy buduj z czasów słów:

```bash
whisperx nagranie.wav --model turbo --language pl --compute_type int8 --threads 8 \
  --output_dir wynik --output_format json
python3 /danaco-nexus/danaco-programs/katalog/skille/whisperx/references/srt_ze_slow.py wynik/nagranie.json napisy.srt
# plansz 9, najdłuższa linia 42 zn, za szybkich (> 17.0 zn/s) 0
```

Normy (polskie napisy dla wideo): do 42 znaków w linii, do 2 linii, 1–7 s na planszę, prędkość
czytania do ok. 15–17 znaków/s, łamanie po interpunkcji, bez jednoliterowych wyrazów na końcu
linii, plansza nie przechodzi przez zmianę mówcy. Skrypt ma opcje `--znaki`, `--linie`, `--max-s`,
`--cps` (pion 9:16: `--znaki 32`). Kontrola gotowego pliku: `python3 /danaco-nexus/danaco-programs/katalog/skille/napisy-srt/references/kontrola_srt.py napisy.srt`
(wynik tego przepisu: 1 uwaga; napisy z `--max_line_width`: 18). Dalsza obróbka (przesunięcia,
łączenie): skill `napisy-srt`;
wypalenie: skill `ffmpeg-9` (przepis 5 tam).

### Przepis 5. Kto mówi (diaryzacja)

```bash
OMP_NUM_THREADS=8 whisperx dialog.wav --model turbo --language pl --compute_type int8 --threads 8 \
  --diarize --diarize_model pyannote/speaker-diarization-community-1 --min_speakers 2 --max_speakers 2 \
  --output_dir wynik --output_format json
```

Dialog 82 s, dwa głosy: granica mówców bezbłędna (41,5 s), 54 s całości z wyrównaniem
i diaryzacją. Etykiety `SPEAKER_00/01` przypisz osobom ręcznie (posłuchaj pierwszej wypowiedzi
każdej). Pojedynczy mówca też dostaje `SPEAKER_00` — liczba unikalnych etykiet ≠ dowód na wiele
osób. Znana liczba osób → `--min_speakers/--max_speakers` (mniej fałszywych podziałów). Nakładające
się głosy i krótkie wtrącenia („mhm”) bywają przypisane złej osobie.

### Przepis 6. Wiele plików, długie nagrania

```bash
whisperx a.wav b.wav c.mp4 --model turbo --language pl --compute_type int8 --threads 8 --output_dir wynik --output_format srt
```

Model wczytuje się raz. Godzina nagrania to ok. 20 min (turbo, bez diaryzacji — ekstrapolacja z 0,32× czasu nagrania) — uruchamiaj
w `tmux` z `timeout`. Długie nagranie z muzyką/ciszą: VAD pomija fragmenty bez mowy; sprawdź, czy
koniec ostatniego segmentu odpowiada długości pliku.

### Przepis 7. Tłumaczenie

`--task translate` daje tekst **tylko po angielsku**. Inne języki: transkrypcja po polsku, potem
tłumaczenie tekstu (np. lokalny model `bielik`/`llama-cpp`) z zachowaniem czasów plansz.

## 3. Kontrola przed oddaniem

1. WER na próbce (przepis 2) albo lektura całości z poprawą nazw własnych.
2. Napisy: `srt_ze_slow.py` → statystyka bez „za szybkich”; `ffmpeg9 -i film.mp4 -vf subtitles=napisy.srt
   -f null -` (czy plik się parsuje).
3. Czasy rosną, koniec ≤ długości pliku (`ffprobe`); przesunięcie względem obrazu sprawdź na
   2–3 planszach w podglądzie.
4. Diaryzacja: liczba mówców zgodna z rzeczywistością, odsłuch kilku zmian mówcy.
5. Dane osobowe: transkrypcje nagrań klientów trzymaj w katalogu projektu, nie w `$TMPDIR`
   współdzielonym z próbami.

## 4. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `LocalEntryNotFoundError` | wywołano program środowiska z pominięciem nakładki / inne `HF_HUB_CACHE` | `whisperx` z `/danaco-nexus/danaco-programs/bin` |
| `--model tiny` nie działa | inne repozytorium w pamięci | `turbo` albo `medium` |
| nazwy własne przekręcone | brak kontekstu | `--initial_prompt` (przepis 3) |
| linie napisów > 42 znaków | `--max_line_width` nie działa | `srt_ze_slow.py` |
| `brak czasów słów` w skrypcie napisów | uruchomiono z `--no_align` | bez `--no_align` |
| liczby jako cyfry | zachowanie Whispera | normalizacja przy porównaniu; w napisach to zwykle pożądane |
| transkrypcja zmyśla zdania („Dziękuję za uwagę”, „Dzięki za oglądanie!”) | halucynacja na ciszy, muzyce albo bełkocie (tak „przeczytał” nieudaną syntezę F5) | sprawdź fragment odsłuchem; dla syntezy — popraw nagranie |
| tekst po angielsku | `--task translate` albo brak `--language pl` przy krótkim nagraniu | `--language pl` |

## 5. Łączenie z innymi programami

`deep-filter` (odszumienie przed transkrypcją nagrań terenowych) · `ffmpeg-9` (wypalanie, ścieżka
napisów) · `napisy-srt` (obróbka SRT) · `pycaps` (animowane napisy słowo po słowie) ·
`musetalk`/`latentsync` (czasy słów do synchronizacji ust) · `python-mowa` (własny kod na
faster-whisper) · lektorzy TTS (kontrola treści).

## 6. Licencje

WhisperX BSD-2-Clause; faster-whisper MIT; modele Whisper (OpenAI) MIT; wav2vec2 XLSR polski
(jonatasgrosman) Apache-2.0; pyannote.audio MIT, model `speaker-diarization-community-1` —
CC-BY-4.0.
