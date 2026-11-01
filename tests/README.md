# tests — testy serwerów MCP programów i agentów

## Cel
Testy serwera `danaco-programs-mcp.py` (JSON-RPC po stdio, na tymczasowym katalogu programów), serwera `danaco-agents-mcp.py`, rejestru agentów w tle (`agent_registry.py`) i skryptu `deploy/danaco-mcp-deploy` (konto próbne).

## Kto korzysta
Administrator przed wdrożeniem obszaru `danaco-mcp-programs-config`: `python3 tests/test_server.py`, `python3 tests/test_agents.py`, `python3 tests/test_account_variables_agents.py`, `python3 tests/test_agent_registry.py`, `tests/test_deploy.sh`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | danaco-official | tak |
| `test_server.py` | `tools/list` bez nazw polskich, etapy ujawniania katalogu i ich limity, granica wyniku z plikiem, przydział, maszyny, `run` oraz środowisko serwera i poleceń bez tokenów | danaco-official | tak |
| `test_agent_registry.py` | pułap łączny 1000 (odrzucenie 1001. agenta, wznowienie, równoległa rezerwacja), guard głębokości, dane podglądu, skracanie raportu, środowisko serwera `danaco-agents-mcp` bez tokenów | danaco-official | tak |
| `test_agents.py` | agenci w tle: lista narzędzi serwera `danaco-agents-mcp` w nazwach angielskich, stan, lista, podgląd, powiadomienie, wiadomość i wznowienie, polecenia `/agent-lista`, `/agent-podglad`, `/agent-napisz` i zakaz kolejnych agentów w hooku | danaco-official | tak |
| `test_account_variables_agents.py` | zmienne pliku konta w serwerze agentów: rodzaje, role, effort, tury, budżet, limity sesji, treść zlecenia, zakres zapisu, worktree, katalog roboczy, zgoda, czas pracy, konta modelu, wiadomości i wznowienia, powiadomienia, wynik, podgląd, zgłoszenia, orkiestrator i narzędzia agenta głównego, nagłówek pochodzenia wiadomości agenta głównego i opis kanału w zadaniu startowym, warunek zatrzymania przez agenta głównego (`danaco_agent_stop`: odmowa świeżego agenta bez korekty, zatrzymanie po korekcie, `zbedny` z powodem, ścieżka Danaco Official bez warunku) | danaco-official | tak |
| `test_team_agents.py` | parametry zespołu `danaco_agent_start` (role, effort, max_turns, budget_usd, write_scope, worktree); moduł wyłączony do przebudowy profili pomocniczych | danaco-official | tak |
| `test_deploy.sh` | rejestracja i kontrola wpisów MCP na koncie próbnym | danaco-official | tak |

## Sprzątanie
Testy działają w katalogu tymczasowym i same go usuwają.
