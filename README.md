# danaco-mcp-programs-config — serwery MCP programów i agentów w tle

## Cel
Serwery MCP (stdio) `danaco-programs-mcp` i `danaco-agents-mcp`. Programy serwera są udostępniane modelom wyłącznie jako narzędzia serwera MCP `danaco-programs-mcp` (nie przez konfigurację zarządzaną). Nazwy narzędzi mają prefiks `danaco_`, parametry są w snake_case; dawne nazwy (polskie, `search`, `list`, `run`, `vm`, `programs_<kategoria>` i podobne) nie istnieją, a hook trybów pracy odrzuca je ze wskazaniem nazwy bieżącej.

Zasady narzędzi (wzór Code CLI, projekt `mcp-tools-redesign.md` koordynatora z 2026-10-29):
- pełna nazwa `mcp__<serwer>__<narzędzie>` w zbiorze `[a-zA-Z0-9_-]`, najwyżej 64 znaki;
- opis: pierwsze zdanie do 160 znaków, całość do 2000 znaków, sekcja `# Instrukcje`, zakazy `NIE`/`NIGDY`, przykłady; nazwy innych narzędzi wstawia serwer z tabeli `TOOL_NAMES`;
- schemat wejścia płaski, `additionalProperties: false`, opis każdego pola pełnym zdaniem z wartością domyślną; **dozwolony wyjątek:** pola nie-skalarne (tablica albo obiekt, np. `ranges`, `edits`, `paths`, `tags`, `headers`) wolno stosować tam, gdzie dają realną funkcję — pole ma wtedy `type: array|object`, opis pełnym zdaniem z wartością domyślną, a jego ścieżki plikowe pozostają na wierzchu wejścia (hooki czytają tylko pola napisowe i listy napisów); serwery `danaco-programs-mcp` i `danaco-agents-mcp` zostają bez pól nie-skalarnych poza istniejącymi `files` i `write_scope`; serwer odrzuca pola spoza schematu i wartości spoza zakresu komunikatem „Błąd argumentów: …” (`isError: true`), liczby i wartości logiczne podane napisem przyjmuje;
- każde narzędzie ma `title` i `annotations` (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`).

### Serwer `danaco-programs-mcp`
| Narzędzie | Parametry | Wynik |
|---|---|---|
| `danaco_programs_search` | `query`, `category`, `kind` (`all`, `programs`, `skills`), `limit` | tekst |
| `danaco_programs_catalog` | `category` (brak = wykaz kategorii) | tekst |
| `danaco_programs_describe` | `name`, `include_skill` | tekst |
| `danaco_programs_run` | `command`, `files`, `results_dir`, `timeout_s`, `keep_job` | tekst i `structuredContent` (`outputSchema`): `type` (`success`, `timeout`, `blocked`, `error`), `message`, `exitCode`, `durationMs`, `bytes`, `truncated`, `stdoutPath`, `stderrPath`, `resultsDir`, `files`, `job` |
| `danaco_vm_catalog` | `pool` (brak = wykaz maszyn), `include_skill` | tekst |

Procedurę kolejnych kroków (wybór, karta, uruchomienie, maszyny) opisuje skill pluginu `/danaco-nexus/danaco-config/danaco-code-cli-config/plugin/skills/danaco-programs/SKILL.md`.

Na danaco-nexus serwer czyta katalog `/danaco-nexus/danaco-programs/catalog` i liczy lokalnie. Na pozostałych serwerach kopiuje katalog z nexusa, a `danaco_programs_run` wykonuje zadanie na nexusie przez `ssh danaco-nexus` w katalogu `/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>` (podkatalogi `input` i `output`; w poleceniu `$INPUT_DIR` i `$OUTPUT_DIR`).

Ujawnianie katalogu w trzech etapach:
| Etap | Źródło | Limit |
|---|---|---|
| 1 | instrukcja serwera: kategorie z liczbą programów | 500 znaków opisu na kategorię |
| 2 | `danaco_programs_catalog` z `category`: programy kategorii | 250 znaków na program |
| 3 | `danaco_programs_describe`: karta programu i skill | 1500 znaków opisu; skill w całości do granicy wyniku |

Limity: opis serwera (instrukcja i opisy narzędzi) mieści się w 40000 znaków (`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH`); wynik narzędzia nie przekracza 10000 znaków (`MAX_MCP_OUTPUT_TOKENS=4000`), a nadwyżka leży w pliku, którego ścieżkę podaje odpowiedź (`$TMPDIR/danaco-programs-results/`, 0600, usuwane po 2 dobach). `danaco_programs_run` zwraca stdout i stderr po najwyżej 4000 znaków; całość leży w `output-stdout.txt` i `output-stderr.txt` w `results_dir`.

Układ katalogu programów: `/danaco-nexus/danaco-programs/catalog/registry/<kategoria>.json` (klucz `tools`; pola wpisu: `command`, `category`, `purpose`, `when_to_use`, `skill`, `skill_optional`, `aliases`, `short_description`, `detailed_description`, `path`, `version`, `verified`), `/danaco-nexus/danaco-programs/catalog/skills/<nazwa>/SKILL.md`, `categories.json`, `aliases.json`, `vms.json`. Wykaz maszyn `vms.json`: klucze `command`, `common_skill`, `queue`, `groups`, `vms`; pola pul `system`, `description`, `slots`, `profiles`, `skill`, `wrapper`, `kind`, `resources`, `limits`, `role_limits`, `permissions`, `template`.

Środowisko: serwer uruchamia się ponownie z samymi zmiennymi z listy dozwolonej (`mcp_environment.py`; `CLAUDE_CODE_MCP_ALLOWLIST_ENV=0` zostaje, filtr działa w serwerze), a polecenia `danaco_programs_run` dziedziczą wyłącznie zestaw systemowy. Zmienne niosące poświadczenia (`TOKEN`, `SECRET`, `PASSWORD`, `API_KEY`, `AUTH` w nazwie) nie przechodzą nigdy, w tym `CLAUDE_CODE_MESSAGING_TOKEN`. Wyjątek dotyczy tylko rodziny zmiennych sterujących własnych narzędzi (`DCC_TOOLS_…`, `DANACO_CODE_CLI_TOOLS_…`): tam fragment blokuje zmienną wyłącznie jako cały człon nazwy rozdzielony `_` (`…_API_KEY`, `…_TOKEN`, `…_PASSWORD`), więc naturalne nazwy z liczbą mnogą (`DCC_TOOLS_CORE_BUDGET_TOKENS`, `DCC_TOOLS_FILES_SECRETS_PATHS`) przechodzą; nazwy spoza rodziny (np. `DANACO_PASSWORD`, `GITHUB_TOKEN`) podlegają dotychczasowemu dopasowaniu podciągu.

### Przydział programów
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
- `danaco_programs_run` odmawia polecenia (wynik `type: blocked`), w którym któreś słowo (po odcięciu ścieżki) jest nazwą programu katalogu spoza przydziału; wrappery z `aliases` podlegają przydziałowi pozycji głównej; to kontrola komunikatu, a granicę stanowi ścieżka poleceń profilu;
- `danaco_vm_catalog` nie podlega przydziałowi programów; pole `pool` przyjmuje też wspólną nazwę pul z pola `groups` (`design-studio`).

### Serwer `danaco-agents-mcp`
| Narzędzie | Parametry |
|---|---|
| `danaco_agent_start` | `task`, `description`, `type`, `role`, `model`, `effort`, `directory`, `max_turns`, `budget_usd`, `write_scope`, `worktree` |
| `danaco_agent_result` | `number`, `wait_s`, `full`; wynik tekstowy i `structuredContent` (`outputSchema`): `number`, `state` (`starting`, `working`, `ready`, `finished`, `error`, `stopped`), `type`, `model`, `description`, `duration`, `costUsd`, `resultPath`, `message` |
| `danaco_agent_send` | `number`, `text` |
| `danaco_agent_stop` | `number` |
| `danaco_agent_list` | `state` (`all`, `working`, `finished`, `failed`, `stopped`) |

Lista modeli w polu `model` pochodzi z konfiguracji agentów (`agents.json` i zmienna konta `DCC_BACKGROUND_AGENTS_ALLOWED_MODELS`); serwer przyjmuje nazwę krótką albo pełny identyfikator. Procedurę kolejnych kroków opisuje skill pluginu `/danaco-nexus/danaco-config/danaco-code-cli-config/plugin/skills/danaco-agents/SKILL.md`.

Agent w tle to osobny proces Danaco Code CLI uruchamiany przez bramę API; konto modelu wybiera brama. Limity:
- na sesję: `DCC_BACKGROUND_AGENTS_RUNNING_LIMIT` (`limit_jednoczesnych` z `agents.json`);
- łącznie na serwerze: 1000 agentów pracujących we wszystkich sesjach i kontach (`agent_registry.py`, `TOTAL_LIMIT`); 1001. agent jest odrzucany także przy wznowieniu zakończonego agenta;
- głębokość 1: agent w tle nie uruchamia kolejnych agentów w tle (zmienna `DANACO_SUBAGENT=1` albo sesja zapisana w rejestrze jako agent);
- raport agenta: `danaco_agent_result` skraca wynik do 40 wierszy i 4000 znaków, `full=true` zwraca najwyżej 10000 znaków; całość zawsze leży w `wynik.txt` w katalogu agenta.

Rejestr agentów `/<serwer>/danaco-cache/system/background-agents/` (katalog 1777 zakłada wpis tmpfiles): jeden plik `<konto>.<sesja>.<numer>.json` na agenta (stan, cel, zużycie, `parent_session`, rola `background`; bez treści zadania i bez tokenów), `.lock` (rezerwacja miejsca w pułapie łącznym), `preview.json` (zapisuje usługa podglądu, nie serwer MCP).

Dane podglądu dla aplikacji desktop: `preview.json` (0640, grupa `danaco-official`) zapisuje wyłącznie usługa `danaco-agents-preview` (`python3 agent_registry.py publish`, odświeżanie co 2 s; jednorazowo `publish --once`, bez zapisu: `agent_registry.py preview`). Usługa działa pod kontem usługowym z grupą `danaco-agents-users-access`, scala wpisy rejestru z widokiem sesji bramy API (`/run/danaco-api-gateway/sessions.json`) i dopisuje konto z puli oraz liczniki żądań i tokenów; serwery MCP działają pod kontem sesji, nie mają tej grupy i nie czytają danych bramy. Struktura: `schema_version`, `generated_at`, `total_limit`, `totals{running,agents,cost_usd}`, `sessions[]{session,account,role,profile,gateway,agents[]{number,agent_id,type,team_role,model,goal,state,started_at,ended_at,last_step,model_account,usage{cost_usd,turns,input_tokens,output_tokens,cache_read_tokens,cache_write_tokens},gateway{pool_account,model,requests,errors,input_tokens,output_tokens,cache_read_tokens,cache_write_tokens,first_seen,last_seen,last_status}}}`; sekcja `gateway` ma wartość `null` bez odczytu widoku bramy. Stany: `starting`, `working`, `ready`, `finished`, `error`, `stopped`.

Podłączenie serwerów: serwery z `servers.tsv` trafiają do sesji wyłącznie z pliku uruchomienia profilu (`launch.json`, sekcja `mcp_servers`, render profilu w `danaco-code-cli-config`; launcher podaje je przez `--mcp-config`). `deploy/danaco-mcp-deploy --check` porównuje pliki uruchomienia profili głównych kont `danaco-official` i `danaco-agent` z `servers.tsv` i zgłasza dawne rejestracje zakresu user w `.claude.json` katalogu konfiguracji konta; bez `--check` usuwa te rejestracje. Nazwa serwera daje prefiks narzędzi `mcp__danaco-programs-mcp__…` i `mcp__danaco-agents-mcp__…`. Kolejne serwery dopisuje się wierszem `nazwa<TAB>plik` w `servers.tsv`.

## Rdzeń wspólny (`mcp_core.py`) i warstwa ochrony (`mcp_guard.py`)
Wszystkie serwery z `servers.tsv` (`danaco-programs-mcp`, `danaco-agents-mcp`, `danaco-files-mcp`, `danaco-shell-mcp`, `danaco-web-mcp`, `danaco-tasks-mcp`) działają na jednym rdzeniu, tylko z biblioteką standardową, w płaskim układzie plików tego katalogu (`sys.path.insert(0, dirname(realpath(__file__)))`):

| Moduł | Rola |
|---|---|
| `mcp_core.py` | `Server` (protokół JSON-RPC po stdio, wątek na wywołanie, `OUTPUT_LOCK`), `schema()`, `text_argument`/`number_argument`/`integer_argument`/`boolean_argument`/`choice_argument`, `ArgumentError`, `deliver`/`store_overflow`/`finalize_text` (przelew wyniku powyżej 10000 znaków do pliku 0600), `session_id()`, `read_tool_hint()`, hierarchia ustawień `setting()`, `ToolSpec` z polami wspólnymi, poziomami schematu i kopertą wyniku, `render_text`/`lint_text`, błędy zwarte |
| `mcp_guard.py` | `check_path(op, path)` (rzuca `PolicyDenied`, kod `protected_path`), `filter_paths`, `partition_paths`, `mask`, `audit`, `status` |
| `cache.py` | `etag`, odpowiedź „bez zmian” (`unchanged_since`), `ContentCache` (LRU w pamięci i na dysku), `SnapshotStore` (migawki dla `cursor`) |
| `activity.py` | digest po polsku, dziennik `activity.jsonl` i `activity.md` (jedno źródło formatu strumienia zdarzeń widoku verbose). Pole `status` zdarzenia: `ok` (OK), `unchanged` (BEZ ZMIAN), `error` (BŁĄD), `denied` (ODMOWA), `limit` (LIMIT), `running` (W TOKU), `exited` (KOD n; zadanie zakończone kodem wyjścia ≠ 0, kod w polu `exit_code`) i `stopped` (ZATRZYMANO; zadanie zatrzymane na żądanie). `exited` i `stopped` nie są błędami narzędzia; wynik narzędzia po kodzie ≠ 0 nadal ma `isError`. Kolumna statusu w `activity.md` ma 10 znaków |
| `results_output.py` | katalog wyników sesji (`DCC_TOOLS_CORE_RESULTS_DIR`) i zapis `save_to` |

Serwery istniejące przekazują do rdzenia swoje krotki `(obsługa, tytuł, opis, schemat, adnotacje, schemat wyniku)` bez zmian; przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1` ich `tools/list` jest identyczny bajt w bajt jak przed wprowadzeniem rdzenia (zrzut porównawczy: `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/tools_list_snapshot.py`). Typ `ToolSpec` jest przygotowany dla kolejnych serwerów narzędzi (dopisywanych razem z ich plikami do `servers.tsv`); opisuje narzędzie nowego typu: rdzeń dokłada pola wspólne wg macierzy `COMMON_MATRIX` (`verbosity`, `fields`, `format`, `meta`, `budget_tokens`, `unchanged_since`, `cursor`, `save_to`, `note`; przy kolizji z polem własnym `format` pole wspólne nazywa się `result_format`), buduje kopertę wyniku i (przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1`) `outputSchema` z kopertą (wymagane tylko `ok`; pozostałe pola: `meta`, `digest`, `saved_to`, `unchanged`, `etag`, `next_cursor`, `error`, `activity`), renderuje tekst funkcją danych (`text`, `json`, `markdown`, `compact`; `quiet` i `verbose`; `DCC_TOOLS_CORE_TEXT_MODE=summary`) i zapisuje zdarzenie w dzienniku aktywności po każdym wywołaniu.

Konwencje:
- **Zmienne:** głowa grupy `DANACO_CODE_CLI_TOOLS_<OBSZAR>_ENABLED` (obszary `FILES`, `SHELL`, `WEB`, `TASKS`, `CORE`; domyślnie `1`; `0` wyłącza obszar, dla `CORE` także dziennik aktywności i zdarzenia widoku), członkowie `DCC_TOOLS_<OBSZAR>_<PARAMETR>`; wszystkie wielkimi literami, każda z wartością domyślną w kodzie.
- **Hierarchia ustawień:** pole wywołania > `DCC_TOOLS_<OBSZAR>_<PARAMETR>` > `DCC_TOOLS_CORE_<PARAMETR>` > wartość domyślna; nieczytelna wartość zmiennej daje następny poziom i wpis ostrzeżenia w dzienniku bezpieczeństwa (bez wartości).
- **Poziomy schematu** (`DCC_TOOLS_CORE_SCHEMA_LEVEL`): `basic` (pola własne narzędzia i `verbosity`), `standard` (domyślnie; dodaje `fields`, `format`, `unchanged_since`, `cursor`, `save_to` oraz pola własne oznaczone `S`), `full` (dodaje `meta`, `budget_tokens`, `note` i pola `F`). Pole spoza poziomu jest odrzucane z komunikatem podającym poziom, na którym jest dostępne (`standard` albo `full`). Opisy pól wspólnych mają najwyżej 80 znaków (`DCC_TOOLS_CORE_SCHEMA_COMPACT=1`).
- **Filtr narzędzi konta:** głowa `DANACO_CODE_CLI_MAIN_AGENT_<OBSZAR>_TOOLS_FILTER_ENABLED=1` włącza listę `DCC_MAIN_AGENT_<OBSZAR>_TOOLS_ALLOWED` (nazwy rozdzielone przecinkami; bez głowy lista nie obowiązuje); narzędzie spoza listy odmawia przy wywołaniu, `tools/list` zostaje pełny.
- **Błędy zwarte:** `ERR <kod>: <komunikat>` i opcjonalnie `hint: <poprawne wywołanie>`; kody: `not_found`, `protected_path`, `stale`, `no_match`, `ambiguous`, `too_large`, `binary`, `timeout`, `cursor_expired`, `disabled`, `invalid_argument`, `limit`, `ssrf_blocked`, `permission` (brak uprawnień systemu plików), `exists` (cel już istnieje), `loop` (pętla dowiązań albo przekierowań), `network` (błąd połączenia, DNS, TLS albo przekroczenie limitu czasu sieci) oraz `internal` (wyłącznie nieprzewidziany wyjątek narzędzia).
- **Wynik narzędzia nowego typu:** `ToolResult.blocks` dodaje bloki `content` (np. obraz) po bloku tekstowym, tylko w odpowiedzi bez błędu; `ToolResult.is_error` ustawia `isError:true` i `ok:false` przy wyniku, który niesie treść (np. kod wyjścia polecenia różny od zera). Klucz `unchanged` koperty oznacza wyłącznie odpowiedź na `unchanged_since` i jest zarezerwowany dla rdzenia (rdzeń usuwa go z `ToolResult.data`; narzędzie używa własnej nazwy, np. `identical`). Zapis `save_to` musi być traktowany przez hooki jako cel zapisu.
- **Kanał do modelu: sam tekst.** Sonda Code CLI wykazała, że gdy odpowiedź ma `structuredContent`, Code CLI podaje modelowi wyłącznie ten JSON i pomija tekst `content`. Dlatego domyślnie (`DCC_TOOLS_CORE_STRUCTURED_OUTPUT=0`) odpowiedzi wszystkich serwerów, także `danaco-programs-mcp` i `danaco-agents-mcp`, nie mają `structuredContent`, a `tools/list` nie deklaruje `outputSchema`: model dostaje czysty tekst z `render_text` (albo tekst serwera istniejącego). `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1` przywraca `structuredContent` i `outputSchema` dla klientów, które ich wymagają (`tools/list` serwerów istniejących jest wtedy bajt w bajt taki jak przed wprowadzeniem rdzenia). Pełna koperta (`ok`, `meta`, `digest`, `etag`, `next_cursor`, pola narzędzia, `error`) trafia zawsze do dziennika `structured.jsonl` w katalogu wyników sesji (jeden wiersz JSON na wywołanie: `request_id` JSON-RPC, `tool`, `session`, `status`, `seq` wiersza dziennika aktywności, `data`; poświadczenia zamaskowane, napisy przycięte do 4000 znaków); przy `DCC_TOOLS_CORE_ACTIVITY_LEVEL=off` albo `DANACO_CODE_CLI_TOOLS_CORE_ENABLED=0` rekord nie powstaje.
- **Rama i treść dosłowna:** `lint_text` sprawdza tylko ramę dodaną przez narzędzie (wiersze sterujące, nagłówki wyniku, potwierdzenia, echo wejścia). Treść pobraną albo odczytaną (dokument, plik, strona) narzędzie oznacza w `ToolResult.verbatim` (napis albo lista fragmentów obecnych w `text`; sam `verbatim` bez `text` staje się tekstem wyniku) — rdzeń pomija ją w lincie, więc nagłówki Markdown strony nie są naruszeniem, a nagłówek dodany przez narzędzie jest. Naruszenia trafiają do dziennika bezpieczeństwa (zdarzenie `lint`) i nie blokują odpowiedzi. Serwer istniejący może zgłosić narzędzia, których tekst w całości składa serwer, parametrem `Server(lint_tools=…)`; `danaco-programs-mcp` zgłasza `danaco_programs_search`, `danaco_programs_catalog` i `danaco_vm_catalog`. Wynik `danaco_programs_search` nie powtarza zapytania.
- **Czysty wynik:** tekst zawiera wyłącznie treść istotną (bez powtórzeń wejścia, ozdobników, metadanych technicznych); metadane są w `structuredContent.meta`, a zdarzenie dla widoku verbose w `activity.md` i `activity.jsonl` (przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1` także w `structuredContent.activity`). Ucięcie kończy jedna linia `…[+<N>L, plik=<ścieżka>]`. Test `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_tool_contract.py` sprawdza reguły opisu i schematu każdego serwera z `servers.tsv` oraz brak nalotu w tekście wyniku (`lint_text`).
- **Ochrona ścieżek:** każde narzędzie dotykające systemu plików woła `mcp_guard.check_path(op, path)` przed otwarciem pliku; lista chroniona pochodzi z `secrets_guard` (ten sam import co hook `dcc_access_control_agent.py`; katalog guardów z `DCC_TOOLS_CORE_GUARDS_DIR`, repozytorium obok albo `/danaco-nexus/danaco-config/danaco-server-config/guards`), uzupełnionego o `DCC_TOOLS_FILES_PATHS_PROTECTED` (dwukropki) i katalogi `.gnupg`. Bez `secrets_guard` działa lista awaryjna (`.sekrety`, `.ssh`, `.gnupg`) i `mcp_guard.status()` oraz pierwszy wpis dziennika (`guard_source`) mówią o tym wprost. Ścieżka jest rozwiązywana (`~`, względna wobec katalogu roboczego, `..`, `realpath`) i sprawdzana w postaci leksykalnej oraz rozwiązanej. `mask()` zastępuje bloki kluczy prywatnych, nagłówki `Authorization`/`Bearer`, znane formaty kluczy (JWT, `ghp_`, `sk-`, `AKIA`, `xox`) i pary `NAZWA=wartość` dla nazw z fragmentami poświadczeń znacznikiem `[ZAMASKOWANO]`; to heurystyka, nie zastępuje blokady ścieżek. Dziennik bezpieczeństwa `DCC_TOOLS_CORE_AUDIT_FILE` (JSONL, 0600) zawiera skrót ścieżki i decyzję, nigdy treść.
- **Próg przelewu wyniku:** Code CLI odrzuca wynik dłuższy niż limit `MAX_MCP_OUTPUT_TOKENS` (sonda: wyniki 10000, 16000 i 40000 znaków przy limicie 4000 tokenów dały błąd Code CLI zamiast treści), więc rdzeń sam przelewa nadwyżkę do pliku wcześniej. Próg znaków = `MAX_MCP_OUTPUT_TOKENS` (bez zmiennej 25000; serwer ją dziedziczy) × `DCC_TOOLS_CORE_CHARS_PER_TOKEN` (domyślnie 2,0) × (100 − `DCC_TOOLS_CORE_RESULT_MARGIN_PCT`)/100 (domyślnie 20), nie więcej niż `DCC_TOOLS_CORE_RESULT_MAX_CHARS` (domyślnie 10000) i nie mniej niż 500. Dla 4000 tokenów to 6400 znaków. Przelicznik 2,0 jest zachowawczy: polski tekst z Markdownem mieścił się w limicie 4000 tokenów do ok. 7000 znaków, a odrzucony był od ok. 8400, więc 2 znaki na token to granica obserwowana; ciąg samych liter x jest dla tokenizera przypadkiem pesymistycznym, dlatego dodatkowo 20 % marginesu (na linię sterującą ucięcia i błąd oszacowania). Próg dotyczy też serwerów `danaco-programs-mcp` i `danaco-agents-mcp`.
- **Przelew wyniku:** komunikat „odczytaj plik narzędziem …” podaje nazwę z `DCC_TOOLS_CORE_READ_TOOL` (domyślnie `mcp__danaco-files-mcp__danaco_read`).
- **Budżety wyników odczytu:** `danaco_read`, `danaco_glob` i `danaco_grep` wyliczają budżet znaków z progu przelewu (`result_limit()`, dla 4000 tokenów 6400 znaków) pomniejszonego o rezerwę na linie sterujące, więc linia `…[+NL, offset=…]` albo `…[+NL, cursor=…]` zawsze mieści się w wyniku.
- **Etag w wyniku:** `danaco_read` i `danaco_web_fetch` zaczynają wynik w trybie domyślnym wierszem `@ etag=<skrót>`; ten skrót podany w `unchanged_since` daje odpowiedź `= <skrót>` bez treści. Tryb `verbosity=quiet` i `format=json` wiersza nie mają, a `verbosity=verbose` ma pełny nagłówek `@ <narzędzie> <czas> etag=… cached=…`. `fields:["etag"]` zwraca sam etag.
- **Maskowanie wyników:** treść wyników `danaco_read`, `danaco_grep`, `danaco_shell`, `danaco_shell_job` i `danaco_web_fetch` przechodzi przez `mcp_guard.mask_result`: bloki kluczy prywatnych, nagłówki `Authorization`, tokeny `Bearer` i dostawców, dane w adresach URL, hasła w poleceniach, nagłówki z kluczem oraz wartości zmiennych o nazwach z poświadczeniem (dłuższe niż 16 znaków) zastępuje zapis `[ZAMASKOWANO: <rodzaj>]`. Rodzaje (bez wartości) trafiają do dziennika bezpieczeństwa (zdarzenie `masked`) i do szczegółów zdarzenia w dzienniku aktywności. Filtr działa, dopóki głowa `DANACO_CODE_CLI_TOOLS_CORE_ENABLED` nie jest równa `0`.
- **Nazwy plików spoza UTF-8:** bajty niepoprawne w UTF-8 w nazwach plików (`danaco_glob`, `danaco_grep`) są pokazywane zapisem `\xNN`.
- **Zamykanie serwera:** po zamknięciu wejścia serwer czeka na trwające wywołania najwyżej 5 s (`mcp_core.SHUTDOWN_GRACE_S`), po czym kończy proces mimo zawieszonych wywołań.

## Kto korzysta
Sesje Danaco Code CLI kont `danaco-official` i `danaco-agent` na obu serwerach; profile Danaco Code CLI (`danaco-code-cli-config`, sekcje `mcp_servers` i `programs`); hook `danaco-programs-hook` (zalicza `danaco_programs_describe` i `danaco_vm_catalog` z polem `pool`); hook trybów pracy (`/danaco-nexus/danaco-config/danaco-server-config/hooks/work-mode`, importuje `background_agents.py`); aplikacja desktop (odczyt `preview.json`); `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy`; kontrola dryfu `danaco-config-drift-check`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | danaco-official | tak |
| `danaco-programs-mcp.py` | serwer MCP programów i maszyn | danaco-official | tak |
| `assignment.py` | wczytanie i ocena przydziału programów, normalizacja nazw kategorii | danaco-official | tak |
| `mcp_environment.py` | lista dozwolona zmiennych środowiska serwerów MCP i poleceń `danaco_programs_run` | danaco-official | tak |
| `danaco-agents-mcp.py` | serwer MCP agentów w tle | danaco-official | tak |
| `background_agents.py` | logika agentów w tle: stan, proces w tle (`runner`), wiadomości, wznowienie, widoki poleceń `/zespol-agenci-lista`, `/zespol-agenci-podglad`, `/zespol-agenci-napisz` i powiadomień | danaco-official | tak |
| `agent_registry.py` | rejestr agentów wszystkich sesji: pułap łączny, guard głębokości, dane podglądu (`publish` dla usługi `danaco-agents-preview`) | danaco-official | tak |
| `agent_display.py` | układ komunikatów o agentach (cel, zadanie, wiadomość, konto z limitem, liczniki); nie czyta tokenów kont | danaco-official | tak |
| `mcp_core.py` | wspólny rdzeń serwerów MCP: protokół, argumenty, przelew wyniku, `ToolSpec`, koperta wyniku, ustawienia | danaco-official | tak |
| `mcp_guard.py` | ochrona ścieżek, maskowanie wyjścia i dziennik decyzji (warstwa 2) | danaco-official | tak |
| `cache.py` | `etag`, „bez zmian”, pamięć podręczna LRU, migawki kursora | danaco-official | tak |
| `activity.py` | digest po polsku i dziennik aktywności (`activity.jsonl`, `activity.md`) | danaco-official | tak |
| `results_output.py` | katalog wyników sesji i zapis `save_to` | danaco-official | tak |
| `servers.tsv` | serwery MCP rejestrowane na kontach: nazwa i program | danaco-official | tak |
| `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/` | rejestracja serwerów MCP na kontach i jej kontrola | danaco-official | tak |
| `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/` | testy serwerów, rdzenia, guarda, kontraktu narzędzi, rejestru i rejestracji; `tools_list_snapshot.py` — zrzut odpowiedzi serwera do porównania bajt w bajt | danaco-official | tak |

## Sprzątanie
Zadania `danaco_programs_run` zostawiają katalogi w `/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>/{input,output}` (poza skrzynką `danaco-cloud`; czyszczone po 7 dniach przez tmpfiles). Wpisy rejestru agentów zakończonych starsze niż 24 godziny usuwa rezerwacja kolejnego agenta; katalogi `<sesja>/` agentów starsze niż 14 dni usuwa się przez `rm` (kosz). Na danaco-server kopia katalogu programów leży w `.cache/danaco-programs` w katalogu domowym konta kont i serwer odświeża ją sam. Pamięć podręczna Pythona (`__pycache__/`) jest wyłączona z repozytorium.
