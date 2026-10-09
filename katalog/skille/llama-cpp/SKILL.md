---
name: llama-cpp
description: "Zestaw narzędzi silnika llama.cpp (0.5.0-dev) na CPU serwera Danaco — (1) MOSS-TTS: lektor do długich nagrań/dialogów z klonem głosu, uruchamiany jako moduł Pythona `moss_tts_delay.llama_cpp`; (2) `llama-cli`/`llama-server`/`llama-mtmd-cli`: silnik lokalnych modeli GGUF (Bielik 11B i 7B, PLLuM 12B, bge-m3, bge-reranker; Qwen3-4B-Instruct-2507 i llama-tts wycofane 02.10.2026) do generowania tekstu, API zgodnego z OpenAI, osadzeń, rerankingu i modeli wielomodalnych — bez wysyłania danych poza serwer. Sięgaj po MOSS-TTS do długiej narracji/audiobooka/dialogu po polsku, a po `llama-server` do lokalnego API LLM/osadzeń/rerankingu w aplikacji Danaco. UWAGA: do WŁASNEGO rozumowania agent używa swojego modelu docelowego, nie słabego lokalnego Qwen3-4B — lokalny LLM to funkcja produktu (offline), nie kanał myślenia agenta."
---

# llama-cpp — silnik llama.cpp: MOSS-TTS, llama-cli/server/tts/mtmd

Kilka narzędzi w jednym katalogu `kod/llama-cpp`, bo współdzielą silnik inferencji **llama.cpp**
(`0.5.0-dev`, commit 308883b). Dwa różne obszary: **lektor MOSS-TTS** (długie formy audio) oraz **silnik
lokalnych modeli GGUF** (tekst, API OpenAI, osadzenia, reranking, wielomodalność). Opisane osobno niżej.

## 1. Do czego służy, kiedy sięgać, a kiedy nie

**A. MOSS-TTS (lektor).** Model lektorski (backbone GGUF przez llama.cpp + tokenizator/dekoder audio ONNX)
zaprojektowany pod **długą narrację i dialogi wielu głosów** (audiobook, wielogodzinne nagrania), z klonem
głosu z próbki referencyjnej, w pełni offline.

**B. Silnik lokalnych LLM (`llama-cli`, `llama-server`, `llama-mtmd-cli`).** Uruchamia modele
GGUF z dysku: polskie `Bielik-11B`/`Bielik-minitron-7B`/`PLLuM-12B` (`/danaco-nexus/danaco-programs/modele/
tekst/`), a także osadzenia `bge-m3` i reranking `bge-reranker-v2-m3`. Daje lokalne API zgodne z OpenAI,
generowanie tekstu, osadzenia i reranking do RAG oraz obsługę modeli wielomodalnych (obraz+tekst).

Sięgaj, gdy zadanie to: długa narracja/audiobook/dialog po polsku (MOSS-TTS); **lokalne, offline API LLM
albo osadzeń/rerankingu wbudowane w aplikację Danaco** (llama-server + Bielik/PLLuM/bge); generowanie
tekstu na danych, które nie mogą opuścić serwera; opis obrazu modelem wielomodalnym (llama-mtmd-cli).

**Dlaczego MOSS-TTS do długich form, a nie do krótkich.** MOSS ma stały koszt startu ~30 s (wczytanie backbone GGUF + dekodera ONNX) i tempo ~6,5 tok/s. Dla jednego zdania ten narzut startu dominuje, więc `chatterbox`/`lekkie` wypadają lepiej. Przy audiobooku czy wielominutowym dialogu model wczytuje się raz, a jego architektura jest pomyślana pod ciągłą, spójną barwę na długim materiale — tu przewaga MOSS rośnie z długością. Zasada: **wczytaj model raz** (moduł jako biblioteka w pętli), nigdy nie uruchamiaj CLI per zdanie długiej narracji.

### Kiedy NIE używać i czym zastąpić na serwerze

