---
name: comfyui-mcp
description: "comfyui-mcp 0.52 to serwer MCP (stdio, JSON-RPC, 41 narzędzi) sterujący ComfyUI: stan serwera i modeli, kolejkowanie grafów w formacie API, status zadania, historia, pobieranie obrazów wyniku, budowa i podgląd grafów, szablony, wysyłanie obrazów wejściowych. Wymaga uruchomionego ComfyUI (CPU) pod COMFYUI_URL; paczka ma skrypt startu ComfyUI w tle, klienta MCP do diagnozy i skryptów oraz generator grafu Z-Image-Turbo. Sięgaj po ten skill przy zleceniach: podłącz ComfyUI jako narzędzie agenta, wygeneruj obraz przepływem ComfyUI z sesji agenta, sprawdź kolejkę i historię ComfyUI, pobierz wynik zadania, dlaczego comfyui-mcp zgłasza CONNECTION_ERROR albo błąd walidacji action. Pojedynczy obraz jednym poleceniem to sd-cpp, grafy przez REST bez MCP to comfyui."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (stdio; wymaga ComfyUI pod COMFYUI_URL); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0033
  program: comfyui-mcp
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "0.52.203"
---

# comfyui-mcp — ComfyUI jako narzędzie agenta

Serwer MCP tłumaczy wywołania narzędzi na REST API ComfyUI. Sam niczego nie generuje: potrzebuje
działającego ComfyUI (`comfyui`, CPU) pod adresem `COMFYUI_URL`. Rozmawia JSON-RPC 2.0 po stdio —
wiadomość w wierszu, logi na stderr, zamknięcie wejścia kończy proces.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/comfyui-mcp` → Node, pakiet `comfyui-mcp` 0.52.203 |
| adres ComfyUI | `COMFYUI_URL`, domyślnie `http://127.0.0.1:8188` |
| ComfyUI | 0.37.0 na CPU, start przez nakładkę `comfyui` z `COMFYUI_KATALOG`; gotowy po około 40 s |
| modele | Z-Image-Turbo GGUF, RealVisXL, Qwen-Image, ControlNet i inne z `/danaco-nexus/danaco-programs/modele` |
| w kliencie | `"mcpServers": {"comfyui": {"command": "/danaco-nexus/danaco-programs/bin/comfyui-mcp", "env": {"COMFYUI_URL": "http://127.0.0.1:PORT"}}}` |

## Kiedy comfyui-mcp, a kiedy inny program

| Zadanie | Program |
|---|---|
| ComfyUI sterowany z sesji agenta narzędziami | `comfyui-mcp` |
| grafy ComfyUI ze skryptu przez REST, serie ziaren | `comfyui` (skrypt `comfy.py` w jego paczce) |
| pojedynczy obraz z opisu jednym poleceniem | `sd-cpp` |
| szkice SDXL w kilka sekund, fotorealizm w Pythonie | `python-obrazy` |

## Przepisy

### Lista narzędzi bez działającego ComfyUI

```bash przepis
python3 "$SKILL_DIR/scripts/mcp-klient.py" lista > narzedzia.txt 2> serwer.txt
head -1 narzedzia.txt; grep -o "'version': '[0-9.]*'" serwer.txt
grep -c -E '^(enqueue_workflow|queue|get_image|get_system_stats) ' narzedzia.txt
# oczekiwane: narzedzi: 41
# oczekiwane: 'version': '0.52.203'
# oczekiwane: 4
```

`tools/list` działa zawsze — plan pracy przed startem ciężkiego ComfyUI.

### Diagnoza: ComfyUI nie działa, zły argument action

```bash przepis
export COMFYUI_URL=http://127.0.0.1:19999
python3 "$SKILL_DIR/scripts/mcp-klient.py" wywolaj get_system_stats '{"action":"health"}' > zdrowie.txt 2>/dev/null || echo "kod=$?"
python3 "$SKILL_DIR/scripts/mcp-klient.py" wywolaj get_system_stats '{}' > zly.txt 2>/dev/null || echo "kod=$?"
grep -o 'CONNECTION_ERROR' zdrowie.txt; grep -o 'expected one of "stats"|"logs"|"health"' zly.txt
# oczekiwane: kod=1
# oczekiwane: CONNECTION_ERROR
# oczekiwane: expected one of "stats"|"logs"|"health"
```

