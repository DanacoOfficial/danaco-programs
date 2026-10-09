---
name: moss-tts
description: "MOSS-TTS — lektor (synteza mowy, TTS) po polsku na CPU przez llama.cpp z klonem głosu z krótkiej próbki WAV, sterowaniem długością nagrania i stabilnym czytaniem długich tekstów; wynik WAV 24 kHz mono. Sięgaj po niego, gdy potrzebne jest nagranie lektorskie PL (narracja, dialog kilku głosów sklejany z kwestii, voice-over do filmu, zapowiedź) w konkretnej barwie głosu z próbki albo o zadanej długości w sekundach — offline, bez klucza API; do szybkich szkiców wybierz piper/lekkie."
---

# moss-tts — lektor PL z klonem głosu (MOSS-TTS, llama.cpp, CPU)

## 1. Do czego służy, mocne strony, kiedy nie

MOSS-TTS (OpenMOSS) to autoregresyjny model mowy 8B (architektura „delay”, szkielet Qwen3) z tokenizerem
audio MOSS-Audio-Tokenizer. Na serwerze działa **bez PyTorcha**: szkielet przez `llama.cpp` (GGUF Q4_K_M),
głowice w NumPy, koder/dekoder audio w ONNX Runtime — wyłącznie CPU, bez sieci.

**Mocne strony (zmierzone 28.09.2026 na ns341156, 16 wątków):**
- **Poprawna, zrozumiała polszczyzna** — w kontrolnych transkrypcjach (faster-whisper) zwykłe zdania
  wyszły słowo w słowo; wyjątki to trzy opisane pułapki: treść próbki (przepis 3), znacznik pauzy
  (przepis 4), nazwa marki (przepis 9) — zob. `proby/transkrypcje-kontrolne.tsv`.
- **Klon głosu z próbki 3 s** (`--reference`), bez treningu; próbka w dowolnej częstotliwości —
  program sam przepróbkowuje (librosa) do 24 kHz.
- **Sterowanie długością w sekundach**: `--tokens N`, gdzie **1 s ≈ 12,5 tokenu** — `--tokens 50` dało
  dokładnie 4,08 s zamiast naturalnych 2,08 s, tekst nadal poprawny (przepis 5). Rzadkość wśród
  lektorów na serwerze; przydatne do dopasowania kwestii do ujęcia filmu.
- **Szybszy niż się spodziewano**: RTF 3,4–6× (6,16 s mowy w 21 s pracy, przepis 9), ~7 s startu.
  Dłuższy tekst = lepszy RTF, bo stały koszt startu się rozkłada.
- **Długie nagrania**: model projektowany do narracji do ~1 h w jednym przebiegu (karta modelu); na tym
  serwerze limit jednego wywołania to `max_new_tokens: 3072` ≈ 4 min mowy.

**Kiedy NIE używać i czym zastąpić** (skille o tych samych nazwach w katalogu skilli):

| Potrzeba | Lepszy wybór | Dlaczego |
|---|---|---|
| szkic, podgląd tekstu, setki zdań | `piper` (0,4 s na zdanie, przepis 12), `lekkie` (Supertonic, sherpa-onnx) | RTF 0,05–0,13 zamiast 3–6 |
| finalny lektor PL z ekspresją/emocją | `chatterbox` | parametr `exaggeration`, mocna jakość PL |
| głos z samego opisu (bez próbki), 48 kHz studyjnie | `python-lektor-voxcpm` | tryb „głos z opisu” |
| inna barwa męska PL do porównania | `python-lektor-f5` (dostrojony „Marek”) | model dostrojony na polskim |
| klon z 6 s, 23 języki, przeniesienie głosu między językami | `chatterbox` | MIT; w próbie 02.10.2026 PQ 7,96 wobec 7,78 MOSS, 2× szybciej (XTTS wycofany 02.10.2026) |
| zamiana głosu w istniejącym nagraniu | `seed-vc` (środowisko glos-konwersja: Seed-VC, Applio/RVC) | to konwersja, nie TTS |

