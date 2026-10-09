---
name: acestep-cpp
description: "Natywny silnik C++ (ggml/llama.cpp) do generowania muzyki z opisu tekstowego — jedyny silnik ACE-Step 1.5 na serwerze (wersję PyTorch `python-muzyka-ace` i skill `ace-step` wycofano 02.10.2026), w dwuetapowym potoku `acestep-ace-lm` (tekst→teksty piosenki+kody audio) → `acestep-ace-synth` (kody→dźwięk, MP3/WAV). Sięgaj po ten skill do generowania podkładów/piosenek gdy liczy się przewidywalna, zmierzona wydajność CPU i mniejszy narzut startowy niż pełny stos Python; użyj `acestep-ace-server` do stałej usługi HTTP zamiast wywoływania CLI za każdym razem; cover i repaint (poprawka fragmentu) przez `acestep-ace-synth --src-audio`. WAŻNE: domyślnie (`use_cot_caption: true`) model językowy potrafi twórczo PRZEPISAĆ podany opis stylu na zupełnie inny (potwierdzone testem) — ustaw `use_cot_caption: false`, żeby zachować dosłowny opis."
---

# acestep-cpp — natywny silnik C++ generowania muzyki (ACE-Step, ggml)

## Do czego służy i mocne strony

`acestep-cpp` to reimplementacja rodziny modeli ACE-Step w C++ na silniku `ggml` (ten sam rdzeń co
`llama.cpp`), z modelami skwantyzowanymi do formatu GGUF. Potok pracy jest jawnie dwuetapowy:
**`ace-lm`** (model językowy 5Hz: z opisu i parametrów generuje tekst piosenki + skwantyzowane „kody
audio" — reprezentację utworu w przestrzeni ukrytej) → **`ace-synth`** (DiT + VAE: zamienia kody
audio na falę dźwiękową, koduje do MP3/WAV). Dodatkowo `acestep-ace-server` uruchamia to jako stałą
usługę HTTP (`/synth`, `/understand`, `/vae`, `/health`, `/props`) zamiast dwóch osobnych wywołań CLI
za każdym razem.

Mocne strony:
- **Bardzo szczegółowe, zmierzalne logi wydajności per etap** — potwierdzone testem: `ace-lm` podaje
  dokładny czas prefill/decode i tokeny/s; `ace-synth` podaje osobno czas enkodowania warunku,
  wczytania/odładowania każdego modelu, czas DiT per krok, czas dekodowania VAE i czas enkodowania
  MP3 (z dokładnym współczynnikiem względem czasu rzeczywistego).
- **Brak narzutu PyTorch/Pythona** — silnik natywny C++: w porównaniu z wycofaną wersją Python ok. 23 s
  zamiast 55 s na utwór 15–20 s i 3,3–4,0 GB zamiast 24,6 GB RAM (przepis 13).
- **Jawne zarządzanie pamięcią między etapami** — log pokazuje wprost „Unload LM"/„Load DiT"/„Unload
  DiT"/„Load VAE-Dec" — modele są wczytywane i zwalniane pojedynczo, nie wszystkie naraz, co ogranicza
  szczytowe zużycie pamięci na współdzielonym serwerze.
- **Wiele wariantów modelu do wyboru** (w `/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf/`):
  `acestep-v15-turbo` (szybki, 8 kroków), `acestep-v15-base`/`sft`, warianty `xl-*` (większe, wyższa
  jakość, wolniejsze) — wybór przez pole `synth_model` w JSON żądania.

## Kiedy NIE używać i czym zastąpić

- **Precyzyjna, nutowa kompozycja** (dokładna melodia, akordy) — `csound`/`lilypond` + `fluidsynth`/
  `musescore`; ACE-Step generuje „w duchu” opisu, nie realizuje zadanych nut.
- **Lektor, mowa** — `piper`, `chatterbox`, `python-lektor-voxcpm`, `moss-tts` (wokal ACE-Step jest śpiewany).
- **Instrumentalne tło/efekty bez wokalu w innej barwie** — `python-stable-audio`.
- **Wielokrotne zapytania w krótkim czasie (usługa, nie jednorazowe zadanie)** — `acestep-ace-server`
  (HTTP) zamiast wielokrotnego startu/zatrzymania CLI — unika ponownego wczytywania modeli przy
  każdym zapytaniu.