- **Własne rozumowanie agenta** (podsumowanie, analiza, kod na potrzeby agenta) → **model docelowy agenta**
  przez właściwy kanał, NIE lokalny Qwen3-4B. Zespół serwera oznaczył lokalny Qwen3-4B jako słaby i wolny
  do tego celu; lokalny LLM to **funkcja produktu offline**, nie kanał myślenia agenta. Nie proponuj
  `llama-cli`/Qwen3-4B jako sposobu rozwiązywania zadań tekstowych agenta.
- **Krótka, pojedyncza wypowiedź lektorska wysokiej jakości** → `chatterbox` (RTF≈2,8–3,8) lub `lekkie`
  (RTF≈0,13, szybki szkic); MOSS-TTS opłaca się dopiero przy długich formach.
- **Konkretny polski model Bielik-minitron** → jego dedykowany skill `bielik-minitron` (llama.cpp jest tam silnikiem).
- **Model w chmurze/przez API** → gdy dane mogą wyjść poza serwer, zewnętrzne API bywa szybsze i lepsze;
  llama.cpp wybieraj dla lokalności/prywatności/offline.

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Binaria (dowiązania w `bin/`) | `llama-cli`, `llama-server`, `llama-mtmd-cli` (`llama-tts` zdjęty z rejestru 02.10.2026) → `…/kod/llama-cpp/program/src/build/bin/` |
| Wersja | `0.5.0-dev (build 1, commit 308883b)`, GNU 15.2.0, Linux x86_64 |
| MOSS-TTS | moduł Pythona `moss_tts_delay.llama_cpp`; env `…/dzwiek/lektor/moss/srodowisko`; config `…/moss/program/konfiguracja/cpu.yaml` |
| Modele tekstu | `/danaco-nexus/danaco-programs/modele/tekst/`: `bielik-11b-v3-instruct-gguf`, `bielik-minitron-7b-v3-instruct-gguf`, `pllum-12b-chat-2512-gguf`, osadzenia `bge-m3`, reranking `bge-reranker-v2-m3`, `mmlw-retrieval-roberta-large` |
| Modele Qwen3 | `/danaco-nexus/danaco-programs/modele/obraz/enkodery/Qwen3-4B-Q8_0.gguf` — bazowy, enkoder tekstu Z-Image i FLUX.2 w `sd-cpp`; wariant Instruct-2507 wycofany 02.10.2026 (przepis 10) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/ai.json`, polecenie `llama-cli`, próba `llama-cli --version` |

Wszystkie binaria są na PATH przez `sciezki.sh`. **Polecenie `moss-tts` z INDEKS.md nie istnieje w
`bin/`** — MOSS uruchamiaj wyłącznie jako moduł Pythona (sekcja 5). Praca CPU-only, offline, bez GPU.

## 3. Pliki tymczasowe, pamięć i cache

- **Brak cache na dysku.** Modele czytane są z katalogów modeli (tylko do odczytu); wynik zapisujesz sam.
  Próby i wyniki trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
- **Wczytanie modelu to stały koszt** (MOSS ~30 s; duże GGUF Q4/Q8 — kilkanaście sekund). Dla wielu
  fragmentów wczytaj model **raz**: MOSS jako biblioteka w pętli, LLM przez `llama-server` (model w RAM
  między zapytaniami), zamiast wielokrotnego startu CLI.
- **`llama-server` trzyma model i KV-cache w RAM** przez cały czas działania — zatrzymuj go po pracy
  (`kill`), nie zostawiaj wiszącego procesu; jeden ciężki model naraz (`free -g` przed startem).
- **Nie modyfikuj wspólnego `cpu.yaml`** w `/danaco-nexus/danaco-programs` — do eksperymentu skopiuj go do `$TMPDIR`
  i wskaż `--config` na kopię (zasada: nic nie zmieniaj w `/danaco-nexus/danaco-programs`).
- Ciężkie procesy uruchamiaj z `nice -n 19 ionice -c3` i hojnym `timeout`.
- **Organizacja modeli na dysku ma znaczenie diagnostyczne:** polskie modele czatu leżą w dedykowanym
  `/danaco-nexus/danaco-programs/modele/tekst/` (Bielik, PLLuM, bge), a Qwen3-4B w `…/modele/obraz/enkodery/` obok
  enkoderów obrazu — to sygnał, że Qwen3-4B pełni tu rolę pomocniczą (enkoder/mały model), a do
  produkcyjnego czatu po polsku właściwe są modele z `modele/tekst/`. Wybieraj model świadomie według katalogu.

## 4. Przegląd narzędzi i opcji

| Narzędzie | Rola | Kluczowe opcje |
|---|---|---|
| MOSS `moss_tts_delay.llama_cpp` | lektor długich form | `--config` (wymagane), `--text`, `--reference`, `--output`, `--max-tokens`, `--text-temp`, `--audio-temp`, `--audio-rep-penalty`, `--low-memory`, `--profile` |
| `llama-cli` | generowanie tekstu w CLI | `-m`, `-p`, `-n` (tokeny), `-st/--single-turn` (jedna tura, konieczne!), `--simple-io`, `-c` (ctx) |
| `llama-server` | API zgodne z OpenAI, osadzenia, reranking | `-m`, `-c`, `--host`, `--port`, `--jinja` (szablon czatu), `--embedding`, `--reranking` |
| `llama-mtmd-cli` | model wielomodalny (obraz+tekst) | `-m`, `--mmproj` (projektor), obraz w promptcie |

**Pola `cpu.yaml` (MOSS), bezpieczne do strojenia:** `n_threads` (16), `n_ctx` (4096), `n_batch`
(prefill), `max_new_tokens`, `n_gpu_layers` (**zawsze 0** — brak GPU), `text_temperature`/
`audio_temperature` (1.7 — wyższa = więcej naturalnej zmienności, ryzyko artefaktów),
`audio_repetition_penalty` (podnieś, gdy audio się „zapętla").

## 5. Przepisy krok po kroku

Numery czasowe MOSS pochodzą z weryfikacji sprzed przeprowadzki serwera (28.09.2026); w bieżącej
weryfikacji potwierdzono uruchamialność binariów (`--version`, wszystkie `0.5.0-dev`) i obecność modeli,
nie każdy render od nowa. Czasy LLM zależą od modelu i długości — traktuj je jako rząd wielkości.

### Przepis 1. MOSS-TTS — synteza krótkiego zdania (pełny render)
```bash
export PYTHONPATH=/danaco-nexus/danaco-programs/dzwiek/lektor/moss/program/src
nice -n 19 ionice -c3 timeout 280 \
  /danaco-nexus/danaco-programs/dzwiek/lektor/moss/srodowisko/bin/python -m moss_tts_delay.llama_cpp \
  --config /danaco-nexus/danaco-programs/dzwiek/lektor/moss/program/konfiguracja/cpu.yaml \
  --text "Dzień dobry, to jest krótki test." --output "$TMPDIR/wynik.wav" --max-tokens 300
