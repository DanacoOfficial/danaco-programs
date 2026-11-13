---
name: tiny-agents
description: "tiny-agents: lekki agent Hugging Face w terminalu. Model przez Inference Providers albo przez endpoint zgodny z OpenAI (na przykład llama-server) plus narzędzia z serwerów MCP, cała konfiguracja w pliku agent.json, uruchomienie poleceniem tiny-agents run. Sięgaj po ten skill przy zleceniach: prosty agent z narzędziami MCP na lokalnym llama-server, prototyp agenta bez pisania kodu, przygotuj agent.json, sprawdź konfigurację agenta, ModuleNotFoundError dla mcp w tiny-agents, OfflineModeIsEnabled przy adresie 127.0.0.1, agent się zapętla. Zadania agentowe produkcyjnie wykonuje Nexus, to narzędzie służy do prób własnych agentów."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie tiny-agents; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0049
  program: tiny-agents
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "nie podano w rejestrze"
---

# tiny-agents — lekki agent z narzędziami MCP

Polecenie `tiny-agents` uruchamia lekkiego agenta Hugging Face w terminalu. Agent łączy trzy
rzeczy: model językowy (zdalnie przez Inference Providers albo lokalnie przez endpoint zgodny z
OpenAI, na przykład `llama-server`), narzędzia z serwerów MCP oraz pętlę rozmowy. Cała
konfiguracja leży w jednym pliku `agent.json`. Polecenie `tiny-agents run ./agent.json` startuje
agenta bez pisania kodu.

Ten plik jest rdzeniem paczki: mówi, kiedy sięgnąć po `tiny-agents`, jak przygotować i sprawdzić
konfigurację, jakie są ograniczenia na danaco-nexus i jak uniknąć typowych błędów. Pliki tematyczne
i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `tiny-agents`

- Prosty agent z narzędziami MCP na lokalnym `llama-server`.
- Prototyp agenta bez pisania kodu: model, endpoint i serwery MCP w jednym pliku JSON.
- Próby własnych agentów przed przeniesieniem pomysłu do właściwego rozwiązania.
- Sprawdzenie, jak zachowuje się własny serwer MCP, gdy korzysta z niego agent.

Czego `tiny-agents` nie robi: zadania agentowe produkcyjnie wykonuje Nexus. To narzędzie służy do
prób własnych agentów, a nie do wykonywania zleceń.

## 2. Kiedy inny program zamiast `tiny-agents`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Własny serwer MCP | `mcp` i skill `mcp-builder` | tu agent tylko korzysta z serwerów |
| Lokalny model jako endpoint | `llama-server` | `tiny-agents` jest jego klientem |
| Interfejs WWW do modelu | `gradio` | ekran zamiast pętli w terminalu |
| Uruchomienie narzędzia Pythona w izolacji | `uvx` | osobne środowisko dla programu |
| Zadania agentowe dla klienta | Nexus | `tiny-agents` jest narzędziem do prób |
| Jednorazowe zapytanie do modelu | zwykłe wywołanie API modelu | agent z pętlą nie jest potrzebny |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `tiny-agents`, plik `/danaco-nexus/danaco-programs/bin/tiny-agents` |
| Środowisko | `kod/python/srodowiska/wiedza` |
| Pakiet `mcp` w tym środowisku | brak (sekcja „Stan na danaco-nexus”) |
| Dział | ai |
| Wywołanie | `tiny-agents run ./agent.json` |
| Sprawdzenie działania | `tiny-agents --help` |
| Pakiet do własnego środowiska | `huggingface_hub[mcp]==1.31.0` |
| Serwer | tylko danaco-nexus |

Zapisy wykonuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do
zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu. Własne środowisko agenta zakładaj w
katalogu zadania.

## 4. Szybki start

```bash
tiny-agents --help
python3 $SKILL_DIR/scripts/utworz-agent.py --tryb hf --wyjscie agent.json
python3 $SKILL_DIR/scripts/sprawdz-agent.py agent.json
```