- **Dosłowne odwzorowanie podanego opisu bez kreatywnej interpretacji** — zawsze ustaw
  `use_cot_caption: false` (patrz pułapka niżej), inaczej model może wygenerować zupełnie inny
  gatunek/nastrój niż zamierzony.

## Uruchamianie na serwerze Nexusa

Polecenia: `acestep-ace-lm`, `acestep-ace-synth`, `acestep-ace-server`, `acestep-ace-understand`,
`acestep-mp3-codec`, `acestep-neural-codec` (plik wykonywalny w `/danaco-nexus/danaco-programs/bin`, w `PATH`).
Zweryfikowana wersja: **acestep.cpp b7ba6d9 (2026-09-24)**.

**Modele GGUF na dysku**: `/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf/` — zawiera wszystkie
warianty (`acestep-v15-turbo-Q8_0.gguf` 2,5 GB, `acestep-5Hz-lm-1.7B-Q8_0.gguf` 2,0 GB,
`acestep-5Hz-lm-4B-Q8_0.gguf` 4,5 GB, `vae-BF16.gguf` 337 MB, warianty `xl-*` do 5,3 GB, plus
`Qwen3-Embedding-0.6B-Q8_0.gguf` do enkodowania tekstu) — **wszystko już obecne lokalnie, żadne
polecenie testowane tu nie wymagało pobierania**. Wskaż ten katalog przez `--models`.