```
Zmierzony podział czasu: wczytanie backbone GGUF + LM heads ~10 s, tokenizator/dekoder ONNX ~7 s,
**inicjalizacja potoku 30,03 s** (koszt stały), generowanie **66 kroków w 10,19 s (6,5 tok/s)**,
dekodowanie 33 klatek 0,80 s, **wynik 2,64 s audio (24 kHz mono)**, całość polecenia **43,5 s**.
Kontrola: `duration=2,64 s`, `mean_volume −20,0 dB` — realna mowa.

### Przepis 2. MOSS-TTS — klon głosu z próbki (`--reference`)
```bash
… -m moss_tts_delay.llama_cpp --config …/cpu.yaml \
  --reference "$TMPDIR/probka_glosu.wav" --text "Tekst czytany klonowanym głosem." --output "$TMPDIR/klon.wav"
```
`--reference` przenosi barwę z krótkiej próbki referencyjnej na całą narrację — jak w innych silnikach
lektorskich serwera. Próbka powinna być czysta (rozważ `deepfilternet` na próbce przed klonowaniem).

### Przepis 3. MOSS-TTS — długa forma bez płacenia 30 s za akapit
Wczytaj model **raz** i generuj w pętli w jednym procesie (import modułu jako biblioteki), zamiast
wywoływać CLI per akapit. Przy 6,5 tok/s: akapit ~600 kroków ≈ 90 s generowania + jednorazowe 30 s
wczytania. Dla audiobooka to jedyny sensowny tryb — inaczej 30 s inicjalizacji mnoży się przez liczbę fragmentów.

### Przepis 4. MOSS-TTS — limit długości i weryfikacja
```bash
… --max-tokens 150 …    # krótszy, szybszy wynik
ffprobe -v error -show_entries format=duration -of default=nk=1 "$TMPDIR/wynik.wav"
ffmpeg -i "$TMPDIR/wynik.wav" -af volumedetect -f null - 2>&1 | grep volume
```
Niższy `--max-tokens` skraca czas proporcjonalnie, ale **ucina** audio, jeśli tekst wymagał więcej kroków
— zawsze sprawdź `ffprobe` (czas trwania vs oczekiwana długość) i `volumedetect` (czy nie milczy).

### Przepis 5. llama-cli — pojedyncze dokończenie (uwaga na tryb czatu!)
```bash
llama-cli -m /danaco-nexus/danaco-programs/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/*.gguf \
  -p "Wymień trzy stolice Europy." -n 200 -st --simple-io
```
**Potwierdzona pułapka:** bez `-st/--single-turn` `llama-cli` wchodzi w tryb interaktywnego czatu i w
teście wypisywał puste znaki zachęty `>` przez 81 s bez żadnego wyniku. `-st` uruchamia jedną turę i
kończy; `--simple-io` poprawia współpracę w podprocesie. Zawsze z hojnym `timeout`. **Do rozumowania
agenta użyj modelu docelowego, nie tego** (sekcja 1).

### Przepis 6. llama-server — lokalne API zgodne z OpenAI
```bash
nice -n 19 llama-server -m /danaco-nexus/danaco-programs/modele/tekst/pllum-12b-chat-2512-gguf/*.gguf \
  -c 4096 --jinja --host 127.0.0.1 --port 18080 > "$TMPDIR/srv.log" 2>&1 &
until curl -sf http://127.0.0.1:18080/health >/dev/null; do sleep 1; done
curl -s http://127.0.0.1:18080/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Napisz jedno zdanie o Gdańsku."}],"max_tokens":80}' | jq -r '.choices[0].message.content'
```
`llama-server` wystawia `/v1/chat/completions` i `/v1/completions` (zgodne z OpenAI), więc aplikacja
Danaco rozmawia z lokalnym Bielikiem/PLLuM tym samym klientem, co z API OpenAI. `--jinja` włącza szablon
czatu modelu. **Wiąż tylko z `127.0.0.1`** — `--host 0.0.0.0` wystawiłoby model bez uwierzytelniania.
Po pracy `kill` procesu serwera.

### Przepis 7. llama-server — osadzenia do RAG (`--embedding`, bge-m3)
```bash
llama-server -m /danaco-nexus/danaco-programs/modele/tekst/bge-m3/*.gguf --embedding --host 127.0.0.1 --port 18081 &
curl -s http://127.0.0.1:18081/v1/embeddings -H 'Content-Type: application/json' \
  -d '{"input":"Zdanie do zindeksowania."}' | jq '.data[0].embedding | length'
```
Tryb `--embedding` zamienia serwer w lokalną usługę osadzeń (bge-m3 — wielojęzyczny, dobry po polsku) do
budowy indeksu wektorowego RAG bez wysyłania tekstu na zewnątrz. Zwraca wektor zgodnie z API OpenAI `/v1/embeddings`.

### Przepis 8. llama-server — reranking wyników RAG (`--reranking`)
```bash
llama-server -m /danaco-nexus/danaco-programs/modele/tekst/bge-reranker-v2-m3/*.gguf --reranking --host 127.0.0.1 --port 18082 &
curl -s http://127.0.0.1:18082/v1/rerank -H 'Content-Type: application/json' \
  -d '{"query":"stolica Polski","documents":["Gdańsk nad morzem","Warszawa jest stolicą"]}' | jq '.results'
```
`bge-reranker-v2-m3` porządkuje kandydatów zwróconych z wyszukiwania wektorowego według trafności do
zapytania — drugi stopień RAG po osadzeniach (przepis 7). Całość lokalnie, po polsku.

### Przepis 9. llama-mtmd-cli — opis obrazu modelem wielomodalnym
```bash
llama-mtmd-cli -m /danaco-nexus/danaco-programs/modele/obraz/enkodery/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf \
  --mmproj /danaco-nexus/danaco-programs/modele/obraz/enkodery/mmproj-F16.gguf --image obraz.png -p "Opisz ten obraz." -st
```
`llama-mtmd-cli` łączy model językowy z projektorem wizyjnym (`--mmproj`) — opis/analiza obrazu lokalnie.
Model Qwen2.5-VL leży w katalogu enkoderów obrazu (używany też przez `sd-cpp`/`comfyui`). Ciężki na CPU — testuj na jednym obrazie.

### Przepis 10. Wybór modelu tekstowego pod język i wielkość
```bash
ls /danaco-nexus/danaco-programs/modele/tekst/     # bielik-11b (jakość), bielik-minitron-7b (szybciej), pllum-12b (duży)
```
Do polskiego: `Bielik-11B-v3-Instruct` (najlepsza jakość, wolniejszy), `Bielik-minitron-7B` (kompromis,
skill `bielik-minitron`), `PLLuM-12B-chat` (duży, polski). Q4_K_M/Q5_K_M to kwantyzacje mieszczące się w
RAM CPU.

Próba audytu 02.10.2026 (`llama-completion`, 16 wątków, `--temp 0`, do 120 tokenów; polecenie: zdanie
zaproszenia na wyprzedaż mebli ogrodowych + dopełniacz l. mn. słowa „mebel”):

| Model | Czas | RAM | tok/s | Gramatyka |
|---|---:|---:|---:|---|
| Bielik 11B v3 Q4_K_M | 19,95 s | 12,1 GB | 5,03 | poprawna („mebli”) |
| Bielik-Minitron 7B v3 | 13,89 s | 5,5 GB | 6,80 | poprawna („mebli”) |
| PLLuM 12B 2512 | 26,52 s | 12,8 GB | 5,43 | poprawna, dłuższa (urwana na limicie) |
| Qwen3-4B-Instruct-2507 Q8_0 (wycofany) | 8,64 s | 4,6 GB | 9,45 | **błędna**: dopełniacz „meble” |

Domyślnie `bielik-minitron`; `bielik` 11B, gdy liczy się styl; Qwen3-4B (bazowy) zostaje wyłącznie
enkoderem tekstu modeli obrazu — nie do czatu po polsku.

### Przepis 11. llama-tts — wycofany 02.10.2026
Binarka `llama-tts` jeszcze leży w `bin/`, ale wpis zdjęto z rejestru: na dysku nie ma żadnego modelu TTS
w formacie llama.cpp ani wokodera, więc polecenie nie ma czego uruchomić. Zamiast niego: długie formy —
MOSS-TTS (przepisy 1–4); krótkie — `piper` (0,40 s na zdanie), `python-lektor-lekkie`, `chatterbox`,
`python-lektor-voxcpm` (porównanie w skillu `chatterbox`).

### Przepis 12. MOSS-TTS — dialog wielu głosów
Do dialogu generuj kolejne kwestie osobno, każda z własnym `--reference` (inny głos na kwestię), a potem
złóż je w oś czasu (`python-wideo`/`ffmpeg`) z pauzami. MOSS jest pomyślany pod takie długie, wielogłosowe
formy — dlatego opłaca się tu, gdzie krótkie silniki (chatterbox) traciłyby na koszcie startu per kwestia.
Utrzymuj jeden proces Pythona wczytujący model raz i przełączający `--reference` między kwestiami.

### Przepis 13. Weryfikacja wyniku (audio i tekst)
```bash
ffprobe -v error -show_entries format=duration -of default=nk=1 wynik.wav   # MOSS
curl -s .../v1/models | jq                                                   # llama-server żyje
```
Audio MOSS sprawdzaj `ffprobe`+`volumedetect` (przepis 4); serwer LLM — endpointem `/health` i `/v1/models`
przed wysłaniem właściwych zapytań.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `chatterbox`/`lekkie`/`python-lektor-f5` | inne silniki lektorskie; MOSS-TTS dla długich form, tamte dla krótkich (porównanie RTF w ich skillach) |
| `deepfilternet` | oczyszczenie próbki `--reference` przed klonem głosu; odszumianie wyniku |
| `python-dzwiek` | normalizacja głośności/miks audio MOSS |
| `bielik-minitron` | dedykowany skill polskiego modelu uruchamianego tym silnikiem |
| `jq` | obróbka JSON z `llama-server` (`/v1/chat/completions`, `/v1/embeddings`, `/v1/rerank`) |
| `sd-cpp`/`comfyui` | współdzielą model wielomodalny Qwen2.5-VL i enkodery obrazu |
| RAG w aplikacji Danaco | bge-m3 (osadzenia) + bge-reranker (reranking) + lokalny LLM (generacja) — pełny stos offline |

`bramka` nie dotyczy tych narzędzi bezpośrednio (to silnik AI, nie projekt kodu), ale kod aplikacji
korzystającej z `llama-server` już podlega bramce jak każdy inny projekt.

## 7. Wydajność

- **MOSS-TTS:** inicjalizacja ~30 s (stała), generowanie ~6,5 tok/s na tym CPU; akapit ~2 min. Wczytuj
  model raz dla wielu fragmentów (przepis 3).
- **LLM przez llama.cpp na CPU:** przepustowość zależy od wielkości modelu i kwantyzacji — model 7B Q5
  jest znacznie szybszy niż 12B Q4; kontekst (`-c`) powyżej potrzeb marnuje RAM. `llama-server` amortyzuje
  wczytanie (model zostaje w RAM), więc dla wielu zapytań jest znacznie efektywniejszy niż `llama-cli` per zapytanie.
- **Jeden ciężki model naraz** — MOSS, duży LLM i serwer rywalizują o RAM/rdzenie; sprawdź `free -g`,
  używaj `nice`/`ionice`, zatrzymuj serwer po pracy.
- Osadzenia/reranking (bge) są lekkie względem generacji — nadają się do wsadowego indeksowania.
- **Planowanie pamięci:** model 12B Q4 zajmuje w RAM rzędu 8–9 GB samych wag plus KV-cache rosnący z
  `-c` i liczbą zapytań; 7B Q5 mieści się wygodniej. Przy `llama-server` z długim kontekstem i wieloma
  równoległymi zapytaniami KV-cache potrafi urosnąć — ustaw `-c` na realną potrzebę, nie „na zapas".
- **`llama-cli` per zapytanie płaci wczytanie modelu za każdym razem** — dla powtarzalnej pracy zawsze
  `llama-server` (model w RAM), a `llama-cli` tylko do jednorazowego, skryptowego dokończenia.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `moss-tts: command not found` | polecenia z INDEKS.md nie ma w `bin/` | uruchom moduł Pythona z `PYTHONPATH` i `--config` (przepis 1) |
| `llama-cli` wisi, wypisuje `>` bez wyniku | domyślny tryb czatu na modelu instrukcyjnym | dodaj `-st/--single-turn` (+ `--simple-io`) (przepis 5) |
| agent „myśli" słabo/wolno lokalnym modelem | użyto Qwen3-4B do rozumowania agenta | agent używa modelu docelowego; lokalny LLM to funkcja produktu |
| MOSS audio ucięte | za niski `--max-tokens` | podnieś limit; zweryfikuj `ffprobe` (przepis 4) |
| `llama-server` nie odpowiada / port zajęty | inny proces na porcie albo model się ładuje | inny `--port`; czekaj na `/health`; `ps`/`kill` starego serwera |
| brak odpowiedzi czatu, dziwny format | brak `--jinja` (szablon czatu modelu) | dodaj `--jinja` dla modeli instrukcyjnych |
| proces zabity, brak RAM | kilka ciężkich modeli naraz | jeden naraz; `free -g`; mniejszy model/kwantyzacja |
| serwer wystawiony na zewnątrz | `--host 0.0.0.0` | wiąż z `127.0.0.1` (brak uwierzytelniania) |

## 9. Checklista

- [ ] MOSS: moduł Pythona + `PYTHONPATH` + `--config` (nie `moss-tts` z bin/); model wczytany raz dla długich form.
- [ ] `llama-cli`: `-st` (jedna tura) + hojny `timeout`; do rozumowania agenta model docelowy, nie lokalny.
- [ ] `llama-server`: `--host 127.0.0.1`, `--jinja` dla czatu, `--embedding`/`--reranking` dla RAG; `kill` po pracy.
- [ ] Wybór modelu: Bielik/PLLuM po polsku; kwantyzacja mieszcząca się w RAM; ctx `-c` nie większy niż potrzeba.
- [ ] Jeden ciężki model naraz, `nice -n 19 ionice -c3`, `free -g` przed startem.
- [ ] Wynik audio: `ffprobe`+`volumedetect`; serwer: `/health` i `/v1/models` przed pracą.
- [ ] Próby w `$TMPDIR`; wspólnego `cpu.yaml` nie modyfikuj (kopia do eksperymentu).

## 10. Ścieżka nauki

1. **MOSS-TTS (15 min).** Przepisy 1, 4: pełny render, `--max-tokens`, weryfikacja `ffprobe`/`volumedetect`.
2. **Głos i długie formy.** Przepisy 2–3: `--reference` (klon), wczytanie modelu raz dla audiobooka.
3. **Lokalny LLM w CLI.** Przepis 5: `llama-cli -st`, pułapka trybu czatu; granica użycia (nie do rozumowania agenta).
4. **API OpenAI lokalnie.** Przepis 6: `llama-server`, `/v1/chat/completions`, `--jinja`, bezpieczeństwo portu.
5. **RAG offline.** Przepisy 7–8: osadzenia bge-m3, reranking bge-reranker — stos wektorowy bez chmury.
6. **Wielomodalność i modele.** Przepisy 9–10, sekcja 6: llama-mtmd-cli (obraz), wybór modelu, integracja
   z `bielik-minitron`, `deepfilternet`, `python-dzwiek`, RAG aplikacji Danaco.

## 11. Licencja

llama.cpp (silnik) — **MIT**. MOSS-TTS — karta modelu/punktu kontrolnego GGUF (OpenMOSS/ResembleAI).
Qwen3-4B — Apache-2.0/Qwen (karta modelu). Bielik i PLLuM — karty modeli (skill `bielik-minitron` dla
Bielika-minitron); bge-m3/bge-reranker — MIT/Apache (karta modelu).