Nie używaj też: do klonowania głosu **bez zgody właściciela** (zasada serwera), do tekstów, w których
kluczowe są dokładne pauzy ze znaczników (przepis 4), ani wtedy, gdy wynik ma trafić do odbiorcy bez
odsłuchu lub kontroli transkrypcją (przepis 3 pokazuje, dlaczego).

## 2. Uruchamianie na serwerze Nexusa

Brak polecenia w `/danaco-nexus/danaco-programs/bin` — wołaj Pythona środowiska wprost (ścieżki z rejestru):
```
/danaco-nexus/danaco-programs/dzwiek/lektor/moss/srodowisko/bin/python -m moss_tts_delay.llama_cpp \
  --config /danaco-nexus/danaco-programs/dzwiek/lektor/moss/program/konfiguracja/cpu.yaml \
  --text "Tekst do przeczytania." --language pl --output wynik.wav [--reference probka.wav]
```
albo krócej gotowym skryptem tego skilla (sprawdzony, przepis 13):
`sh scripts/moss-mow.sh "Tekst." wynik.wav [probka.wav]` — zmienne `MOSS_JEZYK` (pl), `MOSS_WATKI` (16),
`MOSS_MAX` (3072), `MOSS_OPCJE` (dodatkowe opcje).

- Kod: `/danaco-nexus/danaco-programs/dzwiek/lektor/moss/program/src` (pakiet `moss-tts` 0.1.0, moduł
  `moss_tts_delay.llama_cpp`; mostek C `libbackbone_bridge.so` skompilowany na serwerze).
- Modele: `/danaco-nexus/danaco-programs/modele/lektor/moss-tts-gguf/` (`MOSS_TTS_Q4_K_M.gguf` 4,8 GB, `embeddings/`
  1,5 GB, `lm_heads/` 1,5 GB, `tokenizer/`) i `/danaco-nexus/danaco-programs/modele/lektor/moss-audio-tokenizer-onnx/`
  (14 GB, `encoder.onnx`, `decoder.onnx`).
- **Wersja wag**: rejestr i kod mówią „v1.5”, ale karta `moss-tts-gguf/README.md` wymienia 20 języków
  (zestaw MOSS-TTS 1.0; v1.5 ma 31), a funkcja v1.5 „znacznik `[pause Xs]`” działała słabo (przepis 4).
  Traktuj wagi jako MOSS-TTS 8B **1.0 w GGUF** z kodem 1.5. Polski jest obsługiwany w obu.
- Konfiguracja `cpu.yaml` (tylko do odczytu): `n_threads: 16`, `n_ctx: 4096`, `max_new_tokens: 3072`,
  `heads_backend: numpy`, `audio_backend: onnx`, temperatury tekstu 1,5 i audio 1,7, `audio_top_p 0,8`,
  `audio_top_k 25` (zalecane w karcie modelu). **Liczby wątków nie da się zmienić opcją** — trzeba skopiować
  YAML do katalogu roboczego i podać własny `--config` (robi to `scripts/moss-mow.sh`).
- Wynik: WAV PCM 16-bit, **24 000 Hz, mono**.

## 3. Piaskownica agenta (sprawdzone)

- `unshare -rn env HOME=<katalog tylko do odczytu>` (przepis 2) — działa **bez sieci** i bez prawa zapisu
  w HOME, kod 0. Program nic nie pobiera: wszystkie ścieżki modeli są w YAML.
- Z `HOME` i `TMPDIR` ustawionymi na świeże katalogi w katalogu roboczym (przepisy 1, 12, 13) — po
  przebiegu oba **puste**; `find ~` po wszystkich próbach nie pokazał żadnych plików moss/llama/numba.
  Jedynym plikiem jest `--output`.