Praca CPU-only (log jawnie potwierdza: „Detokenizer backend: CPU", „DiT backend: CPU", „VAE backend:
CPU", 12 wątków wykorzystanych w testach), bez okna, w pełni offline po pierwszym dostępie do modeli.
Modele ciężkie — zawsze `nice -n 19 ionice -c3` i `timeout`, najwyżej jeden taki proces naraz.

## Potok dwuetapowy — dokładny wzorzec wywołania

```bash
# Etap 1: LM generuje tekst piosenki + kody audio z opisu (plik wejściowy NIGDY nie jest modyfikowany)
acestep-ace-lm --models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf --request request.json
# -> zapisuje request0.json (ten sam katalog, "0" dopisane przed rozszerzeniem)

# Etap 2: DiT+VAE renderuje dźwięk z kodów audio
acestep-ace-synth --models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf --request request0.json
# -> zapisuje request00.mp3 (kolejne "0" dopisane, rozszerzenie z pola output_format)
```
**Konwencja nazewnictwa wyjścia**: każdy etap dopisuje `0` przed rozszerzeniem pliku wejściowego —
`request.json`→`request0.json`→`request00.mp3`. Zaplanuj nazwy plików wejściowych z tym na uwadze
przy automatyzacji (albo po prostu zawsze odczytuj nazwę z komunikatu „Wrote ..." w logu zamiast
zgadywać ją z góry).

## Pola JSON żądania istotne w praktyce (pełna referencja w `docs/ARCHITECTURE.md` repo)

```json
{
  "caption": "opis stylu — jedyne pole efektywnie wymagane",
  "duration": 10,
  "vocal_language": "pl",
  "inference_steps": 8,
  "shift": 3.0,
  "use_cot_caption": false,
  "lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf",
  "synth_model": "acestep-v15-turbo-Q8_0.gguf",
  "output_format": "mp3",
  "task_type": "text2music"
}
```
- **`use_cot_caption`** (domyślnie `true`) — **KRYTYCZNA PUŁAPKA, potwierdzona testem**: z
  `use_cot_caption: true` (domyślne) podany opis „spokojny instrumentalny podklad fortepianowy, wolne
  tempo" (po polsku) został przez model językowy **całkowicie przepisany** na „An energetic and
  driving electronic track with a distinct Balkan or Eastern European flavor... 125 bpm... festive,
  almost mariachi-like energy" (po angielsku, zupełnie inny styl!) — model „Chain-of-Thought"
  potraktował opis jako luźną inspirację, nie ścisłą specyfikację. Z **`use_cot_caption: false`**
  ten sam opis został zachowany dosłownie w `request0.json` (`"caption": "spokojny instrumentalny
  podklad fortepianowy, wolne tempo"`) — **zawsze ustawiaj `false`, gdy opis ma być respektowany
  dosłownie**, `true` tylko gdy celowo chcesz kreatywnej reinterpretacji/rozbudowania krótkiego opisu.
- **`lm_model`/`synth_model`** — nazwy plików GGUF (nie pełne ścieżki) w katalogu `--models`; wybór
  większego `synth_model` (np. `acestep-v15-xl-*`) daje wyższą jakość kosztem czasu i pamięci.
- **`seed`** (domyślnie `-1`, losowe) — w `request0.json` po etapie LM pojawiają się **dwa** pola
  ziarna: `seed` (ziarno DiT/synth) i `lm_seed` (ziarno etapu LM) — do pełnej powtarzalności ustaw
  oba jawnie w wejściowym `request.json`.

## Przepisy krok po kroku

Przepisy 1–6 pochodzą z etapu przed przeprowadzką serwera (ścieżki zaktualizowane 28.09.2026). Przepisy 7–11 sprawdzono
01.10.2026 na tym serwerze (pełny potok z polskim tekstem, transkrypcja kontrolna, kodeki) – potwierdzają też przepis 1.

**1. Pełny potok od opisu do MP3**
```bash
cat > request.json <<'EOF'
{
  "caption": "spokojny instrumentalny podklad fortepianowy, wolne tempo",
  "duration": 10, "inference_steps": 8, "shift": 3.0,
  "use_cot_caption": false,
  "lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf",
  "synth_model": "acestep-v15-turbo-Q8_0.gguf"
}
EOF
nice -n 19 ionice -c3 timeout 280 acestep-ace-lm \
  --models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf --request request.json
nice -n 19 ionice -c3 timeout 280 acestep-ace-synth \
  --models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf --request request0.json
```
Wynik próby, dokładny podział czasu z logów:
- **Etap `ace-lm`**: „Ace-LM Total 13649ms" (z `use_cot_caption:false`) — prefill 1226 ms, decode
  4061 ms (12,8 tokenów/s), 52 kodów audio wygenerowanych.
- **Etap `ace-synth`**: enkodowanie warunku tekstowego 163 ms; wczytanie detokenizera 214 ms;
  dekodowanie 48/52 kodów → klatki latentne 287 ms; wczytanie DiT 1094 ms; **generowanie DiT: 6308,6
  ms (8 kroków)**; wczytanie VAE 956 ms; **dekodowanie VAE: 5099,2 ms** (240 klatek latentnych →
  460 800 próbek, 9,60 s @ 48 kHz); **enkodowanie MP3: 323 ms (29,68× szybciej niż czas
  rzeczywisty)**. Suma etapu: ok. 16 s.
- **Łącznie oba etapy: ok. 30–38 s dla ok. 9,6–10 s gotowego MP3** (48 000 Hz, stereo).
- Zweryfikowane `ffprobe`+`volumedetect`: `duration=9,60s`, `mean_volume: -15,4 dB`,
  `max_volume: 0,0 dB` — realny, głośny (blisko granicy 0 dB) sygnał muzyczny.

**2. Demonstracja pułapki `use_cot_caption` (dlaczego zawsze `false` dla dosłownego opisu)**
```bash
# to samo co przepis 1, ale BEZ "use_cot_caption": false
```
Wynik próby: dokładnie ten sam polski opis fortepianu dał w efekcie energetyczny elektroniczny
utwór balkański po angielsku, 125 bpm — model „Phase 1" (CoT) całkowicie zmienił kierunek stylistyczny.
**Zawsze testuj to ustawienie na małym przykładzie przed zaufaniem wynikowi w produkcji.**

**3. Odczyt wzbogaconego żądania po etapie LM (diagnostyka/podgląd przed renderem)**
```bash
python3 -m json.tool request0.json
```
Pokazuje dokładnie to, co faktycznie trafi do syntezy: finalny `caption`, `lyrics`, `bpm`,
`keyscale`, `audio_codes` — warto sprawdzić **przed** kosztownym etapem `ace-synth`, żeby nie
marnować czasu na render czegoś, czego etap LM nie zrozumiał zgodnie z intencją.

**4. Wybór innego wariantu modelu (jakość vs szybkość)**
```json
{"synth_model": "acestep-v15-xl-turbo-Q8_0.gguf", ...}
```
Większy model (`xl-*`, do 5,3 GB) — wyższa jakość kosztem dłuższego wczytania i generowania; do
pierwszych testów zostań przy `acestep-v15-turbo-Q8_0.gguf` (najmniejszy, najszybszy z wariantów
turbo).

**5. Uruchomienie jako stała usługa HTTP zamiast powtarzanych wywołań CLI**
```bash
nice -n 19 ionice -c3 acestep-ace-server --models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf &
curl http://127.0.0.1:PORT/health   # {"status":"ok"}
curl http://127.0.0.1:PORT/props    # dostępne modele i domyślne parametry
```
Dla wielu zapytań w krótkim czasie eliminuje powtarzalny narzut wczytywania modeli. Domyślny port 8080 –
podawaj własny `--port`; API jest asynchroniczne (zadania) – sprawdzony przebieg w przepisie 11.

**6. Weryfikacja wyniku**
```bash
ffprobe -v error -show_entries format=duration -show_entries stream=sample_rate,channels,codec_name \
  -of default=noprint_wrappers=1 request00.mp3
ffmpeg -i request00.mp3 -af volumedetect -f null - 2>&1 | grep volume
```
Standardowa kontrola (wyniki przepisu 1).

**7. Piosenka z polskim tekstem, ustalonym ziarnem, tempem i tonacją (sprawdzone 01.10.2026)**
```bash
M=/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf
cat > piosenka.json <<'E'
{
  "caption": "polish indie pop, female vocal, acoustic guitar, warm, 100 bpm",
  "lyrics": "[verse]\nRano kawa i deszcz za oknem\nW Danaco znowu dzień\n[chorus]\nŚpiewamy razem, nie boimy się\n",
  "duration": 15, "vocal_language": "pl", "inference_steps": 8, "shift": 3.0,
  "use_cot_caption": false, "seed": 42, "lm_seed": 42, "bpm": 100, "keyscale": "C major",
  "lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf", "synth_model": "acestep-v15-turbo-Q8_0.gguf",
  "output_format": "mp3"
}
E
nice -n 19 ionice -c3 timeout 300 acestep-ace-lm --models $M --request piosenka.json > lm.log 2>&1      # → piosenka0.json
nice -n 19 ionice -c3 timeout 400 acestep-ace-synth --models $M --request piosenka0.json > syn.log 2>&1  # → piosenka00.mp3
```
Pomiary: etap LM **7,9 s** (`[Ace-LM] Total 6299ms`, 20,8 tok/s, szczyt 4,0 GB RAM), etap syntezy
**15,2 s** (DiT na 16 wątkach CPU, szczyt 3,3 GB) – razem ok. 23 s na 15,2 s muzyki, MP3 48 kHz stereo,
głośność -13,6 LUFS. **Tempo i tonacja**: bez pól `bpm`/`keyscale` etap LM sam wybrał `bpm 136` i
`A minor`, mimo „100 bpm” w opisie; z `"bpm": 100, "keyscale": "C major"` w żądaniu – zachowane
dokładnie (`100 C major` w `piosenka0.json`). Tekst (`lyrics`) z sekcjami `[verse]`, `[chorus]`
przechodzi bez zmian przy `use_cot_caption: false`.

**8. Kontrola, czy wokal śpiewa podany tekst – transkrypcja**
```bash
nice -n 19 whisperx piosenka00.mp3 --model turbo --language pl --compute_type int8 --model_cache_only True -o tr -f txt
cat tr/piosenka00.txt          # Śpiewamy razem, nie bójmy się          (9,7 s)
```
Rozpoznano refren (z drobną zmianą „boimy” → „bójmy”) – zwrotki w 15-sekundowym utworze model nie
zaśpiewał wyraźnie. Krótkie `duration` mieści tylko część tekstu – na pełną zwrotkę + refren planuj
30–60 s. Transkrypcja to jedyna automatyczna kontrola treści wokalu (człowiek musi i tak odsłuchać).

**9. `acestep-ace-understand` – opis istniejącego nagrania (NIE do kontroli tekstu)**
```bash
nice -n 19 ionice -c3 timeout 300 acestep-ace-understand --models $M --src-audio piosenka00.mp3 -o zrozum.json
```
Wynik próby (72,3 s, 3,9 GB): na własnym wygenerowanym utworze (polski indie pop, 15 s) model opisał
„energetic, high-octane synth-pop… four-on-the-floor”, `bpm 130`, `duration 39.0`, `vocal_language
no` i **zmyślony tekst po norwesku**. Nie nadaje się do weryfikacji wyniku; ewentualnie jako
inspiracja opisu stylu dla `cover`/`repaint` z cudzym nagraniem. Do treści wokalu – przepis 8.

**10. Kodeki pomocnicze: MP3↔WAV i neuronowy kodek VAE**
```bash
acestep-mp3-codec -i piosenka00.mp3 -o p.wav --format wav16          # 0,02 s, 15,2 s audio 48 kHz
acestep-neural-codec --vae $M/vae-BF16.gguf --encode -i p.wav --q8 -o p.nac8    # 6,4 s → 25 kB (~13 kb/s)
acestep-neural-codec --vae $M/vae-BF16.gguf --decode -i p.nac8 -o p-z-nac8.wav  # 7,8 s, 15,2 s, -13,2 LUFS
```
Kodek neuronowy zapisuje utwór jako latenty VAE: `.vae` (f32, ok. 51 kb/s), `.nac8` (Q8, ok. 13 kb/s),
`.nac4` (Q4, ok. 6,8 kb/s) – plik 10× mniejszy niż MP3 128 kb/s, ale kodowanie zajmuje wszystkie rdzenie
(1 min 26 s czasu CPU na 15 s audio) i wymaga modelu VAE do odtworzenia. Zastosowanie: archiwum
wariantów do dalszej obróbki modelem, nie dystrybucja. Zwykłe kodowanie – skill `kodeki-dzwieku`.

**11. Serwer HTTP: zadania asynchroniczne /lm → /synth (sprawdzone 01.10.2026)**
```bash
nice -n 19 acestep-ace-server --models $M --port 8796 > srv.log 2>&1 &     # gotowy po ok. 2 s
curl -s 127.0.0.1:8796/health                                             # {"status":"ok"}
curl -s 127.0.0.1:8796/props | jq '.models'                               # lm, embedding, dit (7 wariantów), vae
ID=$(curl -s -X POST 127.0.0.1:8796/lm -H 'content-type: application/json' --data-binary @piosenka.json | jq -r .id)
until curl -s "127.0.0.1:8796/job?id=$ID" | grep -q done; do sleep 1; done    # {"status":"done"} po ok. 4 s
curl -s "127.0.0.1:8796/job?id=$ID&result=1" -o lm-wynik.json             # wzbogacone żądanie (bpm, keyscale, kody)
SID=$(curl -s -X POST 127.0.0.1:8796/synth -H 'content-type: application/json' --data-binary @lm-wynik.json | jq -r .id)
until curl -s "127.0.0.1:8796/job?id=$SID" | grep -q -E 'done|failed'; do sleep 1; done   # po ok. 14 s
curl -s "127.0.0.1:8796/job?id=$SID&result=1" -o synth.bin -D synth.hdr  # multipart/mixed; boundary=ace-batch-boundary
python3 /danaco-nexus/danaco-programs/katalog/skille/acestep-cpp/references/multipart.py synth.bin synth.hdr wynik
# wynik/czesc1.mp3 audio/mpeg 236928    wynik/czesc2.bin application/octet-stream 94720 (latent)
kill %1                                    # albo kill PID z `ss -ltnp | grep :PORT` (nie pkill -f — trafia we własną powłokę)
```
Każde `POST` zwraca od razu `{"id":"…"}`; jeden wątek roboczy wykonuje zadania po kolei (FIFO), wynik
odbiera się `GET /job?id=N&result=1`, anulowanie `POST /job?id=N&cancel=1`; ukończone zadania serwer
trzyma w pamięci (do 32). Odpowiedź `/synth` to `multipart/mixed`: część audio (MP3 14,8 s) i latent
VAE – latent można odesłać jako `src_latents`/`ref_latents` w kolejnych zadaniach (cover, repaint) bez
ponownego kodowania. `--keep-loaded` trzyma modele w pamięci między zadaniami (szybciej, więcej RAM).
Serwer słucha na 127.0.0.1 – nie zmieniaj `--host` bez zgody właściciela; po pracy zakończ proces.

**12. Cover i repaint istniejącego nagrania — `ace-synth --src-audio` (sprawdzone 02.10.2026)**

Oba tryby pomijają etap LM (`ace-lm` niepotrzebny); długość wyniku = długość źródła. Źródło: utwór
z przepisu 7 zapisany jako WAV (15,2 s).
```bash
cat > repaint.json <<'E'
{ "task_type": "repaint", "caption": "polish indie pop, female vocal, acoustic guitar, warm, guitar solo",
  "lyrics": "[verse]\nRano kawa i deszcz za oknem\n…", "vocal_language": "pl",
  "repainting_start": 5.0, "repainting_end": 10.0, "inference_steps": 8, "shift": 3.0,
  "seed": 7, "synth_model": "acestep-v15-turbo-Q8_0.gguf", "output_format": "wav16" }
E
nice -n 19 ionice -c3 timeout 600 acestep-ace-synth --models $M --src-audio piosenka00.wav --request repaint.json
python-dzwiek /danaco-nexus/danaco-programs/katalog/skille/acestep-cpp/references/roznica.py piosenka00.wav repaint0.wav 0-4 6-9 11-14
# 0-4 s: -82.9 dB   6-9 s: 0.9 dB   11-14 s: -85.5 dB
```
- **repaint** (20,9 s, 3,3 GB): poza zaznaczonym odcinkiem wynik jest praktycznie identyczny ze źródłem
  (różnica −83…−86 dB przy WAV; przy MP3 zostają straty kodowania, ok. −34 dB), w odcinku 5–10 s —
  nowa treść. Tak poprawia się jeden nieudany takt lub wers bez generowania całości. Ujemny
  `repainting_start` dopisuje wstęp przed utworem (outpainting), `repainting_end` > długości — zakończenie.
- **cover** (`"task_type": "cover"`, `"audio_cover_strength": 0.5`; 20,6 s, 3,3 GB): różnica +0,4…+3 dB
  w całym utworze — nowa aranżacja z luźną strukturą źródła (źródło przechodzi przez kompresję 25→5 Hz,
  więc mikro-timing i ozdobniki znikają). Bliżej oryginału: `"task_type": "cover-nofsq"` z
  `--ref-audio` tym samym plikiem, siła 0,2–0,5 (wg `docs/ARCHITECTURE.md`, nie testowano).
- `lego` (wymiana ścieżki), `extract` (wydobycie ścieżki), `complete` (dokończenie) — tylko przez pole
  `task_type` w JSON i model `acestep-v15-base` (turbo/sft nie obsługują `lego`); nazwy ścieżek:
  `vocals`, `backing_vocals`, … (lista w `program/src/docs/ARCHITECTURE.md`). Nietestowane.
- **Pułapka formatu**: `"output_format": "wav"` kończy się natychmiast `FATAL: invalid output_format 'wav'
  (use: mp3, wav16, wav24, wav32)` — dla dalszej obróbki i pomiarów używaj `wav16`/`wav24`.
- Na cudzych nagraniach — tylko z prawami do utworu.

**13. Dlaczego nie ma już wersji Python (`ace-step`, wycofana 02.10.2026)**

| Cecha (CPU, ten sam typ zadania) | dawny `python-muzyka-ace` | `acestep-cpp` (GGUF Q8) |
|---|---|---|
| utwór z polskim tekstem | 55,4 s na 20 s (LM bez CoT) | ok. 23 s na 15,2 s |
| szczyt pamięci | **24,6 GB** (cover 15,4 GB) | 4,0 GB (LM) / 3,3 GB (synteza, cover, repaint) |
| cover / repaint | 35 s / 34 s | 21 s / 21 s |
| środowisko | 4,4 GiB bibliotek CUDA na serwerze bez GPU, 18 GB wag | GGUF 2–5 GB na wariant |

Wiedza przeniesiona z dawnego skilla: (1) `use_cot_caption`/`use_cot_language` przepisują opis i język
w obu wersjach — zawsze `false`; (2) transkrypcja `whisperx` pokazała niewyraźną polską wymowę
(„Szpiewamy raz, nieboj się” zamiast „Śpiewamy razem, nie boimy się”) — tekst dla klienta zawsze
odsłuchuje człowiek; (3) krótkie `duration` mieści tylko refren.

## Jakość, wydajność, limity i pułapki

- **`use_cot_caption: true` (domyślne) może całkowicie zmienić styl/gatunek/język utworu względem
  podanego opisu** — patrz przepis 2, to najważniejsza pułapka tego narzędzia, potwierdzona
  bezpośrednim porównaniem tej samej wejściowej treści z obiema wartościami pola.
- **Konwencja nazewnictwa plików wyjściowych (`0` dopisane przed rozszerzeniem) jest łatwa do
  pominięcia w skryptach** — zawsze parsuj nazwę z linii „Wrote ..." w logu zamiast zakładać ją z
  góry, szczególnie przy łańcuchowych wywołaniach wielu żądań.
- **Wydajność zmierzona precyzyjnie per etap** (patrz przepis 1) — enkodowanie MP3 jest praktycznie
  darmowe (29,7× szybciej niż realtime), głównym kosztem czasowym są: decode etapu LM (kilka sekund)
  i generowanie DiT + dekodowanie VAE (razem ok. 11 s dla 8 kroków turbo na 10 s audio) — przy
  planowaniu dłuższych utworów te dwa składniki rosną w przybliżeniu proporcjonalnie do długości.
- **Model wczytywany i zwalniany osobno na każdym etapie** (log „Store: Load/Unload") — to
  celowe zarządzanie pamięcią, nie błąd — pojedynczy proces nigdy nie trzyma jednocześnie LM+DiT+VAE
  w pełnym rozmiarze, co ogranicza szczytowe zużycie RAM na współdzielonym serwerze.

- **Tempo i tonacja z opisu nie są wiążące** – „100 bpm” w `caption` dało `bpm 136`; wiążące są dopiero
  pola `bpm` i `keyscale` w żądaniu (przepis 7).
- **Pamięć**: szczyt etapu LM ok. 4,0 GB, syntezy ok. 3,3 GB, `understand` ok. 3,9 GB (modele Q8, CPU) –
  najwyżej jeden proces naraz na współdzielonym serwerze.
- **`acestep-ace-understand` zmyśla** opis, tempo, długość i tekst (przepis 9) – nie używaj do kontroli.
- **Długość a tekst**: w 15 s zmieścił się tylko refren; tekst dłuższy niż `duration` zostaje ucięty
  albo pominięty bez ostrzeżenia – sprawdzaj transkrypcją (przepis 8).

## Checklista

- [ ] `use_cot_caption: false`, jawne `bpm`, `keyscale`, `vocal_language`, `seed` i `lm_seed`.
- [ ] `duration` dopasowane do długości tekstu (ok. 30–60 s na zwrotkę z refrenem).
- [ ] `nice -n 19 ionice -c3 timeout …`, jeden proces modelu naraz; serwer tylko na 127.0.0.1 i zatrzymany po pracy.
- [ ] Kontrola `piosenka0.json` (caption, lyrics, bpm) przed syntezą; po syntezie `ffprobe`, LUFS, transkrypcja wokalu.
- [ ] Odsłuch przez człowieka przed użyciem; licencja modelu i informacja o treści wygenerowanej przez AI.
- [ ] Pliki pośrednie (`*0.json`, latenty, dzienniki) w katalogu projektu; nic w `~`.

## Łączenie z innymi programami i weryfikacja wyniku

- **Z `python-stable-audio`**: instrumentalne tła i efekty (inna barwa); muzyka z wokalem — tylko tu.
- **Z `ffmpeg`/`ffprobe`**: standardowa weryfikacja parametrów i głośności wyniku (przepis 6).
- **Z `python-dzwiek`**: dalsza obróbka (normalizacja LUFS, miks) wygenerowanego MP3/WAV.
- **Z `whisperx`**: transkrypcja wokalu do kontroli tekstu (przepis 8, ok. 10 s na 15 s utworu).
- **Z `demucs`**: rozdzielenie wygenerowanego utworu na wokal i podkład (np. podkład bez śpiewu do wideo).
- **Z `kodeki-dzwieku`/`ffmpeg`**: Opus/AAC do stron i aplikacji, normalizacja do -14 LUFS przed publikacją.
- **Weryfikacja wyniku**: log „[Ace-Synth] All done" + `ffprobe`/`volumedetect` — dodatkowo zawsze
  porównaj `caption` faktycznie użyty w `request0.json` (przepis 3) z zamierzonym opisem, żeby
  wychwycić ewentualną kreatywną reinterpretację (pułapka `use_cot_caption`) zanim popłynie do
  klienta.

## Licencja

Silnik `acestep.cpp` – **MIT** (`/danaco-nexus/danaco-programs/dzwiek/muzyka/acestep-cpp/program/src/LICENSE`, „Copyright (c)
2023-2026 The acestep.cpp authors”). Modele GGUF ACE-Step 1.5 – według karty modelu `license: mit`
(`/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf/README.md` i `LICENSE`) – użycie komercyjne dozwolone.
Wygenerowana muzyka: sprawdź zasady platformy publikacji dotyczące treści z AI (oznaczanie) i nie
naśladuj chronionych utworów ani głosów konkretnych wykonawców w opisie (`caption`) i tekście.
