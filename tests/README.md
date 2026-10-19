# tests — testy serwera MCP programów

## Cel
Testy serwera `danaco-programs.py` (JSON-RPC po stdio, na tymczasowym katalogu programów w obu układach nazw: obecnym i dawnym) oraz skryptu `deploy/danaco-mcp-deploy` (konto próbne).

## Kto korzysta
Administrator przed wdrożeniem obszaru `danaco-mcp-programs-config`: `python3 tests/test_server.py` i `tests/test_deploy.sh`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | admin | tak |
| `test_server.py` | narzędzia, parametry, przydział, maszyny i `run` w nowym i dawnym układzie nazw | admin | tak |
| `test_team_agents.py` | parametry zespołu `agent_uruchom` (A8): role, effort, max_turns, budget_usd, write_scope (rozłączność), worktree, limity, flagi runnera, `DANACO_WRITE_SCOPE`, budżet po wznowieniu, 3 wykonawców równolegle bez kolizji i scalenie gałęzi | admin | tak |
| `test_agents.py` | agenci w tle (F2.1): lista narzędzi serwera `danaco-agents`, miejsca podagentów bez narzędzia Agent, stan, lista, podgląd, powiadomienie, wiadomość i wznowienie, limit 8, polecenia `/agent-lista`, `/agent-podglad`, `/agent-napisz` i zakaz kolejnych agentów w hooku (bez uruchamiania Code CLI) | admin | tak |
| `test_account_variables_agents.py` | zmienne pliku konta w serwerze agentów (indeks 19.10.2026): rodzaje, role, effort, tury, budżet, limity sesji, treść zlecenia, zakres zapisu, worktree, katalog roboczy, zgoda, czas pracy, konta modelu, wiadomości i wznowienia, powiadomienia, wynik, podgląd, zgłoszenia, orkiestrator i narzędzia agenta głównego | admin | tak |
| `test_deploy.sh` | rejestracja i kontrola wpisów MCP na koncie próbnym | admin | tak |

## Sprzątanie
Testy działają w katalogu tymczasowym i same go usuwają.