### Pełny cykl: start ComfyUI, graf, kolejka, wynik

```bash przepis
# limit: 900
trap 'bash "$SKILL_DIR/scripts/comfyui-w-tle.sh" stop "$PWD/comfy" > /dev/null' EXIT
bash "$SKILL_DIR/scripts/comfyui-w-tle.sh" start "$PWD/comfy" 19182
export COMFYUI_URL=http://127.0.0.1:19182
A=$(python3 "$SKILL_DIR/scripts/graf-z-image.py" "a red ceramic coffee mug on a wooden table, product photo" --rozmiar 256 --kroki 4 --prefiks kubek)
ID=$(python3 "$SKILL_DIR/scripts/mcp-klient.py" wywolaj enqueue_workflow "$A" 2>/dev/null | python3 -c 'import json, sys; print(json.load(sys.stdin)["prompt_id"])')
for _ in $(seq 1 100); do python3 "$SKILL_DIR/scripts/mcp-klient.py" wywolaj queue "{\"action\":\"status\",\"prompt_id\":\"$ID\"}" 2>/dev/null | grep -q '"done": true' && break; sleep 5; done
python3 "$SKILL_DIR/scripts/mcp-klient.py" wywolaj get_image "{\"action\":\"get\",\"filename\":\"kubek_00001_.png\",\"save_dir\":\"$PWD/wynik\"}" 2>/dev/null | grep "Saved to"
bash "$SKILL_DIR/scripts/comfyui-w-tle.sh" stop "$PWD/comfy"
# oczekiwane: gotowy: http://127.0.0.1:19182
# oczekiwane: Saved to:
# oczekiwane: zatrzymano
```

256×256 w 4 krokach trwa około 1,5 min z wczytaniem modeli. Zadanie jest asynchroniczne:
`enqueue` daje `prompt_id`, `queue` (`status`) mówi, kiedy `done`, `get_image` kopiuje plik.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `CONNECTION_ERROR … ECONNREFUSED` | ComfyUI nie działa albo inny port | `scripts/comfyui-w-tle.sh start`, zgodny `COMFYUI_URL` |
| `Input validation error … expected one of` | brak albo zła wartość `action` | wartości z komunikatu albo `mcp-klient.py schemat NARZĘDZIE` |
| `queue action:"status" requires prompt_id` | brak uchwytu zadania | `prompt_id` z odpowiedzi `enqueue` |
| ComfyUI pada przy starcie (`PermissionError … program/temp`) | start `main.py` z katalogu programu | nakładka `comfyui` z `COMFYUI_KATALOG` |
| `health` pokazuje błędy `triton` | węzeł KJNodes bez GPU | informacja; nie wpływa na grafy CPU |
| modele GGUF nie na liście `health` | kategoria `unet_gguf` węzłów GGUF | `list_local_models` z `model_type: "unet"` pokazuje `unet_gguf` (5 modeli) |
| proces ComfyUI zostaje po pracy | serwer w tle | `comfyui-w-tle.sh stop`, sprawdź port |
| klient MCP nie kończy się po `enqueue` | serwer trzyma obserwatora zadania po zamknięciu wejścia | klient paczki kończy go po 10 s; własny klient — `terminate` |
| `EACCES … ~/.comfyui-mcp/instances` w dzienniku | zamknięty katalog domowy | ostrzeżenie: nie zapisuje ustawień generowania, praca trwa |
| jeden ComfyUI zajmuje 10+ GB RAM | modele w pamięci | jeden serwer naraz, `clear_vram` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/narzedzia-i-akcje.md` | wybór narzędzia i akcji, asynchroniczność, sprawdzone wyniki wywołań |
| `scripts/mcp-klient.py` | lista narzędzi, schemat jednego narzędzia, wywołania z wiersza poleceń i skryptów |
| `scripts/comfyui-w-tle.sh` | start ComfyUI w tle z katalogiem zadania i oczekiwaniem na gotowość, zatrzymanie |
| `scripts/graf-z-image.py` | graf Z-Image-Turbo GGUF w formacie API do `enqueue_workflow` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui-mcp` · danaco-id-0033 · plik `SKILL.md`