- Uwaga dla łańcucha: interpreter środowiska `mowa` (używany przez `scripts/sprawdz-mowe.py`) przy starcie
  zostawia w `$TMPDIR` pliki `.ses` i `mat-debug-*.log` — ustaw `TMPDIR` na katalog roboczy zadania.
- **RAM: sprawdzone ponownie (`/usr/bin/time -v` na przepisie 1) — szczyt `Maximum resident set size`
  ok. 22,6 GB**, NIE „5 GB GGUF + 3 GB NumPy/ONNX” (~8 GB) jak wcześniej podawano — poprzedni szacunek
  pominął pliki ONNX `encoder.data`/`decoder.data` (po ok. 7,1 GB każdy) wczytywane przez tokenizer
  audio. Realne ryzyko przy planowaniu równoległych zadań na współdzielonym serwerze. Pojedynczo,
  z rozsądnym priorytetem: `nice -n 19 ionice -c3 timeout 900 …` — kolejkowanie ciężkich programów
  między zadaniami agenta zapewnia `run_program` automatycznie.

## 4. Opcje istotne w praktyce

Wszystkie opcje poza `--config`, `--reference`, `--output`, `--max-tokens`, `--low-memory`, `--profile`
i temperaturami trafiają **jako tekst do promptu modelu** (`processor.py`: pola „Instruction”, „Tokens”,
„Quality”, „Language”) — to wskazówki, nie twarde ustawienia.

| Opcja | Co robi | Wynik prób |
|---|---|---|
| `--language pl` | znacznik języka w prompcie | zalecany; bez niego też poprawnie (przepis 2) |
| `--reference plik.wav` | klon barwy z próbki (3–10 s) | działa; pułapka nakładania treści (przepis 3) |
| `--tokens N` | docelowa długość, 12,5 tokenu/s | dokładne: 50 → 4,08 s (przepis 5) |
| `--instruction "…"` | opis stylu | „mów powoli” nie zmienił tempa (przepis 6) |
| `--quality "…"` | opis jakości w prompcie | tekst wolny, nie przyspiesza; nie testowano wpływu |
| `--max-tokens N` | twardy limit kroków (≈ N/12,5 s) | < 33 → brak dźwięku, błąd (przepis 11) |
| `--audio-temp 1.0…1.7` | losowość barwy/prozodii | 1,0 poprawne, spokojniejsze (przepis 7) |
| `--text-temp`, `--audio-rep-penalty` | próbkowanie tekstu, kara powtórzeń | domyślne z karty modelu |
| `--low-memory` | ładuje części na żądanie | na CPU bez zysku (przepis 8) |
| `--profile` | tabela czasów: generacja, dekodowanie, RTF | na stdout; zawsze przy diagnozie |
| `--heads-backend`, `--n-gpu-layers` | GPU/torch | bez znaczenia: tylko CPU, brak torch |

Tekst może zawierać znaczniki `[pause 1.5s]`, IPA i pinyin (karta modelu) — patrz przepis 4.

## 5. Przepisy (przetestowane na ns341156, 28.09.2026)

Każde uruchomienie: przez wspólną kolejkę autorów dla ciężkich programów (`nice -n 19 ionice -c3
timeout 900`) — dla agenta tę kolejkę zapewnia `run_program` automatycznie.
Skróty: `PY=/danaco-nexus/danaco-programs/dzwiek/lektor/moss/srodowisko/bin/python`,
`CFG=/danaco-nexus/danaco-programs/dzwiek/lektor/moss/program/konfiguracja/cpu.yaml`, `M="-m moss_tts_delay.llama_cpp --config $CFG"`.
„Czas” = czas procesu (bez czekania na blokadę). Kontrola: `scripts/sprawdz-mowe.py` (transkrypcja).

