# danaco-mcp-programs-config — serwery MCP narzędzi Danaco

## Cel
Katalog `/danaco-nexus/danaco-config/danaco-mcp-programs-config` zawiera 6 serwerów MCP (stdio, JSON-RPC 2.0, tylko biblioteka standardowa Pythona) z 25 narzędziami: 15 własnych narzędzi plikowych, powłoki, sieci, zadań i raportu oraz 5 narzędzi programów i 5 narzędzi agentów w tle. Serwery trafiają do sesji wyłącznie z pliku uruchomienia profilu (`launch.json`, sekcja `mcp_servers`).

| Serwer | Plik | Narzędzia | Liczba |
|---|---|---|---|
| `danaco-programs-mcp` | `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-programs-mcp.py` | `danaco_programs_search`, `danaco_programs_catalog`, `danaco_programs_describe`, `danaco_programs_run`, `danaco_vm_catalog` | 5 |
| `danaco-agents-mcp` | `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-agents-mcp.py` | `danaco_agent_start`, `danaco_agent_result`, `danaco_agent_send`, `danaco_agent_stop`, `danaco_agent_list` | 5 |
| `danaco-files-mcp` | `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-files-mcp.py` | `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_stat`, `danaco_write`, `danaco_edit`, `danaco_notebook_edit` | 7 |
| `danaco-shell-mcp` | `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-shell-mcp.py` | `danaco_shell`, `danaco_shell_job` | 2 |
| `danaco-web-mcp` | `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-web-mcp.py` | `danaco_web_fetch` | 1 |
| `danaco-tasks-mcp` | `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-tasks-mcp.py` | `danaco_task_create`, `danaco_task_get`, `danaco_task_list`, `danaco_task_update`, `danaco_report` | 5 |

Narzędzia wyszukiwania w sieci (`danaco_web_search`) nie ma w żadnym serwerze; backend wyszukiwania nie został wybrany.

Pełna nazwa narzędzia w sesji ma postać `mcp__<serwer>__<narzędzie>`; przykład: `mcp__danaco-files-mcp__danaco_read`.

