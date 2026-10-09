# ComfyUI – uruchamianie, REST API, przepisy (sprawdzone 29.09–02.10.2026)

## Uruchamianie na serwerze Nexusa

Od 02.10.2026 polecenie **`/danaco-nexus/danaco-programs/bin/comfyui`** (nakładka) uruchamia serwer z `--cpu`,
`--listen ${COMFYUI_ADRES:-127.0.0.1}`, czterema katalogami i bazą SQLite poza instalacją:
```bash
COMFYUI_KATALOG=/sciezka/zadanie comfyui --port 8188     # bez zmiennej: ./comfyui w katalogu bieżącym
```
Skąd czyta, dokąd pisze: kod, `custom_nodes` i `models` — z `obraz/comfyui/program` (root, tylko odczyt);
`output/`, `temp/`, `input/`, `user/` oraz `--database-url sqlite:///…/user/comfyui.db` — w
`COMFYUI_KATALOG` (zakłada je nakładka). `COMFYUI_KATALOG` podawaj jako ścieżkę **bezwzględną** —
nakładka przechodzi do katalogu programu przed startem. Dalsze argumenty trafiają do `main.py`.
Sprawdzone 02.10.2026 jako `agent`: start w 8–16 s, `user/comfyui.db` założona, brak błędu bazy;
klient `scripts/comfy.py start` i `start.sh` korzystają z tej nakładki.

Wywołanie ręczne bez nakładki (gdy potrzebne inne flagi) — wszystkie poniższe są obowiązkowe:
```bash
cd /danaco-nexus/danaco-programs/obraz/comfyui/program
.venv/bin/python main.py --cpu --listen 127.0.0.1 --port 8188 \
  --output-directory KATALOG_ZADANIA/output \
  --temp-directory KATALOG_ZADANIA/temp \
  --input-directory KATALOG_ZADANIA/input \
  --user-directory KATALOG_ZADANIA/user \
  --database-url sqlite:///KATALOG_ZADANIA/user/comfyui.db
```
**Cztery flagi katalogów i `--database-url` są OBOWIĄZKOWE** — bez nich serwer próbuje pisać do własnych
podkatalogów (`program/temp`, `program/user`, `program/output`), które są **własnością roota i niedostępne
do zapisu** dla konta zadania; bez `--temp-directory` proces **kończy się natychmiast**
(`PermissionError: ... program/temp`) już przy starcie, jeszcze przed uruchomieniem serwera HTTP. Nie
przenoś `custom_nodes`/`models` (zostają w domyślnej lokalizacji programu — tylko do odczytu, to w
porządku, węzły i modele nie muszą być zapisywalne).

Uruchamiaj w `tmux`/tle — serwer działa jako długo żyjący proces HTTP, nie kończy się sam po jednym
zadaniu. Model kolorów pamięci: `--cpu` wymusza tryb czysto procesorowy (na tym serwerze bez GPU
obowiązkowe; bez tej flagi ComfyUI i tak wykryje brak CUDA/ROCm i przełączy się na CPU, ale jawne `--cpu`
jest szybsze przy starcie i jednoznaczne w logach).

**Modele**: mapowanie ścieżek modeli do nowego układu katalogów jest już skonfigurowane w
`extra_model_paths.yaml` (w katalogu programu, sekcja `danaco:`) — checkpointy SDXL
(`modele/obraz/sdxl-realvisxl-5`), modele dyfuzyjne GGUF (`modele/obraz/z-image-turbo`,
`qwen-image-2512`, `qwen-image-edit-2511`...), enkodery tekstu, VAE, ControlNet, IP-Adapter — wszystkie
podpięte automatycznie, nie trzeba kopiować plików do `program/models/`. Sprawdź dostępne checkpointy przez
API: `curl http://127.0.0.1:8188/models/checkpoints`.

## Sterowanie przez API (bez GUI)

| Endpoint | Działanie |
|---|---|
| `GET /system_stats` | sprawdzenie, czy serwer żyje, wersja, pamięć |
| `GET /models/<typ>` | lista dostępnych plików danego typu (`checkpoints`, `loras`, `vae`...) |
| `GET /object_info/<WęzełKlasa>` | pełna specyfikacja wejść/wyjść danego typu węzła (niezbędne do budowy grafu ręcznie, bez GUI) |
| `POST /prompt` | wysłanie grafu (JSON `{"prompt": {...węzły...}}`) do kolejki renderowania; zwraca `prompt_id` |
| `GET /history/<prompt_id>` | status i wynik zadania (pusty/bez `outputs` dopóki nie skończone) |
| `GET /queue` | co aktualnie w kolejce/przetwarzane |

