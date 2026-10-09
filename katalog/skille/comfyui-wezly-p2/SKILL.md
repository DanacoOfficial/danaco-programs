---
name: comfyui-wezly-p2
description: "Węzły niestandardowe ComfyUI na serwerze Nexusa — ComfyUI_LayerStyle (~180 węzłów kompozycji warstw jak w Photoshopie: cień, obrys, blend, maski), ComfyUI-IC-Light (relighting — zmiana oświetlenia produktu/portretu), ComfyUI_IPAdapter_plus (przenoszenie stylu/tożsamości z obrazu referencyjnego), ComfyUI-GGUF (ładowanie modeli dyfuzyjnych skwantyzowanych .gguf), comfyui_controlnet_aux (preprocesory ControlNet: Canny, głębia, pozy) oraz ComfyUI-Manager w trybie ograniczonym do lokalnej listy węzłów (bez zapytań do GitHub). Sięgaj po ten skill, gdy w przepływie ComfyUI (skill `comfyui`) trzeba SKONKRETNIE jednego z tych węzłów — nazwy klas, wymagane wejścia, parametry, przykładowy graf; sam skill `comfyui` opisuje ogólne uruchamianie serwera i API, nie wnętrza tych pakietów."
---

# comfyui-wezly-p2 — LayerStyle, IPAdapter, controlnet_aux, GGUF, IC-Light, Manager

## 0. Zależność od skilla `comfyui`

Start serwera, katalogi zadania, `POST /prompt`, `GET /history`, czasy modeli — skill **`comfyui`**
(klient `scripts/comfy.py`: `start KATALOG --port P --watki 8`, `uruchom`, `modele TYP`,
`wezel KLASA`, `stop KATALOG`). Tutaj: co z sześciu pakietów naprawdę działa na tym serwerze, jak
dobrać parametry, żeby wynik był dobry, i jak to sprawdzić.

## 1. Stan pakietów na serwerze (sprawdzone 01.10.2026, ComfyUI 0.37.0, 2054 klasy węzłów)

| Pakiet | Klas | Stan | Do czego realnie |
|---|---|---|---|
| `ComfyUI_LayerStyle` | 171 | **działa**, bez modelu, ~0,03 s/graf | cienie, obrysy, blend, maski we wsadzie zdjęć |
| `comfyui_controlnet_aux` | 64 | **częściowo**: działają tylko preprocesory bez modelu (Canny, Scribble, Binary, Color, Tile); głębia, linie, pozy — **nie** (sekcja 5) | mapa krawędzi do ControlNet |
| `ComfyUI_IPAdapter_plus` | 37 | **działa z jawnymi loaderami** (SDXL + `ip-adapter-plus_sdxl_vit-h`); `IPAdapterUnifiedLoader` **nie** | styl/kompozycja z obrazu wzorcowego |
| `ComfyUI-GGUF` | 6 | **działa** dla 6 modeli w ścieżce `unet` | modele skwantyzowane (patrz `comfyui`) |
| `ComfyUI-IC-Light` | 7 | **niedostępny**: model `iclight_sd15_fc` leży na dysku, ale poza ścieżkami modeli, i brak bazowego SD 1.5 | — (relighting: sekcja 7) |
| `ComfyUI-Manager` | — | ładuje się, domyślnie `network_mode = public` | lista węzłów; nic nie instaluj |

Wniosek dla planu pracy: do szybkiej, deterministycznej obróbki — LayerStyle i Canny (sekundy);
do generacji ze wzorcem stylu — IPAdapter na SDXL (minuty); do zmiany oświetlenia — nie ten pakiet.

## 2. LayerStyle — kompozycja warstw

### Kryteria dobrego cienia produktowego
- Cień **kontaktowy** (tuż pod obiektem, ciemniejszy) + ewentualnie **rzucony** (dalej, miękki,
  jasny). Pojedynczy twardy cień z dużym przesunięciem wygląda jak klipart z lat 2000.
- Kierunek zgodny ze światłem na zdjęciu produktu; jeden kierunek dla całej serii.
- Krycie 25–45 %, rozmycie ≥ 3 × przesunięcie; tryb `multply` (pisownia z literówką w pakiecie —
  tak jest w liście wartości), żeby cień przyciemniał tło zamiast malować szarą plamę.