**1. Podstawowe zdanie po polsku z profilem czasów**
```
env HOME="$PWD/home" TMPDIR="$PWD/tmp" $PY $M --text "Dzień dobry, to jest test." --language pl --output m1.wav --profile
```
Wynik: 2,08 s mowy, 99,9 KB, 24 kHz mono; czas 24 s: start potoku 12 s (pierwszy raz; później 6,4–7 s),
generacja 59 kroków w 10,7 s (5,5 kroku/s), dekodowanie 0,19 s, RTF 5,45. Transkrypcja: „Dzień dobry.
To jest test.” HOME i TMPDIR puste.

**2. Bez `--language`, bez sieci, HOME tylko do odczytu**
```
mkdir home-ro && chmod 555 home-ro
unshare -rn env HOME="$PWD/home-ro" $PY $M --text "Dzień dobry, to jest test." --output m2.wav
```
Wynik: kod 0, 1,92 s, czas ok. 19 s, transkrypcja słowo w słowo. Model rozpoznaje polski sam, ale
`--language pl` zostaw — karta modelu zaleca podawanie języka, gdy jest znany.

**3. Klon głosu z próbki — i pułapka nakładania się treści**
```
echo "Dzień dobry, to jest krótka próbka głosu." | /danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/piper -q \
  -m /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx -f probka.wav       # 3,17 s, 22 050 Hz
$PY $M --text "Dzień dobry, to jest test." --language pl --reference probka.wav --output m3.wav
$PY $M --text "Zapraszamy na prezentację nowej oferty." --language pl --reference probka.wav --output m3b.wav
```
Wynik: m3 (3,12 s) — transkrypcja **„Dzień dobry. To jest krótka próbka głosu.”**: model powtórzył
treść próbki zamiast zadanego tekstu, bo oba zaczynały się tak samo. m3b (3,20 s, czas 23 s) — poprawnie
„Zapraszamy na prezentację nowej oferty.” w barwie próbki. Reguła: **treść próbki musi się różnić od
tekstu do wygenerowania**, a każde nagranie z `--reference` sprawdzaj transkrypcją. Próbka w innej
częstotliwości (22 050 Hz) jest przepróbkowywana automatycznie. Podobieństwa barwy nie mierzono
obiektywnie — oceń odsłuchem.

**4. Znacznik pauzy `[pause 1.5s]` — działa zawodnie**
```
$PY $M --text "Dzień dobry.[pause 1.5s] To jest test." --language pl --output m4.wav
ffmpeg -hide_banner -nostats -i m4.wav -af silencedetect=n=-40dB:d=0.3 -f null - 2>&1 | grep silence_
```
Wynik: 4,08 s (zamiast ok. 2 s). `silencedetect` (−40 dB, szczytowo) widzi kilka odcinków ok. 0,4 s,
a miara RMS skryptu `sprawdz-mowe.py` — 2,6 s cichego fragmentu; w obu wypadkach pauza jest, ale drugie
zdanie zniekształcone — transkrypcja „Dzień dobry. **Pestest**.” Pauzy między zdaniami wstawiaj montażowo:
generuj zdania osobno i sklejaj z ciszą (`apad`, przepis 10), zamiast znaczników w tekście.

**5. Nagranie o zadanej długości (`--tokens`)**
```
$PY $M --text "Dzień dobry, to jest test." --language pl --tokens 50 --output m5.wav
```
Wynik: **4,08 s** (50 / 12,5 = 4,0 s), tekst poprawny, wolniejsze tempo; czas 16 s. Do dopasowania
kwestii do długości ujęcia: `--tokens $(echo "sekundy*12.5" | bc)`; nie schodź poniżej ok. 70% długości
naturalnej, bo mowa robi się pośpieszna (nie testowano skrajności).

**6. `--instruction` nie steruje tempem**
```
$PY $M --text "Dzień dobry, to jest test." --language pl --instruction "Mów powoli, spokojnym, ciepłym głosem." --output m6.wav
```
Wynik: 1,84 s — **krócej** niż bez instrukcji (2,08 s); tekst poprawny. Tempo reguluj `--tokens`
(przepis 5), a charakter głosu — próbką `--reference`.