Graf w `POST /prompt` to słownik `{"id_węzła": {"class_type": "NazwaKlasy", "inputs": {...}}}` — każde
wejście to albo wartość bezpośrednia, albo referencja `["id_węzła_źródłowego", numer_wyjścia]`. Minimalny
graf generowania obraz-z-tekstu (checkpoint SDXL): `CheckpointLoaderSimple` → dwa `CLIPTextEncode`
(pozytywny/negatywny prompt) → `EmptyLatentImage` → `KSampler` → `VAEDecode` → `SaveImage`. Pełny przykład
w `references/graf-sdxl-podstawowy.json`.

## Przepisy krok po kroku (przetestowane na tym serwerze)

### 1. Uruchomienie serwera i sprawdzenie gotowości
```bash
COMFYUI_KATALOG=/sciezka/zadanie nice -n 19 ionice -c3 comfyui --port 8188 \
  > /sciezka/zadanie/server.log 2>&1 &
```
Czas startu: ~8-15 s (ładowanie ~20 węzłów niestandardowych: GGUF, RMBG, LivePortrait (bez modeli od 02.10.2026), SAM2, ControlNet-aux,
Impact-Pack, WanVideoWrapper, IPAdapter, Frame-Interpolation, IC-Light, Florence2, KJNodes, LayerStyle).
Sprawdź gotowość: `curl http://127.0.0.1:8188/system_stats` — odpowiedź JSON oznacza serwer gotowy do
przyjmowania zadań.

### 2. Lista dostępnych checkpointów
```bash
curl -s http://127.0.0.1:8188/models/checkpoints
```
Wynik na tym serwerze: `["RealVisXL_V5.0_fp16.safetensors"]` (SDXL, pełny plik checkpointu — najprostszy
punkt startu z `CheckpointLoaderSimple`, bez potrzeby osobnego ładowania CLIP/VAE). Modele GGUF
(Z-Image-Turbo itd.) wymagają innego łańcucha węzłów (`UNETLoader`/loader GGUF + osobny `CLIPLoader` +
`VAELoader`) — więcej ruchomych części, zacznij od checkpointu SDXL do pierwszego testu potoku.

### 3. Minimalny graf: tekst → obraz (SDXL, `RealVisXL_V5.0`)
```bash
curl -s -X POST http://127.0.0.1:8188/prompt -H "Content-Type: application/json" \
  -d @references/graf-sdxl-podstawowy.json
→ {"prompt_id": "...", "number": 0, "node_errors": {}}
```
`node_errors: {}` potwierdza, że graf jest strukturalnie poprawny (wszystkie wymagane wejścia węzłów
wypełnione, typy się zgadzają) **zanim** render faktycznie się rozpocznie — sprawdzaj to pole natychmiast po
`POST /prompt`, żeby złapać błędy konfiguracji grafu bez czekania na koniec (potencjalnie długiego) renderu.

### 4. Odpytywanie o wynik
```bash
curl -s http://127.0.0.1:8188/history/<prompt_id>
```
Pusta odpowiedź (`{}`) dopóki zadanie się nie skończy; po zakończeniu zawiera `outputs` z listą
wygenerowanych plików w katalogu `--output-directory` (nazwa wg `filename_prefix` z węzła `SaveImage`).