- Cała seria: te same parametry, ta sama wielkość obiektu w kadrze — inaczej katalog „pływa”.

### Przepis 1 — cień pod warstwą z alfą
Warstwa musi mieć **ten sam rozmiar co tło** i przezroczystość; maska = drugie wyjście `LoadImage`.
```bash
magick logo.png -background none -gravity center -extent 512x512 input/logo.png   # dopasowanie
```
```json
{"1": {"class_type": "LoadImage", "inputs": {"image": "bg.png"}},
 "2": {"class_type": "LoadImage", "inputs": {"image": "logo.png"}},
 "3": {"class_type": "LayerStyle: DropShadow", "inputs": {
   "background_image": ["1", 0], "layer_image": ["2", 0], "layer_mask": ["2", 1],
   "invert_mask": true, "blend_mode": "multply", "opacity": 40,
   "distance_x": 8, "distance_y": 8, "grow": 0, "blur": 24, "shadow_color": "#000000"}},
 "4": {"class_type": "SaveImage", "inputs": {"images": ["3", 0], "filename_prefix": "cien"}}}
```
`invert_mask: true` jest potrzebne, bo `LoadImage` zwraca maskę odwróconą (1 = przezroczyste).

### Pułapka: „sukces” bez efektu
Bez `layer_mask` graf kończy się `status: success`, `node_errors: {}`, ale w logu serwera jest
`Error: DropShadow skipped, because the available mask is not found.` — warstwa jest wklejona, cienia
nie ma. Status HTTP i `node_errors` tego nie wykrywają. Kontrola po każdym grafie LayerStyle:
```bash
/usr/bin/grep -a 'LayerStyle ->' server.log | tail -3     # musi być "Processed", nie "skipped"
```

### Pomiar (sprawdzone 01.10.2026, tło 512×512 #e8e8e8→#bdbdbd, kwadrat 200×200)
| Wariant | PNG | jasność tuż za rogiem obiektu (tło = 193) | ocena |
|---|---|---|---|
| bez maski | 2,6 kB | 201 (brak cienia) | błąd cichy |
| opacity 80, blur 4, dist 15 | 7,1 kB | 157 | twardy, „naklejka” |
| opacity 40, blur 24, dist 8 | 12,5 kB | 186 | miękki, naturalny |

`magick compare -metric AE` bez maski vs z maską: 51 325 różnych pikseli (20 %) — tak sprawdzasz,
że efekt zadziałał, bez oglądania. Czas wykonania grafu 0,03–0,05 s, żaden model nie jest ładowany.

### Przepis 2 — sprawdzenie wejść dowolnej klasy
```bash
python3 $C wezel "LayerStyle: Stroke"            # klient skilla comfyui
curl -s "http://127.0.0.1:PORT/object_info/LayerStyle%3A%20Stroke" | python3 -m json.tool
```
W URL `: ` koduj jako `%3A%20`; w treści `POST /prompt` nazwa klasy idzie dosłownie. Prefiksy:
`LayerStyle:` (efekty: `DropShadow` V1–V3, `Stroke`, `InnerGlow`, `OuterGlow`, `ColorOverlay`,
`GradientOverlay`), `LayerMask:` (maski: `MaskGrow`, `MaskEdgeUltraDetail V3`, `MaskByColor`),
`LayerUtility:` (kadrowanie, skalowanie, kanały, kolory). Węzły `LayerMask:` oparte na modelach
segmentacji (SAM, BiRefNet) wymagają wag — sprawdź `required` przed użyciem; do wycinania tła
pewniejszy jest `rembg` (skill `comfyui`, sekcja D).

### Kiedy nie LayerStyle
Jedno zdjęcie, jednorazowo → `magick` (`\( +clone -background black -shadow 40x12+8+8 \) +swap
-background none -layers merge +repage` — płótno rośnie o margines cienia: 512→560 px, sprawdzone)
albo GIMP. LayerStyle opłaca się przy serii (ten sam graf, podmiana `image`
klientem `comfy.py --ustaw 2.image=…`).