Pierwszy wiersz sprawdza polecenie. Drugi tworzy `agent.json` dla modelu z Inference Providers,
trzeci sprawdza strukturę pliku. Uruchomienie agenta wymaga modelu: zdalnego z kluczem albo
lokalnego `llama-server` (sekcje „Plik agent.json” i „Stan na danaco-nexus”).

## 5. Plik agent.json

Podstawowe pola:

| Pole | Znaczenie |
|---|---|
| `model` | nazwa modelu |
| `provider` | dostawca w Inference Providers (zdalnie, wymaga sieci i klucza) |
| `endpointUrl` | adres endpointu zgodnego z OpenAI, np. `http://127.0.0.1:14110/v1` |
| `servers` | lista serwerów MCP z narzędziami (typ `stdio`, `http` albo `sse`) |

Przykład dla zdalnego modelu (wzór z serwera):

```json
{
  "model": "meta-llama/Llama-3.2-1B-Instruct",
  "provider": "hf-inference",
  "servers": []
}
```

Przykład dla modelu lokalnego:

```json
{
  "model": "nazwa-modelu",
  "endpointUrl": "http://127.0.0.1:14110/v1",
  "servers": []
}
```

Szczegóły pól, typy serwerów MCP, walidacja i generowanie: `references/konfiguracja-agenta.md`.

### 5.1. Skrypt `scripts/utworz-agent.py`

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `--tryb` | `hf` | `hf` ustawia `provider`, `lokalny` ustawia `endpointUrl` |
| `--model` | model z przykładu w trybie `hf` | nazwa modelu; w trybie `lokalny` wymagana |
| `--provider` | `hf-inference` | dostawca w trybie `hf` |
| `--port` | `14110` | port `llama-server` w trybie `lokalny` |
| `--serwer-polecenie` | brak | dodaje serwer MCP typu `stdio` |
| `--serwer-arg` | brak | argument polecenia serwera; można powtarzać |
| `--wyjscie` | `agent.json` | ścieżka pliku wynikowego |

Skrypt wypisuje `zapisano <plik>`.

### 5.2. Skrypt `scripts/sprawdz-agent.py`

Sprawdza strukturę pliku: obecność `model`, jednego z pól `provider` albo `endpointUrl`,
pola `servers` jako listy oraz wymaganych pól każdego serwera (`command` dla `stdio`, `url` dla
`http` i `sse`). Wynik poprawny:

```
agent.json poprawny
model: meta-llama/Llama-3.2-1B-Instruct
serwery: 0
```

Wynik błędny kończy się kodem 1 i wierszem `BŁĄD: ...` z listą nieprawidłowości. Skrypt nie łączy
się z modelem ani nie uruchamia serwerów.

## 6. Stan na danaco-nexus

Cztery fakty, które decydują o tym, co zadziała (zmierzone 02.10.2026):

1. **Środowisko `wiedza` nie ma pakietu `mcp`.** Agent z serwerem MCP kończy się
   `ModuleNotFoundError: No module named 'mcp'`. Obejście: własne środowisko w katalogu zadania
   (0,3 s, 52 MB): `uv venv ta-venv`, potem
   `uv pip install --python ta-venv/bin/python "huggingface_hub[mcp]==1.31.0"`.
2. **Globalny tryb offline blokuje także adres `127.0.0.1`.** Model lokalny wymaga
   `HF_HUB_OFFLINE=0` w uruchomieniu, inaczej błąd `OfflineModeIsEnabled`.
3. **Polskie modele z katalogu nie wywołują narzędzi.** Bielik-Minitron 7B (wycofany 10.10.2026) i Bielik 11B v3 przez
   `llama-server --jinja` odpowiadają tekstem (`tool_calls: None`), zmyślając wywołanie w treści.
   Agent z narzędziami potrzebuje modelu do tego wytrenowanego; na serwerze takiego pliku GGUF nie ma.
4. **Agent czytający z potoku nie kończy się po końcu wejścia**, tylko się zapętla. Zawsze
   `timeout -k`.

