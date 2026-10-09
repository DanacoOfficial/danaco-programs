# ComfyUI – wydajność na CPU, pułapki i typowe błędy

## Jakość i wydajność na CPU

- **Zweryfikowano na tym serwerze — cały potok od `POST /prompt` do faktycznego próbkowania działa
  poprawnie**: `node_errors: {}` natychmiast po wysłaniu grafu, `Requested to load SDXL` →
  `loaded completely; 9794.10 MB loaded` (checkpoint 9,8 GB wczytany w całości), po czym rusza pasek
  postępu `KSampler` z realnym tempem **144-154 s/krok** przy 512×512, `dpmpp_2m`/`karras` (zmierzone:
  krok 1 — 153,81 s, krok 2 — 144,55 s). **SDXL na CPU jest bardzo wolny** — 8 kroków to rząd
  **20+ minut na jeden obraz 512×512**, nawet w spokojnych warunkach; w naszym teście serwer miał
  dodatkowo skrajne obciążenie współdzielone (`uptime`: load average ~143-172 przy 32 rdzeniach — inne
  procesy agentów/instalacji renderowały równolegle w Blenderze, uruchamiały pytest itd.), więc
  **rzeczywisty czas na wyłącznie obciążonym CPU zwykle będzie krótszy** niż powyższe liczby, ale sam
  rząd wielkości (minuty na krok przy SDXL na CPU) jest realistyczny do planowania budżetu zadania.
  Zawsze: (1) najpierw sprawdź `node_errors` i wczytanie modelu (sekundy), zanim zaakceptujesz, że render
  faktycznie ruszył; (2) dla iteracji nad kompozycją/promptem używaj mniejszej rozdzielczości (384×384) i
  mniejszej liczby kroków (4-6) do szybkich podglądów, pełną rozdzielczość/liczbę kroków (20-30) tylko do
  finalnego renderu, uruchamianego w tle z dużym zapasem czasu (`nice -n 19`, bez `timeout` poniżej
  20-30 minut dla SDXL).
- **Modele GGUF (Z-Image-Turbo, Qwen-Image) mogą być szybsze na CPU niż pełny SDXL fp16** dzięki
  kwantyzacji (mniej danych do przeliczenia) — jeśli czas jest krytyczny, rozważ przepływ oparty o
  `z-image-turbo` (Q8_0 GGUF, projektowany pod małą liczbę kroków) zamiast SDXL, kosztem innego łańcucha
  węzłów ładowania (`UNETLoader` GGUF + osobne CLIP/VAE, patrz Przegląd API).
- **`--reserve-vram`/`--lowvram` nieistotne w trybie `--cpu`** — te flagi sterują zarządzaniem VRAM GPU;
  na tym serwerze bez GPU nie mają efektu, nie trzeba ich ustawiać.

## Pułapki i typowe błędy

- **Brak `--temp-directory` (i pozostałych trzech flag katalogów) = natychmiastowy `PermissionError` przy
  starcie** — serwer nawet nie zdąży otworzyć portu HTTP, bo `folder_paths.get_temp_directory()` domyślnie
  wskazuje `program/temp` (własność roota). Zawsze podawaj wszystkie cztery flagi katalogów jawnie, patrz
  sekcja Uruchamianie.
- **Baza `comfyui.db` domyślnie celuje w katalog programu** — samo `--user-directory` nie wystarcza:
  bez `--database-url` log pokazuje próbę zapisu do `program/user/comfyui.db` i
  `[ERROR] Failed to initialize database ... Using RAM pressure cache.` (serwer działa dalej, bez
  trwałej bazy). Naprawa: `--database-url sqlite:///KATALOG/user/comfyui.db` — robi to nakładka
  `comfyui` (sprawdzone 02.10.2026: `Database upgraded … 0007_record_content_split`, plik założony).
- **ComfyUI-Manager próbuje pisać znaczniki `.cnr-id` do katalogów `.git` węzłów niestandardowych**
  (`unable to create file: .../ComfyUI-Manager/.git/.cnr-id` i podobne dla każdego węzła) — te katalogi też
  są częścią wydania (tylko do odczytu); błędy te są **nieszkodliwe** (Manager po prostu nie może
  zaktualizować lokalnych metadanych rejestru węzłów) — nie próbuj ich naprawiać zmianą uprawnień w
  `/danaco-nexus/danaco-programs`.
- **`node_errors` w odpowiedzi `POST /prompt` to jedyny synchroniczny sygnał błędu konfiguracji grafu** —
  faktyczne błędy wykonania (np. plik modelu nie istnieje, niezgodność wymiarów) pojawiają się dopiero w
  `GET /history/<prompt_id>` albo w logu serwera, już po fakcie — sprawdzaj oba miejsca przy diagnozowaniu
  nieudanego renderu.

- **Status zadania sprawdzaj przez `status.status_str`, nie `status.completed`** – po błędzie (np.
  `size mismatch`) `completed` jest `false` na zawsze i pętla czekająca na `true` nigdy się nie kończy;
  `status_str` przyjmuje `success` albo `error` (tak robi `references/czekaj.sh`). Błąd wykonania widać
  też w logu serwera (`RuntimeError: …`), a `Prompt executed in 9.67 seconds` przy błędzie oznacza tylko
  koniec zadania, nie sukces.
