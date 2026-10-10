---
name: sd-cpp-serwer
description: "sd-cpp-serwer to serwer HTTP stable-diffusion.cpp (master-908) na CPU: model GGUF (Z-Image-Turbo, FLUX.2 klein, Chroma, Qwen-Image) wczytany raz i trzymany w pamięci, generowanie obrazów przez API zgodne z OpenAI (images/generations, edits), AUTOMATIC1111 (sdapi txt2img, img2img) i natywne zadania asynchroniczne sdcpp z kolejką i anulowaniem. Paczka ma skrypt startu i zatrzymania z oczekiwaniem na gotowość oraz klienta trzech interfejsów. Sięgaj po ten skill przy zleceniach: lokalne API generowania obrazów dla aplikacji, wiele obrazów z jednego modelu bez ładowania go za każdym razem, podłącz klienta OpenAI do lokalnego generatora, zapytania do serwera są dwa razy wolniejsze niż powinny. Pojedynczy obraz to sd-cpp, grafy z ControlNet comfyui."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, około 10 GB RAM z Z-Image); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0048
  program: sd-cpp-serwer
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "master-908-88411ef"
---

# sd-cpp-serwer — lokalne API generowania obrazów

`sd-cpp-serwer` (`sd-server` ze stable-diffusion.cpp) przyjmuje te same opcje modelu co `sd-cpp`,
wczytuje model raz i odpowiada na zapytania HTTP. Oszczędza tylko ładowanie wag — czas samego
generowania jest taki jak w `sd-cpp`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/sd-cpp-serwer` → `obraz/sd-cpp/program/src/build/bin/sd-server` |
| nasłuch | `-l/--listen-ip` (domyślnie 127.0.0.1), `--listen-port` (domyślnie 1234), `--serve-html-path` |
| interfejsy | OpenAI (`/v1/…`), AUTOMATIC1111 (`/sdapi/v1/…`), natywny z zadaniami (`/sdcpp/v1/…`) |
| czas 256 px, 4 kroki | 36–46 s na zapytanie przy `-t 8` na obciążonym serwerze |
| pamięć | około 10,4 GB z Z-Image-Turbo przez cały czas działania |

## Kiedy sd-cpp-serwer, a kiedy inny program

| Zadanie | Program |
|---|---|
| aplikacja albo seria wielu obrazów przez HTTP | `sd-cpp-serwer` |
| pojedynczy obraz, img2img, wideo, konwersja z wiersza poleceń | `sd-cpp` |
| grafy z ControlNet, maskami, wieloma modelami | `comfyui`, `comfyui-mcp` |
| szkice SDXL-Turbo w Pythonie | `python-obrazy` |

## Przepisy

### Pomoc i opcje nasłuchu

```bash przepis
sd-cpp-serwer --help > pomoc.txt 2>&1 || true
grep -o -- '--listen-port <int>' pomoc.txt; grep -o 'default: 127.0.0.1' pomoc.txt
# oczekiwane: --listen-port <int>
# oczekiwane: default: 127.0.0.1
```

### Serwer i obraz przez interfejs AUTOMATIC1111

```bash przepis
# limit: 600
trap 'bash "$SKILL_DIR/scripts/serwer.sh" stop > /dev/null' EXIT
bash "$SKILL_DIR/scripts/serwer.sh" start 18234
python3 "$SKILL_DIR/scripts/klient.py" sdapi "a paper origami crane on a wooden desk, soft light" --port 18234 -o sdapi.png
curl -sf http://127.0.0.1:18234/v1/models | python3 -c 'import json, sys; print("model:", json.load(sys.stdin)["data"][0]["id"])'
bash "$SKILL_DIR/scripts/serwer.sh" stop
# oczekiwane: gotowy: http://127.0.0.1:18234
# oczekiwane: sdapi: zapisano sdapi.png
# oczekiwane: model: sd-cpp-local
# oczekiwane: zatrzymano
```

### OpenAI z sd_cpp_extra_args i zadanie asynchroniczne

```bash przepis
# limit: 600
trap 'bash "$SKILL_DIR/scripts/serwer.sh" stop > /dev/null' EXIT
bash "$SKILL_DIR/scripts/serwer.sh" start 18235
python3 "$SKILL_DIR/scripts/klient.py" openai "a paper origami crane on a wooden desk, soft light" --port 18235 -o openai.png
python3 "$SKILL_DIR/scripts/klient.py" zadanie "a paper origami crane on a wooden desk, soft light" --port 18235 -o zadanie.png
bash "$SKILL_DIR/scripts/serwer.sh" stop
# oczekiwane: openai: zapisano openai.png
# oczekiwane: zadanie: job_
# oczekiwane: zadanie: zapisano zadanie.png
```

Klient dokleja do opisu blok `<sd_cpp_extra_args>` z krokami i `txt_cfg` 1 — bez niego endpoint
OpenAI liczy z CFG 7 i trwa dwa razy dłużej (`references/api.md`). Zadanie sdcpp zwraca od razu
`id` i `poll_url`; wynik po stanie `completed`.

### Inny model na serwerze

```bash przepis-bez-uruchomienia
# powód: FLUX.2 klein przy 512 px to ponad minuta na obraz, przykład pokazuje tylko wywołanie
M=/danaco-nexus/danaco-programs/modele/obraz
bash "$SKILL_DIR/scripts/serwer.sh" start 18236 --diffusion-model $M/flux2-klein-4b/flux-2-klein-4b-Q8_0.gguf \
  --vae $M/flux2-vae/split_files/vae/flux2-vae.safetensors --llm $M/enkodery/Qwen3-4B-Q8_0.gguf
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| OpenAI dwa razy wolniej niż sdapi | brak `txt_cfg` w `sd_cpp_extra_args`, domyślne CFG 7 | blok `<sd_cpp_extra_args>` z `"guidance":{"txt_cfg":1.0}` |
| inny obraz z OpenAI niż z sdapi przy tym samym ziarnie | różne ustawienia domyślne endpointów | porównuj w obrębie jednego interfejsu |
| `<lora:…>` w opisie nie działa | serwer przyjmuje LoRA tylko w polu `lora` | interfejs sdcpp z polem `lora` |
| port zajęty albo cudzy serwer na 1234 | domyślny port | port z zakresu zadania |
| API dostępne z sieci | `-l 0.0.0.0` | tylko 127.0.0.1; serwer nie ma uwierzytelniania |
| pamięć zajęta po pracy | serwer trzyma model | `scripts/serwer.sh stop` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/api.md` | wybór interfejsu, pola zadań sdcpp, `sd_cpp_extra_args`, pomiary, bezpieczeństwo |
| `scripts/serwer.sh` | start serwera (domyślnie Z-Image-Turbo albo podane opcje modelu) z czekaniem na gotowość, zatrzymanie po PID |
| `scripts/klient.py` | obraz przez sdapi, OpenAI albo zadanie sdcpp z zapisem PNG i pomiarem czasu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp-serwer` · danaco-id-0048 · plik `SKILL.md`
