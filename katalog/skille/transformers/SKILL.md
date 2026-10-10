---
name: transformers
description: "Wiersz poleceń biblioteki Hugging Face Transformers 5.17 (środowisko wiedza, torch CPU): transformers serve uruchamia serwer API zgodny z OpenAI (chat/completions, completions, responses, transkrypcja) z modelu z pamięci podręcznej albo z dysku, transformers chat to czat w terminalu z takim serwerem, transformers download pobiera model z tokenizerem, transformers env wypisuje wersje do zgłoszenia błędu. Sięgaj po ten skill przy zleceniach: wystaw model z Hugging Face jako API zgodne z OpenAI, podłącz aplikację do lokalnego modelu, porozmawiaj z modelem w terminalu, pobierz model transformers, wersje transformers i torch, a także gdy chat odmawia połączenia z localhost w trybie offline. Szybki czat na CPU z modelami GGUF to llama-server, bielik i pllum, własny kod Pythona python-wiedza, pobieranie i kontrola cache hf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, offline); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0051
  program: transformers
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "5.17.0"
---

# transformers — serwer API i czat z modelem Hugging Face

Polecenie `transformers` to wiersz poleceń biblioteki Transformers ze środowiska `wiedza`. Na tym
serwerze najważniejsze jest `serve`: z modelu w pamięci podręcznej robi lokalne API zgodne
z OpenAI, z którym rozmawia każdy klient OpenAI, `curl` albo `transformers chat`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/transformers` (interpreter `kod/python/srodowiska/wiedza`, Python 3.13.15) |
| wersje | transformers 5.17.0, torch 2.14.0+cpu, huggingface_hub 1.31.0, accelerate 1.15.0 |
| podpolecenia | `serve`, `chat`, `download`, `env`, `version`, `add-new-model-like` |
| tryb sieci | `HF_HUB_OFFLINE=1`: modele tylko z pamięci podręcznej `$HF_HOME/hub` albo z dysku |
| model do prób | `HuggingFaceTB/SmolLM2-135M-Instruct` w pamięci podręcznej (270 MB) |

## Kiedy transformers, a kiedy inny program

| Zadanie | Program |
|---|---|
| API zgodne z OpenAI z modelu w formacie transformers | `transformers serve` |
| szybki czat i API z dużym modelem na CPU (GGUF, kwantyzacja) | `llama-server`, `bielik`, `pllum` |
| własny kod: osadzenia, RAG, klasyfikacja | `python-wiedza` |
| pobranie, rozmiar, integralność modelu | `hf` |
| modele obrazu w diffusers | `python-obrazy` |

## Przepisy

### Wersje do zgłoszenia błędu

```bash przepis
transformers env > env.txt 2>&1
grep -E '`transformers` version|PyTorch version' env.txt
# oczekiwane: `transformers` version: 5.17.0
# oczekiwane: 2.14.0+cpu
```

### Serwer API i jedno zapytanie

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/serwuj-i-zapytaj.sh" HuggingFaceTB/SmolLM2-135M-Instruct "What is the capital of France? Answer in one word."
# oczekiwane: Paris
# oczekiwane: tokeny:
```

Skrypt startuje `transformers serve` na losowym porcie, czeka na `/v1/models`, wysyła
`/v1/chat/completions` i zatrzymuje serwer. Opcje serwera, punkty końcowe i klient:
`references/serwer-api.md`.

### Model spoza pamięci podręcznej w trybie offline

```bash przepis
transformers download Qwen/Qwen3-0.6B > pobranie.txt 2>&1 || echo "kod=$?"
grep -o -m1 -i 'offline' pobranie.txt
# oczekiwane: kod=1
# oczekiwane: offline
```

Pobranie wymaga `HF_HUB_OFFLINE=0` i decyzji o miejscu (modele większe niż 1 GB zgłaszaj, powyżej
10 GB tylko po zgodzie właściciela); rozmiar sprawdzisz wcześniej `hf download … --dry-run`.

### Czat w terminalu

```bash przepis-bez-uruchomienia
# powód: czat jest interaktywny (czeka na klawiaturę) i wymaga działającego serwera serve
HF_HUB_OFFLINE=0 transformers chat HuggingFaceTB/SmolLM2-135M-Instruct http://localhost:18431 max_new_tokens=200
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `chat`: `OfflineModeIsEnabled: Cannot reach http://localhost…` | klient używa `huggingface_hub`, który w trybie offline blokuje każdy adres | `HF_HUB_OFFLINE=0` przed `transformers chat` |
| `serve` nie wczytuje modelu z Hub | tryb offline, modelu nie ma w pamięci podręcznej | `hf download` po zgodzie albo ścieżka do katalogu modelu |
| `chat` pyta „Continue generating?” i przerywa | osiągnięty `max_new_tokens` | większy limit albo zapytania HTTP |
| port zajęty | inny serwer na 8000 | `--port` powyżej 18000 |
| odpowiedzi bardzo wolne | model float32 na CPU | mniejszy model albo GGUF w `llama-server` |
| proces zajmuje wszystkie rdzenie | domyślne wątki torch | `OMP_NUM_THREADS=4`, `nice -n 10` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/serwer-api.md` | opcje `serve`, punkty końcowe API, klient `chat`, wybór modelu |
| `scripts/serwuj-i-zapytaj.sh` | szybka próba modelu przez API: start serwera, jedno zapytanie, zatrzymanie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `transformers` · danaco-id-0051 · plik `SKILL.md`