### 5. Pełny przebieg do końca — potwierdzenie na tym serwerze
Graf z przepisu 3 (prompt: „a simple red ceramic coffee mug on a white table, product photo, studio
lighting", 8 kroków `dpmpp_2m`/`karras`, 512×512) **doprowadzony do końca**: `[INFO] Prompt executed in
00:13:42`. Wynik: `output/proba_kubek_00001_.png`, 512×512, 301 695 B — realne, poprawne zdjęcie
produktowe (biały kubek z czerwonym uchem i obwódką na jasnym tle, miękkie cienie, zgodne z promptem) —
`VAEDecode`+`SaveImage` działają poprawnie, plik trafia dokładnie tam, gdzie wskazuje
`--output-directory` z nazwą wg `filename_prefix` (`_00001_` dopisywane automatycznie przy kolejnych
generacjach z tym samym prefiksem, żeby nie nadpisywać poprzednich wyników). Sprawdź:
`identify output/proba_kubek_*.png` — wymiary 512×512, `8-bit sRGB`, plik nie uszkodzony.

### 6. Szybsza droga na CPU: Z-Image Turbo z GGUF (sprawdzone 01–02.10.2026)

Skrypty pomocnicze skilla (`references/`): `start.sh PORT KATALOG` – serwer z czterema katalogami
zadania, czeka na gotowość i zapisuje PID w `KATALOG/server.pid`; `czekaj.sh PROMPT_ID PORT` – czeka na
koniec zadania i wypisuje status i nazwy plików.

```bash
R=/danaco-nexus/danaco-programs/katalog/skille/comfyui/references
$R/start.sh 8189 "$PWD"                         # gotowy po 13–14 s
curl -s -X POST 127.0.0.1:8189/prompt -H 'Content-Type: application/json' -d @$R/graf-z-image-turbo-gguf.json | tee odp.json
$R/czekaj.sh $(jq -r .prompt_id odp.json) 8189  # status: success … zimage_kubek_00001_.png
kill $(cat server.pid)
```

Graf Z-Image Turbo (`graf-z-image-turbo-gguf.json`): `UnetLoaderGGUF` (`z_image_turbo-Q8_0.gguf`) →
`ModelSamplingAuraFlow` (shift 3) → `KSampler` (8 kroków, cfg 1, `res_multistep`, `simple`);
`CLIPLoaderGGUF` (`Qwen3-4B-Q8_0.gguf`, typ `lumina2`) → `CLIPTextEncode` (pozytywny) i
`ConditioningZeroOut` (negatywny); `EmptySD3LatentImage` 512×512; `VAELoader` (`ae.safetensors`) →
`VAEDecode` → `SaveImage`. Graf FLUX schnell usunięto razem z modelem 02.10.2026.

| Model (512×512, ten sam opis „red ceramic coffee mug…”) | Kroki | Czas na krok | Całe zadanie (z wczytaniem modeli) |
|---|---|---|---|
| SDXL RealVisXL (przepis 5, serwer bardzo obciążony) | 8 | 144–154 s | 13 min 42 s |
| FLUX schnell Q8_0 GGUF (wycofany 02.10.2026) | 4 | 34 s | 148 s |
| Z-Image Turbo Q8_0 GGUF | 8 | 19 s | 162 s |

Oba obrazy GGUF były poprawne (czerwony kubek na białym stole, zdjęcie produktowe, obejrzane narzędziem Read). FLUX schnell
zajmował 17,6 GB RAM (model + T5) i nie dawał nic ponad Z-Image — stąd wycofanie. Z-Image 256×256 (02.10.2026):
123 s z wczytaniem modeli. **Naprawa 01.10.2026**: Z-Image GGUF wcześniej kończył się
błędem `Error(s) in loading state_dict for NextDiT: size mismatch for x_pad_token: copying a param with
shape torch.Size([3840]) from checkpoint, the shape in current model is torch.Size([1, 3840])` (ComfyUI
0.37 zmienił kształt parametru, plik GGUF zapisuje wektor 1-D). W `custom_nodes/ComfyUI-GGUF/loader.py`
dodano przywrócenie wymiaru `[1, dim]` dla `x_pad_token`/`cap_pad_token`/`siglip_pad_token` (oznaczone
komentarzem „Danaco 2026-10-01”; kopia oryginału w katalogu weryfikacji). Przy aktualizacji
ComfyUI-GGUF sprawdź, czy poprawka jest nadal potrzebna.

### 7. Sprawdzenie dostępnych modeli i węzłów przed budową grafu

```bash
for t in checkpoints unet_gguf clip_gguf text_encoders vae loras; do echo "$t: $(curl -s 127.0.0.1:8189/models/$t)"; done
# unet_gguf (02.10.2026): Wan2.2-TI2V-5B-Q8_0, qwen-image-2512-Q4_K_M, qwen-image-edit-2511-Q4_K_M,
#            z_image_turbo-Q8_0
# clip_gguf: Qwen2.5-VL-7B-Instruct-Q4_K_M, Qwen3-4B-Q8_0 (Instruct-2507 – wycofywany), mmproj-F16,
#            t5-v1_1-xxl-encoder-Q8_0, umt5-xxl-encoder-Q8_0
# vae: Wan2.2_VAE, ae (FLUX/Z-Image), qwen_image_vae
curl -s 127.0.0.1:8189/object_info/CLIPLoaderGGUF | jq '.CLIPLoaderGGUF.input.required.type[0]'   # dozwolone typy enkodera
curl -s 127.0.0.1:8189/system_stats | jq -c '.system | {comfyui_version, pytorch_version, ram_free}'
# {"comfyui_version":"0.37.0","pytorch_version":"2.14.0+cpu","ram_free":118850727936}
```
`/models` (bez typu) wypisuje wszystkie kategorie (`unet_gguf`, `clip_gguf`, `ipadapter`, `sams`,
`rmbg`, `upscale_models`…). Nazwy plików w grafie muszą być **dokładnie** takie jak w tych listach –
literówka wychodzi dopiero jako `node_errors` po `POST /prompt` (dobry, szybki test grafu).