Dodatkowo: zdalny model (Inference Providers) wymaga `HF_TOKEN`; bez niego `401 Unauthorized`.

Pełne omówienie i diagnoza: `references/ograniczenia-na-serwerze.md`.

## 7. Model lokalny: skrót kolejności

1. Port wolny, np. 14110.
2. `llama-server` z modelem na `127.0.0.1:14110` (z `--jinja` dla modeli do narzędzi); zapisz PID.
3. `agent.json` z `endpointUrl` na ten port.
4. Walidacja `sprawdz-agent.py`.
5. `HF_HUB_OFFLINE=0 timeout -k 5 LIMIT tiny-agents run ./agent.json`.
6. Zatrzymanie po PID i kontrola wolnego portu.

Szczegóły i schemat połączeń: `references/model-lokalny.md`.

## 8. Przepisy

Wszystkie przepisy uruchamiane działają w pustym katalogu i same tworzą dane wejściowe. Zmienna
`SKILL_DIR` wskazuje katalog tej paczki. Przepisy uruchamiane sprawdzają polecenie i
konfigurację; samo połączenie z modelem wymaga serwera modelu albo klucza, więc te przepisy są
oznaczone jako bez uruchomienia.

### Przepis 1: polecenie odpowiada

```bash przepis
tiny-agents --help >/dev/null 2>&1 && echo pomoc-dostepna
# oczekiwane: pomoc-dostepna
```

### Przepis 2: agent.json dla zdalnego modelu

Skrypt tworzy plik z modelem i dostawcą z przykładu, walidator potwierdza strukturę.

```bash przepis
python3 $SKILL_DIR/scripts/utworz-agent.py --tryb hf --wyjscie agent.json
python3 $SKILL_DIR/scripts/sprawdz-agent.py agent.json
# oczekiwane: agent.json poprawny
# oczekiwane: model: meta-llama/Llama-3.2-1B-Instruct
# oczekiwane: serwery: 0
```

### Przepis 3: agent.json dla modelu lokalnego

Endpoint wskazuje `llama-server` na `127.0.0.1` i podanym porcie.

```bash przepis
python3 $SKILL_DIR/scripts/utworz-agent.py --tryb lokalny --model nazwa-modelu --port 14110 --wyjscie agent.json
cat agent.json
python3 $SKILL_DIR/scripts/sprawdz-agent.py agent.json
# oczekiwane: "endpointUrl": "http://127.0.0.1:14110/v1"
# oczekiwane: agent.json poprawny
```

### Przepis 4: agent z serwerem MCP typu stdio

Do agenta dopisany jest serwer MCP uruchamiany jako proces potomny. Walidator liczy serwery.

```bash przepis
python3 $SKILL_DIR/scripts/utworz-agent.py --tryb hf --serwer-polecenie python3 --serwer-arg $SKILL_DIR/scripts/serwer-narzedzi.py --wyjscie agent.json
python3 $SKILL_DIR/scripts/sprawdz-agent.py agent.json
# oczekiwane: serwery: 1
```

### Przepis 5: walidator wykrywa brak modelu

Plik bez pola `model` i bez adresu modelu kończy się błędem; przepis zamienia kod wyjścia na
wiersz do sprawdzenia.

```bash przepis
echo '{"servers": []}' > agent.json
python3 $SKILL_DIR/scripts/sprawdz-agent.py agent.json || echo "kod-wyjscia-$?"
# oczekiwane: brak pola model
# oczekiwane: kod-wyjscia-1
```

### Przepis 6: walidator wykrywa niepełny serwer MCP

Serwer typu `stdio` bez pola `command` jest nieprawidłowy.

```bash przepis
cat > agent.json <<'JSON'
{"model": "nazwa-modelu", "endpointUrl": "http://127.0.0.1:14110/v1",
 "servers": [{"type": "stdio", "args": ["serwer-mcp.py"]}]}
JSON
python3 $SKILL_DIR/scripts/sprawdz-agent.py agent.json || echo "kod-wyjscia-$?"
# oczekiwane: typ stdio wymaga pola command
# oczekiwane: kod-wyjscia-1
```

