# tests — testy serwerów MCP narzędzi Danaco

## Cel
Testy 6 serwerów MCP katalogu `/danaco-nexus/danaco-config/danaco-mcp-programs-config` (`danaco-programs-mcp`, `danaco-agents-mcp`, `danaco-files-mcp`, `danaco-shell-mcp`, `danaco-web-mcp`, `danaco-tasks-mcp`), rdzenia (`mcp_core.py`), warstwy ochrony (`mcp_guard.py`), rejestru agentów w tle (`agent_registry.py`), skryptu `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy` (konto próbne) oraz zgodności `/danaco-nexus/danaco-config/danaco-mcp-programs-config/README.md` z kodem. Testy działają w katalogu tymczasowym i same go usuwają.

## Polecenia
Katalog roboczy poleceń: `/danaco-nexus/danaco-config/danaco-mcp-programs-config` (pytest 9, Python 3.13). Zmienna `$TESTS` oznacza w tabeli `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests`.

| Polecenie | Zakres | Kod wyjścia | Wynik oczekiwany |
|---|---|---|---|
| `PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider $TESTS` | wszystkie testy | `0` przy braku niepowodzeń | podsumowanie `N passed, M skipped`; stan bieżący: 891 zaliczonych, 16 pominiętych, 2 niezaliczone (tabela „Znane niepowodzenia”) |
| `PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider $TESTS/test_readme_contract.py` | zgodność `README.md` z `tools/list` i kodem | `0` | `6 passed, 1 skipped` (pominięty test generujący tabele) |
| `DCC_README_DUMP=1 PYTHONDONTWRITEBYTECODE=1 pytest -q -s -p no:cacheprovider -k dump $TESTS/test_readme_contract.py` | wypisanie tabel parametrów README na standardowe wyjście | `0` | tabele dla 25 narzędzi i lista 134 zmiennych |
| `PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider $TESTS/test_agents.py` | pojedynczy plik testów (dowolny plik `$TESTS/test_*.py`) | `0` przy braku niepowodzeń | podsumowanie `N passed` |

### Znane niepowodzenia
| Test | Przyczyna |
|---|---|
| `$TESTS/test_agents.py::AgentStateTests::test_agents_command_view_in_hook` | test oczekuje składni `/zespol-agenci-podglad`, a widok hooka trybów pracy zwraca `/team-agents-preview` |
| `$TESTS/test_agents.py::CommandsAndProhibitionsTests::test_background_agent_commands` | ta sama rozbieżność nazw poleceń między testem a hookiem trybów pracy |

## Kto korzysta
Administrator przed wdrożeniem obszaru `danaco-mcp-programs-config` oraz agenci zmieniający kod serwerów lub dokumentację README.

## Wykaz
Wszystkie pliki leżą w `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests`.

| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | danaco-official | tak |
| `test_server.py` | `tools/list` bez nazw polskich, etapy ujawniania katalogu i ich limity, granica wyniku z plikiem, przydział, maszyny, `run` oraz środowisko serwera i poleceń bez tokenów | danaco-official | tak |
| `test_agent_registry.py` | pułap łączny 1000 (odrzucenie 1001. agenta, wznowienie, równoległa rezerwacja), guard głębokości, dane podglądu, skracanie raportu, środowisko serwera `danaco-agents-mcp` bez tokenów | danaco-official | tak |
| `test_agents.py` | agenci w tle: lista narzędzi serwera `danaco-agents-mcp`, stan, lista, podgląd, powiadomienie, wiadomość i wznowienie, polecenia `/zespol-agenci-lista`, `/zespol-agenci-podglad`, `/zespol-agenci-napisz` i zakaz kolejnych agentów w hooku | danaco-official | tak |
| `test_account_variables_agents.py` | zmienne pliku konta w serwerze agentów: rodzaje, role, effort, tury, budżet, limity sesji, treść zlecenia, zakres zapisu, worktree, katalog roboczy, zgoda, czas pracy, konta modelu, wiadomości i wznowienia, powiadomienia, wynik, podgląd, zgłoszenia, orkiestrator i narzędzia agenta głównego, nagłówek pochodzenia wiadomości agenta głównego i opis kanału w zadaniu startowym | danaco-official | tak |
| `test_team_agents.py` | parametry zespołu `danaco_agent_start` (role, effort, max_turns, budget_usd, write_scope, worktree); moduł pomijany (`unittest.SkipTest` na początku pliku), więc w wyniku liczony jako pominięty | danaco-official | tak |
| `test_mcp_core.py` | rdzeń `mcp_core.py`: argumenty, schemat, hierarchia ustawień, zapis nadwyżki wyniku, protokół i równoległe wywołania, `ToolSpec` (poziomy schematu, pola wspólne, koperta, formaty, `unchanged_since`, `save_to`, `fields`, budżet, błędy zwarte, dziennik aktywności) oraz filtr środowiska zmiennych sterujących | danaco-official | tak |
| `test_mcp_guard.py` | `mcp_guard.py`: `check_path` (`..`, dowiązania, ścieżki względne, lista awaryjna), `filter_paths`, dziennik decyzji, `mask` na wielu wzorcach, odrzucanie ścieżek z reguł `permissions` profili (wejście: `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/fixtures/removed-permission-rules.json`) | danaco-official | tak |
| `test_cache.py` | `cache.py`: `etag`, „bez zmian”, LRU w pamięci i na dysku, migawki kursora z TTL | danaco-official | tak |
| `test_activity.py` | `activity.py`: digest po polsku, wiersz czytelny, `activity.jsonl` i `activity.md`, `seq`, poziomy, retencja | danaco-official | tak |
| `test_results_output.py` | `results_output.py`: `save_to` (ścieżki względne i bezwzględne, kolizje, dowiązania, ścieżki chronione) | danaco-official | tak |
| `test_tool_contract.py` | kontrakt opisu i schematu każdego serwera z `servers.tsv` oraz brak nalotu w tekście wyniku | danaco-official | tak |
| `test_readme_contract.py` | zgodność `README.md` katalogu z `tools/list` (nazwy narzędzi, wiersze tabel parametrów na poziomach `basic`, `standard`, `full`), z kodem (134 zmienne), z `mcp_core.ERROR_CODES` i `activity.STATUS_LABELS` | danaco-official | tak |
| `test_files_mcp.py` | serwer `danaco-files-mcp`: loader i kontrakt narzędzi, `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_stat`, rejestr odczytów, obrona ścieżek chronionych (w tym `..` i dowiązania), obrazy i PDF, czysty wynik, proces stdio | danaco-official | tak |
| `test_files_read_tools.py` | logika odczytu plików: `files_ops.py`, `files_search.py`, `files_state.py` (bez rdzenia i guarda) | danaco-official | tak |
| `test_files_write_tools.py` | `danaco_write`, `danaco_edit`, `danaco_notebook_edit`: schemat, koperty wyników, czysty wynik, cofanie, kopie | danaco-official | tak |
| `test_report.py` | `danaco_report`: wpisy ręczne, składanie raportu z dziennika aktywności i zadań, statystyki, konfiguracja, zakresy | danaco-official | tak |
| `test_shell_jobs.py` | `shell_jobs.py`: zadania w tle (prawdziwe procesy), czyszczenie wyjścia, tryby wyjścia | danaco-official | tak |
| `test_shell_mcp.py` | serwer `danaco-shell-mcp`: `danaco_shell` i `danaco_shell_job` na rdzeniu `mcp_core`, proces stdio | danaco-official | tak |
| `test_tasks_mcp.py` | serwer `danaco-tasks-mcp`: kontrakt narzędzi, zgodność pól z `Task*`, tablica `tasks.md`, mirror w układzie Code CLI, filtry, widoki, stronicowanie, równoległość, proces stdio | danaco-official | tak |
| `test_tasks_store.py` | magazyn zadań `tasks_store.py` i widoki `tasks_views.py` (bez rdzenia) | danaco-official | tak |
| `test_web_http.py` | `web_http.py`: ochrona SSRF, przekierowania, pamięć podręczna, dekompresja, TLS (bez sieci) | danaco-official | tak |
| `test_web_mcp.py` | serwer `danaco-web-mcp`: schemat, wywołania na lokalnym serwerze HTTP, mapowanie błędów, `save_to`, stronicowanie, proces stdio | danaco-official | tak |
| `test_web_render.py` | `web_render.py`: dekodowanie, konwersja HTML na markdown i tekst, treść główna, sekcje, JSON, stronicowanie | danaco-official | tak |
| `web_fixtures.py` | strony próbne, lokalny serwer HTTP i klasa bazowa testów `danaco_web_fetch` | danaco-official | tak |
| `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/fixtures/removed-permission-rules.json` | reguły `permissions` usunięte z profili; wejście parametryzowanego testu `mcp_guard` | danaco-official | tak |
| `tools_list_snapshot.py` | zrzut odpowiedzi serwera (`initialize`, `ping`, `tools/list`, błędy protokołu) do porównania bajt w bajt przed i po zmianie | danaco-official | tak |
| `test_deploy.sh` | skrypt powłoki: kontrola `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy` na koncie próbnym (`--account-config`); uruchamia się bezpośrednio, nie przez pytest | danaco-official | tak |

## Sprzątanie
Testy działają w katalogu tymczasowym i same go usuwają.