**7. Niższa temperatura audio — spokojniej i przewidywalniej**
```
$PY $M --text "Dzień dobry, to jest test." --language pl --audio-temp 1.0 --output m7.wav
```
Wynik: 2,16 s, czas ok. 18 s, transkrypcja poprawna. Przy powtarzaniu nieudanego nagrania (seplenienie,
dziwna prozodia) obniż do 1,0–1,3 zamiast domyślnych 1,7; do lektora marki porównaj 2–3 warianty odsłuchem.

**8. `--low-memory` — bez korzyści na CPU**
```
$PY $M --text "Dzień dobry, to jest test." --language pl --low-memory --output m8.wav
```
Wynik: poprawnie, czas całkowity ok. 16 s (jak zwykle), ale dekodowanie 2,10 s zamiast 0,2 s (dekoder
ładowany dopiero po generacji), RTF 6,8. Tryb dla małych kart GPU; na tym serwerze (125 GB RAM) pomiń.

**9. Dłuższy tekst — skalowanie czasu**
```
$PY $M --text "Witamy w Danaco Nexus. Nasz asystent pomoże Ci przygotować materiały reklamowe w kilka minut." --language pl --output m9.wav --profile
```
Wynik: 6,16 s mowy, 110 kroków w 19,9 s, całość 21 s, **RTF 3,41**; 296 KB. Transkrypcja: „Witamy w
**Dana Konexus**…” — nazwa marki zlała się; nazwy własne sprawdzaj odsłuchem, w razie potrzeby pisz je
fonetycznie („Danako Neksus”) albo z przecinkiem/pauzą. Budżet: ok. 7 s startu + ok. 2,3 s pracy na
sekundę mowy (12,5 kroku na sekundę mowy ÷ 5,5 kroku/s) → 1 min mowy ≈ 2,5 min, pełny limit 3072 kroki
(ok. 4 min mowy) ≈ 9–10 min; RTF 3,41 tej próby jest wyższy, bo zawiera stały koszt startu.

**10. Dialog dwóch głosów (kwestie osobno + montaż)**
```
echo "Dzień dobry, mówi drugi lektor." | /danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/piper -q \
  -m /danaco-nexus/danaco-programs/modele/piper/pl_PL-darkman-medium.onnx -f probka2.wav
$PY $M --text "A ja odpowiadam drugim głosem." --language pl --reference probka2.wav --output m10.wav
ffmpeg -y -i m3b.wav -i m10.wav -filter_complex "[0:a]apad=pad_dur=0.4[a0];[a0][1:a]concat=n=2:v=0:a=1[a]" -map "[a]" dialog.wav
```
Wynik: m10 2,96 s (czas 24,5 s), dialog 6,56 s z pauzą 0,4 s; transkrypcja całości zgodna z obiema
kwestiami. Ten model czyta jednym głosem na wywołanie — dialog = pętla po kwestiach z różnymi próbkami.
Przykład (po normalizacji, MP3 16 kb/s, 13 KB): `proby/przyklad-dialog-16k.mp3`.

**11. Pułapka: za mały `--max-tokens` → brak dźwięku**
```
$PY $M --text "Dzień dobry, to jest test." --language pl --max-tokens 15 --output m11.wav
```
Wynik: kod **1**, „No audio codes generated / No audio generated”, brak pliku. Model ma opóźnienie 32
kroków (wzór: klatki audio ≈ kroki − 33), więc limit poniżej ~40 nic nie daje, a zbyt niski limit
**ucina** dłuższy tekst bez ostrzeżenia. Licz `--max-tokens ≥ 1,3 × 12,5 × przewidywane sekundy + 40`.