## 3. controlnet_aux — mapy warunkujące

### Co działa (sprawdzone 01.10.2026)
- **Działają** (czyste OpenCV/numpy, 0,5 s z narzutem API): `CannyEdgePreprocessor`,
  `ScribblePreprocessor`, `BinaryPreprocessor`, `ColorPreprocessor`, `TilePreprocessor`.
- **Nie działają**: `DepthAnythingV2Preprocessor`, `LeReS-DepthMapPreprocessor`,
  `LineArtPreprocessor`, `AnimeLineArtPreprocessor`, `Manga2Anime_LineArt_Preprocessor`,
  `PiDiNetPreprocessor`, `DWPreprocessor` — błąd `[Errno 13] Permission denied:
  …/comfyui_controlnet_aux/ckpts` (pakiet chce pobrać wagi do katalogu instalacji; katalog nie
  istnieje, sieć HF jest wyłączona `HF_HUB_OFFLINE=1`). Zmienna `AUX_ANNOTATOR_CKPTS_PATH` zmienia
  katalog, ale wag i tak nie ma — nie obchodź tego pobieraniem.

### Dobór progów Canny (zmierzone na zdjęciu oranżerii 512×768)
| `low/high` | udział pikseli krawędzi | zastosowanie |
|---|---|---|
| 50/100 | 23,7 % | za gęsto: ControlNet kopiuje szum liści i faktury |
| 100/200 (domyślne) | 15,8 % | szczegółowe sceny, architektura |
| 150/250 | 12,3 % | produkt, logo, główne kontury |

Cel: **5–15 %** pikseli krawędzi dla generacji „w stylu, z zachowaniem kompozycji”; > 20 % =
model odtwarza teksturę zamiast interpretować. Pomiar:
```bash
magick canny.png -colorspace gray -threshold 50% -format "%[fx:mean*100]%%\n" info:
```
Przed Canny na zdjęciu z szumem/fakturą zrób `magick wej.png -blur 0x1.5` — usuwa drobnicę lepiej
niż podnoszenie progów, które gubi słabe kontury produktu.

### Pułapka rozmiaru
`resolution` to **krótszy bok** wyniku: zdjęcie 512×768 z `resolution: 768` dało mapę **768×1152**.
Ustaw `resolution` równe krótszemu bokowi latentu generacji (np. 1024 dla SDXL 1024×1024), inaczej
`ControlNetApply` dostaje mapę innego kształtu niż obraz (rozciągnięcie albo błąd rozmiaru).

### Łańcuch
Canny → `ControlNetLoader` (`controlnet-union-sdxl`, w ścieżce `controlnet`) → `ControlNetApplyAdvanced`
(siła 0,5–0,8, `end_percent` 0,6–0,8 — pełna siła do końca usztywnia detale) → `KSampler` SDXL.
Graf bazowy: `comfyui/references/graf-sdxl-podstawowy.json`.

## 4. IPAdapter — styl i kompozycja z obrazu wzorcowego

### Pliki i pułapka loadera
- `GET /models/ipadapter` → `ip-adapter-plus_sdxl_vit-h.safetensors` (tylko SDXL, wariant PLUS);
- `GET /models/clip_vision` → `model.safetensors`, `pytorch_model.bin` (enkoder ViT-H z repozytorium
  IP-Adapter);
- checkpoint: `RealVisXL_V5.0_fp16.safetensors`.

`IPAdapterUnifiedLoader` szuka enkodera po nazwie pliku (wzorzec `ViT.H.14.*s32B.b79K`) i kończy
się **`ClipVision model not found.`** po 3,6 s (sprawdzone). Dlatego zawsze jawnie:
```json
"11": {"class_type": "IPAdapterModelLoader", "inputs": {"ipadapter_file": "ip-adapter-plus_sdxl_vit-h.safetensors"}},
"13": {"class_type": "CLIPVisionLoader", "inputs": {"clip_name": "model.safetensors"}},
"12": {"class_type": "IPAdapterAdvanced", "inputs": {"model": ["3", 0], "ipadapter": ["11", 0],
       "clip_vision": ["13", 0], "image": ["10", 0], "weight": 0.5, "weight_type": "style transfer",
       "combine_embeds": "concat", "start_at": 0.0, "end_at": 1.0, "embeds_scaling": "V only"}},
"7":  {"class_type": "KSampler", "inputs": {"model": ["12", 0], …}}
```