### Przepis 6a: pełny przebieg agenta z lokalnym serwerem modelu

```bash przepis
# limit: 300
LIMIT=20 bash $SKILL_DIR/scripts/proba-z-serwerem.sh HuggingFaceTB/SmolLM2-135M-Instruct "What is the capital of France?"
# oczekiwane: Agent loaded with 0 tools
# oczekiwane: Paris
# oczekiwane: kod agenta: 124
```

Skrypt stawia `transformers serve` z małym modelem z pamięci podręcznej, generuje `agent.json`
z `endpointUrl`, podaje pytanie przez potok i przerywa agenta limitem czasu. Agent odpowiada
w pierwszym wierszu, a potem — po końcu wejścia — powtarza odpowiedź w pętli (pułapka z sekcji „Stan na danaco-nexus”),
dlatego kod 124 jest tu oczekiwany. SmolLM2-135M nie wywołuje narzędzi; przebieg sprawdza samą
pętlę agenta i połączenie z modelem.

### Przepis 7: własne środowisko z pakietem mcp

```bash przepis-bez-uruchomienia
# powód: instalacja pobiera pakiety z sieci i zakłada środowisko w katalogu zadania
uv venv ta-venv
uv pip install --python ta-venv/bin/python "huggingface_hub[mcp]==1.31.0"
```

### Przepis 8: agent z modelem lokalnym

```bash przepis-bez-uruchomienia
# powód: wymaga uruchomionego llama-server z modelem na porcie 14110
python3 $SKILL_DIR/scripts/utworz-agent.py --tryb lokalny --model nazwa-modelu --port 14110
HF_HUB_OFFLINE=0 timeout -k 5 120 tiny-agents run ./agent.json
```

### Przepis 9: agent ze zdalnym modelem

```bash przepis-bez-uruchomienia
# powód: wymaga sieci i klucza HF_TOKEN dostawcy Inference Providers
python3 $SKILL_DIR/scripts/utworz-agent.py --tryb hf --wyjscie agent.json
timeout -k 5 120 tiny-agents run ./agent.json
```

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: No module named 'mcp'` | środowisko `wiedza` bez pakietu `mcp` | własne środowisko z `huggingface_hub[mcp]==1.31.0` w katalogu zadania |
| `OfflineModeIsEnabled: Cannot reach http://127.0.0.1:...` | globalny tryb offline blokuje także lokalny adres | `HF_HUB_OFFLINE=0` w uruchomieniu |
| Model opisuje wywołanie narzędzia, ale go nie wykonuje | brak obsługi narzędzi w modelu (`tool_calls: None`) | model do tego wytrenowany albo model zdalny |
| Agent nie kończy pracy po końcu wejścia | pętla agenta przy wejściu z potoku | `timeout -k 5 LIMIT tiny-agents run ...` |
| `401 Unauthorized` | brak `HF_TOKEN` przy Inference Providers | klucz zmienną środowiska, nie w pliku |
| Odmowa połączenia z `127.0.0.1:PORT` | `llama-server` nie działa albo inny port | uruchom serwer modelu, zgodny port w `endpointUrl` |
| `BŁĄD: brak pola ...` z walidatora | niepełny `agent.json` | uzupełnij pola z sekcji „Plik agent.json” |
| Klucz w pliku `agent.json` albo w logu | zapisany sekret | usuń; klucze tylko jako zmienne środowiska |
| Zapis do katalogu domowego odrzucony | `~` zamknięty do zapisu | pliki w projekcie albo w `$TMPDIR` |
| Port zajęty po poprzedniej próbie | proces `llama-server` nie został zatrzymany | `kill $PID; wait $PID`, potem `ss -ltn` |
| Polecenie przerwane kodem 144 | `pkill -f` trafił we własną powłokę | zatrzymuj po PID |
| Agent wolno odpowiada | mały model lokalny na procesorze | większy limit czasu; traktuj wynik jako prototyp |