**12. Własna konfiguracja (mniej wątków, niższy limit)**
```
sed 's/^n_threads: 16/n_threads: 8/; s/^max_new_tokens: 3072/max_new_tokens: 1000/' $CFG > cpu-8watkow.yaml
env HOME="$PWD/home" TMPDIR="$PWD/tmp" $PY -m moss_tts_delay.llama_cpp --config cpu-8watkow.yaml --text "Dzień dobry, to jest test." --language pl --output m12.wav
```
Wynik: 8 wątków → 5,2 kroku/s (16 wątków: 5,2–5,7), czas ok. 18 s — połowa rdzeni prawie bez straty.
Na obciążonym serwerze używaj 8. HOME/TMPDIR puste. Porównanie: `piper` to samo zdanie w 0,4 s.

**13. Skrypt skilla + kontrola transkrypcją**
```
MOSS_WATKI=12 MOSS_MAX=400 sh scripts/moss-mow.sh "Nagranie gotowe do publikacji." wyniki/wynik.wav
TMPDIR="$PWD/tmp" /danaco-nexus/danaco-programs/dzwiek/mowa/srodowisko/bin/python scripts/sprawdz-mowe.py wyniki/wynik.wav
```
Wynik: 2,24 s mowy w 19,7 s; kontrola wypisała `wynik.wav 2.24 -8.9 0.04 Nagranie gotowe do publikacji.`
(sekundy, szczyt dBFS, najdłuższa cisza, transkrypcja). `sprawdz-mowe.py` używa lokalnego modelu
`/danaco-nexus/danaco-programs/modele/mowa` (faster-whisper, CPU): 14 plików w 9 s.

**14. Głośność do publikacji (EBU R128)**
```
ffmpeg-normalize m9.wav -t -16 -tp -1.5 -ar 48000 -c:a pcm_s24le -o m9-norm.wav -f
ffmpeg -hide_banner -nostats -i m9-norm.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:"
```
Wynik: przed −20,3 LUFS / −5,0 dBFS, po **−16,0 LUFS / −1,5 dBTP**, 48 kHz 24 bit, 0,3 s. Ostrzeżenie
„reverted to dynamic normalization” jest normalne dla mowy przy −1,5 dBTP; do trybu liniowego obniż cel
do −17 LUFS. Na wideo i web −16 LUFS, podcast −16 (stereo)/−19 (mono), telewizja −23 LUFS.

## 6. Jakość, wydajność, limity, typowe błędy

**Wydajność (zmierzona, 16 wątków, obciążenie 6–9):** start potoku 6,4–7 s (12 s przy pierwszym
wczytaniu plików), generacja **5,2–5,7 kroku/s** (≈ 0,43 s mowy na sekundę pracy), dekodowanie 0,2–0,6 s.
RTF 3,4 (6 s mowy) do 6 (2 s mowy); dla długich tekstów RTF zbliża się do ok. 2,3. Skracanie: dłuższe partie tekstu w jednym wywołaniu (start raz),
`--tokens` nie przyspiesza (dłuższe nagranie = więcej kroków), wątki 8–16 bez różnicy, `--low-memory`
szkodzi. Nie ma sensu wiele równoległych procesów — każdy dochodzi do ok. 22,6 GB RAM w szczycie
(sekcja wyżej), nie ~8 GB.

**Jakość na poziomie marki:**
1. Próbka `--reference`: 5–10 s czystego głosu (bez muzyki i pogłosu), treść **inna** niż tekst docelowy,
   mono, najlepiej 24 kHz lub wyżej; nagrania z `piper` służą tylko testom — do marki użyj głosu lektora
   za jego zgodą.
2. Tekst: pełne zdania z interpunkcją, liczby i skróty słownie (`num2words`: „2026” → „dwa tysiące
   dwudziesty szósty”), nazwy obce fonetycznie; długie teksty dziel na akapity po 1–3 zdania, generuj
   osobno, sklejaj z pauzami 0,3–0,6 s.
