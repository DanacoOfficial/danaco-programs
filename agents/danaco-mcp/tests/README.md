# Testy serwerów MCP — testy narzędzi Danaco

| | |
|---|---|
| **Nazwa** | Testy serwerów MCP — testy narzędzi Danaco |
| **Grupa** | Danaco Programs / Agents |
| **Opis** | Testy dziesięciu serwerów MCP narzędzi Danaco (w tym czterech<br>serwerów maszyn wirtualnych): rdzenia, warstwy ochrony ścieżek,<br>rejestru agentów w tle, narzędzi plikowych, powłoki, sieci i<br>zadań oraz skryptu wdrożenia na koncie próbnym. Test zgodności<br>porównuje README katalogu z odpowiedzią tools/list i z kodem,<br>a generator odtwarza regiony parametrów i zmiennych. Testy<br>działają w katalogu tymczasowym, który same usuwają, i uruchamia<br>je pytest 9 w Pythonie 3.13. |
| **Producent** | Danaco Holding Group Sp. z o.o. |
| **Twórca** | Dariusz Naharnowicz |
| **Data** | 2026-11-03 |

**Identyfikacja dokumentu**

| | |
|---|---|
| **Ścieżka** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests` |
| **Zależności** | `/danaco-nexus/danaco-programs/agents/danaco-mcp` (kod serwerów, rdzenia i guarda, plik `README.md`, plik `servers.tsv`)<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/danaco-mcp-deploy` (test `test_deploy.sh`)<br>`/usr/bin/python3` (procesy serwerów uruchamiane przez testy)<br>`/danaco-nexus/danaco-config` albo korzeń z `DANACO_CONFIG_ROOT` (repozytorium konfiguracji: hooki, guardy, wykaz zmiennych)<br>`pytest` 9 w Pythonie 3.13 (uruchamianie testów) |
| **Dokumenty powiązane** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/README.md`<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/README.md` |
| **Źródła normatywne** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/servers.tsv`<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/mcp_core.py` (`ERROR_CODES`)<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/activity.py` (`STATUS_LABELS`)<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/readme_variables.tsv` |
| **Zasada nadrzędna** | przy rozbieżności rozstrzyga kod katalogu `/danaco-nexus/danaco-programs/agents/danaco-mcp`, a test niezgodny z kodem podlega poprawie |
| **Zapisał** | `Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official, 2026-11-03` |
| **Autoryzował** | `oczekuje na zatwierdzenie Danaco Official` |

## Spis treści