### Decyzje parametrów
- `weight_type`: `style transfer` — paleta, faktura, nastrój bez przenoszenia obiektów;
  `composition` — układ plam i brył bez stylu; `style and composition` — oba; `linear` — wszystko
  naraz (najbardziej „kopiuje” wzorzec). W prostym `IPAdapter` są tylko `standard`,
  `prompt is more important`, `style transfer`.
- `weight`: 0,3–0,5 lekki wpływ; 0,6–0,8 wyraźny; > 1 zwykle przepala obraz i ignoruje prompt.
- `start_at`/`end_at`: `end_at` 0,6–0,8 zostawia ostatnie kroki promptowi — ostrzejsze detale
  produktu przy zachowanym klimacie.
- Obraz wzorcowy: kwadratowy kadr z istotą stylu (enkoder ViT-H patrzy na 224×224 ze środka);
  pionowe zdjęcie zostanie przycięte. Do dużych/podłużnych wzorców — `IPAdapterTiled`.

### Wynik próby (01.10.2026)
SDXL RealVisXL 768×768, 6 kroków `dpmpp_2m karras`, cfg 5, wzorzec: zdjęcie zielonej oranżerii,
prompt „ceramic coffee mug on a table”, `style transfer`, waga 0,7: graf 91,5 s (13,5 s/krok przy 8
wątkach, w tym ładowanie modelu). Wynik: kubek w zielono-brązowej palecie wzorca, liście w tle —
**ale wzór liści przeniósł się też na sam kubek**. Wniosek: dla produktu, którego wygląd ma zostać,
waga ≤ 0,5 i/lub `end_at` 0,7; wagę 0,7+ zostaw dla moodboardów.

### Kontrola jakości
1. Seria 3 ziaren × 2 wagi (np. 0,4 i 0,7), plansza `magick montage` — oceniaj obok wzorca.
2. Pytania kontrolne: czy produkt zgadza się z promptem (kształt, materiał), czy paleta wzorca jest
   rozpoznawalna, czy nie przeniosły się obiekty wzorca (napisy, twarze, logo).
3. Ilościowo: podobieństwo do wzorca i jakość — `python-ocena` (pyiqa), jak w skillu `comfyui`.

## 5. GGUF

Loader `UnetLoaderGGUF` widzi tylko pliki z katalogów `unet` w `extra_model_paths.yaml` —
sprawdzone 02.10.2026 (`GET /models/unet_gguf`): `Wan2.2-TI2V-5B-Q8_0`, `qwen-image-2512-Q4_K_M`,
`qwen-image-edit-2511-Q4_K_M`, `z_image_turbo-Q8_0`. Na dysku leżą też `flux-2-klein-4b-Q8_0` i
`Chroma1-HD-Q4_K_M` — **nie są widoczne** dla loadera (brak ich katalogów w ścieżkach; używa ich
`sd-cpp`). FLUX.1 schnell i Qwen-Image-Layered wycofano 02.10.2026 (skill `comfyui`); FLUX.1 Kontext dev pozostaje w użyciu (decyzja właściciela 02.10.2026) — katalog `obraz/flux1-kontext-dev-gguf` dodany do `unet` w `extra_model_paths.yaml`, więc `UnetLoaderGGUF` go widzi (edycja zdjęcia poleceniem; patrz `sd-cpp`/`flux-kontext`). Enkodery tekstu GGUF (`CLIPLoaderGGUF`,
`DualCLIPLoaderGGUF`): `t5-v1_1-xxl-encoder-Q8_0`, `umt5-xxl-encoder-Q8_0`, `Qwen3-4B-Q8_0` (bazowy; wariant Instruct-2507 wycofywany),
`Qwen2.5-VL-7B-Instruct-Q4_K_M`.