## 10. Weryfikacja wyniku

1. `tiny-agents --help` kończy się bez błędu.
2. `sprawdz-agent.py agent.json` wypisuje `agent.json poprawny`.
3. W `agent.json` nie ma klucza ani innych sekretów.
4. Dla modelu lokalnego: `llama-server` odpowiada na wskazanym porcie, a agent uruchomiono z
   `HF_HUB_OFFLINE=0` i limitem czasu.
5. Dla serwera MCP w `servers`: agent działa interpreterem, który ma pakiet `mcp`.
6. Odpowiedź agenta oceniona wprost: czy model faktycznie wywołał narzędzie (pole `tool_calls`),
   a nie tylko opisał wywołanie tekstem.
7. Po pracy procesy zatrzymane, porty wolne, w `~` i w `/danaco-nexus/danaco-programs` nic nie zapisano.

## 11. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Zrób prostego agenta z narzędziami MCP” | `utworz-agent.py` z serwerem `stdio`, własne środowisko z pakietem `mcp`, walidacja, uruchomienie z modelem |
| „Przygotuj agent.json” | `utworz-agent.py`, potem `sprawdz-agent.py` |
| „Agent nie widzi narzędzi” | sprawdź pakiet `mcp` w środowisku agenta i `tool_calls` modelu |
| „Agent nie łączy się z lokalnym modelem” | `HF_HUB_OFFLINE=0`, port w `endpointUrl`, działanie `llama-server` |
| „Sprawdź, czy mój serwer MCP współpracuje z agentem” | najpierw test klientem ze skilla `mcp`, potem podłączenie w `servers` |
| „Agent wisi” | `timeout -k` wokół polecenia, zatrzymanie po PID |
| „Chcę zdalny model” | tryb `hf`, `HF_TOKEN` jako zmienna środowiska |

## 12. Jak działa agent

Agent `tiny-agents` pracuje w pętli:

1. Użytkownik wpisuje polecenie w terminalu.
2. Agent wysyła rozmowę i listę narzędzi (z serwerów MCP z `servers`) do modelu.
3. Model odpowiada tekstem albo prosi o wywołanie narzędzia (pole `tool_calls`).
4. Agent wywołuje narzędzie na właściwym serwerze MCP i dopisuje wynik do rozmowy.
5. Model dostaje wynik i formułuje odpowiedź albo prosi o kolejne narzędzie.
6. Pętla kończy się, gdy model odpowie tekstem bez prośby o narzędzie.

Z tego wynika, że o powodzeniu decydują trzy elementy: model, który potrafi poprosić o narzędzie
(krok 3), serwer MCP z dobrymi opisami narzędzi (krok 2) i dostępny w środowisku pakiet `mcp`
(krok 4). Awaria któregokolwiek objawia się inaczej:

| Awaria | Objaw |
|---|---|
| model nie obsługuje narzędzi | odpowiedź tekstowa udająca wywołanie, `tool_calls: None` |
| zły opis narzędzia | model wywołuje je z błędnymi argumentami albo wcale |
| brak pakietu `mcp` | `ModuleNotFoundError` przy starcie agenta z serwerem MCP |
| serwer MCP zgłasza błąd | model dostaje komunikat błędu i może poprawić wywołanie |

## 13. Wybór modelu

| Cecha | Model lokalny (`endpointUrl`) | Model zdalny (`provider`) |
|---|---|---|
| Sieć i klucz | niepotrzebne | wymagana sieć i `HF_TOKEN` |
| Wymagana zmienna | `HF_HUB_OFFLINE=0` | klucz jako zmienna środowiska |
| Narzędzia | tylko model wytrenowany do wywoływania funkcji; modele polskie z katalogu nie wywołują | zależnie od modelu i dostawcy |
| Jakość i szybkość | mały model na procesorze: wolno i prostsze odpowiedzi | zwykle lepsze |
| Prywatność danych | dane zostają na serwerze | dane wysyłane do dostawcy |
| Przydatność | próby agenta, rozmowa bez narzędzi | agent z narzędziami, jeśli właściciel zezwala na wysyłanie danych |