## Konwencje narzędzi
- Nazwa narzędzia ma prefiks `danaco_`; pełna nazwa `mcp__<serwer>__<narzędzie>` zawiera wyłącznie znaki `[a-zA-Z0-9_-]` i ma najwyżej 64 znaki.
- Nazwy parametrów są w snake_case, z wyjątkiem pól zgodnych z nazwami narzędzi wbudowanych: `taskId`, `blockedBy`, `activeForm`, `addBlockedBy`, `removeBlockedBy`, `addBlocks`, `removeBlocks` (narzędzia `danaco_task_*`) oraz `-A`, `-B`, `-C`, `-i`, `-n` (`danaco_grep`).
- Opis narzędzia: pierwsze zdanie do 160 znaków, całość do 2000 znaków, sekcja `# Instrukcje`, zakazy `NIE`/`NIGDY`, przykłady; nazwy innych narzędzi wstawia serwer z tabeli `TOOL_NAMES`.
- Schemat wejścia: `additionalProperties: false`, opis każdego pola pełnym zdaniem z wartością domyślną. Pola nie-skalarne (`type: array` albo `type: object`: `ranges`, `edits`, `paths`, `tags`, `headers`) mają opis z wartością domyślną, a ich ścieżki plikowe pozostają na wierzchu wejścia, bo hooki czytają tylko pola napisowe i listy napisów. Serwery `danaco-programs-mcp` i `danaco-agents-mcp` mają pola nie-skalarne wyłącznie `files` i `write_scope`.
- Serwer odrzuca pola spoza schematu i wartości spoza zakresu komunikatem `Błąd argumentów: …` (`isError: true`); liczby i wartości logiczne podane napisem przyjmuje.
- Każde narzędzie ma `title` i `annotations` (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`).
- Domyślnie (`DCC_TOOLS_CORE_STRUCTURED_OUTPUT=0`) odpowiedź nie ma `structuredContent`, a `tools/list` nie ma `outputSchema`; model dostaje wyłącznie tekst. Wartość `1` dodaje `structuredContent` i `outputSchema`. Pełna koperta wyniku trafia zawsze do dziennika `structured.jsonl` (rozdział „Katalog wyników”).

### Poziomy schematu
Zmienna `DCC_TOOLS_CORE_SCHEMA_LEVEL` (domyślnie `standard`) wybiera pola widoczne w `tools/list` dla serwerów `danaco-files-mcp`, `danaco-shell-mcp`, `danaco-web-mcp` i `danaco-tasks-mcp`. Serwery `danaco-programs-mcp` i `danaco-agents-mcp` mają stały schemat, więc w ich tabelach kolumna „Poziom” ma wartość `wszystkie`.

| Poziom | Zawartość schematu |
|---|---|
| `basic` | pola własne narzędzia oznaczone poziomem `basic` oraz `verbosity` |
| `standard` (domyślny) | `basic` oraz pola `fields`, `format`, `unchanged_since`, `cursor`, `save_to` (według macierzy narzędzia) i pola własne oznaczone `standard` |
| `full` | `standard` oraz pola `meta`, `budget_tokens`, `note` i pola własne oznaczone `full` |

Pole spoza widocznego poziomu jest odrzucane komunikatem, który podaje poziom, na którym pole jest dostępne. Opisy pól wspólnych mają najwyżej 80 znaków (`DCC_TOOLS_CORE_SCHEMA_COMPACT=1`). Przy kolizji z polem własnym `format` (`danaco_web_fetch`) pole wspólne nazywa się `result_format`.

### Pola wspólne
Rdzeń dokłada do narzędzi własnych pola wspólne według macierzy `COMMON_MATRIX` (`/danaco-nexus/danaco-config/danaco-mcp-programs-config/mcp_core.py`):

| Pole | Narzędzia | Poziom |
|---|---|---|
| `verbosity` | wszystkie narzędzia własne | `basic` |
| `fields` | `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_stat`, `danaco_shell`, `danaco_shell_job`, `danaco_web_fetch`, `danaco_task_get`, `danaco_task_list`, `danaco_report` | `standard` |
| `format` | wszystkie poza `danaco_write` i `danaco_edit` | `standard` |
| `meta` | wszystkie narzędzia własne | `full` |
| `budget_tokens` | `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_shell`, `danaco_shell_job`, `danaco_web_fetch`, `danaco_notebook_edit`, `danaco_task_list`, `danaco_report` | `full` |
| `unchanged_since` | `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_web_fetch`, `danaco_notebook_edit`, `danaco_task_get`, `danaco_task_list`, `danaco_stat` | `standard` |
| `cursor` | `danaco_glob`, `danaco_grep`, `danaco_shell_job`, `danaco_report`, `danaco_task_list` | `standard` |
| `save_to` | `danaco_glob`, `danaco_grep`, `danaco_read`, `danaco_notebook_edit`, `danaco_shell`, `danaco_shell_job`, `danaco_web_fetch`, `danaco_task_list`, `danaco_edit`, `danaco_report` | `standard` |
| `note` | `danaco_write`, `danaco_edit`, `danaco_notebook_edit`, `danaco_shell`, `danaco_task_create`, `danaco_task_update` | `full` |

Pełny zestaw pól każdego narzędzia opisuje jego tabela parametrów.

## Tabele parametrów
Tabele parametrów 25 narzędzi są generowane z odpowiedzi `tools/list` i porównywane z kodem testem `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_readme_contract.py` (rozdział „Testy”). Kolumny: parametr, typ (`enum` podaje dozwolone wartości, `…` zakres liczbowy, `≤N zn.` największą długość napisu, `≤N` największą liczbę elementów tablicy), czy parametr jest wymagany, wartość domyślna (`brak` oznacza brak wartości, a wartość opisana słowami jest zachowaniem przy pominięciu pola), poziom schematu (`basic`, `standard`, `full` albo `wszystkie`) i opis.

### Serwer `danaco-programs-mcp`
Programy katalogu `/danaco-nexus/danaco-programs/catalog` są udostępniane modelom wyłącznie jako narzędzia tego serwera. Na danaco-nexus serwer czyta katalog i liczy lokalnie. Na pozostałych serwerach kopiuje katalog z nexusa, a `danaco_programs_run` wykonuje zadanie na nexusie przez `ssh danaco-nexus` w katalogu `/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>` (podkatalogi `input` i `output`; w poleceniu `$INPUT_DIR` i `$OUTPUT_DIR`).

#### `danaco_programs_search`
Wyszukuje programy i skille katalogu według zadania, tematu albo nazwy; obejmuje wyłącznie programy z przydziału profilu.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `query` | `string ≤200 zn.` | tak | brak | wszystkie | Słowa kluczowe zadania, tematu albo nazwy po polsku lub angielsku. |
| `category` | `enum 3d/ai/audio/code/danaco/data/devops/diagnostics/documents/graphics/images/mobile/security/tests/video/web` | nie | wszystkie kategorie przydziału profilu | wszystkie | Kategoria katalogu, do której należy zawęzić wynik. |
| `kind` | `enum all/programs/skills` | nie | all | wszystkie | Rodzaj wyników: wszystkie, tylko programy albo tylko skille. |
| `limit` | `integer 1…60` | nie | 15 | wszystkie | Najwyższa liczba pozycji wyniku. |

#### `danaco_programs_catalog`
Bez pola `category` zwraca wykaz kategorii, z polem `category` wszystkie programy kategorii.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `category` | `enum 3d/ai/audio/code/danaco/data/devops/diagnostics/documents/graphics/images/mobile/security/tests/video/web` | nie | brak; wtedy narzędzie zwraca wykaz kategorii | wszystkie | Kategoria do otwarcia. |

#### `danaco_programs_describe`
Zwraca kartę programu i jego skill (`SKILL.md`).

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `name` | `string ≤120 zn.` | tak | brak | wszystkie | Dokładna nazwa programu, wrappera albo skilla z wyniku wyszukiwania albo katalogu. |
| `include_skill` | `boolean` | nie | true; wartość false wystarcza, gdy skill wspólny został odczytany wcześniej w tej sesji | wszystkie | Czy dołączyć treść SKILL.md. |

#### `danaco_programs_run`
Wykonuje polecenie bash z programami katalogu na danaco-nexus. Wynik tekstowy ma postać: wiersz `Zadanie <identyfikator> na danaco-nexus (lokalnie|zdalnie): kod wyjścia <n>, czas <s> s.`, sekcje `--- stdout ---` i `--- stderr ---` po najwyżej 4000 znaków oraz wiersz `Wyniki: <liczba> plików, <MB> MB w <results_dir>` z wykazem plików; całość wyjścia leży w plikach `output-stdout.txt` i `output-stderr.txt` w `results_dir`. Polecenie z programem spoza przydziału zwraca komunikat `Polecenie używa programów spoza przydziału tego profilu: …` bez uruchomienia. Przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1` odpowiedź ma także `structuredContent` z polami `type` (`success`: kod 0 i pobrane wyniki; `timeout`: kod 124; `blocked`: program spoza przydziału; `error`: pozostałe przypadki), `message`, `exitCode`, `durationMs`, `bytes`, `truncated`, `stdoutPath`, `stderrPath`, `resultsDir`, `files`, `job`.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `command` | `string ≤20000 zn.` | tak | brak | wszystkie | Polecenie bash wykonywane w $OUTPUT_DIR; pliki wejściowe są w $INPUT_DIR. |
| `files` | `array[string] ≤100` | nie | brak plików | wszystkie | Ścieżki plików albo katalogów wysyłanych do $INPUT_DIR. |
| `results_dir` | `string ≤4096 zn.` | nie | nexus-results/<zadanie> w bieżącym katalogu roboczym | wszystkie | Katalog, do którego wraca zawartość $OUTPUT_DIR. |
| `timeout_s` | `integer 10…86400` | nie | 3600 | wszystkie | Limit czasu polecenia w sekundach. |
| `keep_job` | `boolean` | nie | false | wszystkie | Czy zostawić katalog zadania na danaco-nexus po pobraniu wyników. |

#### `danaco_vm_catalog`
Bez pola `pool` zwraca wykaz maszyn wirtualnych, z polem `pool` szczegóły puli i skill maszyny. Narzędzie nie podlega przydziałowi programów; pole `pool` przyjmuje też wspólną nazwę pul `design-studio`.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `pool` | `enum windows/android/linux/design-studio-graphics/design-studio-3d/design-studio-video/design-studio` | nie | brak; wtedy narzędzie zwraca wykaz wszystkich maszyn | wszystkie | Pula maszyn albo wspólna nazwa pul do szczegółowego opisu. |
| `include_skill` | `boolean` | nie | true. Działa tylko z polem pool | wszystkie | Czy dołączyć skill maszyny. |

#### Ujawnianie katalogu w trzech etapach
| Etap | Źródło | Limit |
|---|---|---|
| 1 | instrukcja serwera: kategorie z liczbą programów | 500 znaków opisu na kategorię |
| 2 | `danaco_programs_catalog` z `category`: programy kategorii | 250 znaków na program |
| 3 | `danaco_programs_describe`: karta programu i skill | 1500 znaków opisu; skill w całości do granicy wyniku |

Opis serwera (instrukcja i opisy narzędzi) mieści się w 40000 znaków (`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH`).

#### Układ katalogu programów
`/danaco-nexus/danaco-programs/catalog/registry/<kategoria>.json` (klucz `tools`; pola wpisu: `command`, `category`, `purpose`, `when_to_use`, `skill`, `skill_optional`, `aliases`, `short_description`, `detailed_description`, `path`, `version`, `verified`), `/danaco-nexus/danaco-programs/catalog/skills/<nazwa>/SKILL.md`, `categories.json`, `aliases.json`, `vms.json`. Wykaz maszyn `vms.json` ma klucze `command`, `common_skill`, `queue`, `groups`, `vms`; pola pul: `system`, `description`, `slots`, `profiles`, `skill`, `wrapper`, `kind`, `resources`, `limits`, `role_limits`, `permissions`, `template`.

#### Przydział programów
Serwer filtruje katalog według przydziału profilu. Plik przydziału składa `danaco-code-cli` z sekcji `programs` pliku `tools.json` profilu i podaje w zmiennej `DANACO_ASSIGNMENT`:

```json
{"categories": ["devops", "security"], "programs": ["ffmpeg9"], "all": false}
```

| Pole | Znaczenie |
|---|---|
| `categories` | całe kategorie katalogu; wielkość liter i znaki diakrytyczne bez znaczenia |
| `programs` | pojedyncze polecenia katalogu, dodawane do kategorii |
| `all` | `true`: cały katalog, listy są pomijane |

Zasady:
- brak zmiennej albo pusta wartość: pełny katalog;
- zmienna wskazuje plik nieczytelny albo niepoprawny: katalog pusty i ostrzeżenie w instrukcji serwera;
- `danaco_programs_catalog`, `danaco_programs_search`, `danaco_programs_describe` i instrukcja serwera pokazują wyłącznie programy z przydziału oraz ich skille; skille wspólne (bez programu) zostają widoczne;
- `danaco_programs_run` odmawia polecenia (wynik `type: blocked`), w którym któreś słowo (po odcięciu ścieżki) jest nazwą programu katalogu spoza przydziału; wrappery z `aliases` podlegają przydziałowi pozycji głównej; to kontrola komunikatu, a granicę stanowi ścieżka poleceń profilu.

#### Środowisko serwera i poleceń
Serwer uruchamia się ponownie z samymi zmiennymi z listy dozwolonej (`/danaco-nexus/danaco-config/danaco-mcp-programs-config/mcp_environment.py`; `CLAUDE_CODE_MCP_ALLOWLIST_ENV=0` zostaje, filtr działa w serwerze), a polecenia `danaco_programs_run` dziedziczą wyłącznie zestaw systemowy. Zmienne niosące poświadczenia (`TOKEN`, `SECRET`, `PASSWORD`, `API_KEY`, `AUTH` w nazwie) nie przechodzą nigdy, w tym `CLAUDE_CODE_MESSAGING_TOKEN`. Wyjątek dotyczy rodziny zmiennych sterujących narzędzi własnych (`DCC_TOOLS_…`, `DANACO_CODE_CLI_TOOLS_…`): fragment blokuje zmienną wyłącznie jako cały człon nazwy rozdzielony `_` (`…_API_KEY`, `…_TOKEN`, `…_PASSWORD`), więc nazwy z liczbą mnogą (`DCC_TOOLS_CORE_BUDGET_TOKENS`) przechodzą; nazwy spoza rodziny (na przykład `DANACO_PASSWORD`, `GITHUB_TOKEN`) podlegają dopasowaniu podciągu.

### Serwer `danaco-agents-mcp`
Agent w tle to osobny proces Danaco Code CLI uruchamiany przez bramę API; konto modelu wybiera brama. Lista modeli w polu `model` pochodzi z konfiguracji agentów (`/danaco-nexus/danaco-config/danaco-server-config/hooks/work-mode/agents.json` oraz zmienna konta `DCC_BACKGROUND_AGENTS_ALLOWED_MODELS`); serwer przyjmuje nazwę krótką albo pełny identyfikator.

#### `danaco_agent_start`
Uruchamia agenta w tle; agent nie widzi rozmowy, więc `task` jest pełnym zleceniem.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `task` | `string ≤100000 zn.` | tak | brak | wszystkie | Pełne zadanie: cel, zakres, zakazy, ścieżki bezwzględne i oczekiwany wynik. |
| `description` | `string ≤120 zn.` | nie | początek zadania | wszystkie | Krótki opis celu do wykazu agentów. |
| `type` | `enum ogolny/orkiestrator/planowanie/rozpoznanie/weryfikator/wykonawca` | nie | typ z roli, bez roli typ domyślny konta | wszystkie | Typ agenta i jego uprawnienia. |
| `role` | `enum researcher/executor/controller/debugger` | nie | brak roli | wszystkie | Rola w zespole z własnymi wartościami domyślnymi. |
| `model` | `string ≤200 zn.` | nie | model domyślny konta albo typu | wszystkie | Model agenta: nazwa krótka albo pełny identyfikator z listy dozwolonej (sonnet-5-5, opus-5-5, opus-4-8). |
| `effort` | `enum low/medium/high/xhigh/max` | nie | wartość z roli albo profilu | wszystkie | Wysiłek modelu. |
| `directory` | `string ≤4096 zn.` | nie | katalog tej sesji | wszystkie | Katalog roboczy agenta jako ścieżka bezwzględna. |
| `max_turns` | `integer 0…1000` | nie | 0, czyli wartość z roli albo brak limitu | wszystkie | Limit tur jednego uruchomienia. |
| `budget_usd` | `number 0…1000.0` | nie | 0, czyli wartość z roli | wszystkie | Budżet w USD łącznie ze wznowieniami; po przekroczeniu agent zostaje zatrzymany. |
| `write_scope` | `array[string] ≤10` | nie | zakres z roli albo konta | wszystkie | Jedyne katalogi zapisu agenta, rozłączne z zakresami pracujących agentów. |
| `worktree` | `boolean` | nie | wartość z roli (executor: true) | wszystkie | Czy agent dostaje własny git worktree na osobnej gałęzi. |

#### `danaco_agent_result`
Zwraca stan i wynik agenta. Stany: `starting`, `working`, `ready`, `finished`, `error`, `stopped`. Wynik jest skracany do 40 wierszy i 4000 znaków, `full=true` zwraca najwyżej 10000 znaków; całość leży w `wynik.txt` w katalogu agenta. Przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1` odpowiedź ma także `structuredContent` z polami `number`, `state`, `type`, `model`, `description`, `duration`, `costUsd`, `resultPath`, `message`.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `number` | `integer 1…` | tak | brak | wszystkie | Numer agenta w tej sesji z wyniku uruchomienia albo wykazu agentów. |
| `wait_s` | `integer 0…1800` | nie | 0 | wszystkie | Najdłuższy czas oczekiwania na koniec bieżącej tury agenta w sekundach. |
| `full` | `boolean` | nie | false, czyli wynik skrócony | wszystkie | Czy zwrócić wynik do granicy odpowiedzi narzędzia. |

#### `danaco_agent_send`
Przesyła wiadomość agentowi: działający dostaje ją przy najbliższym kroku, zakończony zostaje wznowiony.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `number` | `integer 1…` | tak | brak | wszystkie | Numer agenta w tej sesji z wyniku uruchomienia albo wykazu agentów. |
| `text` | `string ≤50000 zn.` | tak | brak | wszystkie | Treść wiadomości dla agenta. |

#### `danaco_agent_stop`
Kończy proces agenta i zachowuje jego sesję do wznowienia.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `number` | `integer 1…` | tak | brak | wszystkie | Numer agenta w tej sesji z wyniku uruchomienia albo wykazu agentów. |

#### `danaco_agent_list`
Zwraca wykaz agentów uruchomionych przez tę sesję: numer, stan, cel, typ, model, czas, koszt i plik wyniku.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `state` | `enum all/working/finished/failed/stopped` | nie | all | wszystkie | Filtr stanu agentów. |

#### Limity agentów
- na sesję: `DCC_BACKGROUND_AGENTS_RUNNING_LIMIT` (`limit_jednoczesnych` z `agents.json`);
- łącznie na serwerze: 1000 agentów pracujących we wszystkich sesjach i kontach (`TOTAL_LIMIT` w `/danaco-nexus/danaco-config/danaco-mcp-programs-config/agent_registry.py`); 1001. agent jest odrzucany także przy wznowieniu zakończonego agenta;
- głębokość 1: agent w tle nie uruchamia kolejnych agentów w tle (zmienna `DANACO_SUBAGENT=1` albo sesja zapisana w rejestrze jako agent).

#### Rejestr agentów i dane podglądu
Rejestr agentów leży w `/<serwer>/danaco-cache/system/background-agents/` (katalog 1777 zakłada wpis tmpfiles): jeden plik `<konto>.<sesja>.<numer>.json` na agenta (stan, cel, zużycie, `parent_session`, rola `background`; bez treści zadania i bez tokenów), plik `.lock` (rezerwacja miejsca w pułapie łącznym) i `preview.json`.

Dane podglądu dla aplikacji desktop zapisuje plik `preview.json` (0640, grupa `danaco-official`), wyłącznie usługa `danaco-agents-preview` (`python3 /danaco-nexus/danaco-config/danaco-mcp-programs-config/agent_registry.py publish`, odświeżanie co 2 s; `publish --once` zapisuje jednorazowo, `agent_registry.py preview` wypisuje dane bez zapisu). Usługa działa pod kontem usługowym z grupą `danaco-agents-users-access`, scala wpisy rejestru z widokiem sesji bramy API (`/run/danaco-api-gateway/sessions.json`) i dopisuje konto z puli oraz liczniki żądań i tokenów; serwery MCP działają pod kontem sesji, nie mają tej grupy i nie czytają danych bramy. Struktura: `schema_version`, `generated_at`, `total_limit`, `totals{running,agents,cost_usd}`, `sessions[]{session,account,role,profile,gateway,agents[]{number,agent_id,type,team_role,model,goal,state,started_at,ended_at,last_step,model_account,usage{cost_usd,turns,input_tokens,output_tokens,cache_read_tokens,cache_write_tokens},gateway{pool_account,model,requests,errors,input_tokens,output_tokens,cache_read_tokens,cache_write_tokens,first_seen,last_seen,last_status}}}`; sekcja `gateway` ma wartość `null` bez odczytu widoku bramy.

### Serwer `danaco-files-mcp`
Narzędzia plikowe z ochroną ścieżek (`mcp_guard.check_path`), odczytem rejestrowanym dla kontroli zmian (`stale`) i zapisem atomowym. `danaco_read` obsługuje obrazy (blok `image` albo opis, `DCC_TOOLS_FILES_READ_IMAGE_MODE`) i PDF (tekst albo obrazy stron).

#### `danaco_read`
Czyta plik tekstowy, obraz, PDF lub notatnik i zwraca treść; odczyt jest rejestrowany dla kontroli zmian.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `file_path` | `string` | nie | brak; wymagana, gdy nie podano paths | basic | Ścieżka bezwzględna pliku do odczytu. |
| `offset` | `integer 0…` | nie | 1 | basic | Numer pierwszego wiersza (od 1). |
| `limit` | `integer 1…` | nie | 2000 | basic | Liczba wierszy. |
| `pages` | `string` | nie | pierwsze 20 stron | standard | Strony PDF, np. 3, 1-5 albo 2,5-7. |
| `ranges` | `array[array]` | nie | brak | standard | Pary [od, do] numerów wierszy do odczytu. |
| `tail` | `integer 1…` | nie | brak | standard | Liczba ostatnich wierszy. |
| `around` | `object` | nie | brak | standard | Okolice trafień: {pattern: wyrażenie, context: liczba wierszy}. |
| `paths` | `array[string]` | nie | brak | standard | Dodatkowe pliki odczytywane w tym wywołaniu (do 20 łącznie). |
| `syntax` | `enum outline` | nie | brak | standard | Wartość outline zwraca zarys pliku zamiast treści. |
| `symbol` | `string` | nie | brak | standard | Nazwa funkcji lub klasy do odczytu, np. Klasa.metoda. |
| `header_only` | `boolean` | nie | false | standard | Zwraca tylko rozmiar, skrót, EOL i liczbę wierszy. |
| `numbers` | `boolean` | nie | true | standard | Numeruje wiersze. |
| `max_chars` | `integer 200…10000` | nie | 10000 | standard | Limit znaków odpowiedzi (do 10000). |
| `max_columns` | `integer 20…` | nie | 4000 | full | Maksymalna długość wiersza. |
| `outline_first` | `boolean` | nie | false | standard | Duży plik bez zakresu zwraca zarys. |
| `json_path` | `string` | nie | brak | standard | Ścieżka w JSON, np. a.b[0].c. |
| `json_depth` | `integer 0…20` | nie | brak | standard | Głębokość podglądu JSON. |
| `diff_since` | `string` | nie | brak | standard | Początek sha256 poprzedniego odczytu albo last. |
| `known` | `object` | nie | brak | standard | Znane skróty plików {ścieżka: początek sha256}. |
| `pdf_mode` | `enum text/image` | nie | text | standard | Tryb PDF: text albo image. |
| `encoding` | `string` | nie | wykrywane automatycznie | full | Kodowanie pliku, np. cp1250. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `budget_tokens` | `integer 0…` | nie | 0 | full | Przybliżony pułap tokenów odpowiedzi; 0 wyłącza. |
| `unchanged_since` | `string` | nie | brak | standard | Etag poprzedniego wyniku; zgodny daje odpowiedź bez treści. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |

#### `danaco_glob`
Wyszukuje pliki i katalogi po wzorcu glob i zwraca ścieżki posortowane (domyślnie od najnowszych).

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `pattern` | `string` | tak | brak | basic | Wzorzec glob, np. *.py albo ** dla podkatalogów. |
| `path` | `string` | nie | bieżący katalog | basic | Katalog startowy. |
| `sort` | `enum mtime/name/size` | nie | mtime | standard | Klucz sortowania. |
| `order` | `enum asc/desc` | nie | desc dla mtime i size, asc dla name | standard | Kierunek sortowania. |
| `limit` | `integer 1…` | nie | 1000 | standard | Maksymalna liczba wpisów. |
| `offset` | `integer 0…` | nie | 0 | standard | Liczba pominiętych wpisów. |
| `type` | `enum f/d/l` | nie | f | standard | Typ wpisu: f plik, d katalog, l dowiązanie. |
| `max_depth` | `integer 0…` | nie | 0 | standard | Maksymalna głębokość (0 bez limitu). |
| `newer_than` | `string` | nie | brak | standard | Tylko nowsze: data ISO, 2h, 7d lub plik wzorcowy. |
| `older_than` | `string` | nie | brak | standard | Tylko starsze: data ISO, 2h, 7d lub plik wzorcowy. |
| `include_hidden` | `boolean` | nie | false | standard | Uwzględnia wpisy ukryte (z kropką). |
| `respect_gitignore` | `boolean` | nie | false | standard | Pomija pliki z .gitignore (tylko pliki). |
| `exclude` | `array[string]` | nie | brak | standard | Wzorce wykluczeń w stylu gitignore. |
| `count_only` | `boolean` | nie | false | standard | Zwraca samą liczbę wpisów. |
| `group_by` | `enum dir/ext/none` | nie | brak | standard | Liczniki zamiast listy: dir, ext albo none (lista). |
| `group_depth` | `integer 1…20` | nie | 1 | standard | Głębokość grupowania katalogów. |
| `columns` | `array[string]` | nie | same ścieżki | standard | Dodatkowe kolumny: size, mtime, mode, type, lines. |
| `path_style` | `enum absolute/relative/factored` | nie | absolute | standard | Postać ścieżek. |
| `view` | `enum list/tree` | nie | list | standard | Widok: list albo tree (drzewo z licznikami). |
| `exclude_preset` | `array[string]` | nie | vcs | standard | Zestawy wykluczeń: vcs, deps, build, cache. |
| `min_size` | `string` | nie | brak | full | Najmniejszy rozmiar, np. 10k. |
| `max_size` | `string` | nie | brak | full | Największy rozmiar, np. 2M. |
| `name_regex` | `string` | nie | brak | full | Wyrażenie regularne nazwy pliku. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `budget_tokens` | `integer 0…` | nie | 0 | full | Przybliżony pułap tokenów odpowiedzi; 0 wyłącza. |
| `unchanged_since` | `string` | nie | brak | standard | Etag poprzedniego wyniku; zgodny daje odpowiedź bez treści. |
| `cursor` | `string` | nie | pierwsza strona | standard | Kursor następnej strony z poprzedniej odpowiedzi. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |

#### `danaco_grep`
Przeszukuje treść plików wyrażeniem regularnym (ripgrep) i zwraca pliki, liczby albo dopasowane wiersze.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `pattern` | `string` | tak | brak | basic | Wyrażenie regularne do znalezienia. |
| `path` | `string` | nie | bieżący katalog | basic | Plik lub katalog do przeszukania. |
| `glob` | `string` | nie | brak | basic | Filtr nazw plików, np. *.py. |
| `type` | `string` | nie | brak | basic | Typ plików rg, np. py, js, md. |
| `output_mode` | `enum content/files_with_matches/count` | nie | files_with_matches | basic | Postać wyniku. |
| `-A` | `integer 0…` | nie | 0 | basic | Wiersze kontekstu po trafieniu. |
| `-B` | `integer 0…` | nie | 0 | basic | Wiersze kontekstu przed trafieniem. |
| `-C` | `integer 0…` | nie | 0 | basic | Wiersze kontekstu wokół trafienia. |
| `-i` | `boolean` | nie | false | basic | Ignoruje wielkość liter. |
| `-n` | `boolean` | nie | true | basic | Numeruje wiersze w output_mode=content. |
| `multiline` | `boolean` | nie | false | basic | Dopasowanie przez granice wierszy. |
| `head_limit` | `integer 0…` | nie | 1000 | basic | Maksymalna liczba wierszy wyniku (0 bez limitu). |
| `offset` | `integer 0…` | nie | 0 | basic | Liczba pominiętych wierszy wyniku. |
| `fixed_strings` | `boolean` | nie | false | standard | Wzorzec jako tekst dosłowny. |
| `sort` | `enum path/mtime` | nie | kolejność rg | standard | Kolejność plików: path albo mtime. |
| `max_columns` | `integer 20…` | nie | 500 | standard | Maksymalna długość wiersza wyniku. |
| `max_count_per_file` | `integer 0…` | nie | bez limitu | standard | Maksymalna liczba trafień w pliku. |
| `files_without_match` | `boolean` | nie | false | standard | Zwraca pliki bez trafień. |
| `adaptive` | `boolean` | nie | false | standard | Przy wielu trafieniach zwraca liczniki zamiast treści. |
| `count_by` | `enum file/dir/ext` | nie | brak | standard | Liczniki grupowane: file, dir albo ext. |
| `dedupe_lines` | `boolean` | nie | false | standard | Zwija identyczne wiersze z liczbą wystąpień. |
| `only_matching` | `boolean` | nie | false | standard | Zwraca tylko dopasowane fragmenty. |
| `trim` | `boolean` | nie | false | standard | Usuwa białe znaki z początku i końca wierszy. |
| `enclosing` | `boolean` | nie | false | standard | Dodaje nazwę obejmującej funkcji lub klasy Pythona. |
| `replace` | `string` | nie | brak | full | Podgląd zamiany ($1 grupy), bez zapisu. |
| `paths` | `array[string]` | nie | brak | standard | Lista plików do przeszukania zamiast path. |
| `threads` | `integer 0…` | nie | 0 | full | Liczba wątków rg (0 automatycznie). |
| `max_filesize` | `string` | nie | 10M | full | Największy przeszukiwany plik, np. 10M. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `budget_tokens` | `integer 0…` | nie | 0 | full | Przybliżony pułap tokenów odpowiedzi; 0 wyłącza. |
| `unchanged_since` | `string` | nie | brak | standard | Etag poprzedniego wyniku; zgodny daje odpowiedź bez treści. |
| `cursor` | `string` | nie | pierwsza strona | standard | Kursor następnej strony z poprzedniej odpowiedzi. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |

#### `danaco_stat`
Zwraca metadane wielu ścieżek bez czytania treści: istnienie, typ, rozmiar, czas, skrót.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `paths` | `array[string]` | tak | brak | basic | Ścieżki do sprawdzenia (do 200). |
| `columns` | `array[string]` | nie | type, size, mtime | basic | Kolumny wyniku. |
| `hash` | `boolean` | nie | false | basic | Dolicza sha256 plików. |
| `known` | `object` | nie | brak | basic | Znane skróty {ścieżka: początek sha256}. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `unchanged_since` | `string` | nie | brak | standard | Etag poprzedniego wyniku; zgodny daje odpowiedź bez treści. |

#### `danaco_write`
Zapisuje plik atomowo: tworzy, nadpisuje albo dopisuje treść na końcu lub na początku.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `file_path` | `string` | tak | brak | basic | Ścieżka pliku do zapisu; wymagane. |
| `content` | `string` | nie | brak | basic | Treść do zapisania; alternatywa dla content_from. |
| `mode` | `enum create/overwrite/append/prepend` | nie | overwrite | basic | Tryb zapisu: create, overwrite, append albo prepend. |
| `expect_sha256` | `string` | nie | brak | basic | Oczekiwany skrót sha256 bieżącego pliku; niezgodny odrzuca zapis. |
| `mkdir_parents` | `boolean` | nie | false | basic | Utworzenie brakujących katalogów nadrzędnych. |
| `mode_octal` | `string` | nie | prawa istniejącego pliku | basic | Prawa pliku w zapisie ósemkowym, np. 0644. |
| `eol` | `enum keep/lf/crlf` | nie | keep (styl istniejącego pliku) | basic | Końce wierszy treści: keep, lf albo crlf. |
| `skip_if_identical` | `boolean` | nie | true | standard | Pominięcie zapisu, gdy treść jest identyczna z plikiem. |
| `content_from` | `string` | nie | brak | standard | Ścieżka pliku, z którego pochodzi treść; alternatywa dla content. |
| `diff` | `enum none/stat/unified` | nie | stat | standard | Diff w wyniku: none, stat albo unified. |
| `validate` | `enum off/warn/reject` | nie | warn | standard | Kontrola składni json, toml, xml i py: off, warn albo reject. |
| `dry_run` | `boolean` | nie | false | standard | Podgląd bez zapisu: diff, walidacja i rozmiar. |
| `encoding` | `enum utf-8/base64/cp1250/iso-8859-2` | nie | kodowanie istniejącego pliku | full | Kodowanie treści: utf-8, base64, cp1250 albo iso-8859-2. |
| `backup` | `boolean` | nie | false | full | Kopia nadpisywanego pliku w katalogu kopii. |
| `final_newline` | `enum keep/add/strip` | nie | keep | full | Końcowy znak nowej linii: keep, add albo strip. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `note` | `string ≤160 zn.` | nie | brak | full | Jedno zdanie po polsku: po co to wywołanie. |

#### `danaco_edit`
Edytuje plik: zamienia fragment, zastępuje zakres wierszy albo wstawia tekst; zapis atomowy.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `file_path` | `string` | tak | brak | basic | Ścieżka pliku do edycji; wymagane. |
| `old_string` | `string` | nie | brak | basic | Fragment do zastąpienia. |
| `new_string` | `string` | nie | brak | basic | Tekst zastępczy; pusty napis usuwa fragment. |
| `replace_all` | `boolean` | nie | false | basic | Zamiana wszystkich dopasowań old_string. |
| `dry_run` | `boolean` | nie | false | basic | Podgląd diffu bez zapisu. |
| `expect_sha256` | `string` | nie | brak | basic | Oczekiwany skrót sha256 bieżącego pliku; niezgodny odrzuca zmianę. |
| `occurrence` | `integer 1…` | nie | brak | basic | Numer dopasowania do zamiany, od 1. |
| `regex` | `boolean` | nie | false | basic | Traktuje old_string jako wyrażenie regularne; new_string może zawierać grupy. |
| `expected_count` | `integer 1…` | nie | brak | basic | Wymagana liczba dopasowań; inna liczba odrzuca zmianę. |
| `diff` | `enum none/stat/unified` | nie | stat | standard | Diff w wyniku: none, stat albo unified. |
| `context_lines` | `integer 0…` | nie | 0 | standard | Liczba wierszy kontekstu wokół zmiany w wyniku. |
| `line_range` | `array[integer] ≤2` | nie | brak | standard | Zakres wierszy [od, do] zastępowany przez new_string. |
| `insert_after` | `string` | nie | brak | standard | Wiersz kotwicy, po którym wstawiany jest new_string. |
| `insert_before` | `string` | nie | brak | standard | Wiersz kotwicy, przed którym wstawiany jest new_string. |
| `at_line` | `integer 1…` | nie | brak | standard | Numer wiersza: pozycja wstawienia albo zawężenie kotwicy. |
| `in_lines` | `array[integer] ≤2` | nie | cały plik | standard | Zakres wierszy [od, do], w którym szukany jest old_string. |
| `whitespace` | `enum exact/trailing/indent/normalize` | nie | exact | standard | Tolerancja białych znaków: exact, trailing, indent albo normalize. |
| `undo` | `string` | nie | brak | standard | Identyfikator undo z wyniku edycji; przywraca poprzednią treść. |
| `on_missing` | `enum error/skip` | nie | error | standard | Zachowanie przy braku dopasowania: error albo skip. |
| `validate` | `enum off/warn/reject` | nie | warn | standard | Kontrola składni json, toml, xml i py: off, warn albo reject. |
| `apply` | `enum sequential/independent` | nie | sequential | full | Semantyka edits: sequential albo independent. |
| `whole_word` | `boolean` | nie | false | full | Dopasowanie wyłącznie całych słów. |
| `backup` | `boolean` | nie | false | full | Kopia pliku przed zmianą w katalogu kopii. |
| `edits` | `array[object] ≤200` | nie | brak | basic | Lista zmian wykonywanych transakcyjnie: wszystkie albo żadna. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |
| `note` | `string ≤160 zn.` | nie | brak | full | Jedno zdanie po polsku: po co to wywołanie. |

#### `danaco_notebook_edit`
Odczytuje i zmienia notebook Jupyter (nbformat 4): komórki, wyjścia, eksport; zapis atomowy.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `file_path` | `string` | tak | brak | basic | Ścieżka notebooka .ipynb; wymagane. |
| `action` | `enum read/replace/insert/delete/move/clear_outputs/normalize/export/copy/ops` | tak | brak | basic | Operacja: read, replace, insert, delete, move, copy, clear_outputs, normalize, export albo ops. |
| `cell_id` | `string` | nie | brak | basic | Identyfikator komórki. |
| `index` | `integer 0…` | nie | brak | basic | Numer komórki od 0; dla insert pozycja nowej komórki. |
| `new_index` | `integer 0…` | nie | brak (copy wstawia po oryginale) | basic | Docelowa pozycja komórki dla move i copy. |
| `cell_type` | `enum code/markdown/raw` | nie | code przy insert | basic | Typ komórki: code, markdown albo raw. |
| `source` | `string` | nie | brak | basic | Nowa treść komórki. |
| `view` | `enum full/outline` | nie | full | standard | Widok odczytu: full albo outline (zarys). |
| `index_range` | `array[integer] ≤2` | nie | wszystkie | standard | Zakres numerów komórek [od, do] w odczycie. |
| `cell_ids` | `array[string]` | nie | wszystkie | standard | Identyfikatory komórek do odczytu. |
| `outputs` | `enum none/summary/text/full` | nie | summary | standard | Wyjścia w odczycie: none, summary, text albo full. |
| `find` | `string` | nie | brak | standard | Tekst wyszukiwany w źródłach komórek przy odczycie. |
| `source_max_chars` | `integer 0…` | nie | 2000 | standard | Limit znaków źródła komórki w odczycie; 0 bez limitu. |
| `ops` | `array[object] ≤200` | nie | brak | standard | Operacje wykonywane w jednym zapisie, gdy action=ops. |
| `expect_sha256` | `string` | nie | brak | standard | Oczekiwany skrót sha256 pliku; niezgodny odrzuca zmianę. |
| `export_format` | `enum py/md` | nie | py | standard | Format eksportu: py albo md. |
| `syntax_check` | `boolean` | nie | false | full | Kontrola składni zmienionych komórek code. |
| `dry_run` | `boolean` | nie | false | full | Podgląd zmiany bez zapisu. |
| `backup` | `boolean` | nie | false | full | Kopia notebooka przed zmianą w katalogu kopii. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `budget_tokens` | `integer 0…` | nie | 0 | full | Przybliżony pułap tokenów odpowiedzi; 0 wyłącza. |
| `unchanged_since` | `string` | nie | brak | standard | Etag poprzedniego wyniku; zgodny daje odpowiedź bez treści. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |
| `note` | `string ≤160 zn.` | nie | brak | full | Jedno zdanie po polsku: po co to wywołanie. |

### Serwer `danaco-shell-mcp`
Powłoka bash na hoście sesji: na pierwszym planie z limitem czasu albo w tle. Zadania w tle obsługuje `danaco_shell_job`. Wynik zadania w tle zaczyna się wierszem `JOB job-N`.

#### `danaco_shell`
Wykonuje polecenie bash na hoście sesji.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `command` | `string ≤100000 zn.` | tak | brak | basic | Polecenie bash do wykonania. |
| `cwd` | `string` | nie | katalog zapamiętany z poprzedniego wywołania | basic | Katalog roboczy tego wywołania. |
| `timeout_s` | `integer 1…86400` | nie | 120 (w tle bez limitu) | basic | Limit czasu w sekundach; po przekroczeniu kod 124. |
| `background` | `boolean` | nie | false | basic | Czy uruchomić w tle i od razu zwrócić jobId. |
| `stdin` | `string` | nie | brak | basic | Tekst przekazany poleceniu na standardowe wejście. |
| `env` | `object` | nie | brak | basic | Dodatkowe zmienne środowiska, tylko z listy dozwolonej (bez poświadczeń). |
| `max_output_chars` | `integer 0…10000` | nie | 4000 | basic | Najwyższa liczba znaków wyjścia w odpowiedzi (głowa i ogon). |
| `tail` | `boolean` | nie | false | basic | Czy pokazać tylko koniec wyjścia. |
| `merge_stderr` | `boolean` | nie | false | basic | Czy zapisać stderr razem ze stdout w kolejności zdarzeń. |
| `description` | `string ≤200 zn.` | nie | brak | basic | Krótki opis polecenia; służy za etykietę zadania. |
| `output` | `enum auto/head_tail/head/tail/stderr/errors/summary/none` | nie | auto | standard | Tryb wyjścia: auto, head_tail, head, tail, stderr, errors, summary albo none. |
| `output_filter` | `string ≤500 zn.` | nie | brak | standard | Wyrażenie regularne; w odpowiedzi tylko pasujące wiersze. |
| `filter_context` | `integer 0…20` | nie | 0 | standard | Liczba wierszy kontekstu wokół trafień output_filter. |
| `dedupe_lines` | `boolean` | nie | true | standard | Czy zwijać kolejne identyczne wiersze do postaci wiersz (×N). |
| `quiet_on_success` | `boolean` | nie | false | standard | Czy przy kodzie 0 zwrócić tylko wiersz OK bez wyjścia. |
| `label` | `string ≤80 zn.` | nie | opis | standard | Etykieta zadania widoczna na liście i w dzienniku. |
| `stdin_file` | `string` | nie | brak | full | Plik przekazany poleceniu na standardowe wejście. |
| `max_mem_mb` | `integer 0…` | nie | 0 | full | Limit pamięci wirtualnej polecenia w MB; 0 to brak. |
| `max_cpu_s` | `integer 0…` | nie | 0 | full | Limit czasu procesora polecenia w sekundach; 0 to brak. |
| `nice` | `integer 0…19` | nie | 0 | full | Obniżenie priorytetu polecenia (nice) od 0 do 19. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `budget_tokens` | `integer 0…` | nie | 0 | full | Przybliżony pułap tokenów odpowiedzi; 0 wyłącza. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |
| `note` | `string ≤160 zn.` | nie | brak | full | Jedno zdanie po polsku: po co to wywołanie. |

#### `danaco_shell_job`
Obsługuje zadania w tle uruchomione przez `danaco_shell`: stan, wyjście przyrostowe, zatrzymanie, ponowienie i sprzątanie.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `action` | `enum status/output/stop/list/rerun/purge` | tak | brak | basic | Operacja: status, output, stop, list, rerun albo purge. |
| `job_id` | `string` | nie | ostatnie zadanie w tle | basic | Identyfikator zadania (job-N). |
| `since` | `integer 0…` | nie | 0 | basic | Bajt, od którego czytać oba strumienie; przyrostowo służy cursor. |
| `wait_s` | `integer 0…120` | nie | 0, a z wait_for lub until 120 | basic | Sekundy oczekiwania na zdarzenie, z sufitem 120. |
| `max_output_chars` | `integer 0…10000` | nie | 4000 | basic | Najwyższa liczba znaków wyjścia w odpowiedzi. |
| `wait_for` | `string ≤500 zn.` | nie | brak | standard | Wyrażenie regularne; czeka na wiersz pasujący od cursor lub since i zwraca pasujące. |
| `until` | `enum exit/output/any` | nie | any (status czeka na koniec zadania) | standard | Na co czekać: exit, output albo any. |
| `output` | `enum auto/head_tail/head/tail/stderr/errors/summary/none` | nie | auto | standard | Tryb wyjścia: auto, head_tail, head, tail, stderr, errors, summary albo none. |
| `output_filter` | `string ≤500 zn.` | nie | brak | standard | Wyrażenie regularne; w odpowiedzi tylko pasujące wiersze. |
| `filter_context` | `integer 0…20` | nie | 0 | standard | Liczba wierszy kontekstu wokół trafień filtra. |
| `dedupe_lines` | `boolean` | nie | true | standard | Czy zwijać kolejne identyczne wiersze do postaci wiersz (×N). |
| `signal` | `enum TERM/INT/HUP/KILL` | nie | TERM | standard | Sygnał dla akcji stop: TERM, INT, HUP albo KILL. |
| `grace_s` | `number 0…60` | nie | 5 | standard | Sekundy zwłoki przed wysłaniem KILL przy stop. |
| `older_than_s` | `integer 0…` | nie | 0 (wszystkie zakończone) | full | Dla purge: usuwa zakończone zadania starsze niż tyle sekund. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `budget_tokens` | `integer 0…` | nie | 0 | full | Przybliżony pułap tokenów odpowiedzi; 0 wyłącza. |
| `cursor` | `string` | nie | pierwsza strona | standard | Kursor następnej strony z poprzedniej odpowiedzi. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |

### Serwer `danaco-web-mcp`
Pobieranie stron i danych spod adresów http i https z kontrolą adresów (kod `ssrf_blocked`), pamięcią podręczną i konwersją do markdown.

#### `danaco_web_fetch`
Pobiera stronę lub dane spod adresu http/https i zwraca treść jako markdown, tekst, nagłówki HTTP, odnośniki albo metadane.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `url` | `string` | tak | brak | basic | Adres http lub https do pobrania. |
| `method` | `enum GET/HEAD` | nie | GET | basic | Metoda żądania. |
| `result_format` | `enum markdown/text/raw/headers/links/headings/meta` | nie | markdown | basic | Postać wyniku, np. text albo meta. |
| `main_only` | `boolean` | nie | true | basic | Tylko treść główna bez nawigacji, stopek i skryptów. |
| `links` | `enum inline/list/none` | nie | inline | standard | Odnośniki w treści: w tekście, jako przypisy albo usunięte. |
| `images` | `enum drop/alt` | nie | alt | standard | Obrazy: pominięte albo jako tekst alternatywny. |
| `section` | `string` | nie | cała strona | standard | Tekst nagłówka sekcji do zwrócenia; reszta strony jest pomijana. |
| `find` | `string` | nie | brak | standard | Wyrażenie regularne; wynik zawiera tylko pasujące akapity z kontekstem. |
| `find_context` | `integer 0…10` | nie | 1 | standard | Liczba akapitów kontekstu wokół trafienia find. |
| `json_path` | `string` | nie | cała odpowiedź | standard | Wycinek odpowiedzi JSON, np. items[0].name albo data[*].id. |
| `outline_first` | `boolean` | nie | false | standard | Dla długiej strony zwraca zarys z nagłówkami zamiast treści. |
| `max_bytes` | `integer 200…9700` | nie | 9500 | basic | Największy fragment wyniku w bajtach UTF-8; resztę czyta się przez offset. |
| `offset` | `integer 0…` | nie | 0 | basic | Początek fragmentu wyniku w bajtach UTF-8. |
| `timeout_s` | `number 1…300` | nie | 30 | basic | Limit czasu pobrania w sekundach. |
| `follow_redirects` | `boolean` | nie | true | basic | Podążanie za przekierowaniami z ponowną kontrolą hosta. |
| `cache` | `enum use/revalidate/bypass/only` | nie | use | standard | Pamięć podręczna: use, revalidate (zawsze warunkowe GET), bypass albo only. |
| `retries` | `integer 0…5` | nie | 1 | standard | Liczba powtórzeń po błędzie sieci, 429 i 5xx. |
| `links_filter` | `string` | nie | brak | standard | Wyrażenie regularne zawężające odnośniki przy result_format=links. |
| `same_host` | `boolean` | nie | false | standard | Przy result_format=links tylko odnośniki do tego samego hosta. |
| `charset` | `string` | nie | wykrywane | full | Wymuszone kodowanie znaków odpowiedzi, np. iso-8859-2. |
| `headers` | `object` | nie | brak | standard | Dodatkowe nagłówki żądania z listy dozwolonej (Accept, Accept-Language, Referer...). |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `budget_tokens` | `integer 0…` | nie | 0 | full | Przybliżony pułap tokenów odpowiedzi; 0 wyłącza. |
| `unchanged_since` | `string` | nie | brak | standard | Etag poprzedniego wyniku; zgodny daje odpowiedź bez treści. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |

### Serwer `danaco-tasks-mcp`
Zadania sesji (magazyn JSON w katalogu `DCC_TOOLS_TASKS_DIR`, tablica `tasks.md` w katalogu wyników) i raport sesji. Nazwy pól wejścia zadań są zgodne z wbudowanymi narzędziami zadań Code CLI (tworzenie, odczyt, lista i aktualizacja zadania).

#### `danaco_task_create`
Tworzy zadanie albo wsad zadań (pole `tasks`) na liście sesji z zależnościami, priorytetem, tagami i wykonawcą. Wsad jest atomowy: błąd w jednym zadaniu nie tworzy żadnego; zależność tworząca cykl jest odrzucana.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `subject` | `string ≤300 zn.` | nie | brak (wtedy wymagane jest pole tasks) | basic | Temat zadania w trybie pojedynczym. |
| `description` | `string ≤20000 zn.` | nie | brak | basic | Opis zadania: zakres i kryterium wykonania. |
| `activeForm` | `string ≤400 zn.` | nie | brak | basic | Forma czynna do paska postępu, na przykład Piszę testy. |
| `status` | `enum pending/in_progress/completed/blocked/cancelled` | nie | pending | basic | Stan początkowy zadania. |
| `priority` | `enum low/normal/high/urgent` | nie | normal | basic | Priorytet: low, normal, high albo urgent. |
| `tags` | `array[string]` | nie | brak | basic | Tagi zadania, najwyżej 20 (litery, cyfry, . : / # + @ -). |
| `blockedBy` | `array[string]` | nie | brak | basic | Numery zadań, na które to zadanie czeka. |
| `blocks` | `array[string]` | nie | brak | basic | Numery zadań, które czekają na to zadanie. |
| `owner` | `string ≤80 zn.` | nie | brak | basic | Osoba odpowiedzialna za zadanie: numer agenta albo nazwa; pusty napis zdejmuje przypisanie. | <!-- nazwy-ok -->
| `metadata` | `object` | nie | brak | basic | Dane dodatkowe do 8192 znaków; w zmianie null usuwa klucz. |
| `ref` | `string ≤31 zn.` | nie | brak | standard | Lokalna nazwa zadania we wsadzie, zaczyna się literą. |
| `tasks` | `array[object] ≤200` | nie | brak | standard | Wsad zadań z polami jak w trybie pojedynczym. |
| `dedupe` | `boolean` | nie | false | standard | Czy zwrócić istniejące otwarte zadanie o tym samym temacie. |
| `done_when` | `string ≤400 zn.` | nie | brak | standard | Kryterium ukończenia widoczne w karcie zadania. |
| `due` | `string` | nie | brak | standard | Termin w postaci RRRR-MM-DD albo RRRR-MM-DDTGG:MM. |
| `estimate_min` | `integer 0…` | nie | brak | standard | Szacunek pracy w minutach. |
| `parent_id` | `string` | nie | brak | standard | Numer zadania nadrzędnego (widok tree). |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `note` | `string ≤160 zn.` | nie | brak | full | Jedno zdanie po polsku: po co to wywołanie. |

#### `danaco_task_get`
Zwraca kartę zadania: pola, opis, blokady i ostatnie wpisy historii zmian.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `taskId` | `string` | tak | brak | basic | Numer zadania. |
| `ids` | `array[string]` | nie | brak | standard | Dodatkowe numery zadań w tym samym wywołaniu. |
| `history` | `enum none/last/full` | nie | last | standard | Zakres historii: none, last albo full. |
| `since_rev` | `integer 0…` | nie | 0 | standard | Zwraca wpisy historii nowsze niż ta rewizja. |
| `with_blockers` | `boolean` | nie | false | standard | Czy dopisać stan zadań blokujących. |
| `description_max_chars` | `integer 0…` | nie | 0 | full | Ucina opis do tylu znaków; 0 nie ucina. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `unchanged_since` | `string` | nie | brak | standard | Etag poprzedniego wyniku; zgodny daje odpowiedź bez treści. |

#### `danaco_task_list`
Wypisuje zadania sesji z filtrami oraz widokami list, summary, board i tree.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `status` | `enum pending/in_progress/completed/blocked/cancelled/open/all` | nie | all | basic | Filtr statusu; open to pending, in_progress i blocked. |
| `owner` | `string` | nie | brak | basic | Filtr przypisania: numer agenta albo nazwa. | <!-- nazwy-ok -->
| `tag` | `string` | nie | brak | basic | Filtr tagu. |
| `view` | `enum list/summary/board/tree` | nie | list | standard | Widok: list, summary, board albo tree. |
| `ready` | `boolean` | nie | false | standard | Czy tylko zadania pending bez niezakończonych blokad. |
| `include_done` | `boolean` | nie | false | standard | Czy pokazać także dawno zakończone zadania. |
| `sort` | `enum priority/updated/created/id` | nie | id | standard | Sortowanie: priority, updated, created albo id. |
| `order` | `enum asc/desc` | nie | asc | standard | Kierunek sortowania. |
| `group_by` | `enum status/owner/tag/priority` | nie | brak | standard | Grupowanie widoku list. | <!-- nazwy-ok -->
| `search` | `string` | nie | brak | standard | Fragment tematu, opisu albo tagu. |
| `overdue` | `boolean` | nie | false | standard | Czy tylko otwarte zadania po terminie. |
| `changed_since` | `integer 0…` | nie | brak | standard | Tylko zadania zmienione po tej rewizji magazynu. |
| `limit` | `integer 0…` | nie | 0 | standard | Rozmiar strony widoku list; 0 oznacza całość. |
| `offset` | `integer 0…` | nie | 0 | standard | Liczba pominiętych zadań widoku list. |
| `parent_id` | `string` | nie | brak | full | Tylko dzieci tego zadania. |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `budget_tokens` | `integer 0…` | nie | 0 | full | Przybliżony pułap tokenów odpowiedzi; 0 wyłącza. |
| `unchanged_since` | `string` | nie | brak | standard | Etag poprzedniego wyniku; zgodny daje odpowiedź bez treści. |
| `cursor` | `string` | nie | pierwsza strona | standard | Kursor następnej strony z poprzedniej odpowiedzi. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |

#### `danaco_task_update`
Zmienia status, pola i zależności jednego lub wielu zadań albo usuwa zadanie (`status=deleted`). Pole pominięte w wywołaniu nie zmienia wartości zadania; wartości w kolumnie „Domyślna” pól `priority` i `description` są treścią opisu pola w `tools/list`, a nie wartością przypisywaną przy pominięciu.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `taskId` | `string` | tak | brak | basic | Numer zmienianego zadania. |
| `ids` | `array[string]` | nie | brak | standard | Dodatkowe numery zadań zmienianych tak samo. |
| `status` | `enum pending/in_progress/completed/blocked/cancelled/deleted` | nie | bez zmiany | basic | Nowy status; deleted usuwa zadanie. |
| `subject` | `string ≤300 zn.` | nie | bez zmiany | basic | Nowy temat. |
| `description` | `string ≤20000 zn.` | nie | brak | basic | Opis zadania: zakres i kryterium wykonania. |
| `activeForm` | `string ≤400 zn.` | nie | brak | basic | Forma czynna do paska postępu, na przykład Piszę testy. |
| `priority` | `enum low/normal/high/urgent` | nie | bez zmiany | standard | Priorytet: low, normal, high albo urgent. |
| `owner` | `string ≤80 zn.` | nie | brak | basic | Osoba odpowiedzialna za zadanie: numer agenta albo nazwa; pusty napis zdejmuje przypisanie. | <!-- nazwy-ok -->
| `metadata` | `object` | nie | brak | basic | Dane dodatkowe do 8192 znaków; w zmianie null usuwa klucz. |
| `tags` | `array[string]` | nie | brak | basic | Tagi zadania, najwyżej 20 (litery, cyfry, . : / # + @ -). |
| `add_tags` | `array[string]` | nie | brak | standard | Tagi do dopisania. |
| `remove_tags` | `array[string]` | nie | brak | standard | Tagi do usunięcia. |
| `addBlockedBy` | `array[string]` | nie | brak | basic | Numery zadań, na które zadanie ma czekać. |
| `removeBlockedBy` | `array[string]` | nie | brak | standard | Numery blokad do zdjęcia. |
| `addBlocks` | `array[string]` | nie | brak | basic | Numery zadań, które mają czekać na to zadanie. |
| `removeBlocks` | `array[string]` | nie | brak | standard | Numery zadań, które przestają czekać na to zadanie. |
| `comment` | `string ≤400 zn.` | nie | brak | standard | Uzasadnienie zmiany do historii zadania. |
| `done_summary` | `string ≤300 zn.` | nie | brak | standard | Podsumowanie ukończenia do 300 znaków. |
| `expect_rev` | `integer 0…` | nie | brak | standard | Oczekiwana rewizja zadania; inna odrzuca zmianę. |
| `done_when` | `string ≤400 zn.` | nie | brak | full | Kryterium ukończenia widoczne w karcie zadania. |
| `due` | `string` | nie | brak | full | Termin w postaci RRRR-MM-DD albo RRRR-MM-DDTGG:MM. |
| `estimate_min` | `integer 0…` | nie | brak | full | Szacunek pracy w minutach. |
| `parent_id` | `string` | nie | brak | standard | Numer zadania nadrzędnego (widok tree). |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `note` | `string ≤160 zn.` | nie | brak | full | Jedno zdanie po polsku: po co to wywołanie. |

#### `danaco_report`
Składa raport sesji (wykonane, problemy, decyzje, następne) z dziennika aktywności i zadań bez udziału modelu. Wpisy ręczne i nagłówek raportu leżą w podkatalogu `reports/` katalogu wyników sesji.

| Parametr | Typ | Wymagane | Domyślna | Poziom | Opis |
|---|---|---|---|---|---|
| `action` | `enum add/show/render/stats/config` | tak | brak | basic | Operacja raportu. |
| `title` | `string ≤120 zn.` | nie | bez zmiany | standard | Tytuł raportu zapisywany przy add. |
| `summary` | `string ≤600 zn.` | nie | bez zmiany | standard | Streszczenie raportu do 600 znaków zapisywane przy add. |
| `items` | `array[object] ≤50` | nie | brak | basic | Wpisy dla add: kind (done, problem, decision, next), text i opcjonalnie ref. |
| `scope` | `enum session/today/all` | nie | session | standard | Zakres danych: session, today albo all. |
| `since` | `string` | nie | bez granicy | standard | Dolna granica czasu UTC (RRRR-MM-DD lub RRRR-MM-DDTGG:MM:SSZ). |
| `verbosity` | `enum quiet/normal/verbose` | nie | normal | basic | Szczegółowość wyniku: quiet, normal albo verbose. |
| `fields` | `array[string]` | nie | wszystkie | standard | Nazwy pól wyniku do zwrócenia; reszta pomijana. |
| `format` | `enum text/json/markdown/compact` | nie | text | standard | Postać tekstu wyniku: text, json, markdown albo compact. |
| `meta` | `enum none/min/full` | nie | min | full | Zakres bloku meta w danych strukturalnych. |
| `budget_tokens` | `integer 0…` | nie | 0 | full | Przybliżony pułap tokenów odpowiedzi; 0 wyłącza. |
| `unchanged_since` | `string` | nie | brak | standard | Etag poprzedniego wyniku; zgodny daje odpowiedź bez treści. |
| `save_to` | `string` | nie | brak | standard | Plik zapisu wyniku; w odpowiedzi tylko ścieżka i podgląd. |

## Formaty wyniku
Tekst wyniku narzędzi własnych składa rdzeń (`render_text`); zawiera wyłącznie treść istotną, bez powtórzeń wejścia, ozdobników i metadanych technicznych.

| Postać | Znaczenie |
|---|---|
| `OK <wynik>` | potwierdzenie sukcesu, na przykład `OK 3` (numer zadania), `OK purge 2`, `OK <czas> <liczba>L` (powłoka); przy `verbosity=quiet` jedyna treść |
| `ERR <kod>: <komunikat>` | błąd narzędzia; `<kod>` pochodzi z zamkniętej listy kodów błędów (poniżej); komunikat ma najwyżej 400 znaków |
| `hint: <poprawne wywołanie>` | wiersz po `ERR` albo po wyniku, najwyżej 200 znaków; podaje gotową poprawną postać wywołania |
| `JOB job-N …` | zadanie powłoki uruchomione w tle (`danaco_shell` z `background=true`, `danaco_shell_job` z `action=rerun`) |
| `warn: <tekst>` | ostrzeżenie niebędące błędem, na przykład niezapisany raport; najwyżej 190 znaków |
| `unblocked: <numery>` | zadania odblokowane zmianą (`danaco_task_update`) |
| `= <etag>` | odpowiedź „bez zmian” na `unchanged_since` zgodny z etagiem |
| `…[+<N>L, plik=<ścieżka>]` | ostatni wiersz wyniku uciętego powyżej progu; reszta leży w pliku |
| `@ <narzędzie> <czas>ms etag=<etag> cached=<0|1>` | wiersz nagłówkowy przy `verbosity=verbose` |

Odpowiedź z błędem lub z wynikiem niosącym kod wyjścia różny od zera (`danaco_shell`) ma `isError: true`.

### Kody błędów
Lista zamknięta w `ERROR_CODES` (`/danaco-nexus/danaco-config/danaco-mcp-programs-config/mcp_core.py`). Kod spoza listy jest zastępowany kodem `internal`.

| Kod | Znaczenie |
|---|---|
| `not_found` | plik, ścieżka, zadanie albo zasób nie istnieje |
| `protected_path` | ścieżka chroniona przez `mcp_guard` (sekrety, `.ssh`, `.gnupg`, `DCC_TOOLS_FILES_PATHS_PROTECTED`) |
| `stale` | plik zmienił się od odczytu albo skrót, rewizja lub zakres wierszy jest nieaktualny |
| `no_match` | brak dopasowania wzorca albo fragmentu |
| `ambiguous` | więcej dopasowań, niż dopuszcza wywołanie |
| `too_large` | plik albo wynik przekracza limit rozmiaru |
| `binary` | plik binarny, którego operacja nie obsługuje |
| `timeout` | przekroczony limit czasu operacji |
| `cursor_expired` | kursor wygasł (czas życia `DCC_TOOLS_CORE_CURSOR_TTL_S`) albo nie istnieje |
| `disabled` | obszar, narzędzie albo funkcja jest wyłączona (zmienna `..._ENABLED=0` albo lista narzędzi konta) |
| `invalid_argument` | argument jest nieprawidłowy albo spoza schematu |
| `limit` | przekroczony limit liczby albo rozmiaru (na przykład liczby zadań) |
| `ssrf_blocked` | adres odrzucony przez kontrolę sieci (`danaco_web_fetch`) |
| `permission` | brak uprawnień systemu plików |
| `exists` | cel już istnieje |
| `loop` | pętla dowiązań albo przekierowań |
| `network` | błąd połączenia, DNS, TLS albo przekroczenie limitu czasu sieci |
| `internal` | wyłącznie nieprzewidziany wyjątek narzędzia |

### Próg wyniku i zapis nadwyżki
Code CLI odrzuca wynik dłuższy niż limit `MAX_MCP_OUTPUT_TOKENS`, więc rdzeń sam zapisuje nadwyżkę do pliku. Próg w znakach = `MAX_MCP_OUTPUT_TOKENS` (bez zmiennej 25000) × `DCC_TOOLS_CORE_CHARS_PER_TOKEN` (2,0) × (100 − `DCC_TOOLS_CORE_RESULT_MARGIN_PCT`)/100 (20), nie więcej niż `DCC_TOOLS_CORE_RESULT_MAX_CHARS` (10000) i nie mniej niż 500; dla `MAX_MCP_OUTPUT_TOKENS=4000` próg wynosi 6400 znaków. Wynik `danaco_programs_run` zwraca stdout i stderr po najwyżej 4000 znaków. Plik z nadwyżką ma prawa 0600 i jest usuwany po 2 dobach; komunikat o ucięciu podaje nazwę narzędzia odczytu z `DCC_TOOLS_CORE_READ_TOOL` (domyślnie `mcp__danaco-files-mcp__danaco_read`).

## Katalog wyników
Zmienna `DCC_TOOLS_CORE_RESULTS_DIR` (domyślnie `$TMPDIR/danaco-tools/activity`) wskazuje katalog wyników czytany przez Danaco Official. Dla każdej sesji powstaje w nim katalog `<sesja>/` (znaki spoza `A-Za-z0-9._-` zastępuje `_`; sesja bez identyfikatora: `bez-sesji`) o układzie:

| Ścieżka w `<sesja>/` | Zawartość |
|---|---|
| `activity.jsonl` | jedno zdarzenie JSON na wywołanie narzędzia (do 1000 bajtów na wiersz) |
| `activity.md` | te same zdarzenia jako wiersze czytelne: `<HH:MM:SS>Z <STATUS:10> <narzędzie:13> <cel> — <digest> [<czas>]` (do 200 znaków) i najwyżej `DCC_TOOLS_CORE_ACTIVITY_VIEW_DETAIL_LINES` wierszy `  > przyczyna` dla stanów `error`, `denied`, `limit`, `exited` |
| `structured.jsonl` | pełna koperta wyniku na wywołanie: `request_id` JSON-RPC, `tool`, `session`, `status`, `seq` wiersza dziennika, `data`; poświadczenia zamaskowane, napisy przycięte do 4000 znaków; plik nie powstaje przy `DCC_TOOLS_CORE_ACTIVITY_LEVEL=off` ani `DANACO_CODE_CLI_TOOLS_CORE_ENABLED=0` |
| `tasks.md` | tablica zadań sesji (zapisywana przy `DCC_TOOLS_TASKS_BOARD_SYNC=1`) |
| `reports/` | wpisy ręczne (`items.jsonl`) i nagłówek (`meta.json`) raportu sesji |
| `files/` | pliki zapisane przez pole `save_to` ze ścieżką względną |

Pole `save_to`: ścieżka względna wskazuje plik w `files/` (po rozwiązaniu nie może z niego wyjść, także przez dowiązanie); ścieżka bezwzględna jest dozwolona wyłącznie w korzeniach z `DCC_TOOLS_CORE_SAVE_TO_ROOTS` i w katalogu wyników; każda ścieżka przechodzi `mcp_guard.check_path`. Plik ma prawa 0660 (katalogi 0770) i jest tworzony atomowo; kolizja nazwy daje sufiks `-2`, `-3` (z `DCC_TOOLS_CORE_SAVE_TO_OVERWRITE=1` plik jest nadpisywany). Odpowiedź podaje `saved_to`, rozmiar, skrót i pierwsze `DCC_TOOLS_CORE_SAVE_PREVIEW_LINES` wierszy podglądu.

### Stany dziennika aktywności
Pole `status` zdarzenia w `activity.jsonl`; kolumna statusu w `activity.md` ma 10 znaków. `exited` i `stopped` nie są błędami narzędzia; wynik narzędzia po kodzie wyjścia różnym od zera ma nadal `isError: true`. Pozostałe pola zdarzenia: `v`, `seq`, `ts`, `session`, `agent`, `tool`, `kind` (`read`, `write`, `exec`, `net`, `task`, `report`), `phase`, `target`, `digest`, `elapsed_ms`, `ref`, `corr`, `parent`, `note`, `detail`, `exit_code`; pola puste są pomijane.

| Stan | Etykieta w `activity.md` | Znaczenie |
|---|---|---|
| `ok` | OK | wywołanie zakończone powodzeniem |
| `unchanged` | BEZ ZMIAN | odpowiedź na `unchanged_since` zgodny z etagiem |
| `error` | BŁĄD | błąd narzędzia (kody poza `denied` i `limit`) |
| `denied` | ODMOWA | kody `protected_path`, `disabled`, `ssrf_blocked`, `permission` |
| `limit` | LIMIT | kody `limit`, `too_large`, `timeout` |
| `running` | W TOKU | początek długiej operacji (`exec`, `net`) po `DCC_TOOLS_CORE_ACTIVITY_VIEW_START_AFTER_MS` |
| `exited` | KOD n | zadanie zakończone kodem wyjścia różnym od zera; kod w polu `exit_code` |
| `stopped` | ZATRZYMANO | zadanie zatrzymane na żądanie |

Dziennik starszy niż `DCC_TOOLS_CORE_ACTIVITY_KEEP_DAYS` dni jest usuwany przy zapisie.

## Rdzeń wspólny i warstwa ochrony
Wszystkie serwery działają na jednym rdzeniu, tylko z biblioteką standardową, w płaskim układzie plików katalogu (`sys.path.insert(0, dirname(realpath(__file__)))`).

| Moduł | Rola |
|---|---|
| `mcp_core.py` | `Server` (protokół JSON-RPC po stdio, wątek na wywołanie, `OUTPUT_LOCK`), `schema()`, funkcje argumentów (`text_argument`, `number_argument`, `integer_argument`, `boolean_argument`, `choice_argument`), `ArgumentError`, `deliver`/`store_overflow`/`finalize_text`, `session_id()`, `read_tool_hint()`, hierarchia ustawień `setting()`, `ToolSpec` z polami wspólnymi, poziomami schematu i kopertą wyniku, `render_text`, `lint_text` |
| `mcp_guard.py` | `check_path(op, path)` (rzuca `PolicyDenied`, kod `protected_path`), `filter_paths`, `partition_paths`, `mask`, `audit`, `status` |
| `cache.py` | `etag`, odpowiedź „bez zmian”, `ContentCache` (LRU w pamięci i na dysku), `SnapshotStore` (migawki dla `cursor`) |
| `activity.py` | digest po polsku, dziennik `activity.jsonl` i `activity.md` |
| `results_output.py` | katalog wyników sesji i zapis `save_to` |

Dwa rodzaje narzędzi w jednym `Server`: narzędzia serwerów `danaco-programs-mcp` i `danaco-agents-mcp` przekazują do rdzenia krotki `(obsługa, tytuł, opis, schemat, adnotacje, schemat wyniku)` i ich `tools/list` jest identyczny bajt w bajt przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1` (zrzut porównawczy: `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/tools_list_snapshot.py`); pozostałe narzędzia opisuje `ToolSpec`, dla którego rdzeń dokłada pola wspólne, buduje kopertę wyniku (przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1` także `outputSchema`, wymagane tylko `ok`; pola `meta`, `digest`, `saved_to`, `unchanged`, `etag`, `next_cursor`, `error`, `activity`), renderuje tekst (`text`, `json`, `markdown`, `compact`; `quiet` i `verbose`; `DCC_TOOLS_CORE_TEXT_MODE=summary`) i zapisuje zdarzenie w dzienniku aktywności po każdym wywołaniu.

- **Hierarchia ustawień:** pole wywołania > `DCC_TOOLS_<OBSZAR>_<PARAMETR>` > `DCC_TOOLS_CORE_<PARAMETR>` > wartość domyślna z kodu; nieczytelna wartość zmiennej daje następny poziom i wpis ostrzeżenia w dzienniku bezpieczeństwa (bez wartości).
- **Głowy grup:** `DANACO_CODE_CLI_TOOLS_<OBSZAR>_ENABLED` dla obszarów `FILES`, `SHELL`, `WEB`, `TASKS`, `CORE` (domyślnie `1`; `0` wyłącza obszar, dla `CORE` także dziennik aktywności i zdarzenia widoku); członkowie grupy mają prefiks `DCC_TOOLS_<OBSZAR>_`.
- **Filtr narzędzi konta:** głowa `DANACO_CODE_CLI_MAIN_AGENT_<OBSZAR>_TOOLS_FILTER_ENABLED=1` włącza listę `DCC_MAIN_AGENT_<OBSZAR>_TOOLS_ALLOWED` (nazwy rozdzielone przecinkami; bez głowy lista nie obowiązuje); narzędzie spoza listy odmawia przy wywołaniu (kod `disabled`), `tools/list` zostaje pełny.
- **Wynik narzędzia nowego typu:** `ToolResult.blocks` dodaje bloki `content` (obraz) po bloku tekstowym, tylko w odpowiedzi bez błędu; `ToolResult.is_error` ustawia `isError: true` i `ok: false` przy wyniku niosącym treść. Klucz `unchanged` koperty jest zarezerwowany dla rdzenia. Zapis `save_to` jest dla hooków celem zapisu.
- **Rama i treść dosłowna:** `lint_text` sprawdza wyłącznie ramę dodaną przez narzędzie (wiersze sterujące, nagłówki wyniku, potwierdzenia, echo wejścia); treść pobraną albo odczytaną narzędzie oznacza w `ToolResult.verbatim`. Naruszenia trafiają do dziennika bezpieczeństwa (zdarzenie `lint`) i nie blokują odpowiedzi.
- **Ochrona ścieżek:** każde narzędzie dotykające systemu plików woła `mcp_guard.check_path(op, path)` przed otwarciem pliku. Lista chroniona pochodzi z `secrets_guard` (katalog guardów z `DCC_TOOLS_CORE_GUARDS_DIR`, repozytorium obok albo `/danaco-nexus/danaco-config/danaco-server-config/guards`), uzupełnionego o `DCC_TOOLS_FILES_PATHS_PROTECTED` (dwukropki) i katalogi `.gnupg`. Bez `secrets_guard` działa lista awaryjna (`.sekrety`, `.ssh`, `.gnupg`), a `mcp_guard.status()` i pierwszy wpis dziennika (`guard_source`) to zgłaszają. Ścieżka jest rozwiązywana (`~`, względna wobec katalogu roboczego, `..`, `realpath`) i sprawdzana w postaci leksykalnej oraz rozwiązanej. `mask()` zastępuje bloki kluczy prywatnych, nagłówki `Authorization`/`Bearer`, znane formaty kluczy (JWT, `ghp_`, `sk-`, `AKIA`, `xox`) i pary `NAZWA=wartość` dla nazw z fragmentami poświadczeń znacznikiem `[ZAMASKOWANO]`; to heurystyka, która nie zastępuje blokady ścieżek. Dziennik bezpieczeństwa `DCC_TOOLS_CORE_AUDIT_FILE` (JSONL, 0600) zawiera skrót ścieżki i decyzję, nigdy treść.
- **Budżety wyników odczytu:** `danaco_read`, `danaco_glob` i `danaco_grep` wyliczają budżet znaków z progu przelewu (`result_limit()`, dla 4000 tokenów 6400 znaków) pomniejszonego o rezerwę na linie sterujące, więc linia `…[+NL, offset=…]` albo `…[+NL, cursor=…]` zawsze mieści się w wyniku.
- **Etag w wyniku:** `danaco_read` i `danaco_web_fetch` zaczynają wynik w trybie domyślnym wierszem `@ etag=<skrót>`; ten skrót podany w `unchanged_since` daje odpowiedź `= <skrót>` bez treści. Tryb `verbosity=quiet` i `format=json` wiersza nie mają, a `verbosity=verbose` ma pełny nagłówek `@ <narzędzie> <czas> etag=… cached=…`. `fields:["etag"]` zwraca sam etag.
- **Maskowanie wyników:** treść wyników `danaco_read`, `danaco_grep`, `danaco_shell`, `danaco_shell_job` i `danaco_web_fetch` przechodzi przez `mcp_guard.mask_result`: bloki kluczy prywatnych, nagłówki `Authorization`, tokeny `Bearer` i dostawców, dane w adresach URL, hasła w poleceniach, nagłówki z kluczem oraz wartości zmiennych o nazwach z poświadczeniem (dłuższe niż 16 znaków) zastępuje zapis `[ZAMASKOWANO: <rodzaj>]`. Rodzaje (bez wartości) trafiają do dziennika bezpieczeństwa (zdarzenie `masked`) i do szczegółów zdarzenia w dzienniku aktywności. Filtr działa, dopóki głowa `DANACO_CODE_CLI_TOOLS_CORE_ENABLED` nie jest równa `0`.
- **Nazwy plików spoza UTF-8:** bajty niepoprawne w UTF-8 w nazwach plików (`danaco_glob`, `danaco_grep`) są pokazywane zapisem `\xNN`.
- **Zamykanie serwera:** po zamknięciu wejścia serwer czeka na trwające wywołania najwyżej 5 s (`mcp_core.SHUTDOWN_GRACE_S`), po czym kończy proces mimo zawieszonych wywołań.

## Zmienne sterujące
Tabela zawiera wszystkie zmienne `DCC_TOOLS_*` i `DANACO_CODE_CLI_TOOLS_*` czytane w kodzie katalogu (134). Wartość domyślna pochodzi z kodu. `$TMPDIR` oznacza zmienną środowiska serwera (na kontach Danaco `/danaco-nexus/danaco-cache/accounts/<konto>/tmp`; `/tmp`, gdy zmiennej brak), a `$DANACO_SESSION` katalog sesji Danaco Code CLI. Wartości logiczne zapisuje się jako `1` i `0`, listy rozdziela przecinkami albo dwukropkami (`…_PATHS_PROTECTED`, `…_SAVE_TO_ROOTS`).

| Zmienna | Domyślna | Opis |
|---|---|---|
| `DANACO_CODE_CLI_TOOLS_CORE_ENABLED` | 1 | Włącza rdzeń: dziennik aktywności, zdarzenia widoku i raport; `0` wyłącza. |
| `DANACO_CODE_CLI_TOOLS_FILES_ENABLED` | 1 | Włącza narzędzia plikowe serwera `danaco-files-mcp`; `0` wyłącza (kod `disabled`). |
| `DANACO_CODE_CLI_TOOLS_SHELL_ENABLED` | 1 | Włącza narzędzia powłoki; `0` wyłącza. |
| `DANACO_CODE_CLI_TOOLS_TASKS_ENABLED` | 1 | Włącza narzędzia zadań; `0` wyłącza. |
| `DANACO_CODE_CLI_TOOLS_WEB_ENABLED` | 1 | Włącza narzędzie pobierania stron; `0` wyłącza. |
| `DCC_TOOLS_CORE_ACTIVITY_KEEP_DAYS` | 14 | Liczba dni przechowywania dzienników aktywności; starsze są usuwane (najmniej 1). |
| `DCC_TOOLS_CORE_ACTIVITY_LEVEL` | all | Zakres dziennika aktywności: `off`, `mutations` (zapisy, wykonania, sieć, zadania) albo `all`. |
| `DCC_TOOLS_CORE_ACTIVITY_VIEW` | 1 | `0` wyłącza zdarzenia widoku (`activity.md`). |
| `DCC_TOOLS_CORE_ACTIVITY_VIEW_BLOCK` | 0 | `1` dodaje wiersz zdarzenia jako dodatkowy blok odpowiedzi adresowany do użytkownika. |
| `DCC_TOOLS_CORE_ACTIVITY_VIEW_DETAIL_LINES` | 3 | Największa liczba wierszy przyczyny pod zdarzeniem błędu w `activity.md`. |
| `DCC_TOOLS_CORE_ACTIVITY_VIEW_START_AFTER_MS` | 2000 | Po ilu milisekundach długa operacja (`exec`, `net`) zapisuje zdarzenie `running`; `0` wyłącza. |
| `DCC_TOOLS_CORE_ACTIVITY_VIEW_TARGET_MAX` | 120 | Największa liczba znaków celu w wierszu `activity.md`. |
| `DCC_TOOLS_CORE_AUDIT_FILE` | `$TMPDIR/danaco-tools/audit.jsonl` | Plik dziennika bezpieczeństwa (JSONL, 0600) z decyzjami o ścieżkach. |
| `DCC_TOOLS_CORE_BUDGET_TOKENS` | 0 | Domyślny pułap tokenów odpowiedzi dla pola `budget_tokens`; `0` wyłącza. |
| `DCC_TOOLS_CORE_CACHE_DIR` | `$TMPDIR/danaco-tools/cache` | Katalog pamięci podręcznej na dysku. |
| `DCC_TOOLS_CORE_CACHE_MAX_MB` | 64 | Największy rozmiar pamięci podręcznej na dysku w MB. |
| `DCC_TOOLS_CORE_CHARS_PER_TOKEN` | 2.0 | Przelicznik znaków na token przy obliczaniu progu wyniku. |
| `DCC_TOOLS_CORE_CLEAN_STRICT` | 1 | Kontrola ramy wyniku (`lint_text`) i usuwanie echa wejścia z danych wyniku; `0` łagodzi kontrolę. |
| `DCC_TOOLS_CORE_CURSOR_MAX` | 32 | Największa liczba migawek kursora. |
| `DCC_TOOLS_CORE_CURSOR_TTL_S` | 300 | Czas życia kursora w sekundach; po nim kod `cursor_expired`. |
| `DCC_TOOLS_CORE_DEDUPE` | explicit | Odpowiedź „bez zmian”: `off`, `explicit` (tylko z `unchanged_since`) albo `auto` (także powtórzony wynik w oknie czasu). |
| `DCC_TOOLS_CORE_DEDUPE_WINDOW_S` | 600 | Okno czasu w sekundach dla `DCC_TOOLS_CORE_DEDUPE=auto`. |
| `DCC_TOOLS_CORE_DIGEST_MAX_CHARS` | 280 | Największa długość digestu zdarzenia w znakach. |
| `DCC_TOOLS_CORE_ECHO_INPUT` | 0 | `1` zostawia w danych wyniku echo pól wejścia (`content`, `command`, `url` i podobne), gdy `DCC_TOOLS_CORE_CLEAN_STRICT=0`. |
| `DCC_TOOLS_CORE_ERRORS` | compact | Postać błędu w kopercie: `compact` albo `verbose` (z nazwą klasy wyjątku w polu `detail`). |
| `DCC_TOOLS_CORE_ETAG_LEN` | 12 | Długość etagu w znakach (od 4 do 64). |
| `DCC_TOOLS_CORE_FORMAT` | text | Domyślna postać tekstu wyniku: `text`, `json`, `markdown` albo `compact`. |
| `DCC_TOOLS_CORE_GUARDS_DIR` | brak | Katalog guardów z modułem `secrets_guard`; bez wartości serwer szuka `<repozytorium>/danaco-server-config/guards`. |
| `DCC_TOOLS_CORE_META` | min | Domyślny zakres bloku `meta`: `none`, `min` albo `full`. |
| `DCC_TOOLS_CORE_READ_TOOL` | mcp__danaco-files-mcp__danaco_read | Nazwa narzędzia odczytu podawana w komunikatach o zapisie nadwyżki wyniku. |
| `DCC_TOOLS_CORE_REPORT_AUTOSAVE` | 1 | `1` zapisuje raport sesji w katalogu `reports/` przy każdym `danaco_report` z `scope=session`. |
| `DCC_TOOLS_CORE_REPORT_ENABLED` | 1 | `0` wyłącza narzędzie `danaco_report` (kod `disabled`). |
| `DCC_TOOLS_CORE_REPORT_MAX_LINES` | 40 | Największa liczba wierszy raportu. |
| `DCC_TOOLS_CORE_RESULTS_DIR` | `$TMPDIR/danaco-tools/activity` | Katalog wyników sesji (rozdział „Katalog wyników”). |
| `DCC_TOOLS_CORE_RESULT_MARGIN_PCT` | 20 | Margines procentowy odejmowany od progu wyniku (od 0 do 90). |
| `DCC_TOOLS_CORE_RESULT_MAX_CHARS` | 10000 | Sufit progu wyniku w znakach. |
| `DCC_TOOLS_CORE_SAVE_PREVIEW_LINES` | 10 | Liczba wierszy podglądu w odpowiedzi po `save_to`. |
| `DCC_TOOLS_CORE_SAVE_TO_OVERWRITE` | 0 | `1` pozwala `save_to` nadpisywać istniejący plik. |
| `DCC_TOOLS_CORE_SAVE_TO_ROOTS` | brak | Dodatkowe korzenie dla bezwzględnych ścieżek `save_to` (dwukropki). |
| `DCC_TOOLS_CORE_SAVINGS_STATS` | 1 | Dodaje `saved_tokens_est` do bloku `meta` przy `meta=full`. |
| `DCC_TOOLS_CORE_SCHEMA_COMPACT` | 1 | `0` wydłuża opisy pól wspólnych o dodatkowe zdanie. |
| `DCC_TOOLS_CORE_SCHEMA_LEVEL` | standard | Poziom schematu: `basic`, `standard` albo `full`. |
| `DCC_TOOLS_CORE_STRUCTURED_OUTPUT` | 0 | `1` dodaje `structuredContent` do odpowiedzi i `outputSchema` do `tools/list`. |
| `DCC_TOOLS_CORE_TEXT_MODE` | render | Postać tekstu: `render` albo `summary` (skrót zamiast treści). |
| `DCC_TOOLS_CORE_VERBOSITY` | normal | Domyślna szczegółowość wyniku: `quiet`, `normal` albo `verbose`. |
| `DCC_TOOLS_FILES_BACKUP` | 0 | `1` włącza kopię pliku przed zapisem i edycją. |
| `DCC_TOOLS_FILES_BACKUP_DIR` | `<DCC_TOOLS_FILES_STATE_DIR>/backups` | Katalog kopii plików. |
| `DCC_TOOLS_FILES_EDIT_BATCH` | 1 | `0` usuwa z `danaco_edit` pole `edits` (edycje wsadowe). |
| `DCC_TOOLS_FILES_EDIT_CONTEXT_LINES` | 0 | Liczba wierszy kontekstu wokół zmiany w wyniku edycji. |
| `DCC_TOOLS_FILES_EDIT_DIFF` | stat | Domyślny diff w wyniku edycji: `none`, `stat` albo `unified`. |
| `DCC_TOOLS_FILES_EDIT_UNDO_KEEP` | 20 | Liczba migawek cofania (`undo`) zachowywanych na sesję. |
| `DCC_TOOLS_FILES_EDIT_VALIDATE` | warn | Kontrola składni po edycji: `off`, `warn` albo `reject`. |
| `DCC_TOOLS_FILES_EDIT_WHITESPACE` | exact | Tolerancja białych znaków w `old_string`: `exact`, `trailing`, `indent` albo `normalize`. |
| `DCC_TOOLS_FILES_GLOB_EXCLUDE_DEFAULT` | vcs | Zestawy wykluczeń `danaco_glob` (`vcs`, `deps`, `build`, `cache`; lista rozdzielona przecinkami). |
| `DCC_TOOLS_FILES_GLOB_MAX_RESULTS` | 1000 | Domyślna liczba wpisów `danaco_glob`. |
| `DCC_TOOLS_FILES_GLOB_TIMEOUT_S` | 30 | Limit czasu przeszukiwania `danaco_glob` w sekundach. |
| `DCC_TOOLS_FILES_GREP_BACKEND` | rg | Program wyszukiwania `danaco_grep` (ripgrep). |
| `DCC_TOOLS_FILES_GREP_COUNT_FIRST_MAX` | 50 | Liczba trafień, powyżej której tryb `adaptive` zwraca liczniki. |
| `DCC_TOOLS_FILES_GREP_MAX_FILESIZE` | 10M | Największy plik przeszukiwany przez `danaco_grep`. |
| `DCC_TOOLS_FILES_GREP_MAX_LINE_CHARS` | 500 | Największa długość wiersza wyniku `danaco_grep` (przy braku `max_columns`). |
| `DCC_TOOLS_FILES_GREP_MAX_MATCHES` | 1000 | Domyślne `head_limit` w `danaco_grep`. |
| `DCC_TOOLS_FILES_GREP_THREADS` | 0 | Liczba wątków `rg`; `0` oznacza automatycznie. |
| `DCC_TOOLS_FILES_GREP_TIMEOUT_S` | 60 | Limit czasu `danaco_grep` w sekundach. |
| `DCC_TOOLS_FILES_MAX_BYTES` | 10485760 | Największy rozmiar pliku i wyniku operacji zapisu w bajtach (kod `too_large`). |
| `DCC_TOOLS_FILES_NOTEBOOK_OUTPUTS` | summary | Domyślne wyjścia w odczycie notebooka: `none`, `summary`, `text` albo `full`. |
| `DCC_TOOLS_FILES_NOTEBOOK_SOURCE_MAX_CHARS` | 2000 | Limit znaków źródła komórki w odczycie notebooka; `0` bez limitu. |
| `DCC_TOOLS_FILES_NOTEBOOK_SYNTAX_CHECK` | 0 | `1` włącza kontrolę składni zmienionych komórek `code`. |
| `DCC_TOOLS_FILES_PATHS_PROTECTED` | brak | Dodatkowe chronione ścieżki (dwukropki); uzupełniają listę z `secrets_guard`. |
| `DCC_TOOLS_FILES_READ_ENCODING_FALLBACK` | utf-8,cp1250,iso-8859-2 | Kolejność kodowań próbowanych przy odczycie, gdy plik nie jest w UTF-8. |
| `DCC_TOOLS_FILES_READ_FULL_MAX_BYTES` | 67108864 | Największy plik czytany w całości w bajtach. |
| `DCC_TOOLS_FILES_READ_IMAGE_MAX_BYTES` | 3500000 | Największy rozmiar obrazu przekazywanego w bloku `image` w bajtach. |
| `DCC_TOOLS_FILES_READ_IMAGE_MAX_DIM` | 2000 | Największy wymiar obrazu w pikselach przed zmniejszeniem. |
| `DCC_TOOLS_FILES_READ_IMAGE_MODE` | block | Obraz w odczycie: `block` (blok `image`) albo `describe` (opis tekstowy). |
| `DCC_TOOLS_FILES_READ_MAX_CHARS` | 10000 | Największa liczba znaków odpowiedzi `danaco_read` (do 10000). |
| `DCC_TOOLS_FILES_READ_MAX_COLUMNS` | 4000 | Największa długość wiersza w `danaco_read`. |
| `DCC_TOOLS_FILES_READ_MAX_LINES` | 2000 | Domyślna liczba wierszy `danaco_read`. |
| `DCC_TOOLS_FILES_READ_NUMBERS` | 1 | Numerowanie wierszy w `danaco_read`; `0` wyłącza. |
| `DCC_TOOLS_FILES_READ_OUTLINE_THRESHOLD` | 0 | Liczba wierszy, powyżej której odczyt bez zakresu zwraca zarys; `0` wyłącza. |
| `DCC_TOOLS_FILES_READ_PDF_IMAGE_PAGES` | 3 | Największa liczba stron PDF zwracanych jako obrazy. |
| `DCC_TOOLS_FILES_READ_PDF_MAX_PAGES` | 20 | Największa liczba stron PDF w jednym odczycie. |
| `DCC_TOOLS_FILES_READ_SNAPSHOT_MAX_KB` | 256 | Największy rozmiar migawki odczytu (dla `diff_since`) w KB. |
| `DCC_TOOLS_FILES_ROOTS_ALLOWED` | brak | Korzenie, w których wolno zapisywać (dwukropki lub przecinki); brak wartości oznacza brak ograniczenia. |
| `DCC_TOOLS_FILES_STALE_CHECK` | 1 | Odrzucanie zapisu pliku zmienionego od odczytu (kod `stale`); `0` wyłącza. |
| `DCC_TOOLS_FILES_STATE_DIR` | `$TMPDIR/danaco-tools/files-state` | Katalog stanu: migawki odczytów, cofanie i kopie. |
| `DCC_TOOLS_FILES_WRITE_DIFF` | stat | Domyślny diff w wyniku `danaco_write`: `none`, `stat` albo `unified`. |
| `DCC_TOOLS_FILES_WRITE_SKIP_IDENTICAL` | 1 | Pomijanie zapisu, gdy treść jest identyczna z plikiem. |
| `DCC_TOOLS_FILES_WRITE_VALIDATE` | warn | Kontrola składni przy zapisie: `off`, `warn` albo `reject`. |
| `DCC_TOOLS_SHELL_COLLAPSE_CR` | 1 | Zwijanie nadpisań wiersza znakiem powrotu karetki w wyjściu. |
| `DCC_TOOLS_SHELL_COLLAPSE_REPEATS` | 1 | Zwijanie kolejnych identycznych wierszy wyjścia do postaci `wiersz (×N)`. |
| `DCC_TOOLS_SHELL_ENV_ALLOWED` | DANACO_SESSION,TMPDIR | Zmienne środowiska, które pole `env` może ustawić poleceniu. |
| `DCC_TOOLS_SHELL_FOREGROUND` | 1 | `0` odrzuca polecenia na pierwszym planie (dozwolone tylko `background=true`). |
| `DCC_TOOLS_SHELL_JOBS_DIGEST` | 1 | Zapis zdarzeń zadań w tle w dzienniku aktywności. |
| `DCC_TOOLS_SHELL_JOBS_DIR` | `$TMPDIR/danaco-tools/shell-jobs` | Katalog zadań w tle (wyjście, stan, postęp). |
| `DCC_TOOLS_SHELL_JOBS_KEEP_DAYS` | 2 | Liczba dni przechowywania zakończonych zadań w tle. |
| `DCC_TOOLS_SHELL_JOBS_MAX` | 8 | Największa liczba jednocześnie działających zadań w tle (najmniej 1). |
| `DCC_TOOLS_SHELL_JOBS_STALL_S` | 300 | Liczba sekund bez wyjścia, po której zadanie w tle ma etykietę stanu `STALL`; `0` wyłącza. |
| `DCC_TOOLS_SHELL_JOBS_WAIT_MAX_S` | 120 | Sufit pola `wait_s` w `danaco_shell_job` w sekundach. |
| `DCC_TOOLS_SHELL_JOB_PROGRESS` | brak | Zmienna ustawiana przez serwer w środowisku zadania w tle; wskazuje plik, do którego zadanie zapisuje postęp (wiersz z liczbą i znakiem %). Serwer jej nie czyta. |
| `DCC_TOOLS_SHELL_LIMIT_CPU_S` | 0 | Sufit pola `max_cpu_s` w sekundach; `0` bez sufitu. |
| `DCC_TOOLS_SHELL_LIMIT_MEM_MB` | 0 | Sufit pola `max_mem_mb` w MB; `0` bez sufitu. |
| `DCC_TOOLS_SHELL_OUTPUT_HEAD_RATIO` | 0.375 | Udział głowy w wyjściu ucinanym w trybie `head_tail` (od 0.05 do 0.95). |
| `DCC_TOOLS_SHELL_OUTPUT_MAX_CHARS` | 4000 | Domyślne `max_output_chars` (do 10000). |
| `DCC_TOOLS_SHELL_OUTPUT_MODE` | auto | Domyślny tryb wyjścia: `auto`, `head_tail`, `head`, `tail`, `stderr`, `errors`, `summary` albo `none`. |
| `DCC_TOOLS_SHELL_QUIET_ON_SUCCESS` | 0 | `1` zwraca przy kodzie 0 tylko wiersz `OK`. |
| `DCC_TOOLS_SHELL_STRIP_ANSI` | 1 | Usuwanie sekwencji ANSI z wyjścia. |
| `DCC_TOOLS_SHELL_TIMEOUT_DEFAULT_S` | 120 | Domyślny limit czasu polecenia na pierwszym planie w sekundach. |
| `DCC_TOOLS_SHELL_TIMEOUT_MAX_S` | 86400 | Sufit pola `timeout_s` w sekundach. |
| `DCC_TOOLS_SHELL_USAGE` | 1 | Dołączanie zużycia procesora i pamięci zadania w tle do wyniku. |
| `DCC_TOOLS_TASKS_AUTO_UNBLOCK` | 1 | Automatyczne zdejmowanie blokady z zadań, których blokady zostały zakończone. |
| `DCC_TOOLS_TASKS_BOARD_SYNC` | 1 | Zapis tablicy `tasks.md` w katalogu wyników przy każdej zmianie. |
| `DCC_TOOLS_TASKS_DEDUPE` | 0 | Domyślna wartość pola `dedupe` przy tworzeniu zadań. |
| `DCC_TOOLS_TASKS_DIR` | `$DANACO_SESSION/tasks`, a bez sesji `$TMPDIR/danaco-tools/tasks` | Katalog magazynu zadań (plik JSON na sesję). |
| `DCC_TOOLS_TASKS_HISTORY_KEEP` | 50 | Liczba wpisów historii zachowywanych na zadanie. |
| `DCC_TOOLS_TASKS_LIST_DONE_DAYS` | 7 | Liczba dni, przez które zakończone zadania są widoczne na liście. |
| `DCC_TOOLS_TASKS_LIST_FORMAT` | compact | Domyślny format listy zadań. |
| `DCC_TOOLS_TASKS_MAX` | 500 | Największa liczba zadań w sesji (kod `limit`). |
| `DCC_TOOLS_TASKS_NATIVE_DIR` | `$CLAUDE_CONFIG_DIR/tasks` | Katalog mirror zadań w układzie Code CLI. |
| `DCC_TOOLS_TASKS_NATIVE_SYNC` | 1 | Zapis mirror zadań w układzie Code CLI (wymaga `CLAUDE_CODE_SESSION_ID`). |
| `DCC_TOOLS_WEB_FETCH_BATCH` | 0 | `1` włącza pobieranie wsadowe. |
| `DCC_TOOLS_WEB_FETCH_BATCH_MAX` | 8 | Największa liczba adresów we wsadzie. |
| `DCC_TOOLS_WEB_FETCH_CACHE_TTL_S` | 900 | Czas życia pamięci podręcznej pobrań w sekundach; `0` wyłącza. |
| `DCC_TOOLS_WEB_FETCH_COMPRESSION` | 1 | Żądanie skompresowanych odpowiedzi (gzip). |
| `DCC_TOOLS_WEB_FETCH_IMAGES` | alt | Domyślna obsługa obrazów: `drop` albo `alt`. |
| `DCC_TOOLS_WEB_FETCH_LINKS` | inline | Domyślna obsługa odnośników: `inline`, `list` albo `none`. |
| `DCC_TOOLS_WEB_FETCH_MAIN_ONLY` | 1 | Domyślnie tylko treść główna strony. |
| `DCC_TOOLS_WEB_FETCH_MAX_BYTES` | 2097152 | Największy pobierany rozmiar z jednego adresu po dekompresji w bajtach. |
| `DCC_TOOLS_WEB_FETCH_OUTLINE_THRESHOLD` | 0 | Liczba bajtów, powyżej której strona bez zakresu zwraca zarys; `0` wyłącza. |
| `DCC_TOOLS_WEB_FETCH_PAGE_BYTES` | 9500 | Domyślny rozmiar fragmentu wyniku (`max_bytes`) w bajtach. |
| `DCC_TOOLS_WEB_FETCH_RETRIES` | 1 | Liczba powtórzeń po błędzie sieci, 429 i 5xx. |
| `DCC_TOOLS_WEB_FETCH_REVALIDATE` | 1 | Warunkowe żądania GET przy odświeżaniu pamięci podręcznej. |
| `DCC_TOOLS_WEB_FETCH_TIMEOUT_S` | 30 | Limit czasu pobrania w sekundach. |
| `DCC_TOOLS_WEB_FETCH_USER_AGENT` | DanacoAgent/1.0 | Nagłówek `User-Agent` żądań. |
| `DCC_TOOLS_WEB_HOSTS_DENIED` | brak | Odrzucane nazwy hostów, domeny, adresy i sieci CIDR (kod `ssrf_blocked`). |
| `DCC_TOOLS_WEB_LOCAL_ALLOWED` | 0 | `1` zdejmuje kontrolę adresów lokalnych i prywatnych; `HOSTS_DENIED` działa nadal. |

## Uruchomienie i wdrożenie
Serwer uruchamia się jako proces stdio; klient wysyła `initialize`, `notifications/initialized` i `tools/list`. Przykład dla serwera programów (po jednym obiekcie JSON na wiersz, odpowiedź na `tools/list` ma `id` równy 2):

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"reczny","version":"1"}}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  | env -i PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -I /danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-programs-mcp.py
```

Kod wyjścia serwera po zamknięciu wejścia wynosi `0`. Plik `/danaco-nexus/danaco-config/danaco-mcp-programs-config/servers.tsv` wymienia serwery (kolumny rozdzielone tabulatorem: nazwa serwera, plik w katalogu):

| Nazwa | Plik |
|---|---|
| `danaco-programs-mcp` | `danaco-programs-mcp.py` |
| `danaco-agents-mcp` | `danaco-agents-mcp.py` |
| `danaco-files-mcp` | `danaco-files-mcp.py` |
| `danaco-shell-mcp` | `danaco-shell-mcp.py` |
| `danaco-web-mcp` | `danaco-web-mcp.py` |
| `danaco-tasks-mcp` | `danaco-tasks-mcp.py` |

Serwery z `servers.tsv` trafiają do sesji wyłącznie z pliku uruchomienia profilu (`launch.json`, sekcja `mcp_servers`, render profilu w `/danaco-nexus/danaco-config/danaco-code-cli-config`); launcher podaje je przez `--mcp-config`. Skrypt `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy` porównuje pliki uruchomienia profili głównych kont `danaco-official` i `danaco-agent` z `servers.tsv`:

| Wywołanie | Działanie | Kod wyjścia |
|---|---|---|
| `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy --check` | porównanie bez zmian; zgłasza różnice i dawne rejestracje zakresu user w `.claude.json` katalogu konfiguracji konta | `0` bez różnic, `1` przy różnicach |
| `sudo /danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy` | usuwa dawne rejestracje zakresu user na bieżącym serwerze | `0` po wykonaniu, `1` bez uprawnień roota |
| `--server danaco-nexus\|danaco-server` | wskazuje serwer (domyślnie nazwa hosta) | `64` dla innej nazwy |
| `--accounts "K1 K2"` | konta profili głównych (domyślnie `danaco-official danaco-agent`) | — |
| `--account-config KATALOG` | katalog próbny z plikami `launch.json` i `.claude.json` zamiast kont (bez roota) | — |

Nazwa serwera daje prefiks narzędzi `mcp__<serwer>__…`. Kolejny serwer dopisuje się wierszem `nazwa<TAB>plik` w `servers.tsv`.

## Testy
Testy leżą w `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests` (opis: `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/README.md`). Polecenie wszystkich testów (pytest 9, Python 3.13):

```bash
cd /danaco-nexus/danaco-config/danaco-mcp-programs-config
PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider tests
```

Kod wyjścia `0` oznacza komplet zaliczony. Test zgodności tego dokumentu z kodem:

```bash
cd /danaco-nexus/danaco-config/danaco-mcp-programs-config
PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_readme_contract.py
```

Test porównuje z `tools/list` (poziomy `basic`, `standard`, `full` każdego serwera z `servers.tsv`) nazwy 25 narzędzi i wiersz po wierszu tabele parametrów, z kodem katalogu listę 134 zmiennych, z `mcp_core.ERROR_CODES` listę kodów błędów, a z `activity.STATUS_LABELS` stany dziennika. Po zmianie schematu narzędzia tabelę generuje polecenie `DCC_README_DUMP=1 pytest -q -s -k dump /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_readme_contract.py` (wypisuje tabele na standardowe wyjście).

## Kto korzysta
Sesje Danaco Code CLI kont `danaco-official` i `danaco-agent` na obu serwerach; profile Danaco Code CLI (`danaco-code-cli-config`, sekcje `mcp_servers` i `programs`); hook `danaco-programs-hook` (zalicza `danaco_programs_describe` i `danaco_vm_catalog` z polem `pool`); hook trybów pracy (`/danaco-nexus/danaco-config/danaco-server-config/hooks/work-mode`, importuje `background_agents.py`); aplikacja desktop (odczyt `preview.json` i katalogu wyników); `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy`; kontrola dryfu `danaco-config-drift-check`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | danaco-official | tak |
| `servers.tsv` | serwery MCP: nazwa i plik | danaco-official | tak |
| `danaco-programs-mcp.py` | serwer MCP programów i maszyn | danaco-official | tak |
| `danaco-programs.py` | wywołanie programów katalogu z wiersza poleceń | danaco-official | tak |
| `assignment.py` | wczytanie i ocena przydziału programów, normalizacja nazw kategorii | danaco-official | tak |
| `mcp_environment.py` | lista dozwolona zmiennych środowiska serwerów MCP i poleceń `danaco_programs_run` | danaco-official | tak |
| `danaco-agents-mcp.py` | serwer MCP agentów w tle | danaco-official | tak |
| `danaco-agents.py` | wywołanie agentów w tle z wiersza poleceń | danaco-official | tak |
| `background_agents.py` | logika agentów w tle: stan, proces w tle (`runner`), wiadomości, wznowienie, widoki poleceń `/zespol-agenci-lista`, `/zespol-agenci-podglad`, `/zespol-agenci-napisz` i powiadomień | danaco-official | tak |
| `agent_registry.py` | rejestr agentów wszystkich sesji: pułap łączny, guard głębokości, dane podglądu (`publish` dla usługi `danaco-agents-preview`) | danaco-official | tak |
| `agent_display.py` | układ komunikatów o agentach (cel, zadanie, wiadomość, konto z limitem, liczniki); nie czyta tokenów kont | danaco-official | tak |
| `danaco-files-mcp.py` | serwer MCP narzędzi plikowych | danaco-official | tak |
| `files_read_tools.py` | narzędzia `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_stat` | danaco-official | tak |
| `files_write_tools.py` | narzędzia `danaco_write`, `danaco_edit`, `danaco_notebook_edit` | danaco-official | tak |
| `files_ops.py` | operacje plikowe: kodowania, obrazy, PDF, uruchamianie programów pomocniczych | danaco-official | tak |
| `files_search.py` | wyszukiwanie plików i treści (glob, ripgrep) | danaco-official | tak |
| `files_state.py` | stan odczytów (migawki, skróty) dla kontroli `stale` | danaco-official | tak |
| `danaco-shell-mcp.py` | serwer MCP powłoki: `danaco_shell`, `danaco_shell_job` | danaco-official | tak |
| `shell_jobs.py` | zadania powłoki w tle: proces, wyjście, stan, postęp | danaco-official | tak |
| `danaco-web-mcp.py` | serwer MCP pobierania stron: `danaco_web_fetch` | danaco-official | tak |
| `web_http.py` | klient http: kontrola adresów, przekierowania, pamięć podręczna, ponowienia | danaco-official | tak |
| `web_render.py` | konwersja stron do markdown, tekstu, odnośników i nagłówków | danaco-official | tak |
| `danaco-tasks-mcp.py` | serwer MCP zadań i raportu: `danaco_task_*`, `danaco_report` | danaco-official | tak |
| `tasks_store.py` | magazyn zadań: pola, zależności, historia, rewizje | danaco-official | tak |
| `tasks_views.py` | widoki zadań: list, summary, board, tree, tablica `tasks.md` | danaco-official | tak |
| `report_tool.py` | składanie raportu sesji z dziennika aktywności i zadań | danaco-official | tak |
| `mcp_core.py` | wspólny rdzeń serwerów MCP: protokół, argumenty, zapis nadwyżki wyniku, `ToolSpec`, koperta wyniku, ustawienia | danaco-official | tak |
| `mcp_guard.py` | ochrona ścieżek, maskowanie wyjścia i dziennik decyzji | danaco-official | tak |
| `cache.py` | `etag`, „bez zmian”, pamięć podręczna LRU, migawki kursora | danaco-official | tak |
| `activity.py` | digest po polsku i dziennik aktywności (`activity.jsonl`, `activity.md`) | danaco-official | tak |
| `results_output.py` | katalog wyników sesji i zapis `save_to` | danaco-official | tak |
| `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/` | kontrola rejestracji serwerów MCP względem profili kont | danaco-official | tak |
| `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/` | testy serwerów, rdzenia, guarda, kontraktu narzędzi, rejestru, wdrożenia i zgodności README | danaco-official | tak |

## Sprzątanie
Zadania `danaco_programs_run` zostawiają katalogi w `/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>/{input,output}` (poza skrzynką `danaco-cloud`; czyszczone po 7 dniach przez tmpfiles). Wpisy rejestru agentów zakończonych starsze niż 24 godziny usuwa rezerwacja kolejnego agenta; katalogi `<sesja>/` agentów starsze niż 14 dni usuwa się przez `rm` (kosz). Na danaco-server kopia katalogu programów leży w `.cache/danaco-programs` w katalogu domowym konta i serwer odświeża ją sam. Dzienniki aktywności starsze niż `DCC_TOOLS_CORE_ACTIVITY_KEEP_DAYS` dni usuwa zapis nowego zdarzenia; zakończone zadania powłoki w tle starsze niż `DCC_TOOLS_SHELL_JOBS_KEEP_DAYS` dni usuwa `danaco_shell_job` z `action=purge` oraz kolejne uruchomienie zadania. Pamięć podręczna Pythona (`__pycache__/`) jest wyłączona z repozytorium.
