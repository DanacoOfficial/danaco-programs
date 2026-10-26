---
skill: tiny-agents
danaco-id: danaco-id-0049
program: tiny-agents
plik: references/konfiguracja-agenta.md
temat: "Plik agent.json: model, dostawca, endpoint, serwery MCP typu stdio, http i sse; walidacja i generowanie"
---

# Konfiguracja agenta: agent.json

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy tworzysz albo poprawiasz plik `agent.json` dla `tiny-agents`: wybierasz
model i sposób połączenia z nim, dopisujesz serwery MCP z narzędziami albo chcesz sprawdzić
plik przed uruchomieniem agenta. Ograniczenia środowiska serwera są w
`references/ograniczenia-na-serwerze.md`, a model lokalny w `references/model-lokalny.md`.

## Spis treści

1. Budowa pliku
2. Model w Inference Providers
3. Model na endpoincie zgodnym z OpenAI
4. Serwery MCP
5. Walidacja skryptem paczki
6. Generowanie skryptem paczki
7. Uruchomienie agenta
8. Typowe błędy konfiguracji

## 1. Budowa pliku

Plik `agent.json` to obiekt JSON z polami:

| Pole | Wymagane | Znaczenie |
|---|---|---|
| `model` | tak | nazwa modelu |
| `provider` | jedno z dwóch | dostawca w Inference Providers (zdalnie) |
| `endpointUrl` | jedno z dwóch | adres endpointu zgodnego z OpenAI (np. `llama-server`) |
| `servers` | w paczce tak | lista serwerów MCP z narzędziami; może być pusta |

Walidator paczki (`$SKILL_DIR/scripts/sprawdz-agent.py`) wymaga pola `servers`, bo wszystkie
przykłady z serwera je mają; pusta lista `[]` oznacza agenta bez narzędzi.

Minimalny plik agenta bez narzędzi:

```json
{
  "model": "meta-llama/Llama-3.2-1B-Instruct",
  "provider": "hf-inference",
  "servers": []
}
```

## 2. Model w Inference Providers

Pola `model` i `provider` kierują zapytania do zdalnych dostawców Hugging Face.

- Wymaga sieci i klucza: bez zmiennej `HF_TOKEN` zapytanie kończy się `401 Unauthorized`.
- Klucza nie zapisuj w `agent.json` ani w repozytorium; podawaj go zmienną środowiska w
  chwili uruchomienia.
- Przykład z serwera: model `meta-llama/Llama-3.2-1B-Instruct`, dostawca `hf-inference`.

## 3. Model na endpoincie zgodnym z OpenAI

Dla modelu lokalnego (`llama-server`) zamiast `provider` podaj `endpointUrl`:

```json
{
  "model": "nazwa-modelu",
  "endpointUrl": "http://127.0.0.1:14110/v1",
  "servers": []
}
```

Zasady:

1. Adres kończy się na `/v1`; port musi się zgadzać z portem uruchomionego `llama-server`.
2. Nasłuch tylko na `127.0.0.1`.
3. Klient Hugging Face musi mieć wyłączony tryb offline (`HF_HUB_OFFLINE=0`), inaczej każde
   zapytanie, także do `127.0.0.1`, kończy się błędem `OfflineModeIsEnabled`.

Szczegóły uruchomienia serwera modelu: `references/model-lokalny.md`.

## 4. Serwery MCP

Każdy wpis w `servers` opisuje serwer, z którego agent bierze narzędzia. Pole `type`
przyjmuje wartości `stdio`, `http` albo `sse`.

| `type` | Wymagane pola | Opis |
|---|---|---|
| `stdio` | `command`, opcjonalnie `args` (lista) | agent uruchamia serwer jako proces potomny |
| `http` | `url` | serwer dostępny przez sieć |
| `sse` | `url` | serwer dostępny przez zdarzenia SSE |

Przykład serwera stdio:

```json
{
  "type": "stdio",
  "command": "/sciezka/do/interpretera/python",
  "args": ["/sciezka/do/projektu/serwer-mcp.py"]
}
```

Uwagi:

- W `command` podaj pełną ścieżkę interpretera, który ma pakiet `mcp`. Środowisko, z którego
  działa polecenie `tiny-agents` na serwerze, takiego pakietu nie ma (zob.
  `references/ograniczenia-na-serwerze.md`).
- Serwer MCP napisany według skilla `mcp` można podłączyć tak samo jak każdy inny.

## 5. Walidacja skryptem paczki

```
python3 $SKILL_DIR/scripts/sprawdz-agent.py agent.json
```

Poprawny plik daje trzy wiersze: `agent.json poprawny`, `model: <nazwa>`, `serwery: <liczba>`.
Przy błędzie skrypt kończy się kodem 1 i wypisuje `BŁĄD:` z listą nieprawidłowości, na przykład
`BŁĄD: brak pola model; brak pola provider albo endpointUrl`. Walidator sprawdza strukturę,
nie łączy się z modelem ani nie uruchamia serwerów MCP.

## 6. Generowanie skryptem paczki

```
python3 $SKILL_DIR/scripts/utworz-agent.py --tryb lokalny --model nazwa-modelu --port 14110
```

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `--tryb` | `hf` | `hf` ustawia `provider`, `lokalny` ustawia `endpointUrl` |
| `--model` | model z przykładu w trybie `hf` | nazwa modelu; w trybie `lokalny` wymagana |
| `--provider` | `hf-inference` | dostawca w trybie `hf` |
| `--port` | `14110` | port `llama-server` w trybie `lokalny` |
| `--serwer-polecenie` | brak | dodaje serwer `stdio` z tym poleceniem |
| `--serwer-arg` | brak | argument polecenia serwera; opcję można powtarzać |
| `--wyjscie` | `agent.json` | ścieżka pliku wynikowego |

## 7. Uruchomienie agenta

```
tiny-agents run ./agent.json
```

Agent czyta polecenia ze standardowego wejścia. Uruchamiaj go zawsze z limitem czasu
(`timeout -k`), bo agent czytający z potoku nie kończy się po końcu wejścia, tylko się zapętla.

## 8. Typowe błędy konfiguracji

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `BŁĄD: brak pola model` | pusty lub brakujący `model` | uzupełnij nazwę modelu |
| `BŁĄD: brak pola provider albo endpointUrl` | agent nie wie, gdzie wysłać zapytanie | dodaj dostawcę albo adres endpointu |
| `ModuleNotFoundError: No module named 'mcp'` | środowisko agenta bez pakietu `mcp` | własne środowisko w katalogu zadania |
| `OfflineModeIsEnabled` przy adresie `127.0.0.1` | globalny tryb offline Hugging Face | `HF_HUB_OFFLINE=0` w uruchomieniu |
| `401 Unauthorized` | brak `HF_TOKEN` przy Inference Providers | podaj klucz zmienną środowiska |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tiny-agents` · danaco-id-0049 · plik `references/konfiguracja-agenta.md`
