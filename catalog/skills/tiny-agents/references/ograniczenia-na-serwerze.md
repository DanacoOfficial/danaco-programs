---
skill: tiny-agents
danaco-id: danaco-id-0049
program: tiny-agents
plik: references/ograniczenia-na-serwerze.md
temat: "Stan tiny-agents na danaco-nexus: brak pakietu mcp w środowisku, tryb offline, pętla po końcu wejścia, klucz Hugging Face"
---

# Ograniczenia tiny-agents na danaco-nexus

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `tiny-agents` zgłasza `ModuleNotFoundError` dla `mcp`, zapytania do
lokalnego modelu kończą się błędem `OfflineModeIsEnabled`, agent się zapętla po końcu wejścia
albo zdalny model odpowiada `401`. Stan opisany tu został zmierzony na serwerze 02.10.2026.

## Spis treści

1. Środowisko polecenia
2. Brak pakietu mcp i obejście
3. Tryb offline Hugging Face
4. Pętla po końcu wejścia
5. Klucz Hugging Face
6. Modele katalogu a wywoływanie narzędzi
7. Szybka diagnoza

## 1. Środowisko polecenia

Polecenie `tiny-agents` (`/danaco-nexus/danaco-programs/bin/tiny-agents`) działa w środowisku
`kod/python/srodowiska/wiedza`. To środowisko nie zawiera pakietu `mcp`, więc agent bez serwerów
MCP w `servers` uruchomi się, ale agent z serwerem MCP nie.

## 2. Brak pakietu mcp i obejście

Pierwszy serwer MCP w `agent.json` kończy się błędem:

```
ModuleNotFoundError: No module named 'mcp'
```

Obejście bez zmian w programach serwera polega na własnym środowisku w katalogu zadania. Zmierzony
koszt: 0,3 s i 52 MB:

```
uv venv ta-venv
uv pip install --python ta-venv/bin/python "huggingface_hub[mcp]==1.31.0"
```

Potem uruchom agenta poleceniem z tego środowiska (`ta-venv/bin/tiny-agents run ./agent.json`).
Instalacja pobiera pakiety z sieci, więc wykonaj ją w katalogu zadania, nie w środowisku
współdzielonym. Nie instaluj niczego w środowisku `wiedza`.

## 3. Tryb offline Hugging Face

Na serwerze obowiązuje globalny tryb offline Hugging Face. Blokuje on każde żądanie klienta
Hugging Face, także do `127.0.0.1`. Objaw:

```
OfflineModeIsEnabled: Cannot reach http://127.0.0.1:14110/v1/chat/completions
```

Agent z modelem lokalnym (`endpointUrl` na `llama-server`) wymaga więc uruchomienia z
`HF_HUB_OFFLINE=0`. Ustaw tę zmienną tylko dla jednego uruchomienia, tak jak pozostałe
zmienne zadania.

## 4. Pętla po końcu wejścia

Agent czytający polecenia z potoku nie kończy się po `exit` ani po końcu wejścia, tylko się
zapętla. Każde uruchomienie agenta w skrypcie owiń w `timeout -k`:

```
timeout -k 5 120 tiny-agents run ./agent.json
```

Pierwsza liczba to czas po sygnale TERM, po którym proces zostaje zabity; druga to limit
całkowity w sekundach.

## 5. Klucz Hugging Face

Inference Providers (model zdalny) wymagają sieci i klucza `HF_TOKEN`. Bez niego odpowiedź to
`401 Unauthorized`. Klucz podawaj zmienną środowiska w uruchomieniu, nigdy w pliku
`agent.json`, w repozytorium ani w logach. Do prób bez klucza użyj modelu lokalnego.

## 6. Modele katalogu a wywoływanie narzędzi

Polskie modele z katalogu (Bielik-Minitron 7B, wycofany 10.10.2026, i Bielik 11B v3) uruchomione przez
`llama-server --jinja` na zapytanie z listą narzędzi odpowiadają tekstem: pole `tool_calls`
jest puste (`None`), a wywołanie narzędzia model zmyśla w treści odpowiedzi. Agent z narzędziami
potrzebuje modelu wytrenowanego do wywoływania funkcji. Na serwerze takiego pliku GGUF nie ma
(stan na 02.10.2026). Małe modele lokalne ogólnie słabo wywołują narzędzia.

Wniosek dla zlecenia: prosty agent z modelem lokalnym działa jako rozmówca; agent, który ma
wywoływać narzędzia MCP, wymaga modelu do tego przystosowanego albo modelu zdalnego z kluczem.

## 7. Szybka diagnoza

| Objaw | Sprawdź | Naprawa |
|---|---|---|
| `ModuleNotFoundError: No module named 'mcp'` | czy polecenie jest z `/danaco-nexus/danaco-programs/bin` | własne środowisko z `huggingface_hub[mcp]` |
| `OfflineModeIsEnabled` | zmienna `HF_HUB_OFFLINE` | `HF_HUB_OFFLINE=0` dla uruchomienia |
| `401 Unauthorized` | obecność `HF_TOKEN` (bez wypisywania wartości) | podaj klucz zmienną środowiska |
| agent nie kończy pracy | brak `timeout` | `timeout -k` wokół polecenia |
| model pisze o wywołaniu narzędzia, ale go nie wykonuje | `tool_calls: None` | model bez obsługi narzędzi |
| odmowa połączenia z `127.0.0.1` | czy `llama-server` działa i na jakim porcie | uruchom serwer modelu, zgodny port w `endpointUrl` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tiny-agents` · danaco-id-0049 · plik `references/ograniczenia-na-serwerze.md`
