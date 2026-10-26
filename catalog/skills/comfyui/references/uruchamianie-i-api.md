---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/uruchamianie-i-api.md
temat: "Uruchamianie serwera ComfyUI na CPU, katalogi zadania, REST API, graf jako JSON i klient comfy.py"
---
# Uruchamianie i API

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy uruchamiasz ComfyUI po raz pierwszy w zadaniu, piszesz własny graf albo diagnozujesz start serwera.

## Serwer

Polecenie `comfyui` to nakładka z `/danaco-nexus/danaco-programs/bin/comfyui`. Dodaje `--cpu`, nasłuch na `127.0.0.1`, katalogi `output/`, `temp/`,
`input/`, `user/` i bazę SQLite `user/comfyui.db` w katalogu wskazanym zmienną `COMFYUI_KATALOG` (ścieżka bezwzględna; bez zmiennej `./comfyui`).
Kod, węzły i modele są w instalacji tylko do odczytu; wszystko, co serwer zapisuje, trafia do katalogu zadania. Bez nakładki serwer
kończy się przy starcie (`PermissionError … program/temp`) albo działa bez bazy (`Failed to initialize database`).

```bash
python3 $SKILL_DIR/scripts/comfy.py start . --port 20418 --watki 8     # gotowy po 12 s, PID w server.pid
python3 $SKILL_DIR/scripts/comfy.py stop .                             # po pracy
```

`start` ustawia `OMP_NUM_THREADS`, `MKL_NUM_THREADS` i `OPENBLAS_NUM_THREADS` na liczbę wątków (domyślnie 8) i uruchamia serwer z `nice -n 19`.
Wybierz port powyżej 20000 i uruchamiaj jeden serwer naraz: modele zajmują pamięć w całości (Z-Image ok. 11 GB,
SDXL 9,8 GB, Qwen-Image kilkadziesiąt GB). Serwer zatrzymuj po numerze procesu z `server.pid`, nie przez `pkill -f` (wzorzec trafia w powłokę).

## Punkty końcowe

| Endpoint | Działanie |
|---|---|
| `GET /system_stats` | żywotność, wersja ComfyUI i PyTorch, wolna pamięć |
| `GET /models/<typ>` | pliki modeli danego typu (`unet_gguf`, `clip_gguf`, `vae`, `checkpoints`, …); bez typu lista kategorii |
| `GET /object_info/<Klasa>` | wejścia i wyjścia węzła (do ręcznej budowy grafu) |
| `POST /prompt` | wysłanie grafu `{"prompt": {...}}`; odpowiedź ma `prompt_id` i `node_errors` |
| `GET /history/<id>` | status i wyniki; puste do końca zadania |
| `GET /queue` | zadania w kolejce i w toku |

Graf to słownik `{"id": {"class_type": "…", "inputs": {…}}}`, a wejście jest wartością albo odwołaniem `["id_źródła", numer_wyjścia]`.
`node_errors` w odpowiedzi na `POST /prompt` to jedyny sygnał błędu konfiguracji bez czekania na render: literówka w nazwie modelu lub brak
wymaganego wejścia pokazuje się po sekundach. Błędy wykonania widać dopiero w `/history` i w logu serwera. Status czytaj z `status.status_str`
(`success` albo `error`); pole `completed` po błędzie nigdy nie zmienia się na `true`.

## Klient comfy.py

| Polecenie | Działanie |
|---|---|
| `start KATALOG --port P --watki N [--modele-dodatkowe PLIK.yaml]` | serwer w tle z katalogami zadania, czeka na gotowość; plik dodaje ścieżki modeli (powiększanie, LoRA, enkoder Qwen) |
| `uruchom GRAF.json --ustaw ID.pole=wartość … --ziarna 1,2,3` | podmiana pól grafu i seria ziaren; plik wynikowy dostaje przyrostek `_sZIARNO` |
| `uruchom … --wejscie plik.png --katalog-serwera .` | kopiuje obraz do `input/` i wpisuje go w węzły `LoadImage` |
| `uruchom … --sucho` | wypisuje graf po podmianach, bez serwera (sprawdzenie parametrów) |
| `uruchom … --receptura receptury.jsonl` | dopisuje wiersz JSON z promptem, ziarnem, rozmiarem, grafem i czasem |
| `modele [TYP]`, `wezel KLASA` | listy modeli i wejścia węzła |
| `stop KATALOG` | zatrzymanie serwera |

Podmiana `ID.pole=wartość` rozpoznaje liczby; tekst zawierający `=` zostaje w całości (dzieli pierwsze `=`). Graf z pliku może mieć klucz
`_plik` i nadrzędny klucz `prompt`: klient pomija pola zaczynające się od podkreślnika.

Port wybieraj powyżej 20000 (pula zadań równoległych sesji); protokół, websocket i kolejkę wielu zadań opisują `references/rest-i-websocket.md` i `references/parametryzacja-i-kolejka.md`.

## Własny graf

1. `python3 scripts/comfy.py wezel KSampler` — wejścia węzła i dozwolone wartości.
2. Skopiuj najbliższy graf z `assets/` i zmień tylko to, co trzeba (model, rozmiar, kroki).
3. `uruchom --sucho`, potem szkic w małej rozdzielczości z jednym ziarnem; `node_errors` musi być puste.

## Ręczne uruchomienie bez nakładki

Potrzebne są wszystkie flagi katalogów (`--output-directory`, `--temp-directory`, `--input-directory`, `--user-directory`) i
`--database-url sqlite:///KATALOG/user/comfyui.db`, bo katalog programu jest własnością roota. Zwykle wystarcza nakładka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/uruchamianie-i-api.md`