1. [Przeznaczenie i zakres](#1-przeznaczenie-i-zakres)
2. [Architektura](#2-architektura)
3. [Role i kontrola dostępu](#3-role-i-kontrola-dostępu)
4. [Struktura zawartości](#4-struktura-zawartości)
5. [Przepływy danych](#5-przepływy-danych)
6. [Bezpieczeństwo](#6-bezpieczeństwo)
7. [Cykl życia](#7-cykl-życia)
8. [Eksploatacja i utrzymanie](#8-eksploatacja-i-utrzymanie)
9. [Elementy zależne](#9-elementy-zależne)
10. [Diagnostyka i usuwanie awarii](#10-diagnostyka-i-usuwanie-awarii)
11. [Weryfikacja i kryteria odbioru](#11-weryfikacja-i-kryteria-odbioru)
12. [Rejestr zmian](#12-rejestr-zmian)

---

## 1. Przeznaczenie i zakres

Katalog `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests` zawiera testy 6 serwerów MCP
katalogu `/danaco-nexus/danaco-programs/agents/danaco-mcp` (`danaco-programs-mcp`,
`danaco-agents-mcp`, `danaco-files-mcp`, `danaco-shell-mcp`, `danaco-web-mcp`, `danaco-tasks-mcp`),
rdzenia (`mcp_core.py`), warstwy ochrony (`mcp_guard.py`), rejestru agentów w tle
(`agent_registry.py`), skryptu
`/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/danaco-mcp-deploy` (konto próbne)
oraz zgodności `/danaco-nexus/danaco-programs/agents/danaco-mcp/README.md` z kodem. Testy
działają w katalogu tymczasowym i same go usuwają.

Terminy dokumentu:

- **serwer MCP** — proces stdio, który udostępnia modelowi narzędzia przez komunikaty JSON-RPC
- **rdzeń** — wspólny kod serwerów w pliku `mcp_core.py` i modułach pomocniczych
- **guard** — moduł `mcp_guard.py`, który odrzuca ścieżki chronione i maskuje poświadczenia w
  wynikach
- **region README** — fragment pliku `README.md` między znacznikami `<!-- generowane: … -->` i
  `<!-- /generowane -->` odtwarzany przez generator
- **generator README** — funkcja `--write` pliku `test_readme_contract.py`, która odtwarza regiony z
  `tools/list` i z wykazu `code-cli-variables.json`

Zakres: opis obejmuje wszystkie pliki katalogu `tests`. Test skryptu wdrożenia `test_deploy.sh` jest
skryptem powłoki uruchamianym bezpośrednio, nie przez pytest.

---

## 2. Architektura

- **Platforma:** pytest 9 w Pythonie 3.13; testy są klasami `unittest` oraz funkcjami pytest
- **Ładowanie serwerów:** moduł `module_loader.py` importuje pliki serwerów o nazwach z myślnikami
  (`danaco-*-mcp.py`), których instrukcja `import` nie obsługuje
- **Procesy stdio:** testy serwerów uruchamiają proces serwera i wymieniają komunikaty JSON-RPC
  (`initialize`, `tools/list`, `tools/call`)
- **Zrzut odpowiedzi:** `tools_list_snapshot.py` zapisuje odpowiedź serwera (`initialize`, `ping`,
  `tools/list`, błędy protokołu) do porównania bajt w bajt przed i po zmianie
- **Kontrakt importów:** `test_import_contract.py` sprawdza analizą AST kontrakt z pliku
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/.importlinter` bez programu lint-imports
- **Serwer HTTP testów sieci:** `web_fixtures.py` uruchamia lokalny serwer HTTP ze stronami próbnymi
  i udostępnia klasę bazową testów `danaco_web_fetch`
- **Zgodność README:** `test_readme_contract.py` porównuje `README.md` z `tools/list` serwerów, z
  kodem katalogu, z `mcp_core.ERROR_CODES` i z `activity.STATUS_LABELS`

---

## 3. Role i kontrola dostępu

Nie dotyczy: testy nie nadają uprawnień, a uruchamia je każde konto z prawem odczytu katalogu;
`test_deploy.sh` pracuje na koncie próbnym (`--account-config`) bez uprawnień roota.

---

## 4. Struktura zawartości

Wszystkie pliki leżą w `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests`:

- `README.md` — ten opis · tworzy: danaco-official · trwały: tak
- `module_loader.py` — ładowanie modułów serwerów o nazwach z myślnikami (`danaco-*-mcp.py`) · tworzy: danaco-official · trwały: tak
- `test_agents_list_view.py` — testy narzędzia `danaco_agent_list` (serwer `danaco-agents-mcp`): enum `state`, pole `wait_s`, odnośniki do stanu agentów · tworzy: danaco-official · trwały: tak
- `test_agents_result_view.py` — testy widoku `danaco_agent_result`: powiadomienia postępu w czasie `wait_s` i bloki `resource_link` · tworzy: danaco-official · trwały: tak
- `test_agents_send_view.py` — testy bloków `resource_link` wyniku `danaco_agent_send` (serwer `danaco-agents-mcp`) · tworzy: danaco-official · trwały: tak
- `test_agents_stop_view.py` — testy narzędzia `danaco_agent_stop`: odnośniki `resource_link` do stanu i wyniku częściowego oraz jedno powiadomienie na zmianę stanu · tworzy: danaco-official · trwały: tak
- `test_agents_watch.py` — testy obserwatora rejestru agentów w tle i zasobów agentów (`agent_watch.py`, serwer `danaco-agents-mcp`) · tworzy: danaco-official · trwały: tak
- `test_files_edit_links.py` — testy bloków `resource_link` w wyniku `danaco_edit`: zmieniony plik, kopia `backup=true`, `undo`, `dry_run`, błędy bez bloków · tworzy: danaco-official · trwały: tak
- `test_files_grep_view.py` — widok wyniku `danaco_grep`: odnośniki `file://` przy `files_with_matches` i powiadomienia postępu `przeszukuję` · tworzy: danaco-official · trwały: tak
- `test_files_notebook_edit_view.py` — odnośniki `resource_link` w wynikach `danaco_notebook_edit`: tekst wyniku bez zmian, bloki po bloku tekstowym · tworzy: danaco-official · trwały: tak
- `test_files_read_symbols.py` — testy `danaco_read`: `syntax=symbols`, powiadomienia postępu (PDF jako obrazy, odczyt wielu plików, ticker) i odnośnik do pliku źródłowego · tworzy: danaco-official · trwały: tak
- `test_files_stat_view.py` — testy odnośników `resource_link` i postępu narzędzia `danaco_stat`: bloki dla istniejących plików zwykłych spoza listy chronionej, `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS=0`, odpowiedź „bez zmian” oraz powiadomienie postępu haszowania · tworzy: danaco-official · trwały: tak
- `test_files_write_view.py` — testy odnośników `resource_link` w wyniku `danaco_write`: zapis, brak zmian, dry_run, kopia, odrzucenia · tworzy: danaco-official · trwały: tak
- `test_programs_catalog_links.py` — bloki `resource_link` w wyniku `danaco_programs_catalog`: odnośnik do zasobu katalogu, odnośniki do skilli programów kategorii, odnośniki `file://` przy wyłączonych zasobach, kategoria spoza przydziału, `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS=0` i `tools/list` bez różnic · tworzy: danaco-official · trwały: tak
- `test_programs_describe_links.py` — bloki `resource_link` wyniku `danaco_programs_describe`: skill (zasób `danaco://programs/skill/…`), plik programu (`file://`, tylko gdy istnieje lokalnie) i wpis rejestru (`file://…/registry/<kategoria>.json`); tekst wyniku bez zmian, brak bloków przy… · tworzy: danaco-official · trwały: tak
- `test_programs_run_view.py` — widok wyniku `danaco_programs_run`: postęp trzech faz, odnośniki `resource_link` z rodzajem pliku, podgląd obrazu i pole `preview` · tworzy: danaco-official · trwały: tak
- `test_programs_vm_catalog_links.py` — bloki `resource_link` wyniku `danaco_vm_catalog`: wykaz maszyn (`danaco://programs/vms`), skill puli, skill wspólny i `vms.json`, tekst wyniku bez zmian oraz wyłączenie odnośników zmienną `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS` · tworzy: danaco-official · trwały: tak
- `test_server.py` — `tools/list` bez nazw polskich, etapy ujawniania katalogu i ich limity, granica wyniku z plikiem, przydział, maszyny, `run` oraz środowisko serwera i poleceń bez tokenów · tworzy: danaco-official · trwały: tak
- `test_server_entry_points.py` — punkty wejścia serwera plików i filtr środowiska procesu: rejestracja narzędzi z dwóch modułów, `main`, `tools_list` oraz ponowne uruchomienie z samymi zmiennymi dozwolonymi · tworzy: danaco-official · trwały: tak
- `test_server_shutdown.py` — zamykanie serwera po końcu wejścia i odporność pętli JSON-RPC na komunikaty niebędące obiektami · tworzy: danaco-official · trwały: tak
- `test_agent_registry.py` — pułap łączny 1000 (odrzucenie 1001. agenta, wznowienie, równoległa rezerwacja), guard głębokości, dane podglądu, skracanie raportu, środowisko serwera `danaco-agents-mcp` bez tokenów · tworzy: danaco-official · trwały: tak
- `test_agents.py` — agenci w tle: lista narzędzi serwera `danaco-agents-mcp`, stan, lista, podgląd, powiadomienie, wiadomość i wznowienie, polecenia `/team-agents-list`, `/team-agents-preview`, `/team-agents-write` i zakaz kolejnych agentów w hooku · tworzy: danaco-official · trwały: tak
- `test_agent_start_notify.py` — pole `notify` i odnośniki wyniku `danaco_agent_start`: schemat bez `required` i reszta `tools/list` jak przed zmianą, zapis trybu we wpisie rejestru (pole, zmienna `DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY`, domyślne `finish`), błąd argumentu, bloki `resource_link` oraz brak bloków w wyniku z błędem · tworzy: danaco-official · trwały: tak
- `test_account_variables_agents.py` — zmienne pliku konta w serwerze agentów: rodzaje, role, effort, tury, budżet, limity sesji, treść zlecenia, zakres zapisu, worktree, katalog roboczy, zgoda, czas pracy, konta modelu, wiadomości i wznowienia, powiadomienia, wynik, podgląd, zgłoszenia, orkiestrator i narzędzia agenta głównego, nagłówek pochodzenia wiadomości agenta głównego i opis kanału w zadaniu startowym · tworzy: danaco-official · trwały: tak
- `test_tasks_get_progress.py` — karta zadania `danaco_task_get`: wiersz postępu (`progress`), sufiks postępu zadania blokującego i odnośniki `resource_link` do kart zadań · tworzy: danaco-official · trwały: tak
- `test_tasks_resources.py` — zasoby sesji serwera danaco-tasks-mcp: `danaco://task/{id}` i `danaco://tasks` (wykaz, odczyt, błędy adresu), powiadomienia `updated` z haków magazynu zadań i raportu (bez obserwatora mtime) oraz zasób `danaco://session/status` w renderze Markdown · tworzy: danaco-official · trwały: tak
- `test_tasks_timeline.py` — widok `view=timeline` narzędzia danaco_task_list: grupy wg terminu due (funkcje widoku ze stałym czasem i serwer po stdio), stronicowanie, konflikt z group_by, format json, brak zmian widoków list/summary/board/tree oraz odnośniki `resource_link` wyniku listy · tworzy: danaco-official · trwały: tak
- `test_tasks_update_progress.py` — pole `progress` narzędzia `danaco_task_update`: zapis, wiele zadań, niezależność od statusu, `expect_rev`, tekst bez pola oraz odnośniki · tworzy: danaco-official · trwały: tak
- `test_team_agents.py` — parametry zespołu `danaco_agent_start` (role, effort, max_turns, budget_usd, write_scope, worktree); moduł pomijany (`unittest.SkipTest` na początku pliku), więc w wyniku liczony jako pominięty · tworzy: danaco-official · trwały: tak
- `test_mcp_core.py` — rdzeń `mcp_core.py`: argumenty, schemat, hierarchia ustawień, zapis nadwyżki wyniku, protokół i równoległe wywołania, `ToolSpec` (poziomy schematu, pola wspólne, koperta, formaty, `unchanged_since`, `save_to`, `fields`, budżet, błędy zwarte, dziennik aktywności) oraz filtr środowiska zmiennych sterujących · tworzy: danaco-official · trwały: tak
- `test_mcp_core_branches.py` — gałęzie rdzenia `mcp_core` pomijane przez pozostałe testy: ustawienia, przelew do pliku, wybór pól zagnieżdżonych, wynik w postaciach skróconych, błędne argumenty, zapis odpowiedzi ze znakami zastępczymi i pętla `serve` w procesie testu · tworzy: danaco-official · trwały: tak
- `test_mcp_guard.py` — `mcp_guard.py`: `check_path` (`..`, dowiązania, ścieżki względne, lista awaryjna), `filter_paths`, dziennik decyzji, `mask` na wielu wzorcach, odrzucanie ścieżek z reguł `permissions` profili (wejście: `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/fixtures/removed-permission-rules.json`) · tworzy: danaco-official · trwały: tak
- `test_mcp_guard_policy.py` — polityka ścieżek `mcp_guard` pod kątem mutacji: odmowa przy błędzie (fail-closed), katalog roboczy przekazywany do `secrets_guard`, ścieżki względne w zmiennej chronionej, ładowanie guardu, dziennik decyzji i reguły wykluczeń · tworzy: danaco-official · trwały: tak
- `test_output_masking.py` — wspólny filtr rdzenia maskujący poświadczenia w wynikach `danaco_read`, `danaco_grep`, `danaco_shell`, `danaco_shell_job` i `danaco_web_fetch` (zapis `[ZAMASKOWANO: <rodzaj>]`, wpis w dzienniku bezpieczeństwa i w szczegółach zdarzenia) · tworzy: danaco-official · trwały: tak
- `test_guard_mask_independent.py` — maskowanie wyników `danaco_read`, `danaco_grep` i `danaco_shell` niezależne od głowy `DANACO_CODE_CLI_TOOLS_CORE_ENABLED`: wyłącza je wyłącznie `DANACO_CODE_CLI_TOOLS_CORE_MASK_RESULTS=0` · tworzy: danaco-official · trwały: tak
- `test_cache.py` — `cache.py`: `etag`, „bez zmian”, LRU w pamięci i na dysku, migawki kursora z TTL · tworzy: danaco-official · trwały: tak
- `test_activity.py` — `activity.py`: digest po polsku, wiersz czytelny, `activity.jsonl` i `activity.md`, `seq`, poziomy, retencja · tworzy: danaco-official · trwały: tak
- `test_results_output.py` — `results_output.py`: `save_to` (ścieżki względne i bezwzględne, kolizje, dowiązania, ścieżki chronione) · tworzy: danaco-official · trwały: tak
- `test_session_summary.py` — `session_summary.py`: pulpit sesji `session.json` (liczniki z dziennika, zadania, zadania w tle, dwa serwery jednej sesji, maskowanie, przełącznik, ograniczanie zapisów) · tworzy: danaco-official · trwały: tak
- `test_tool_contract.py` — kontrakt opisu i schematu każdego serwera z `servers.tsv` (serwery maszyn wirtualnych: krótkie nazwy narzędzi bez przedrostka `danaco_`, krotki bez pól wspólnych) oraz brak nalotu w tekście wyniku · tworzy: danaco-official · trwały: tak
- `test_vm_server.py` — serwery maszyn wirtualnych (`danaco-vm-mcp.py` na rdzeniu): lista narzędzi czterech pul, zdolności rdzenia, budowa polecenia `danaco-vm` na mocku w PATH, znacznik błędu przy kodzie wyjścia, błędy argumentów, zrzut ekranu jako blok obrazu · tworzy: danaco-official · trwały: tak
- `test_builtin_tool_names.py` — teksty dla modelu (opisy narzędzi, opisy pól, instrukcje serwerów, komunikaty rdzenia) bez nazw narzędzi wbudowanych Code CLI (Read, Write, Edit, Bash, Glob, Grep, WebFetch, Task*) · tworzy: danaco-official · trwały: tak
- `test_clean_output.py` — czysty wynik: reguły lintu ramy, wybór pól `fields` z danymi nieskalarnymi, nagłówek verbose przy `save_to` i korelacja zdarzeń zakończenia zadań w tle · tworzy: danaco-official · trwały: tak
- `test_import_contract.py` — kontrakt importów z pliku `.importlinter` sprawdzany analizą AST: moduły narzędzi nie importują się wzajemnie poza rdzeniem, a rdzeń nie importuje narzędzi · tworzy: danaco-official · trwały: tak
- `test_markings.py` — znakowanie wyników i dokumentów: znacznik krótki w pierwszym wierszu każdego wyniku narzędzia, literał pełny `Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official` w wyniku `verbose`, w dzienniku aktywności, w zapisanym wyniku, w plikach zapisywanych na polecenie (nagłówek, pole `_danaco`, sidecar, metadane notatnika), w nagłówkach kodu i w każdym dokumencie `.md` katalogu MCP (wyjątek: `CHANGELOG.md` — generowany co godzinę przez `danaco-changelog --write` z timera, wykluczony w `.git/info/exclude`, nie podlega znakowi); obiekt `_danaco` w metadanych wyniku · tworzy: danaco-official · trwały: tak
- `test_minor_findings.py` — drobne ustalenia przeglądu kodu: typy pól wyszukiwania, limit rozwinięć klamer, `stat` dowiązań, wynik wsadu bez sukcesu, kontrola pliku po otwarciu, lista zapasowa bez `secrets_guard`, numery przypisów i wybór bloków w renderze strony · tworzy: danaco-official · trwały: tak
- `test_readme_contract.py` — zgodność `README.md` katalogu z `tools/list` (nazwy 26 narzędzi stałych, regiony parametrów na poziomach `basic`, `standard`, `full`, regiony narzędzi czterech serwerów maszyn wirtualnych i rodzina narzędzi kategorii `danaco_programs_<kategoria>`), z kodem (155 zmiennych), z `mcp_core.ERROR_CODES` i `activity.STATUS_LABELS`, macierz pól wspólnych z `mcp_core.COMMON_MATRIX`, brak nierozwiniętego szablonu nazw zmiennych i kryterium „Wszystkie testy” bez niezaliczonych; generator regionów README (`--write`) · tworzy: danaco-official · trwały: tak
- `test_files_mcp.py` — serwer `danaco-files-mcp`: loader i kontrakt narzędzi, `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_stat`, rejestr odczytów, obrona ścieżek chronionych (w tym `..` i dowiązania), obrazy i PDF, czysty wynik, proces stdio · tworzy: danaco-official · trwały: tak
- `test_files_read_tools.py` — logika odczytu plików: `files_ops.py`, `files_search.py`, `files_state.py` (bez rdzenia i guarda) · tworzy: danaco-official · trwały: tak
- `test_files_read_safety.py` — bezpieczeństwo i odporność narzędzi odczytu: pliki nieregularne, filtry czasu przez politykę ścieżek, nazwy plików spoza UTF-8 oraz budżety wyników wyliczane z `MAX_MCP_OUTPUT_TOKENS` · tworzy: danaco-official · trwały: tak
- `test_files_ops_gaps.py` — luki testów `files_ops` wskazane przez testy mutacyjne: uruchamianie programów, wyszukiwanie programów, dekodowanie, rozpoznawanie typów i wymiarów obrazów, konwersja obrazów, odczyt PDF, wycinek JSON i notatniki · tworzy: danaco-official · trwały: tak
- `test_files_glob_sizes.py` — `danaco_glob` (PW-31): widok `view=sizes` (wiersze katalogów od największych, `razem`, `group_depth`, `count_only`, `type=d`, stronicowanie kursorem, tożsamość widoków `list` i `tree`) oraz powiadomienia postępu przeszukiwania · tworzy: danaco-official · trwały: tak
- `test_files_write_tools.py` — `danaco_write`, `danaco_edit`, `danaco_notebook_edit`: schemat, koperty wyników, czysty wynik, cofanie, kopie · tworzy: danaco-official · trwały: tak
- `test_grep_protection_layers.py` — warstwy ochrony wyniku `danaco_grep` (filtr wyniku i wykluczenie w poleceniu `rg`): znacznik z drzewa chronionego nie pojawia się w wyniku, a wyłączenie obu warstw go ujawnia · tworzy: danaco-official · trwały: tak
- `test_report.py` — `danaco_report`: wpisy ręczne, składanie raportu z dziennika aktywności i zadań, statystyki, konfiguracja, zakresy · tworzy: danaco-official · trwały: tak
- `test_report_activity_export.py` — `danaco_report` action=activity (filtry stanów i narzędzi, limit, kursor, maskowanie) i action=export (md, html, json, odnośniki `resource_link`), pola dotyczące jednej akcji, tożsamość tekstu istniejących akcji · tworzy: danaco-official · trwały: tak
- `test_status_tool.py` — `danaco_status`: rejestracja i przełączniki, układ tekstu, sekcje, quiet, etag z `unchanged_since`, format json, `fields`, błędy argumentów, odnośniki, zdarzenie dziennika i czyste funkcje renderujące · tworzy: danaco-official · trwały: tak
- `test_shell_jobs.py` — `shell_jobs.py`: zadania w tle (prawdziwe procesy), czyszczenie wyjścia, tryby wyjścia · tworzy: danaco-official · trwały: tak
- `test_shell_jobs_runner.py` — gałęzie runnera zadań powłoki (`shell_jobs.runner_main` i funkcje pomocnicze) wykonywane w procesie testu: dekodowanie statusu, oczekiwanie z pidfd i bez, limity czasu, przekazywanie sygnałów, limity zasobów i pełny przebieg `runner_main` · tworzy: danaco-official · trwały: tak
- `test_shell_job_policy.py` — czekanie `danaco_shell_job` ograniczone jawnym sufitem oraz powtórzenie zadania (`rerun`) przechodzące tę samą walidację argumentów i ten sam `mcp_guard` co nowe wywołanie `danaco_shell` · tworzy: danaco-official · trwały: tak
- `test_shell_mcp.py` — serwer `danaco-shell-mcp`: `danaco_shell` i `danaco_shell_job` na rdzeniu `mcp_core`, proces stdio · tworzy: danaco-official · trwały: tak
- `test_shell_progress.py` — `danaco_shell` (PW-40): pola `progress_regex` i `notify`, procent w powiadomieniach postępu pierwszego planu, filtr powiadomienia o końcu zadania w tle, pola stanu zadania `progress_regex` i `notify`, odnośniki zadania w tle i pełnego wyjścia · tworzy: danaco-official · trwały: tak
- `test_shell_job_view.py` — `danaco_shell_job`: akcja `wait_any`, pole `progress_regex` i sufiks procentu w wierszu stanu, postęp oczekiwania, zasoby `danaco://job/{id}/…` i `danaco://jobs`, subskrypcja stanu zadania (start, koniec, STALL), odnośniki wyniku · tworzy: danaco-official · trwały: tak
- `test_tasks_mcp.py` — serwer `danaco-tasks-mcp`: kontrakt narzędzi, zgodność pól z `Task*`, tablica `tasks.md`, mirror w układzie Code CLI, filtry, widoki, stronicowanie, równoległość, proces stdio · tworzy: danaco-official · trwały: tak
- `test_tasks_progress.py` — pole `progress` w `danaco_task_create`: walidacja, wsad, kopia natywna (`metadata.progress`), pasek postępu w widokach list, board, tree, summary i w `tasks.md` (`DANACO_CODE_CLI_TOOLS_TASKS_PROGRESS_BAR`), odnośniki `danaco://task/<numer>` w wyniku · tworzy: danaco-official · trwały: tak
- `test_tasks_store.py` — magazyn zadań `tasks_store.py` i widoki `tasks_views.py` (bez rdzenia) · tworzy: danaco-official · trwały: tak
- `test_tasks_store_gaps.py` — luki testów `tasks_store` wskazane przez testy mutacyjne: zależności, wczytywanie stanu, tworzenie wsadu, walidacja pól, zmiana z kontrolą rewizji i odczyt z historią · tworzy: danaco-official · trwały: tak
- `test_web_http.py` — `web_http.py`: ochrona SSRF, przekierowania, pamięć podręczna, dekompresja, TLS (bez sieci) · tworzy: danaco-official · trwały: tak
- `test_web_mcp.py` — serwer `danaco-web-mcp`: schemat, wywołania na lokalnym serwerze HTTP, mapowanie błędów, `save_to`, stronicowanie, proces stdio · tworzy: danaco-official · trwały: tak
- `test_web_render.py` — `web_render.py`: dekodowanie, konwersja HTML na markdown i tekst, treść główna, sekcje, JSON, stronicowanie · tworzy: danaco-official · trwały: tak
- `test_web_tables.py` — `danaco_web_fetch`: `result_format=tables` i pole `table` (numer, nagłówek sekcji, `colspan`, ucięcie komórki, `main_only`, stronicowanie, `unchanged_since`), powiadomienia postępu pobrania i ponowień (`DANACO_CODE_CLI_TOOLS_WEB_PROGRESS_MIN_BYTES`) · tworzy: danaco-official · trwały: tak
- `fixtures/web/` — strony HTML próbne testu tabel (`tables.html`, `no-tables.html`) · tworzy: danaco-official · trwały: tak
- `fixtures/programs_tools_list.jsonl` — wzorzec `initialize` i `tools/list` serwera `danaco-programs-mcp` (wersja 4.1.0, narzędzia kategorii przykładowego katalogu) dla testu odnośników wyszukiwania · tworzy: danaco-official · trwały: tak
- `fixtures/symbols_module.py` — moduł próbny do widoku `syntax=symbols` narzędzia `danaco_read` (klasy, metody, funkcje) · tworzy: danaco-official · trwały: tak
- `fixtures/three_pages.pdf` — trzystronicowy PDF próbny do powiadomień postępu odczytu `danaco_read` · tworzy: danaco-official · trwały: tak
- `fixtures/web/tables.html` — strona HTML próbna z tabelami do `result_format=tables` narzędzia `danaco_web_fetch` · tworzy: danaco-official · trwały: tak
- `fixtures/web/no-tables.html` — strona HTML próbna bez tabel (`OK 0 tabel`) · tworzy: danaco-official · trwały: tak
- `web_fixtures.py` — strony próbne, lokalny serwer HTTP i klasa bazowa testów `danaco_web_fetch` · tworzy: danaco-official · trwały: tak
- `tools_list_snapshot.py` — zrzut odpowiedzi serwera (`initialize`, `ping`, `tools/list`, błędy protokołu) do porównania bajt w bajt przed i po zmianie · tworzy: danaco-official · trwały: tak
- `result_snapshot.py` — zrzut wyników 26 narzędzi stałych, bez narzędzi kategorii i maszyn wirtualnych (pierwszy blok `text`, `isError`, typy bloków `content`) i `tools/list` serwera agentów do porównania bajt w bajt; `--write` zapisuje zrzuty, bez opcji porównuje; `--results-dir` wskazuje katalog zrzutów · tworzy: danaco-official · trwały: tak
- `test_byte_identity.py` — tożsamość bajtowa wyników 26 narzędzi względem zrzutów z `snapshots/results/` (jeden podtest na przypadek `CASES`; pomijany, gdy brak katalogu zrzutów) · tworzy: danaco-official · trwały: tak
- `test_progress_notifications.py` — powiadomienia postępu `notifications/progress`: serwer `danaco-shell-mcp` po stdio (token tekstowy, liczbowy i obiektowy, brak `_meta`, wyłączenie, odstęp, `AFTER_MS`, wywołania równoległe, brak komunikatów po odpowiedzi) oraz moduł `mcp_notify` i integracja z `Server` w procesie testu · tworzy: danaco-official · trwały: tak
- `test_logging_notify.py` — dziennik serwera do klienta `notifications/message` i metoda `logging/setLevel`: zdolność `logging` w `initialize` (domyślnie i przy `off`, zgodność ze zrzutem `snapshots/initialize/`), odmowa w `danaco-files-mcp`, poziom `info`, wyłączenie, maskowanie (`danaco.guard`), zakończenie zadania w tle (`danaco.shell`), błąd `-32602` · tworzy: danaco-official · trwały: tak
- `snapshots/` — dane testowe (`fixtures/`), zrzuty wyników narzędzi (`results/`) dla `result_snapshot.py` i zrzuty odpowiedzi `initialize` (`initialize/`) · tworzy: danaco-official · trwały: tak
- `test_deploy.sh` — skrypt powłoki: kontrola `/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/danaco-mcp-deploy` na koncie próbnym (`--account-config`); uruchamia się bezpośrednio, nie przez pytest · tworzy: danaco-official · trwały: tak
- `result_snapshot.py` — zrzut tekstu wyników narzędzi wszystkich serwerów z `servers.tsv` (pierwszy blok `text`, `isError`, typy bloków `content`) do porównania bajt w bajt; `--write` zapisuje zrzuty, bez opcji porównuje · tworzy: danaco-official · trwały: tak
- `test_result_links.py` — bloki `resource_link` w wyniku: odnośniki rdzenia (nadwyżka, `save_to`), `ToolResult.links`, serwery krotkowe, zmienne `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS` i `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX`, kolejność bloków i zasada adresów `danaco://` · tworzy: danaco-official · trwały: tak
- `test_resources.py` — zasoby MCP (PW-04): zdolność `resources` i metody `resources/*` w każdym serwerze po stdio, zasób nadwyżki (odczyt, ucięcie do `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES`, maskowanie, ochrona ścieżek, `-32602` i `-32002`), zasoby `danaco://session/*` (odczyt z tego samego serwera, `files/`, `status`), dziennik odczytu, przełącznik `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES=0`, subskrypcje i powiadomienia (odstęp 500 ms, zamknięcie), obserwator mtime (zmiana w innym procesie w ≤3 s, brak wątku bez subskrypcji, brak pętli po odczycie) oraz `mcp_resources.is_registered` · tworzy: danaco-official · trwały: tak
- `test_prompts.py` — prompty i zasoby serwera `danaco-programs-mcp` (PW-10): `prompts/list` (skille przydziału i skille wspólne, nazwy `[a-zA-Z0-9_-]`, opisy do 250 znaków, kolejność, `DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS_MAX`), `prompts/get` (treść `SKILL.md`, argument `zadanie`, `-32602`, maskowanie, ucięcie), przełącznik `DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS=0`, zasoby `danaco://programs/*`, przeładowanie przydziału (`DANACO_CODE_CLI_TOOLS_PROGRAMS_ASSIGNMENT_RELOAD`, powiadomienia `list_changed`) i zgodność `tools/list` oraz `initialize` ze zrzutem `tools_list_snapshot.py` · tworzy: danaco-official · trwały: tak
- `test_programs_links.py` — odnośniki `resource_link` do skilli w wyniku `danaco_programs_search` (PW-11): adres `danaco://programs/skill/<nazwa>`, `name` i `description` odnośnika, kolejność wyniku, program bez skilla, pozycja spoza przydziału, `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS=0`, `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX`, `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES=0` (adres `file://`), `DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS=0`, błąd argumentów i stały `tools/list` względem `fixtures/programs_tools_list.jsonl` · tworzy: danaco-official · trwały: tak
- `test_byte_identity.py` — test tożsamości bajtowej: wynik każdego przypadku `CASES` z `result_snapshot.py` jest identyczny ze zrzutem (jeden podtest na przypadek; pomijany tylko bez katalogu zrzutów) · tworzy: danaco-official · trwały: tak
- `snapshots/` — dane testu tożsamości bajtowej: zrzuty wyników (`results/<serwer>/<narzędzie>-<nr>.txt` i `.json`) oraz dane próbne (`fixtures/`: pliki tekstowe, JSON, notatnik, obraz, plik z wartością do maskowania, strona HTML i drzewo `drzewo/`). Zawartość zarządzana przez `result_snapshot.py`. · tworzy: danaco-official · trwały: tak
- `fixtures/` — dane wejściowe testów · tworzy: danaco-official · trwały: tak
<!-- nazwy-ok:start -->
- `fixtures/*.json` — dane wejściowe parametryzowanych testów; plik `removed-permission-rules.json` zawiera reguły `permissions` usunięte z profili i jest wejściem testu `mcp_guard` · tworzy: danaco-official · trwały: tak
<!-- nazwy-ok:end -->
- `__pycache__/` — pamięć podręczna bajtkodu Pythona, wyłączona z repozytorium · tworzy: Python · trwały: nie

---

## 5. Przepływy danych

Przepływ testu zgodności README:

```
tools/list (3 poziomy)  ──┐
kod katalogu *.py       ──┤
ERROR_CODES             ──┼──► test_readme_contract.py
STATUS_LABELS           ──┤              │
code-cli-variables.json ──┘              ▼
                                   README.md (regiony)
```

- **Wejście:** odpowiedź `tools/list` każdego serwera z `servers.tsv` na poziomach schematu `basic`,
  `standard`, `full`; zmienne `DANACO_CODE_CLI_TOOLS_*` i `DANACO_CODE_CLI_TOOLS_*` czytane w kodzie;
  `mcp_core.ERROR_CODES`; `activity.STATUS_LABELS`; plik `readme_variables.tsv`
- **Wyjście testu:** zaliczenie albo niezgodność regionu, zmiennej, kodu błędu lub stanu z
  komunikatem o poleceniu odtworzenia
- **Wyjście generatora:** region parametrów każdego z 26 narzędzi i region zmiennych w pliku
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/README.md`

Pozostałe testy tworzą katalog tymczasowy, zapisują w nim dane próbne (sesje, pliki, dzienniki) i
usuwają go po zakończeniu.

---

## 6. Bezpieczeństwo

- **Zakres zapisu:** testy zapisują wyłącznie w katalogu tymczasowym; wyjątek stanowi
  `python3 /danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_readme_contract.py --write`,
  który zapisuje `/danaco-nexus/danaco-programs/agents/danaco-mcp/README.md`
- **Testy ochrony:** `test_mcp_guard.py`, `test_mcp_guard_policy.py`,
  `test_grep_protection_layers.py`, `test_files_read_safety.py`, `test_output_masking.py` i
  `test_guard_mask_independent.py` sprawdzają odrzucanie ścieżek chronionych (`..`, dowiązania, ścieżki względne), maskowanie
  poświadczeń w wynikach oraz zachowanie przy błędzie (fail-closed)
- **Dane wejściowe testów:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/fixtures/removed-permission-rules.json`
  zawiera reguły odmowy ścieżek i poleceń (`path_deny`, `command_deny`, `agent_launch_deny`) oraz
  reguły dozwolone (`command_allow`) usunięte z profili; plik nie zawiera poświadczeń
- **Środowisko procesów:** testy `test_server.py` i `test_agent_registry.py` sprawdzają, że
  środowisko serwerów i poleceń nie przenosi tokenów

---

## 7. Cykl życia

Nie dotyczy: katalog nie przechowuje stanu trwałego; każdy test tworzy własny katalog tymczasowy i
usuwa go po zakończeniu.

---

## 8. Eksploatacja i utrzymanie

Katalog roboczy poleceń: `/danaco-nexus/danaco-programs/agents/danaco-mcp` (pytest 9, Python
3.13).

Wszystkie testy:

```bash
cd /danaco-nexus/danaco-programs/agents/danaco-mcp
export PYTHONDONTWRITEBYTECODE=1
pytest -q -p no:cacheprovider tests
```

Test zgodności README:

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
cd "$R"
export PYTHONDONTWRITEBYTECODE=1
pytest -q -p no:cacheprovider \
  "$R/tests/test_readme_contract.py"
```

Odtworzenie regionów README po zmianie schematu narzędzia albo wykazu zmiennych (zapis w README):

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
python3 "$R/tests/test_readme_contract.py" --write
```

Wypisanie regionów README na standardowe wyjście bez zapisu:

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
cd "$R"
export PYTHONDONTWRITEBYTECODE=1 DANACO_CODE_CLI_README_DUMP=1
pytest -q -s -p no:cacheprovider -k dump \
  "$R/tests/test_readme_contract.py"
```

Pojedynczy plik testów (dowolny plik `test_*.py`):

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
cd "$R"
export PYTHONDONTWRITEBYTECODE=1
pytest -q -p no:cacheprovider "$R/tests/test_agents.py"
```

Test skryptu wdrożenia (uruchamiany bezpośrednio):

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
bash "$R/tests/test_deploy.sh"
```

Dodanie zmiennej sterującej w kodzie wymaga wpisu w wykazie
`/danaco-nexus/danaco-config/danaco-code-cli-config/variables/code-cli-variables.json` (typ, wartość
domyślna, dozwolone wartości, opis) i uruchomienia generatora README.

Testy działają w katalogu tymczasowym i same go usuwają.

Hooki trybów pracy, guardy i wykaz zmiennych Code CLI testy czytają z repozytorium konfiguracji, które
leży poza tym katalogiem. Jego korzeń wyznacza `mcp_environment.config_root()`: zmienna środowiska
`DANACO_CONFIG_ROOT`, a bez niej `/danaco-nexus/danaco-config`. Do przebiegu na innej gałęzi albo
kopii tego repozytorium służy `export DANACO_CONFIG_ROOT=<korzeń>` przed poleceniem pytest.

---

## 9. Elementy zależne

- **Administrator:** uruchamia testy przed wdrożeniem obszaru `/danaco-nexus/danaco-programs/agents/danaco-mcp`
- **Agenci zmieniający kod serwerów lub dokumentację README:** uruchamiają test zgodności README i
  generator README
- **README katalogu:** `/danaco-nexus/danaco-programs/agents/danaco-mcp/README.md` zawiera
  regiony odtwarzane przez generator

---

## 10. Diagnostyka i usuwanie awarii

### Znane niepowodzenia

Brak znanych niepowodzeń w testach tego katalogu.

### Objawy

- **Niezgodność regionu parametrów** — diagnoza: komunikat testu
  `test_parameter_lists_match_tools_list` wskazuje narzędzie; naprawa: generator README (rozdział „Eksploatacja i utrzymanie”)
- **Niezgodność zmiennych** — diagnoza: `test_variables_match_code` porównuje nazwy z kodu, z wykazu
  `code-cli-variables.json` i z README; naprawa: wpis w wykazie, potem generator README
- **Brak odpowiedzi `tools/list`** — diagnoza: komunikat testu zawiera końcówkę standardowego
  wyjścia błędów procesu serwera; naprawa: uruchomienie serwera ręcznie według rozdziału „Eksploatacja i utrzymanie” README
  katalogu

---

## 11. Weryfikacja i kryteria odbioru

- **Wszystkie testy:** polecenie z rozdziału „Eksploatacja i utrzymanie” · wynik oczekiwany: kod wyjścia `0` przy braku
  niepowodzeń i podsumowanie `N passed, M skipped`; stan bieżący: 1930 zaliczonych, 17 pominiętych,
  0 niezaliczonych (brak znanych niepowodzeń — rozdział „Diagnostyka i usuwanie awarii”)
- **Test zgodności README:** polecenie z rozdziału „Eksploatacja i utrzymanie” · wynik oczekiwany: kod wyjścia `0` i
  `11 passed, 1 skipped` (pominięty test wypisujący regiony)
- **Wypisanie regionów:** polecenie z rozdziału „Eksploatacja i utrzymanie” z `DANACO_CODE_CLI_README_DUMP=1` · wynik oczekiwany: kod
  wyjścia `0`, regiony 26 narzędzi stałych, regiony narzędzi serwerów maszyn wirtualnych i wykaz 155 zmiennych
- **Pojedynczy plik testów:** polecenie z rozdziału „Eksploatacja i utrzymanie” · wynik oczekiwany: kod wyjścia `0` i
  podsumowanie `N passed`
- **Wykaz plików:**
  `/usr/local/sbin/danaco-directory-check --no-report --scope /danaco-nexus/danaco-programs/agents/danaco-mcp`
  · wynik oczekiwany: `spoza wykazu 0`, `wpisy bez pliku 0`, `opisy niepełne 0`
- **Standard README:**
  `/usr/local/sbin/danaco-directory-check --scope /danaco-nexus/danaco-programs/agents/danaco-mcp --report PLIK`
  · wynik oczekiwany: sekcja „Opisy niezgodne ze standardem README” pliku `PLIK` nie zawiera ścieżki
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/README.md`

---

## 12. Rejestr zmian

Nie dotyczy: katalog nie jest odrębnym elementem z rejestrem zmian, a historię zmian prowadzi
repozytorium git. Katalog został przeniesiony z repozytorium danaco-config (ostatni stan tam:
`49d47f23`); historia została zachowana przez `git subtree`.

---

## Cel

Katalog zawiera testy serwerów MCP narzędzi Danaco, test zgodności README z kodem, zrzuty wyników do
porównania bajt w bajt i dane testowe. Testy czytają hooki, guardy i wykaz zmiennych z repozytorium
konfiguracji wskazanego przez `DANACO_CONFIG_ROOT`.

## Kto korzysta

Administrator uruchamia testy przed wdrożeniem, a agenci zmieniający kod serwerów lub dokumentację
uruchamiają test zgodności README i generator regionów README.

## Wykaz

Pełny wykaz stoi w rozdziale „Struktura zawartości”; skrót według grup:

- `test_*.py` — testy pytest serwerów, rdzenia, ochrony ścieżek, agentów w tle i zgodności README · tworzy: danaco-official · trwały: tak
- `test_deploy.sh` — test skryptu wdrożenia na koncie próbnym, uruchamiany bezpośrednio · tworzy: danaco-official · trwały: tak
- `module_loader.py`, `web_fixtures.py`, `tools_list_snapshot.py`, `result_snapshot.py` — moduły pomocnicze testów i zrzutów · tworzy: danaco-official · trwały: tak
- `fixtures/` — dane wejściowe testów · tworzy: danaco-official · trwały: tak
- `snapshots/` — zrzuty wyników narzędzi i dane testu tożsamości bajtowej; własny opis w `snapshots/README.md` · tworzy: danaco-official · trwały: tak
- `README.md` — ten opis · tworzy: danaco-official · trwały: tak

## Sprzątanie

Testy działają w katalogu tymczasowym i same go usuwają; wyniki pytest zapisuje się w `$TMPDIR`. Przy
`PYTHONDONTWRITEBYTECODE=1` i `-p no:cacheprovider` nie powstają `__pycache__` ani `.pytest_cache`;
powstałe usuwa się przez `rm -rf` z pełną ścieżką. Nowy plik dopisuje się do wykazu w rozdziale „Struktura zawartości”.

---

*Koniec dokumentu. Testy serwerów MCP — testy narzędzi Danaco, 2026-11-03.*

---
*Autoryzował: oczekuje na zatwierdzenie Danaco Official.*
*© 2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone — Dariusz Naharnowicz.*
*Warunki korzystania: `/danaco-nexus/danaco-services/LICENSE.md`. Kontakt: support@danaco-group.pl*
