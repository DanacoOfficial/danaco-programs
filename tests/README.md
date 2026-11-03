# tests — testy serwerów MCP programów i agentów

## Cel
Testy serwera `danaco-programs-mcp.py` (JSON-RPC po stdio, na tymczasowym katalogu programów), serwera `danaco-agents-mcp.py`, rejestru agentów w tle (`agent_registry.py`) i skryptu `deploy/danaco-mcp-deploy` (konto próbne).

## Kto korzysta
Administrator przed wdrożeniem obszaru `danaco-mcp-programs-config`: `python3 /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_server.py`, `python3 /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_agents.py`, `python3 /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_account_variables_agents.py`, `python3 /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_agent_registry.py`, `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_deploy.sh`; testy rdzenia: `pytest /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_mcp_core.py /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_mcp_guard.py /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_cache.py /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_activity.py /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_results_output.py /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_tool_contract.py`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | danaco-official | tak |
| `test_server.py` | `tools/list` bez nazw polskich, etapy ujawniania katalogu i ich limity, granica wyniku z plikiem, przydział, maszyny, `run` oraz środowisko serwera i poleceń bez tokenów | danaco-official | tak |
| `test_agent_registry.py` | pułap łączny 1000 (odrzucenie 1001. agenta, wznowienie, równoległa rezerwacja), guard głębokości, dane podglądu, skracanie raportu, środowisko serwera `danaco-agents-mcp` bez tokenów | danaco-official | tak |
| `test_agents.py` | agenci w tle: lista narzędzi serwera `danaco-agents-mcp` w nazwach angielskich, stan, lista, podgląd, powiadomienie, wiadomość i wznowienie, polecenia `/agent-lista`, `/agent-podglad`, `/agent-napisz` i zakaz kolejnych agentów w hooku | danaco-official | tak |
| `test_account_variables_agents.py` | zmienne pliku konta w serwerze agentów: rodzaje, role, effort, tury, budżet, limity sesji, treść zlecenia, zakres zapisu, worktree, katalog roboczy, zgoda, czas pracy, konta modelu, wiadomości i wznowienia, powiadomienia, wynik, podgląd, zgłoszenia, orkiestrator i narzędzia agenta głównego, nagłówek pochodzenia wiadomości agenta głównego i opis kanału w zadaniu startowym | danaco-official | tak |
| `test_team_agents.py` | parametry zespołu `danaco_agent_start` (role, effort, max_turns, budget_usd, write_scope, worktree); moduł wyłączony do przebudowy profili pomocniczych | danaco-official | tak |
| `test_mcp_core.py` | rdzeń `mcp_core.py`: argumenty, schemat, hierarchia ustawień, przelew wyniku, protokół i równoległe wywołania, `ToolSpec` (poziomy schematu, pola wspólne, koperta, formaty, `unchanged_since`, `save_to`, `fields`, budżet, błędy zwarte, dziennik aktywności) oraz filtr środowiska zmiennych sterujących | danaco-official | tak |
| `test_mcp_guard.py` | `mcp_guard.py`: `check_path` (`..`, dowiązania, ścieżki względne, lista awaryjna), `filter_paths`, dziennik decyzji, `mask` na wielu wzorcach, odrzucanie przez `mcp_guard` ścieżek z reguł usuniętych z `settings.json` profili (fixture `fixtures/removed-permission-rules.json`) | danaco-official | tak |
| `test_cache.py` | `cache.py`: `etag`, „bez zmian”, LRU w pamięci i na dysku, migawki kursora z TTL | danaco-official | tak |
| `test_activity.py` | `activity.py`: digest po polsku, wiersz czytelny, `activity.jsonl` i `activity.md`, `seq`, poziomy, retencja | danaco-official | tak |
| `test_results_output.py` | `results_output.py`: `save_to` (ścieżki względne i bezwzględne, kolizje, dowiązania, ścieżki chronione) | danaco-official | tak |
| `test_tool_contract.py` | kontrakt opisu i schematu każdego serwera z `servers.tsv` oraz brak nalotu w tekście wyniku | danaco-official | tak |
| `tools_list_snapshot.py` | zrzut odpowiedzi serwera (`initialize`, `ping`, `tools/list`, błędy protokołu) do porównania bajt w bajt przed i po zmianie | danaco-official | tak |
| `test_deploy.sh` | rejestracja i kontrola wpisów MCP na koncie próbnym | danaco-official | tak |

## Sprzątanie
Testy działają w katalogu tymczasowym i same go usuwają.