Dane klienta nie trafiają do zdalnego dostawcy bez decyzji właściciela. W razie wątpliwości
zostań przy modelu lokalnym.

## 14. Agent z własnym serwerem MCP: pełny przebieg

Skrypt `$SKILL_DIR/scripts/serwer-narzedzi.py` to serwer MCP `kalkulator-vat` z dwoma narzędziami
(`brutto` i `netto_z_brutto`). Przebieg prób:

1. Utwórz środowisko z pakietem `mcp` w katalogu zadania (przepis 7).
2. Przetestuj serwer klientem ze skilla `mcp`; dopiero działający serwer podłącz do agenta.
3. Wygeneruj `agent.json` z serwerem `stdio`: w `--serwer-polecenie` podaj pełną ścieżkę
   interpretera z własnego środowiska, w `--serwer-arg` ścieżkę skryptu serwera.
4. Zwaliduj plik `sprawdz-agent.py`.
5. Uruchom model (lokalny `llama-server` albo zdalny dostawca) i agenta z limitem czasu.
6. Poproś agenta o przeliczenie kwoty: „Ile wynosi brutto dla 100 zł netto przy stawce 23?”
   Poprawna odpowiedź to 123,00 zł, a w przebiegu widać wywołanie narzędzia `brutto`.
7. Zatrzymaj procesy i sprawdź porty.

Jeżeli w kroku 6 model odpowiada tekstem, a narzędzie nie zostaje wywołane, przyczyną jest
model (sekcja „Stan na danaco-nexus”, trzeci punkt), a nie konfiguracja.

## 15. Bezpieczeństwo

- Klucze (`HF_TOKEN` i inne) tylko jako zmienne środowiska w chwili uruchomienia; nigdy w
  `agent.json`, w repozytorium, w logach ani na ekranie.
- Serwer MCP w `servers` uruchamia się jako proces z uprawnieniami agenta i wykonuje to, co
  zapisano w jego narzędziach. Podłączaj tylko serwery, których kod znasz.
- Narzędzia, które zapisują, usuwają albo wysyłają dane, powinny wymagać jawnego argumentu
  potwierdzającego opisanego w opisie narzędzia.
- Endpoint modelu lokalnego nasłuchuje tylko na `127.0.0.1`.
- Dane klienta nie opuszczają serwera bez decyzji właściciela (sekcja „Wybór modelu”).

## 16. Porządek po próbie

1. Agent zatrzymany; sprawdź, że nie zostały procesy potomne serwerów MCP.
2. `llama-server` zatrzymany po PID; port wolny.
3. Własne środowisko (`ta-venv`) zostaje w katalogu zadania albo jest usunięte przez `rm`
   (trafia do kosza), jeśli nie będzie potrzebne.
4. `agent.json` zostaje w katalogu projektu bez sekretów.
5. Nic nie zapisano w `~`, w `/danaco-nexus/danaco-programs` ani w środowisku `wiedza`.

## 17. Zmienne środowiska w pracy z agentem

| Zmienna | Wartość | Kiedy |
|---|---|---|
| `HF_HUB_OFFLINE` | `0` | agent z modelem lokalnym na `127.0.0.1` |
| `HF_TOKEN` | klucz dostawcy | wyłącznie model zdalny (Inference Providers) |
| `TMPDIR` | ustawiona na serwerze | pliki tymczasowe poza katalogiem domowym |

Zmienne podawaj w poleceniu uruchamiającym (`HF_HUB_OFFLINE=0 tiny-agents run ...`), tak żeby
nie zostawały w powłoce ani w plikach. Obecność klucza sprawdzaj bez wypisywania wartości.

## 18. Drzewo diagnostyczne

Gdy agent nie działa, przejdź pytania po kolei i zatrzymaj się przy pierwszej odpowiedzi „nie”:

1. Czy `tiny-agents --help` działa? Jeśli nie, polecenie jest niedostępne: zgłoś brak.
2. Czy `sprawdz-agent.py agent.json` wypisuje `agent.json poprawny`? Jeśli nie, popraw plik.
3. Czy w `servers` jest serwer MCP? Jeśli tak, czy agent działa interpreterem z pakietem
   `mcp`? Jeśli nie, utwórz własne środowisko (przepis 7).
4. Czy model lokalny odpowiada? Sprawdź port i działanie `llama-server`.
5. Czy uruchomiono agenta z `HF_HUB_OFFLINE=0`? Jeśli nie, błąd `OfflineModeIsEnabled` jest
   spodziewany.
6. Czy model zdalny dostał klucz `HF_TOKEN`? Jeśli nie, spodziewane jest `401`.
7. Czy model potrafi wywoływać narzędzia? Jeśli odpowiada tekstem, a `tool_calls` jest puste,
   model nie obsługuje narzędzi.
8. Czy polecenie ma `timeout -k`? Jeśli nie, agent może wisieć po końcu wejścia.

## 19. Kryteria oceny prototypu agenta

| Kryterium | Dobry wynik |
|---|---|
| Konfiguracja | `agent.json` przechodzi walidację, bez sekretów |
| Start | agent startuje w kilka sekund i zgłasza gotowość do rozmowy |
| Użycie narzędzia | w przebiegu widać wywołanie narzędzia z poprawnymi argumentami |
| Odpowiedź | zgodna z wynikiem narzędzia (np. 123,00 zł dla 100 zł netto i stawki 23%) |
| Błąd narzędzia | model reaguje na komunikat błędu i poprawia wywołanie albo wyjaśnia problem |
| Zakończenie | proces kończy się w limicie czasu, porty wolne |

## 20. Czego nie obiecywać

- Że agent z małym modelem lokalnym będzie wywoływał narzędzia: modele polskie z katalogu tego
  nie robią.
- Że wynik prototypu nadaje się do zadań klienta: zadania agentowe wykonuje Nexus.
- Że zdalny model jest dostępny bez klucza i sieci.
- Że środowisko `wiedza` obsłuży serwery MCP: potrzebne jest własne środowisko z pakietem `mcp`.
- Że agent zakończy się sam po końcu wejścia: bez `timeout -k` może pracować w nieskończoność.
- Że odpowiedź agenta jest poprawna tylko dlatego, że brzmi pewnie: porównaj ją z wynikiem
  narzędzia widocznym w przebiegu.
- Że wersja pakietu w osobnym środowisku jest taka sama jak w środowisku polecenia: podano
  wersję przypiętą w przepisie 7, a wersji polecenia rejestr nie podaje.

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/konfiguracja-agenta.md](references/konfiguracja-agenta.md) | gdy tworzysz albo poprawiasz `agent.json`, dopisujesz serwery MCP lub walidujesz plik |
| [references/ograniczenia-na-serwerze.md](references/ograniczenia-na-serwerze.md) | gdy widzisz `ModuleNotFoundError`, `OfflineModeIsEnabled`, `401` albo agent się zapętla |
| [references/model-lokalny.md](references/model-lokalny.md) | gdy agent ma korzystać z modelu lokalnego przez `llama-server` |
| [scripts/utworz-agent.py](scripts/utworz-agent.py) | gdy chcesz wygenerować `agent.json` z opcji |
| [scripts/sprawdz-agent.py](scripts/sprawdz-agent.py) | gdy chcesz sprawdzić strukturę `agent.json` przed uruchomieniem |
| [scripts/serwer-narzedzi.py](scripts/serwer-narzedzi.py) | gdy potrzebujesz prostego serwera MCP do próby agenta z narzędziami |
| [scripts/proba-z-serwerem.sh](scripts/proba-z-serwerem.sh) | gdy chcesz sprawdzić cały przebieg agenta z lokalnym modelem bez llama-server |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tiny-agents` · danaco-id-0049 · plik `SKILL.md`