Wybór kwantyzacji: Q8_0 ≈ jakość fp16 przy połowie RAM; Q4_K_M — ~¼ RAM, widoczna utrata drobnych
detali i tekstu na obrazie. Do finałów z tekstem/logo wybieraj Q8, do szkiców wystarczy Q4.
`UnetLoaderGGUFAdvanced` ma `dequant_dtype`/`patch_dtype` — na CPU zostaw `default`. Lista na żywo:
`python3 $C modele unet_gguf`, `python3 $C modele clip_gguf`. Gotowe grafy i czasy — skill `comfyui`.

## 6. Manager

Domyślny `config.ini` w katalogu użytkownika zadania (`KATALOG/user/__manager/config.ini`) ma
`network_mode = public`, `db_mode = cache`, `allow_git_url_install = False`,
`allow_pip_install = False`. Przy starcie Manager pobiera z GitHub listy węzłów (`FETCH DATA from:
https://raw.githubusercontent.com/…` — 5 wpisów `cache updated` w logu) i wypisuje „installing
dependencies”. Zadanie bez sieci: przed startem zapisz w **swoim** katalogu zadania:
```ini
[default]
network_mode = offline
db_mode = local
```
Nigdy nie zmieniaj `config.ini` w `/danaco-nexus/danaco-programs/obraz/comfyui/program/user/` i nie instaluj
węzłów przez Manager — nowy pakiet to zmiana w `/danaco-nexus/danaco-programs`, decyzja właściciela.

## 7. IC-Light — stan i zastępstwo

`LoadAndApplyICLightUnet.model_path` pokazuje tylko pliki z katalogu `unet` (Wan VAE, LTX) — model
`/danaco-nexus/danaco-programs/modele/obraz/ic-light/iclight_sd15_fc.safetensors` nie jest w ścieżkach, a IC-Light
FC wymaga bazowego checkpointu **SD 1.5**, którego na serwerze nie ma (jest tylko SDXL). Relighting
w tym pakiecie jest więc niewykonalny bez decyzji właściciela (dopisanie ścieżki + model SD 1.5).
Zastępstwo: img2img z opisem światła (`comfyui`, przepis B, denoise 0,35–0,45) albo edycja
`qwen-image-edit-2511` przez GGUF („change lighting to warm sunset from the left”) — oba zmieniają też
szczegóły produktu, więc porównaj z oryginałem przed oddaniem.

## 8. Typowe błędy i diagnoza

| Objaw | Przyczyna | Działanie |
|---|---|---|
| sukces, a obraz bez efektu LayerStyle | brak `layer_mask` / rozmiary warstw różne | log `skipped`; przepis 1 |
| `ClipVision model not found.` | `IPAdapterUnifiedLoader` | jawne loadery (sekcja 4) |
| `Permission denied: …/ckpts` | preprocesor wymagający wag | tylko preprocesory z listy „działają” |
| ControlNet ignoruje kontur / kopiuje fakturę | progi Canny złe | 5–15 % krawędzi |
| mapa innego rozmiaru niż latent | `resolution` = krótszy bok | ustaw równą latentowi |
| `No module named 'triton'` (RMBG SAM3) w logu startu | CPU bez Triton | nieszkodliwe |
| `Failed to initialize database … comfyui.db` | prawa w katalogu instalacji | nieszkodliwe |
| `404`/`{}` z `/object_info/LayerStyle: …` | brak kodowania URL | `%3A%20` |

Weryfikacja każdego grafu: `node_errors` puste → `GET /history/<id>` `status_str: success` → log
serwera bez `skipped`/`Error` → `magick identify` (rozmiar) → porównanie z wariantem bazowym
(`magick compare -metric AE`) albo plansza do oceny wzrokowej.

## 9. Licencje

Kod węzłów: LayerStyle — MIT; IC-Light, IPAdapter_plus, GGUF, controlnet_aux — Apache-2.0; Manager —
GPL-3.0. **Wagi mają własne licencje** (RealVisXL, FLUX, Qwen-Image, IP-Adapter) — przed użyciem
komercyjnym sprawdź `comfyui/references/licencje-modeli.md`.