3. Każde nagranie: `sprawdz-mowe.py` (zgodność transkrypcji z tekstem, cisze) + odsłuch; przy błędzie
   powtórz z `--audio-temp 1.2`.
4. Mastering: odszumianie tylko w razie potrzeby (`deep-filter`), `ffmpeg-normalize` do −16 LUFS / −1,5 dBTP,
   eksport 48 kHz do wideo.

**Limity:** `n_ctx 4096` (prompt + próbka + generacja; długa próbka zjada kontekst — przy przekroczeniu
błąd „Prompt length … >= n_ctx”); `max_new_tokens 3072` ≈ 4 min mowy na wywołanie; wyjście 24 kHz mono
(nie 48 kHz — do wideo przepróbkuj, przepis 14).

**Typowe błędy:**
| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nagranie mówi treść próbki | tekst zaczyna się jak próbka | inna próbka albo inny początek tekstu (przepis 3) |
| „No audio generated”, kod 1 | `--max-tokens` < ~40 | podnieś limit (przepis 11) |
| urwany koniec długiego tekstu | limit `max_new_tokens` | własny YAML z wyższym limitem, dziel tekst |
| zniekształcenie po `[pause …]` | znacznik słabo wspierany w tych wagach | pauzy montażowo (przepis 10) |
| nazwa marki niewyraźna | model zgaduje wymowę | zapis fonetyczny, osobne zdanie |
| „Prompt length … >= n_ctx” | za długa próbka lub tekst | próbka ≤ 10 s, tekst dziel na części |
| bardzo wolno | inne ciężkie procesy na serwerze | blokada `flock`, `nice`, 8 wątków |

## 7. Łączenie z innymi programami

- **Tekst → lektor:** `bielik-minitron`/`bielik` (szkic tekstu) → `typograf` → `num2words` dla liczb →
  `moss-tts` → `sprawdz-mowe.py` → `ffmpeg-normalize` → montaż.
- **Podgląd przed finałem:** najpierw `piper` (0,4 s), zatwierdzenie tekstu, dopiero potem `moss-tts`
  (ok. 3–6× dłużej niż nagranie).
- **Film:** długość ujęcia z `ffprobe` → `--tokens` (przepis 5) → `ffmpeg9 -i wideo.mp4 -i lektor.wav
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest wynik.mp4`; napisy: `whisperx` na nagraniu
  → `srt`, `pycaps`.
- **Podkład:** muzyka (`ace-step`, `stable-audio`) pod lektorem: `ffmpeg … -filter_complex
  "[1:a]volume=0.15[m];[0:a][m]amix=inputs=2:duration=first"` albo sidechain (`sidechaincompress`).
- **Kontrola:** `ffprobe` (24 kHz mono), `ffmpeg -af ebur128` (LUFS), `silencedetect` (pauzy),
  `sprawdz-mowe.py` / `whisperx` (treść), `audiowaveform` (obraz fali do akceptacji klienta).

## 8. Licencja

- **Modele MOSS-TTS** (szkielet GGUF, embeddingi, głowice) i **MOSS-Audio-Tokenizer**: **Apache License 2.0**
  (karta `moss-tts-gguf/README.md`: `license: apache-2.0`; README repozytorium: „Models in MOSS-TTS Family
  are licensed under the Apache License 2.0”) — użycie komercyjne dozwolone.
- **Kod** `moss-tts` (OpenMOSS): Apache-2.0 (`src/LICENSE`); **llama.cpp**: MIT; **ONNX Runtime**: MIT.
- **Klon głosu**: licencja modelu nie zastępuje zgody osoby, której głos jest klonowany — na serwerze
  obowiązuje zasada „głos z próbki tylko za zgodą właściciela”; zachowaj zgodę w dokumentacji projektu.
  Rozważ oznaczenie nagrania jako wygenerowanego (`c2patool`).
