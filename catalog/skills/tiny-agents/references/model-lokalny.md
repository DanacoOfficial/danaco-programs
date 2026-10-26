---
skill: tiny-agents
danaco-id: danaco-id-0049
program: tiny-agents
plik: references/model-lokalny.md
temat: "Agent z modelem lokalnym: llama-server jako endpoint zgodny z OpenAI, port, zmienne, kolejność uruchamiania i zatrzymanie"
---

# Agent z modelem lokalnym przez llama-server

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz uruchomić prostego agenta bez zdalnego dostawcy, na modelu
lokalnym udostępnionym przez `llama-server`: ustalasz kolejność uruchamiania, port, plik
`agent.json` i sposób zatrzymania procesów. Strukturę pliku opisuje
`references/konfiguracja-agenta.md`, a ograniczenia serwera `references/ograniczenia-na-serwerze.md`.

## Spis treści

1. Schemat połączeń
2. Kolejność uruchamiania
3. Plik agent.json dla modelu lokalnego
4. Zmienne środowiska
5. Zatrzymanie procesów
6. Oczekiwania wobec wyniku
7. Gdy trzeba narzędzi

## 1. Schemat połączeń

```
tiny-agents  --->  http://127.0.0.1:PORT/v1  --->  llama-server  --->  model GGUF
     |
     +---> serwery MCP (opcjonalnie, procesy potomne typu stdio)
```

`llama-server` udostępnia endpoint zgodny z OpenAI. `tiny-agents` wysyła do niego zapytania
przez klienta Hugging Face, a narzędzia bierze z serwerów MCP wpisanych w `agent.json`.

## 2. Kolejność uruchamiania

1. Wybierz wolny port, np. 14110 (zakres 14100–14199 jest używany w próbach).
2. Uruchom `llama-server` z modelem na `127.0.0.1` i tym portem. Dla modeli, które mają
   wywoływać narzędzia, użyj opcji `--jinja`. Opis programu: `llama-server` w katalogu programów.
3. Poczekaj na gotowość pętlą z krótkim odstępem, a nie jednym `sleep`; zapisz PID procesu.
4. Wygeneruj `agent.json`: `python3 $SKILL_DIR/scripts/utworz-agent.py --tryb lokalny --model NAZWA --port 14110`.
5. Sprawdź plik: `python3 $SKILL_DIR/scripts/sprawdz-agent.py agent.json`.
6. Uruchom agenta z `HF_HUB_OFFLINE=0` i limitem czasu.
7. Zatrzymaj agenta i `llama-server`; sprawdź, że port jest wolny.

## 3. Plik agent.json dla modelu lokalnego

```json
{
  "model": "nazwa-modelu",
  "endpointUrl": "http://127.0.0.1:14110/v1",
  "servers": []
}
```

Nazwa modelu w polu `model` ma zgadzać się z tym, co oczekuje serwer; sprawdź ją w opisie
uruchomionego `llama-server`. Port w `endpointUrl` ma być identyczny jak port serwera.

## 4. Zmienne środowiska

| Zmienna | Wartość | Po co |
|---|---|---|
| `HF_HUB_OFFLINE` | `0` | wyłącza globalny tryb offline, który blokuje także adres `127.0.0.1` |
| `TMPDIR` | domyślnie ustawiona | pliki tymczasowe poza katalogiem domowym |
| `HF_TOKEN` | niepotrzebna | klucz dotyczy tylko zdalnych dostawców |

Zmienne ustawiaj w poleceniu uruchamiającym agenta, nie w pliku `agent.json`.

## 5. Zatrzymanie procesów

1. Agenta uruchamiaj przez `timeout -k 5 LIMIT_W_SEKUNDACH`.
2. `llama-server` zatrzymaj po zapisanym PID: `kill $PID; wait $PID 2>/dev/null`.
3. Sprawdź port: `ss -ltn | grep -c ':14110 '` powinno dać 0.
4. Nie używaj `pkill -f` ani `pgrep -f` ze wzorcem z wiersza poleceń: wzorzec trafia także
   we własną powłokę i przerywa bieżące polecenie.

## 6. Oczekiwania wobec wyniku

- Agent z modelem lokalnym i pustym `servers` działa jak rozmówca: odpowiada tekstem.
- Małe modele lokalne odpowiadają wolno i gorzej niż duże modele zdalne; traktuj wynik jako
  prototyp.
- Czas odpowiedzi zależy od modelu i procesora; ustaw limit czasu z zapasem.

## 7. Gdy trzeba narzędzi

Aby agent wywoływał narzędzia z serwerów MCP, potrzebuje modelu wytrenowanego do wywoływania
funkcji. Polskie modele z katalogu odpowiadają na zapytania z narzędziami zwykłym tekstem i nie
wypełniają pola `tool_calls` (stan na 02.10.2026). W takim zadaniu:

1. użyj modelu zdalnego z kluczem `HF_TOKEN` (tryb `hf`), albo
2. zgłoś właścicielowi brak modelu lokalnego z obsługą narzędzi.

Własny serwer narzędzi napisany według skilla `mcp` można przetestować niezależnie od agenta
klientem z tego skilla, i dopiero potem podłączyć do agenta w osobnym środowisku z pakietem `mcp`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tiny-agents` · danaco-id-0049 · plik `references/model-lokalny.md`