- **`pkill -f 'main.py … --port 8189'` zabija też powłokę**, w której wpisano polecenie (wzorzec pasuje do
  jej wiersza poleceń) – zatrzymuj serwer przez PID (`kill $(cat server.pid)` ze `start.sh`).
- **`Error loading …/ComfyUI-RMBG/py/AILab_SAM3Segment.py: No module named 'triton'`** przy starcie –
  węzeł SAM3 wymaga GPU/triton i jest pomijany; pozostałe węzły RMBG i reszta serwera działają.
- **Każdy model i enkoder zajmuje RAM w całości** (CPU): Z-Image ok. 11 GB, SDXL
  9,8 GB – nie uruchamiaj kilku serwerów ComfyUI naraz; jeden serwer obsługuje kolejkę zadań po kolei.

## Łączenie z innymi programami i weryfikacja wyniku

- **Wejście**: obrazy referencyjne/maski z `rawtherapee`/`magick`/`rembg`, modele z
  `/danaco-nexus/danaco-programs/modele/obraz/*` (już podpięte przez `extra_model_paths.yaml`).
- **Wyjście → dalej**: wygenerowane obrazy do `python-ocena` (ocena jakości/wybór najlepszego wariantu z
  kilku generacji — ten sam pomysł co przy wyborze wariantów `rawtherapee`), do dalszej obróbki
  `rawtherapee`/`magick`/`gimp`, albo bezpośrednio jako materiał do `hyperframes`/montażu wideo.
- **`comfyui-mcp`** (`/danaco-nexus/danaco-programs/bin/comfyui-mcp`, 41 narzędzi MCP przez stdio) – ten sam serwer
  sterowany z sesji agenta; adres przez `COMFYUI_URL` (domyślnie `http://127.0.0.1:8188`), więc przy
  serwerze na innym porcie ustaw `COMFYUI_URL=http://127.0.0.1:8189`.
- **Weryfikacja wyniku**: `identify`/`ffprobe` na pliku z `--output-directory` (wymiary zgodne z
  `EmptyLatentImage`, brak uszkodzenia pliku); `python-ocena` (`niqe`/`musiq`/`clipiqa`) jako ilościowy
  sygnał jakości przy generowaniu wielu wariantów do wyboru.


## Pomiary 02.10.2026 (8 wątków przez `scripts/comfy.py start --watki 8`, serwer umiarkowanie obciążony)

| Zadanie (Z-Image Turbo Q8_0, 8 kroków, `res_multistep`) | Czas na krok | Całe zadanie |
|---|---|---|
| txt2img 512×512 (pierwsze – z wczytaniem modeli: UNet 6,4 GB, enkoder 4,4 GB, VAE 0,3 GB) | 31 s | 265 s |
| img2img 512×512, denoise 0,6 (model w pamięci) | 32 s | 264 s |
| img2img 512×512, denoise 0,85 | ~30 s | 240 s |
| txt2img 384×384 (szkic) | 18 s | 150–159 s |

Wnioski: (1) 8 wątków ≈ 31 s/krok vs 19 s/krok przy 32 wątkach (01.10) – 4× mniej rdzeni daje tylko
~1,6× wolniej (pamięć i narzut, nie same obliczenia); na serwerze współdzielonym 8 wątków to dobry
kompromis. (2) KSampler z `denoise < 1` wykonuje i tak wszystkie `steps` kroków (na skróconym
harmonogramie) – img2img nie jest szybszy. (3) 384×384 to ~0,57× czasu kroku 512×512 (0,56× pikseli).

## img2img – wybór `denoise` (sprawdzone na krześle z brzozy → „orzech”)

| denoise | Efekt | RMSE do wejścia |
|---|---|---|
| 0,6 | kształt i kompozycja zachowane, kolor drewna prawie bez zmian (lekko cieplejszy) | 3,7% |
| 0,85 | drewno ciemne (orzech), ale model DODAŁ tapicerowane siedzisko – zmiana projektu | 9,0% |

Zmiana samej barwy materiału: lepiej `magick -modulate`/`-fill … -tint` z maską albo inpainting
z maską przedmiotu niż wysokie `denoise`. Plansza: `examples/img2img-denoise-0-0.6-0.85.jpg`.

## Węzły usuwania tła (ComfyUI-RMBG) – bez modeli

`GET /models/rmbg` → `[]`; węzeł `RMBG` pobiera modele (RMBG-2.0, BEN, INSPYRENET) do
`program/models/RMBG` (tylko do odczytu) z Hugging Face (tryb offline) – w tej instalacji **nie
zadziała**. Do usuwania tła: `rembg -m isnet-general-use` albo `-m birefnet-general` (modele w
`/danaco-nexus/danaco-programs/modele/rembg/models`)
poza ComfyUI. Podpięcie modeli do węzła wymaga decyzji właściciela (wpis w `extra_model_paths.yaml`).
Brak też modeli `upscale_models` (`/models/upscale_models` → `[]`).
