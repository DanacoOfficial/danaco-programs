# Danaco MCP Programs Config — serwery MCP narzędzi Danaco

| | |
|---|---|
| **Nazwa** | Danaco MCP Programs Config — serwery MCP narzędzi Danaco |
| **Grupa** | Danaco Programs / Agents |
| **Opis** | Katalog serwerów MCP narzędzi Danaco: dziesięć serwerów stdio<br>(JSON-RPC 2.0, biblioteka standardowa Pythona) z 84 narzędziami<br>programów, agentów w tle, plików, powłoki, sieci, zadań<br>i maszyn wirtualnych.<br>Wspólny rdzeń zapisuje dziennik aktywności i katalog wyników,<br>a warstwa ochrony odrzuca ścieżki chronione i maskuje<br>poświadczenia. Serwery trafiają do sesji wyłącznie z pliku<br>uruchomienia profilu Danaco Code CLI (launch.json), a zgodność<br>opisu z kodem sprawdza test README. |
| **Producent** | Danaco Holding Group Sp. z o.o. |
| **Twórca** | Dariusz Naharnowicz |
| **Data** | 2026-11-03 |

**Identyfikacja dokumentu**

| | |
|---|---|
| **Ścieżka** | `/danaco-nexus/danaco-programs/agents/danaco-mcp` |
| **Zależności** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/servers.tsv`<br>`/usr/bin/python3` (biblioteka standardowa, bez pakietów zewnętrznych)<br>`/danaco-nexus/danaco-programs/catalog` (katalog programów)<br>`/danaco-nexus/danaco-config/danaco-code-cli-config` (profile i `launch.json`)<br>`/danaco-nexus/danaco-config/danaco-code-cli-config/variables/code-cli-variables.json` (wykaz zmiennych)<br>`/danaco-nexus/danaco-config/danaco-server-config/hooks/work-mode/agents.json` (modele i limity agentów) |
| **Dokumenty powiązane** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/README.md`<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/README.md` |
| **Źródła normatywne** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/servers.tsv`<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/mcp_core.py` (`ERROR_CODES`, `COMMON_MATRIX`)<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/activity.py` (`STATUS_LABELS`)<br>odpowiedź `tools/list` każdego serwera z `servers.tsv` |
| **Zasada nadrzędna** | przy rozbieżności rozstrzygają odpowiedź `tools/list` i kod katalogu, które sprawdza test `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_readme_contract.py` |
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

Katalog `/danaco-nexus/danaco-programs/agents/danaco-mcp` zawiera 10 serwerów MCP (stdio,
JSON-RPC 2.0, tylko biblioteka standardowa Pythona) z 84 narzędziami: 16 własnych narzędzi
plikowych, powłoki, sieci, zadań, raportu i stanu sesji, 5 narzędzi programów, 16 narzędzi
kategorii katalogu programów (`danaco_programs_<kategoria>`), 5 narzędzi agentów w tle oraz 42
narzędzia maszyn wirtualnych (cztery serwery, po jednej puli). Liczba narzędzi kategorii równa się
liczbie kategorii katalogu programów na danym hoście (16 w katalogu na danaco-nexus); pozostałe
liczby są stałe.
Serwery trafiają do sesji wyłącznie z pliku uruchomienia profilu (`launch.json`, sekcja
`mcp_servers`).

Serwery katalogu:

- **`danaco-programs-mcp`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-programs-mcp.py` · narzędzia (5
  stałych i po jednym na kategorię katalogu, na danaco-nexus 5 + 16): `danaco_programs_search`,
  `danaco_programs_catalog`, `danaco_programs_describe`, `danaco_programs_run`,
  `danaco_vm_catalog` oraz `danaco_programs_<kategoria>` (`3d`, `ai`, `audio`, `code`, `danaco`,
  `data`, `devops`, `diagnostics`, `documents`, `graphics`, `images`, `mobile`, `security`,
  `tests`, `video`, `web`)
- **`danaco-agents-mcp`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-agents-mcp.py` · narzędzia (5):
  `danaco_agent_start`, `danaco_agent_result`, `danaco_agent_send`, `danaco_agent_stop`,
  `danaco_agent_list`
- **`danaco-files-mcp`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-files-mcp.py` · narzędzia (7):
  `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_stat`, `danaco_write`, `danaco_edit`,
  `danaco_notebook_edit`
- **`danaco-shell-mcp`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-shell-mcp.py` · narzędzia (2):
  `danaco_shell`, `danaco_shell_job`
- **`danaco-web-mcp`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-web-mcp.py` · narzędzia (1):
  `danaco_web_fetch`
- **`danaco-tasks-mcp`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-tasks-mcp.py` · narzędzia (6):
  `danaco_task_create`, `danaco_task_get`, `danaco_task_list`, `danaco_task_update`, `danaco_report`,
  `danaco_status`
- **`danaco-vm-windows`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-vm-windows-mcp.py` · narzędzia (9):
  `info`, `status`, `start`, `stop`, `exec`, `upload`, `get`, `screenshot`, `input`
- **`danaco-vm-android`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-vm-android-mcp.py` · narzędzia (13):
  `info`, `status`, `start`, `stop`, `exec`, `upload`, `get`, `screenshot`, `input`, `install`,
  `run`, `ui`, `logcat`
- **`danaco-vm-linux`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-vm-linux-mcp.py` · narzędzia (7):
  `info`, `status`, `start`, `stop`, `exec`, `upload`, `get`
- **`danaco-vm-design-studio`:** plik
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/danaco-vm-design-studio-mcp.py` ·
  narzędzia (13): `info`, `status`, `start`, `stop`, `exec`, `upload`, `get`, `screenshot`,
  `input`, `sheet`, `render`, `preview`, `profile`

Narzędzia maszyn wirtualnych mają krótkie nazwy bez przedrostka `danaco_` (nazwy wpisane w
uprawnieniach `tools.json` kont jako `mcp__danaco-vm-<pula>__<narzędzie>`); rozróżnia je przedrostek
serwera.

Narzędzie `danaco_web_search` nie istnieje w żadnym serwerze. Pełna nazwa narzędzia w sesji ma
postać `mcp__<serwer>__<narzędzie>`; przykład: `mcp__danaco-files-mcp__danaco_read`.

Terminy dokumentu:

- **serwer MCP** — proces stdio, który odpowiada na komunikaty JSON-RPC `initialize`, `tools/list` i
  `tools/call` i udostępnia modelowi narzędzia
- **narzędzie** — funkcja serwera z nazwą, schematem wejścia i wynikiem tekstowym wywoływana przez
  model
- **rdzeń** — wspólny kod serwerów w pliku `mcp_core.py` i modułach pomocniczych (rozdział „Architektura”)
- **poziom schematu** — zakres pól wejścia widoczny w `tools/list`: `basic`, `standard` albo `full`
- **pole wspólne** — pole wejścia dokładane przez rdzeń do narzędzi własnych według macierzy
  `COMMON_MATRIX`
- **koperta wyniku** — struktura danych wyniku narzędzia (`ok`, `data`, `meta`, `digest` i pola
  pokrewne) zapisywana w dzienniku `structured.jsonl`
- **dziennik aktywności** — pliki `activity.jsonl` i `activity.md` sesji z jednym zdarzeniem na
  wywołanie narzędzia
- **etag** — skrót wyniku; zgodny z `unchanged_since` daje odpowiedź bez treści
- **kursor** — znacznik migawki wyniku, który pozwala pobrać kolejną stronę wyniku
- **przydział programów** — lista kategorii i programów katalogu dostępnych profilowi
- **agent w tle** — osobny proces Danaco Code CLI uruchamiany przez bramę API na zlecenie sesji

Zakres: opis obejmuje serwery, rdzeń, warstwę ochrony, rejestr agentów, wdrożenie i testy katalogu.
Katalogi `/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy` i
`/danaco-nexus/danaco-programs/agents/danaco-mcp/tests` mają własne pliki README.

---

## 2. Architektura

Wszystkie serwery działają na jednym rdzeniu, tylko z biblioteką standardową, w płaskim układzie
plików katalogu (`sys.path.insert(0, dirname(realpath(__file__)))`).

### Rdzeń wspólny i warstwa ochrony

Moduły rdzenia:

- **`mcp_core.py`:** `Server` (protokół JSON-RPC po stdio, wątek na wywołanie, `OUTPUT_LOCK`),
  `schema()`, funkcje argumentów (`text_argument`, `number_argument`, `integer_argument`,
  `boolean_argument`, `choice_argument`), `ArgumentError`,
  `deliver`/`store_overflow`/`finalize_text`, `session_id()`, `read_tool_hint()`, hierarchia
  ustawień `setting()`, `ToolSpec` z polami wspólnymi, poziomami schematu i kopertą wyniku,
  `render_text`, `lint_text`
- **`mcp_guard.py`:** `check_path(op, path)` (rzuca `PolicyDenied`, kod `protected_path`),
  `filter_paths`, `partition_paths`, `mask`, `audit`, `status`
- **`mcp_notify.py`:** powiadomienia postępu `notifications/progress` dla wywołań z
  `_meta.progressToken`: `open_call`, `close_call`, `progress`, `ticker`; nie importuje narzędzi
- **`mcp_resources.py`:** zasoby MCP (`danaco://…`), subskrypcje: `Provider`, `register`,
  `list_resources`, `list_templates`, `read`, `subscribe`, `unsubscribe`, `notify_updated`,
  `notify_list_changed`, `is_registered`; rejestruje zasoby wspólne rdzenia (`register_core`);
  importuje z rdzenia tylko `mcp_core`, `mcp_guard` i `activity`
- **`cache.py`:** `etag`, odpowiedź „bez zmian”, `ContentCache` (LRU w pamięci i na dysku),
  `SnapshotStore` (migawki dla `cursor`)
- **`activity.py`:** digest po polsku, dziennik `activity.jsonl` i `activity.md`
- **`results_output.py`:** katalog wyników sesji i zapis `save_to`
- **`session_summary.py`:** pulpit sesji `session.json` (`build`, `refresh`, `flush`); stan zadań, zadań w
  tle i agentów czytają funkcje `read_state` modułów `tasks_store`, `shell_jobs` i `agent_registry`

Dwa rodzaje narzędzi w jednym `Server`:

- **Narzędzia serwerów `danaco-programs-mcp` i `danaco-agents-mcp`:** przekazują do rdzenia krotki
  `(obsługa, tytuł, opis, schemat, adnotacje, schemat wyniku)`; ich `tools/list` jest identyczny
  bajt w bajt przy `DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT=1` (zrzut porównawczy:
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/tools_list_snapshot.py`)
- **Pozostałe narzędzia:** opisuje `ToolSpec`; rdzeń dokłada pola wspólne, buduje kopertę wyniku
  (przy `DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT=1` także `outputSchema`, wymagane tylko `ok`; pola `meta`,
  `digest`, `saved_to`, `unchanged`, `etag`, `next_cursor`, `error`, `activity`), renderuje tekst
  (`text`, `json`, `markdown`, `compact`; `quiet` i `verbose`; `DANACO_CODE_CLI_TOOLS_CORE_TEXT_MODE=summary`) i
  zapisuje zdarzenie w dzienniku aktywności po każdym wywołaniu

Zasady rdzenia:

- **Hierarchia ustawień:** pole wywołania > `DANACO_CODE_CLI_TOOLS_<OBSZAR>_<PARAMETR>` >
  `DANACO_CODE_CLI_TOOLS_CORE_<PARAMETR>` > wartość domyślna z kodu; nieczytelna wartość zmiennej daje następny
  poziom i wpis ostrzeżenia w dzienniku bezpieczeństwa (bez wartości)
- **Głowy grup:** `DANACO_CODE_CLI_TOOLS_<OBSZAR>_ENABLED` dla obszarów `FILES`, `SHELL`, `WEB`,
  `TASKS`, `CORE` (domyślnie `1`; `0` wyłącza obszar, dla `CORE` także dziennik aktywności i
  zdarzenia widoku); członkowie grupy mają prefiks `DANACO_CODE_CLI_TOOLS_<OBSZAR>_`
- **Wynik narzędzia nowego typu:** `ToolResult.blocks` dodaje bloki `content` (obraz) po bloku
  tekstowym, tylko w odpowiedzi bez błędu; `ToolResult.is_error` ustawia `isError: true` i
  `ok: false` przy wyniku niosącym treść; klucz `unchanged` koperty jest zarezerwowany dla rdzenia;
  zapis `save_to` jest dla hooków celem zapisu; `ToolResult.links` (`ToolResult.add_link(ścieżka,
  opis)`) niesie odnośniki do plików wyniku, które rdzeń dokłada jako bloki `resource_link` po
  tekście i blokach obrazu (tylko w odpowiedzi bez błędu i bez „bez zmian”, najwyżej
  `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX`, bez powtórzeń `uri`); rdzeń sam dodaje odnośniki do pliku
  nadwyżki (`store_overflow`) i do pliku `save_to`; serwery narzędzi krotkowych przekazują odnośniki
  kluczem `links` danych albo wywołaniem `add_call_link`; adres `danaco://` jest emitowany tylko do
  zasobu zarejestrowanego w procesie, inaczej odnośnik jest adresem `file://`
- **Rama i treść dosłowna:** `lint_text` sprawdza wyłącznie ramę dodaną przez narzędzie (wiersze
  sterujące, nagłówki wyniku, potwierdzenia, echo wejścia); treść pobraną albo odczytaną narzędzie
  oznacza w `ToolResult.verbatim`; naruszenia trafiają do dziennika bezpieczeństwa (zdarzenie
  `lint`) i nie blokują odpowiedzi
- **Budżety wyników odczytu:** `danaco_read`, `danaco_glob` i `danaco_grep` wyliczają budżet znaków
  z progu przelewu (`result_limit()`, dla 4000 tokenów 6400 znaków) pomniejszonego o rezerwę na
  linie sterujące; linia `…[+NL, offset=…]` albo `…[+NL, cursor=…]` zawsze mieści się w wyniku
- **Etag w wyniku:** `danaco_read` i `danaco_web_fetch` zaczynają wynik w trybie domyślnym wierszem
  `@ etag=<skrót>`; ten skrót podany w `unchanged_since` daje odpowiedź `= <skrót>` bez treści; tryb
  `verbosity=quiet` i `format=json` wiersza nie mają, a `verbosity=verbose` ma pełny nagłówek
  `@ <narzędzie> <czas> etag=… cached=…`; pole `fields` z wartością `etag` zwraca sam etag
- **Nazwy plików spoza UTF-8:** bajty niepoprawne w UTF-8 w nazwach plików (`danaco_glob`,
  `danaco_grep`) są pokazywane zapisem `\xNN`
- **Zamykanie serwera:** po zamknięciu wejścia serwer czeka na trwające wywołania najwyżej 5 s
  (`mcp_core.SHUTDOWN_GRACE_S`), po czym kończy proces mimo zawieszonych wywołań

### Konwencje narzędzi

- **Nazwa narzędzia:** prefiks `danaco_`; pełna nazwa `mcp__<serwer>__<narzędzie>` zawiera wyłącznie
  znaki `[a-zA-Z0-9_-]` i ma najwyżej 64 znaki
- **Nazwy parametrów:** snake_case, z wyjątkiem pól zgodnych z nazwami narzędzi wbudowanych:
  `taskId`, `blockedBy`, `activeForm`, `addBlockedBy`, `removeBlockedBy`, `addBlocks`,
  `removeBlocks` (narzędzia `danaco_task_*`) oraz `-A`, `-B`, `-C`, `-i`, `-n` (`danaco_grep`)
- **Opis narzędzia:** pierwsze zdanie do 160 znaków, całość do 2000 znaków, sekcja `# Instrukcje`,
  zakazy `NIE`/`NIGDY`, przykłady; nazwy innych narzędzi wstawia serwer z tabeli `TOOL_NAMES`
- **Schemat wejścia:** `additionalProperties: false`, opis każdego pola pełnym zdaniem z wartością
  domyślną; pola nie-skalarne (`type: array` albo `type: object`, między innymi `ranges`, `around`,
  `known`, `paths`, `exclude`, `columns`, `edits`, `line_range`, `in_lines`, `ops`, `index_range`,
  `cell_ids`, `env`, `headers`, `tags`, `blockedBy`, `blocks`, `metadata`, `ids`, `add_tags`,
  `remove_tags`, `addBlockedBy`, `removeBlockedBy`, `addBlocks`, `removeBlocks`, `tasks`, `items`)
  mają opis z wartością domyślną, a ich ścieżki plikowe pozostają na wierzchu wejścia (hooki czytają
  tylko pola napisowe i listy napisów). W polu `known` (`danaco_read`, `danaco_stat`) ścieżki są
  kluczami obiektu i hook ich nie widzi; pliki z `known` są zawsze także w `file_path` albo `paths`.
  Serwery `danaco-programs-mcp` i `danaco-agents-mcp` mają pola nie-skalarne wyłącznie `files` i
  `write_scope`
- **Walidacja:** serwer odrzuca pola spoza schematu i wartości spoza zakresu komunikatem
  `Błąd argumentów: …` (`isError: true`); liczby i wartości logiczne podane napisem przyjmuje
- **Adnotacje:** każde narzędzie ma `title` i `annotations` (`readOnlyHint`, `destructiveHint`,
  `idempotentHint`, `openWorldHint`)
- **Wynik strukturalny:** przy `DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT=0` (domyślnie) odpowiedź nie ma
  `structuredContent`, a `tools/list` nie ma `outputSchema`; model dostaje wyłącznie tekst; wartość
  `1` dodaje `structuredContent` i `outputSchema`; pełna koperta wyniku trafia zawsze do dziennika
  `structured.jsonl` (rozdział „Przepływy danych”)

### Poziomy schematu

Zmienna `DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL` (domyślnie `standard`) wybiera pola widoczne w `tools/list`
dla serwerów `danaco-files-mcp`, `danaco-shell-mcp`, `danaco-web-mcp` i `danaco-tasks-mcp`. Serwery
`danaco-programs-mcp` i `danaco-agents-mcp` mają stały schemat; w ich wykazach parametrów poziom ma
wartość `wszystkie`.

- **`basic`:** pola własne narzędzia oznaczone poziomem `basic` oraz `verbosity`
- **`standard` (domyślny):** `basic` oraz pola `fields`, `format`, `unchanged_since`, `cursor`,
  `save_to` (według macierzy narzędzia) i pola własne oznaczone `standard`
- **`full`:** `standard` oraz pola `meta`, `budget_tokens`, `note` i pola własne oznaczone `full`

Pole spoza widocznego poziomu jest odrzucane komunikatem, który podaje poziom, na którym pole jest
dostępne. Opisy pól wspólnych mają najwyżej 80 znaków (`DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_COMPACT=1`). Przy
kolizji z polem wspólnym `format` pole własne `danaco_web_fetch` nazywa się `result_format`.

### Pola wspólne

Rdzeń dokłada do narzędzi własnych pola wspólne według macierzy `COMMON_MATRIX`
(`/danaco-nexus/danaco-programs/agents/danaco-mcp/mcp_core.py`):

<!-- generowane: macierz -->
- **`verbosity`:** poziom `basic` · narzędzia: wszystkie narzędzia własne
- **`fields`:** poziom `standard` · narzędzia: `danaco_read`, `danaco_glob`, `danaco_grep`,
  `danaco_stat`, `danaco_shell`, `danaco_shell_job`, `danaco_web_fetch`, `danaco_task_get`,
  `danaco_task_list`, `danaco_report`, `danaco_status`
- **`format`:** poziom `standard` · narzędzia: wszystkie poza `danaco_write` i `danaco_edit`
- **`meta`:** poziom `full` · narzędzia: wszystkie narzędzia własne
- **`budget_tokens`:** poziom `full` · narzędzia: `danaco_read`, `danaco_glob`, `danaco_grep`,
  `danaco_notebook_edit`, `danaco_shell`, `danaco_shell_job`, `danaco_web_fetch`,
  `danaco_task_list`, `danaco_report`
- **`unchanged_since`:** poziom `standard` · narzędzia: `danaco_read`, `danaco_glob`, `danaco_grep`,
  `danaco_stat`, `danaco_notebook_edit`, `danaco_web_fetch`, `danaco_task_get`, `danaco_task_list`,
  `danaco_report`, `danaco_status`
- **`cursor`:** poziom `standard` · narzędzia: `danaco_glob`, `danaco_grep`, `danaco_shell_job`,
  `danaco_task_list`, `danaco_report`
- **`save_to`:** poziom `standard` · narzędzia: `danaco_read`, `danaco_glob`, `danaco_grep`,
  `danaco_edit`, `danaco_notebook_edit`, `danaco_shell`, `danaco_shell_job`, `danaco_web_fetch`,
  `danaco_task_list`, `danaco_report`
- **`note`:** poziom `full` · narzędzia: `danaco_write`, `danaco_edit`, `danaco_notebook_edit`,
  `danaco_shell`, `danaco_task_create`, `danaco_task_update`
<!-- /generowane -->

Pełny zestaw pól każdego narzędzia podaje jego wykaz parametrów w rozdziale „Struktura zawartości”.

### Ujawnianie katalogu w trzech etapach

- **Prompty skilli:** skille przydziału jako `prompts/list`; `prompts/get` zwraca `SKILL.md` ·
  polecenia ukośnikowe klienta `/mcp__danaco-programs-mcp__<skill>`, bez trzech etapów poniżej
- **Instrukcja serwera:** kategorie i liczba programów · limit: 500 znaków opisu na
  kategorię
- **Wykaz programów kategorii:** `danaco_programs_catalog` z `category` zwraca programy kategorii · limit: 250 znaków
  na program
- **Karta programu:** `danaco_programs_describe` zwraca kartę programu i skill · limit: 1500 znaków opisu;
  skill w całości do granicy wyniku; skill w całości jest też zasobem `danaco://programs/skill/<nazwa>`.
  Po tekście wynik niesie bloki `resource_link` (kolejność: skill, plik programu, wpis rejestru): do SKILL.md
  (także przy `include_skill=false`), do pliku programu `file://<path>` (tylko gdy plik istnieje lokalnie, na
  danaco-nexus) i do wpisu rejestru `file://…/registry/<kategoria>.json`

Opis serwera (instrukcja i opisy narzędzi) mieści się w 40000 znaków
(`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH`); `prompts/list` jest osobną metodą i nie wchodzi do tego
limitu.

Prompty skilli (moduł `programs_prompts.py`): przy `DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS=1` (domyślnie) `initialize`
deklaruje zdolność `prompts` (`listChanged` równe `true`). Metoda `prompts/list` zwraca po jednej
pozycji na skill z przydziału profilu: skille programów i skille wspólne bez programu (tak jak
`danaco_programs_search` z `kind=skills`), w kolejności kategorii z `categories.json`, potem nazwy;
najwyżej `DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS_MAX` (100) pozycji. Pozycja ma pola `name` (nazwa katalogu
skilla zawężona do `[a-zA-Z0-9_-]`, do 64 znaków; znak spoza zbioru zastępuje `-`, kolizja dostaje
sufiks `-2`, `-3`), `title` (nazwa programu albo skilla), `description` (`short_description` wpisu
do 250 znaków; dla skilla wspólnego pierwsze zdanie `SKILL.md`) i opcjonalny argument `zadanie`.
Metoda `prompts/get` (`name`, `arguments.zadanie`) zwraca `SKILL.md` w całości (do
`DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES`, po maskowaniu poświadczeń) jako pierwszy komunikat roli `user`
oraz, gdy podano zadanie, komunikat `Zadanie: <zadanie>`. Skill spoza przydziału albo nieistniejący
kończy się błędem `-32602` z komunikatem `ERR not_found: skill …`. Przy `0` odpowiedź `initialize`
jest taka jak dawniej, a metody `prompts/*` zwracają błąd metody nieznanej (`-32601`).

### Układ katalogu programów

- **Rejestry kategorii:** `/danaco-nexus/danaco-programs/catalog/registry/<kategoria>.json` (klucz
  `tools`; pola wpisu: `command`, `category`, `purpose`, `when_to_use`, `skill`, `skill_optional`,
  `aliases`, `short_description`, `detailed_description`, `path`, `version`, `verified`)
- **Skille:** `/danaco-nexus/danaco-programs/catalog/skills/<nazwa>/SKILL.md`
- **Pliki wspólne:** `categories.json`, `aliases.json`, `vms.json` w
  `/danaco-nexus/danaco-programs/catalog`
- **Wykaz maszyn `vms.json`:** klucze `command`, `common_skill`, `queue`, `groups`, `vms`; pola pul:
  `system`, `description`, `slots`, `profiles`, `skill`, `wrapper`, `kind`, `resources`, `limits`,
  `role_limits`, `permissions`, `template`

### Środowisko serwera i poleceń

Serwer uruchamia się ponownie z samymi zmiennymi z listy dozwolonej
(`/danaco-nexus/danaco-programs/agents/danaco-mcp/mcp_environment.py`;
`CLAUDE_CODE_MCP_ALLOWLIST_ENV=0` zostaje, filtr działa w serwerze), a polecenia
`danaco_programs_run` dziedziczą wyłącznie zestaw systemowy. Zmienne niosące poświadczenia (`TOKEN`,
`SECRET`, `PASSWORD`, `API_KEY`, `AUTH` w nazwie) nie przechodzą nigdy, w tym
`CLAUDE_CODE_MESSAGING_TOKEN`.

Polecenia `danaco_shell` dostają `DANACO_SESSION` (katalog sesji; gdy ma ją serwer), `TMPDIR` oraz
`DANACO_CODE_CLI_SESSION_ID`: identyfikator sesji Code CLI (UUID), który serwer wyprowadza z własnej
`DANACO_CODE_CLI_SESSION_ID`, a gdy jej nie ma, z `CLAUDE_CODE_SESSION_ID` (`mcp_environment.code_cli_session_id`);
wartość niebędąca UUID nie przechodzi. `CLAUDE_CODE_SESSION_ID` do poleceń nie przechodzi, więc ta zmienna jest
jedynym źródłem identyfikatora sesji dla programów uruchamianych z powłoki MCP (czytają ją m.in.
`danaco-session-title` i `danaco-session-takeover`). Pole `env` wywołania nie może jej nadpisać (nie ma jej na liście
`DANACO_CODE_CLI_TOOLS_SHELL_ENV_ALLOWED`).

Wyjątek dotyczy rodziny zmiennych sterujących narzędzi własnych (`DANACO_CODE_CLI_TOOLS_…`,
`DANACO_CODE_CLI_TOOLS_…`): fragment blokuje zmienną wyłącznie jako cały człon nazwy rozdzielony `_`
(`…_API_KEY`, `…_TOKEN`, `…_PASSWORD`); nazwy z liczbą mnogą (`DANACO_CODE_CLI_TOOLS_CORE_BUDGET_TOKENS`)
przechodzą, a nazwy spoza rodziny (`DANACO_PASSWORD`, `GITHUB_TOKEN`) podlegają dopasowaniu
podciągu.

---

## 3. Role i kontrola dostępu

Macierz dostępu do danych serwerów agentów:

```
Podmiot                Zasób            Dostęp
---------------------  ---------------  -------
serwer MCP             rejestr agentów  zapis
serwer MCP             widok bramy API  brak
danaco-agents-preview  rejestr agentów  odczyt
danaco-agents-preview  widok bramy API  odczyt
danaco-agents-preview  preview.json     zapis
aplikacja desktop      preview.json     odczyt
aplikacja desktop      session.json     odczyt
aplikacja desktop      katalog wyników  odczyt
```

Usługa `danaco-agents-preview` działa pod kontem usługowym z grupą `danaco-agents-users-access`.
Serwery MCP działają pod kontem sesji, nie mają tej grupy i nie czytają danych bramy.

### Przydział programów

Serwer filtruje katalog programów według przydziału profilu. Plik przydziału składa
`danaco-code-cli` z sekcji `programs` pliku `tools.json` profilu i podaje w zmiennej
`DANACO_ASSIGNMENT`:

```json
{
  "categories": ["devops", "security"],
  "programs": ["ffmpeg9"],
  "all": false
}
```

- **`categories`:** całe kategorie katalogu; wielkość liter i znaki diakrytyczne bez znaczenia
- **`programs`:** pojedyncze polecenia katalogu, dodawane do kategorii
- **`all`:** `true` — cały katalog, listy są pomijane

Zasady przydziału:

- brak zmiennej albo pusta wartość: pełny katalog;
- zmienna wskazuje plik nieczytelny albo niepoprawny: katalog pusty i ostrzeżenie w instrukcji
  serwera;
- `danaco_programs_catalog`, `danaco_programs_search`, `danaco_programs_describe` i instrukcja serwera pokazują wyłącznie programy z przydziału oraz ich skille; skille wspólne (bez programu) zostają widoczne;
- `danaco_programs_run` odmawia polecenia (wynik `type: blocked`), w którym któreś słowo (po odcięciu ścieżki) jest nazwą programu katalogu spoza przydziału; wrappery z `aliases` podlegają przydziałowi pozycji głównej; to kontrola komunikatu, a granicę stanowi ścieżka poleceń profilu;
- prompty (`prompts/list`, `prompts/get`) i zasoby `danaco://programs/…` obejmują wyłącznie skille
  z przydziału oraz skille wspólne bez programu.

Przeładowanie przydziału (`DANACO_CODE_CLI_TOOLS_PROGRAMS_ASSIGNMENT_RELOAD`, domyślnie `0`): przy `1`
`initialize` deklaruje `tools.listChanged` równe `true`, a serwer przy każdym `tools/call` i
`prompts/list` porównuje czas modyfikacji i rozmiar pliku `DANACO_ASSIGNMENT`. Po zmianie wczytuje
przydział ponownie (plik niepoprawny daje katalog pusty z opisem błędu w instrukcji, jak przy
starcie), odświeża listy i wysyła `notifications/tools/list_changed`,
`notifications/prompts/list_changed` (przy włączonych promptach) i
`notifications/resources/list_changed` (przy włączonych zasobach). Przy `0` nic z tego nie
następuje, a `initialize` nie ma `tools.listChanged` równego `true`.

### Filtr narzędzi konta

Głowa `DANACO_CODE_CLI_MAIN_AGENT_<OBSZAR>_TOOLS_FILTER_ENABLED=1` włącza listę
`DANACO_CODE_CLI_MAIN_AGENT_<OBSZAR>_TOOLS_ALLOWED` (nazwy rozdzielone przecinkami; bez głowy lista nie
obowiązuje). Narzędzie spoza listy odmawia przy wywołaniu (kod `disabled`), a `tools/list` zostaje
pełny.

### Limity agentów

- **Na sesję:** `DANACO_CODE_CLI_BACKGROUND_AGENTS_RUNNING_LIMIT` (`limit_jednoczesnych` z `agents.json`)
- **Łącznie na serwerze:** 1000 agentów pracujących we wszystkich sesjach i kontach (`TOTAL_LIMIT` w
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/agent_registry.py`); 1001. agent jest
  odrzucany także przy wznowieniu zakończonego agenta
- **Głębokość 1:** agent w tle nie uruchamia kolejnych agentów w tle (zmienna `DANACO_SUBAGENT=1`
  albo sesja zapisana w rejestrze jako agent)

Lista modeli w polu `model` pochodzi z konfiguracji agentów
(`/danaco-nexus/danaco-config/danaco-server-config/hooks/work-mode/agents.json` oraz zmienna konta
`DANACO_CODE_CLI_BACKGROUND_AGENTS_ALLOWED_MODELS`); serwer przyjmuje nazwę krótką albo pełny identyfikator.
Powiadomienie domyślne: `DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY` (`agents.json`).

---

## 4. Struktura zawartości

Wykaz plików i katalogów `/danaco-nexus/danaco-programs/agents/danaco-mcp`:

- `README.md` — ten opis · tworzy: danaco-official · trwały: tak
- `.importlinter` — kontrakt importów: moduły narzędzi nie importują się wzajemnie poza rdzeniem, a rdzeń nie importuje narzędzi (sprawdza go `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_import_contract.py`) · tworzy: danaco-official · trwały: tak
- `servers.tsv` — serwery MCP: nazwa i plik · tworzy: danaco-official · trwały: tak
- `danaco-programs-mcp.py` — serwer MCP programów, kategorii katalogu (`danaco_programs_<kategoria>`) i wykazu maszyn · tworzy: danaco-official · trwały: tak
- `danaco-programs.py` — wywołanie programów katalogu z wiersza poleceń · tworzy: danaco-official · trwały: tak
- `programs_run.py` — elementy narzędzia `run` wspólne dla serwerów katalogu programów: ucięcie i zapis wyjścia oraz konto na nexusie · tworzy: danaco-official · trwały: tak
- `assignment.py` — wczytanie i ocena przydziału programów, normalizacja nazw kategorii, stan pliku przydziału do przeładowania (`signature`, `changed_since`) · tworzy: danaco-official · trwały: tak
- `programs_prompts.py` — prompty MCP serwera `danaco-programs-mcp` (`prompts/list`, `prompts/get`: skille przydziału) i zasoby `danaco://programs/catalog`, `danaco://programs/skill/{nazwa}`, `danaco://programs/vms` · tworzy: danaco-official · trwały: tak
- `mcp_environment.py` — lista dozwolona zmiennych środowiska serwerów MCP i poleceń `danaco_programs_run` oraz położenie repozytorium konfiguracji (`server_name`, `config_root`, zmienna środowiska `DANACO_CONFIG_ROOT`) · tworzy: danaco-official · trwały: tak
- `danaco-agents-mcp.py` — serwer MCP agentów w tle · tworzy: danaco-official · trwały: tak
- `danaco-agents.py` — wywołanie agentów w tle z wiersza poleceń · tworzy: danaco-official · trwały: tak
- `background_agents.py` — logika agentów w tle: stan, proces w tle (`runner`), wiadomości, wznowienie, widoki poleceń `/team-agents-list`, `/team-agents-preview`, `/team-agents-write` i powiadomień · tworzy: danaco-official · trwały: tak
- `agent_registry.py` — rejestr agentów wszystkich sesji: pułap łączny, guard głębokości, dane podglądu (`publish` dla usługi `danaco-agents-preview`) · tworzy: danaco-official · trwały: tak
- `agent_display.py` — układ komunikatów o agentach (cel, zadanie, wiadomość, konto z limitem, liczniki); nie czyta tokenów kont · tworzy: danaco-official · trwały: tak
- `agent_watch.py` — obserwator rejestru agentów sesji (wątek-demon co 2 s: powiadomienia `notifications/message` logger `danaco.agents`, `notifications/resources/updated`, odświeżenie `session.json`) i zasoby `danaco://agent/{number}/status`, `danaco://agent/{number}/result`, `danaco://agents` · tworzy: danaco-official · trwały: tak
- `danaco-files-mcp.py` — serwer MCP narzędzi plikowych · tworzy: danaco-official · trwały: tak
- `files_read_tools.py` — narzędzia `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_stat` · tworzy: danaco-official · trwały: tak
- `files_write_tools.py` — narzędzia `danaco_write`, `danaco_edit`, `danaco_notebook_edit` · tworzy: danaco-official · trwały: tak
- `files_ops.py` — operacje plikowe: kodowania, obrazy, PDF, uruchamianie programów pomocniczych · tworzy: danaco-official · trwały: tak
- `files_search.py` — wyszukiwanie plików i treści (glob, ripgrep) · tworzy: danaco-official · trwały: tak
- `files_state.py` — stan odczytów (migawki, skróty) dla kontroli `stale` · tworzy: danaco-official · trwały: tak
- `danaco-shell-mcp.py` — serwer MCP powłoki: `danaco_shell`, `danaco_shell_job` · tworzy: danaco-official · trwały: tak
- `shell_jobs.py` — zadania powłoki w tle: proces, wyjście, stan, postęp · tworzy: danaco-official · trwały: tak
- `danaco-web-mcp.py` — serwer MCP pobierania stron: `danaco_web_fetch` · tworzy: danaco-official · trwały: tak
- `web_http.py` — klient http: kontrola adresów, przekierowania, pamięć podręczna, ponowienia · tworzy: danaco-official · trwały: tak
- `web_render.py` — konwersja stron do markdown, tekstu, odnośników i nagłówków · tworzy: danaco-official · trwały: tak
- `danaco-tasks-mcp.py` — serwer MCP zadań, raportu i stanu sesji: `danaco_task_*`, `danaco_report`, `danaco_status` · tworzy: danaco-official · trwały: tak
- `tasks_store.py` — magazyn zadań: pola, zależności, historia, rewizje · tworzy: danaco-official · trwały: tak
- `tasks_views.py` — widoki zadań: list, summary, board, tree, tablica `tasks.md` · tworzy: danaco-official · trwały: tak
- `report_tool.py` — składanie raportu sesji z dziennika aktywności i zadań · tworzy: danaco-official · trwały: tak
- `status_tool.py` — narzędzie `danaco_status`: pulpit sesji z `session.json` · tworzy: danaco-official · trwały: tak
- `danaco-vm-mcp.py` — wspólny serwer MCP maszyn wirtualnych: jedna pula na proces (argument `windows`, `android`, `linux` albo `design-studio`), narzędzia `info`, `status`, `start`, `stop`, `exec`, `upload`, `get`, `screenshot`, `input` i narzędzia puli; backend `danaco-vm`; działa na rdzeniu `mcp_core` · tworzy: danaco-official · trwały: tak
- `danaco-vm-windows-mcp.py` — uruchomienie serwera maszyn wirtualnych dla puli windows (`servers.tsv` nie przenosi argumentów) · tworzy: danaco-official · trwały: tak
- `danaco-vm-android-mcp.py` — uruchomienie serwera maszyn wirtualnych dla puli android · tworzy: danaco-official · trwały: tak
- `danaco-vm-linux-mcp.py` — uruchomienie serwera maszyn wirtualnych dla puli linux · tworzy: danaco-official · trwały: tak
- `danaco-vm-design-studio-mcp.py` — uruchomienie serwera maszyn wirtualnych dla puli design-studio · tworzy: danaco-official · trwały: tak
- `mcp_core.py` — wspólny rdzeń serwerów MCP: protokół, argumenty, zapis nadwyżki wyniku, `ToolSpec`, koperta wyniku, ustawienia · tworzy: danaco-official · trwały: tak
- `mcp_guard.py` — ochrona ścieżek, maskowanie wyjścia i dziennik decyzji · tworzy: danaco-official · trwały: tak
- `mcp_notify.py` — powiadomienia postępu (`notifications/progress`) dla wywołań z `_meta.progressToken`: kontekst wywołania, `progress`, `ticker` · tworzy: danaco-official · trwały: tak
- `mcp_resources.py` — zasoby MCP (`resources/*`, adresy `danaco://…`): rejestr dostawców, odczyt z ochroną ścieżek i maskowaniem, subskrypcje, powiadomienia `notifications/resources/updated` i `notifications/resources/list_changed`, obserwator mtime plików sesji · tworzy: danaco-official · trwały: tak
- `cache.py` — `etag`, „bez zmian”, pamięć podręczna LRU, migawki kursora · tworzy: danaco-official · trwały: tak
- `activity.py` — digest po polsku i dziennik aktywności (`activity.jsonl`, `activity.md`) · tworzy: danaco-official · trwały: tak
- `results_output.py` — katalog wyników sesji i zapis `save_to` · tworzy: danaco-official · trwały: tak
- `session_summary.py` — pulpit sesji `session.json` w katalogu wyników: liczniki, trwające wywołania, zadania, zadania w tle, agenci, ostatnie zdarzenia i ostrzeżenia, budowane z plików sesji · tworzy: danaco-official · trwały: tak
<!-- nazwy-ok:start -->
- `deploy/` — kontrola rejestracji serwerów MCP względem profili kont; własny opis w `/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/README.md` · tworzy: danaco-official · trwały: tak
- `tests/` — testy serwerów, rdzenia, guarda, kontraktu narzędzi, rejestru, wdrożenia i zgodności README; własny opis w `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/README.md` · tworzy: danaco-official · trwały: tak
- `tests/result_snapshot.py` — zrzut wyników 26 narzędzi do porównania bajt w bajt (`--write` zapisuje, bez opcji porównuje) · tworzy: danaco-official · trwały: tak
- `tests/snapshots/` — dane testowe (`fixtures/`) i zrzuty wyników narzędzi (`results/`) dla `tests/result_snapshot.py` i `tests/test_byte_identity.py` · tworzy: danaco-official · trwały: tak
<!-- nazwy-ok:end -->
- `__pycache__/` — pamięć podręczna bajtkodu Pythona, wyłączona z repozytorium · tworzy: Python · trwały: nie

### Wykaz narzędzi i parametrów

Wykaz parametrów 26 narzędzi stałych (bez narzędzi kategorii `danaco_programs_<kategoria>` i bez
narzędzi maszyn wirtualnych, opisanych w ich serwerach) jest generowany z odpowiedzi `tools/list`
i porównywany z kodem testem
`/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_readme_contract.py` (rozdział
„Weryfikacja i kryteria odbioru”). Każda pozycja zawiera po nazwie parametru, rozdzielone znakiem „ · ”: typ, pole „wymagany”,
pole „domyślna”, pole „poziom” i opis:

- **typ:** `enum` podaje dozwolone wartości, `…` zakres liczbowy, `≤N zn.` największą długość
  napisu, `≤N` największą liczbę elementów tablicy
- **domyślna:** `brak` oznacza brak wartości; wartość opisana słowami jest zachowaniem przy
  pominięciu pola
- **poziom:** `basic`, `standard`, `full` albo `wszystkie`

Wykazy odpowiadają `tools/list` przy domyślnych wartościach zmiennych; pola włączane zmienną
(`urls` przy `DANACO_CODE_CLI_TOOLS_WEB_FETCH_BATCH=1`) nie są w nich ujęte.

Regiony między znacznikami `<!-- generowane: parametry … -->` i `<!-- /generowane -->` odtwarza
polecenie z rozdziału „Weryfikacja i kryteria odbioru”; ręczna edycja regionu jest nadpisywana. Opis pola jest opisem z
`tools/list` z jedną normalizacją: zapisy wprowadzające przykład generator zastępuje zapisem
„przykład:” (lista `EDITORIAL_REPLACEMENTS` w pliku
`/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_readme_contract.py`). Każdą
wykonaną podmianę zgłasza test jako ostrzeżenie z nazwą narzędzia i pola; przy opisach zgodnych ze
standardem liczba podmian wynosi 0, a README odpowiada `tools/list` co do treści.

### Serwer `danaco-programs-mcp`

Programy katalogu `/danaco-nexus/danaco-programs/catalog` są udostępniane modelom wyłącznie jako
narzędzia tego serwera. Na danaco-nexus serwer czyta katalog i liczy lokalnie. Na pozostałych
serwerach kopiuje katalog z nexusa, a `danaco_programs_run` wykonuje zadanie na nexusie przez
`ssh danaco-nexus` w katalogu
`/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>` (podkatalogi `input` i
`output`; w poleceniu `$INPUT_DIR` i `$OUTPUT_DIR`).
Wyniki danaco_programs_search, danaco_programs_catalog i danaco_programs_describe niosą odnośniki
resource_link do skilli (danaco://programs/skill/…).

Wersja serwera: 4.1.0 (3.0.0 → 4.1.0: narzędzia kategorii i krótka instrukcja serwera; prompty,
zasoby i przeładowanie przydziału z wersji kandydata bez zmian). Instrukcja serwera zawiera zasady
trzech poziomów katalogu i zasadę przydziału; wykaz kategorii z liczbą programów i wykaz maszyn
wirtualnych leżą w zasobie `danaco://programs/catalog`.

#### `danaco_programs_<kategoria>`

Rodzina narzędzi „otwórz kategorię”: po jednym narzędziu `danaco_programs_<kategoria>` na każdą
kategorię katalogu objętą przydziałem profilu (na danaco-nexus 16: `3d`, `ai`, `audio`, `code`,
`danaco`, `data`, `devops`, `diagnostics`, `documents`, `graphics`, `images`, `mobile`, `security`,
`tests`, `video`, `web`). Narzędzie powstaje z `categories.json` w pętli (`category_handler`) i
korzysta z funkcji wykazu i wyszukiwania programów, więc wynik jest taki sam jak
`danaco_programs_catalog` z polem `category` (bez pola `query`) albo `danaco_programs_search` z
polem `category` (z polem `query`, najwyżej 30 pozycji). Opis narzędzia zaczyna się od pierwszego
zdania opisu kategorii. Jedyne pole wejścia to opcjonalne `query` (`string`, 2…200 znaków; domyślnie
brak, wtedy wykaz wszystkich programów kategorii). Liczba narzędzi zależy od katalogu, dlatego
README nie wylicza ich pól wierszami generowanymi.

#### `danaco_programs_search`

Wyszukuje programy i skille katalogu według zadania, tematu albo nazwy; obejmuje wyłącznie programy
z przydziału profilu.

<!-- generowane: parametry danaco_programs_search -->
- **`query`:** `string ≤200 zn.` · wymagany: tak · domyślna: brak (wymagany) · poziom: wszystkie ·
  Słowa kluczowe zadania, tematu albo nazwy po polsku lub angielsku.
- **`category`:**
  `enum 3d/ai/audio/code/danaco/data/devops/diagnostics/documents/graphics/images/mobile/security/tests/video/web`
  · wymagany: nie · domyślna: wszystkie kategorie przydziału profilu · poziom: wszystkie · Kategoria
  katalogu, do której zawęża się wynik.
- **`kind`:** `enum all/programs/skills` · wymagany: nie · domyślna: all · poziom: wszystkie ·
  Rodzaj wyników: all (programy i skille), programs albo skills.
- **`limit`:** `integer 1…60` · wymagany: nie · domyślna: 15 · poziom: wszystkie · Najwyższa liczba
  pozycji wyniku.
<!-- /generowane -->

#### `danaco_programs_catalog`

Bez pola `category` zwraca wykaz kategorii, z polem `category` wszystkie programy kategorii.
Po bloku tekstowym wynik niesie bloki `resource_link`: pierwszy wskazuje zasób `danaco://programs/catalog`
(`katalog`), a przy `category` kolejne wskazują `danaco://programs/skill/<nazwa>` po jednym dla każdego
skilla programów kategorii (do `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX`); przy `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES=0` są to
adresy `file://` do `categories.json` i `SKILL.md`, a przy `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS=0` bloków brak.

<!-- generowane: parametry danaco_programs_catalog -->
- **`category`:**
  `enum 3d/ai/audio/code/danaco/data/devops/diagnostics/documents/graphics/images/mobile/security/tests/video/web`
  · wymagany: nie · domyślna: brak · poziom: wszystkie · Kategoria do otwarcia; bez niej wynikiem
  jest wykaz kategorii.
<!-- /generowane -->

#### `danaco_programs_describe`

Zwraca kartę programu i jego skill (`SKILL.md`).

<!-- generowane: parametry danaco_programs_describe -->
- **`name`:** `string ≤120 zn.` · wymagany: tak · domyślna: brak (wymagany) · poziom: wszystkie ·
  Dokładna nazwa programu, wrappera albo skilla z wyniku wyszukiwania lub katalogu.
- **`include_skill`:** `boolean` · wymagany: nie · domyślna: true · poziom: wszystkie · Dołącza
  treść SKILL.md; wartość false wystarcza dla skilla wspólnego odczytanego w tej sesji.
<!-- /generowane -->

#### `danaco_programs_run`

Wykonuje polecenie bash z programami katalogu na danaco-nexus. Wynik tekstowy składa się z:

- **Wiersz nagłówkowy:**
  `Zadanie <identyfikator> na danaco-nexus (lokalnie|zdalnie): kod wyjścia <n>, czas <s> s.`
- **Sekcje wyjścia:** `--- stdout ---` i `--- stderr ---` po najwyżej 4000 znaków
- **Wiersz wyników:** `Wyniki: <liczba> plików, <MB> MB w <results_dir>` z wykazem plików
- **Pełne wyjście:** pliki `output-stdout.txt` i `output-stderr.txt` w `results_dir`
- **Polecenie z programem spoza przydziału:** komunikat
  `Polecenie używa programów spoza przydziału tego profilu: …` bez uruchomienia
- **`structuredContent` przy `DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT=1`:** pola `type`, `message`,
  `exitCode`, `durationMs`, `bytes`, `truncated`, `stdoutPath`, `stderrPath`, `resultsDir`, `files`,
  `job`; pole `type` ma wartość `success` (kod 0 i pobrane wyniki), `timeout` (kod 124), `blocked`
  (program spoza przydziału) albo `error` (pozostałe przypadki)
- **Odnośniki `resource_link` do output-stdout.txt, output-stderr.txt i plików wyników (z rodzajem i
  rozmiarem w opisie); przy `DANACO_CODE_CLI_TOOLS_PROGRAMS_RUN_PREVIEW_IMAGES=1` pierwszy obraz jako blok
  `image`:** odnośniki do `output-stdout.txt` i `output-stderr.txt` występują, gdy wyjście przekroczyło
  limit odpowiedzi i zostało zapisane; po nich następują pliki z wykazu „Wyniki:” w jego kolejności, z
  opisem `obraz, 12 kB`, `pdf, 1,2 MB`, `tekst, 300 B`, `wideo, …`, `audio, …` albo `plik, …` (rodzaj po
  rozszerzeniu); liczbę bloków ogranicza `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX`, a przy `type: blocked` i
  `error` bloków nie ma; blok `image` (limity `DANACO_CODE_CLI_TOOLS_FILES_READ_IMAGE_MAX_DIM` i
  `…_MAX_BYTES`) leży między tekstem a odnośnikami i występuje tylko przy `type: success`; pole
  `preview` (`name`, `kind`, `bytes` pierwszych 5 rozpoznanych plików) trafia wyłącznie do
  `structured.jsonl`
- **Postęp:** przy `progressToken` powiadomienia `1/3 wysyłam pliki`, `2/3 wykonuję na danaco-nexus ·
  gg:mm:ss` i `3/3 pobieram wyniki`; tekst wyniku bez zmian

<!-- generowane: parametry danaco_programs_run -->
- **`command`:** `string ≤20000 zn.` · wymagany: tak · domyślna: brak (wymagany) · poziom: wszystkie
  · Polecenie bash wykonywane w $OUTPUT_DIR; pliki wejściowe leżą w $INPUT_DIR.
- **`files`:** `array[string] ≤100` · wymagany: nie · domyślna: brak plików · poziom: wszystkie ·
  Pliki lub katalogi wysyłane do $INPUT_DIR.
- **`results_dir`:** `string ≤4096 zn.` · wymagany: nie · domyślna: nexus-results/<nazwa job> w
  katalogu roboczym · poziom: wszystkie · Katalog, do którego wraca zawartość $OUTPUT_DIR.
- **`timeout_s`:** `integer 10…86400` · wymagany: nie · domyślna: 3600 · poziom: wszystkie · Timeout
  polecenia w sekundach.
- **`keep_job`:** `boolean` · wymagany: nie · domyślna: false · poziom: wszystkie · Zostawia katalog
  job na danaco-nexus po pobraniu wyników.
<!-- /generowane -->

#### `danaco_vm_catalog`

Bez pola `pool` zwraca wykaz maszyn wirtualnych, z polem `pool` szczegóły puli i skill maszyny.
Narzędzie nie podlega przydziałowi programów; pole `pool` przyjmuje też wspólną nazwę pul
`design-studio`. Wynik niesie odnośniki resource_link do skilla puli, skilla wspólnego i vms.json.
Bez `pool` wynik niesie jeden odnośnik `danaco://programs/vms`.

<!-- generowane: parametry danaco_vm_catalog -->
- **`pool`:**
  `enum windows/android/linux/design-studio-graphics/design-studio-3d/design-studio-video/design-studio`
  · wymagany: nie · domyślna: brak (wykaz wszystkich maszyn) · poziom: wszystkie · Pula maszyn albo
  wspólna nazwa pul do opisu szczegółowego.
- **`include_skill`:** `boolean` · wymagany: nie · domyślna: true · poziom: wszystkie · Dołącza
  skill maszyny; działa tylko z pool.
<!-- /generowane -->

### Serwer `danaco-agents-mcp`

Agent w tle to osobny proces Danaco Code CLI uruchamiany przez bramę API; konto modelu wybiera
brama.

#### `danaco_agent_start`

Uruchamia agenta w tle. Agent nie widzi rozmowy; `task` jest pełnym zleceniem.

<!-- generowane: parametry danaco_agent_start -->
- **`task`:** `string ≤100000 zn.` · wymagany: tak · domyślna: brak (wymagany) · poziom: wszystkie ·
  Pełne zadanie: cel, zakres, zakazy, ścieżki bezwzględne i oczekiwany wynik.
- **`description`:** `string ≤120 zn.` · wymagany: nie · domyślna: początek task · poziom: wszystkie
  · Krótki opis celu do wykazu agentów.
- **`type`:** `enum ogolny/orkiestrator/planowanie/rozpoznanie/weryfikator/wykonawca` · wymagany:
  nie · domyślna: typ z roli, bez roli typ domyślny konta · poziom: wszystkie · Typ agenta i jego
  uprawnienia.
- **`notify`:** `enum none/finish/error` · wymagany: nie · domyślna: wartość
  DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY (finish) · poziom: wszystkie · Powiadomienie dziennika do klienta po
  zmianie stanu agenta: finish (zakończenie, błąd, zatrzymanie), error (tylko błąd) albo none.
- **`role`:** `enum researcher/executor/controller/debugger` · wymagany: nie · domyślna: brak roli ·
  poziom: wszystkie · Rola ustawiająca wartości domyślne pozostałych pól.
- **`model`:** `string ≤200 zn.` · wymagany: nie · domyślna: model roli, konta albo typu · poziom:
  wszystkie · Model agenta: nazwa krótka albo pełny identyfikator z listy konta (sonnet-5-5,
  opus-5-5, opus-4-8).
- **`effort`:** `enum low/medium/high/xhigh/max` · wymagany: nie · domyślna: wartość z roli albo
  konta · poziom: wszystkie · Wysiłek modelu: low, medium, high, xhigh albo max.
- **`directory`:** `string ≤4096 zn.` · wymagany: nie · domyślna: katalog roboczy tej sesji ·
  poziom: wszystkie · Katalog roboczy agenta jako ścieżka bezwzględna.
- **`max_turns`:** `integer 0…1000` · wymagany: nie · domyślna: 0 (wartość z roli, bez roli brak
  limitu) · poziom: wszystkie · Limit tur agenta.
- **`budget_usd`:** `number 0…1000.0` · wymagany: nie · domyślna: 0 (wartość z roli) · poziom:
  wszystkie · Budżet w USD łącznie ze wznowieniami; po przekroczeniu agent zostaje zatrzymany.
- **`write_scope`:** `array[string] ≤10` · wymagany: nie · domyślna: zakres z roli albo konta ·
  poziom: wszystkie · Jedyne katalogi zapisu agenta, rozłączne z zakresami pracujących agentów.
- **`worktree`:** `boolean` · wymagany: nie · domyślna: wartość z roli (executor i debugger: true) ·
  poziom: wszystkie · Przydziela agentowi własny git worktree na osobnej gałęzi.
<!-- /generowane -->

#### `danaco_agent_result`

Zwraca stan i wynik agenta.

- **Stany:** `starting`, `working`, `ready`, `finished`, `error`, `stopped`
- **Wynik:** skracany do 40 wierszy i 4000 znaków; `full=true` zwraca najwyżej 10000 znaków; całość
  leży w `wynik.txt` w katalogu agenta
- **`structuredContent` przy `DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT=1`:** pola `number`, `state`, `type`,
  `model`, `description`, `duration`, `costUsd`, `resultPath`, `message`
- **Odnośniki `resource_link`:** `danaco://agent/<n>/result` (gdy istnieje `wynik.txt`, także gdy wynik nie
  został ucięty) i `danaco://agent/<n>/status`; przy stanie `error` dodatkowo `file://` katalogu agenta
  („katalog agenta: dzienniki”); wynik z błędem (agent nieznany) bez odnośników. W czasie `wait_s`
  (klient podał `progressToken`) powiadomienia postępu: `agent <n> (<typ>) · <stan> · <hh:mm:ss> ·
  ostatni krok: <do 60 znaków>`; wpis rejestru jest czytany nie częściej niż co 2 s.

<!-- generowane: parametry danaco_agent_result -->
- **`number`:** `integer 1…` · wymagany: tak · domyślna: brak (wymagany) · poziom: wszystkie · Numer
  agenta w tej sesji z wyniku uruchomienia albo wykazu.
- **`wait_s`:** `integer 0…1800` · wymagany: nie · domyślna: 0 · poziom: wszystkie · Najdłuższy czas
  oczekiwania na koniec bieżącej tury agenta (s).
- **`full`:** `boolean` · wymagany: nie · domyślna: false · poziom: wszystkie · Zwraca wynik do
  granicy wyniku narzędzia zamiast skróconego.
<!-- /generowane -->

#### `danaco_agent_send`

Przesyła wiadomość agentowi: działający dostaje ją przy najbliższym kroku, zakończony zostaje
wznowiony. Wynik niesie odnośnik resource_link do stanu agenta.

<!-- generowane: parametry danaco_agent_send -->
- **`number`:** `integer 1…` · wymagany: tak · domyślna: brak (wymagany) · poziom: wszystkie · Numer
  agenta w tej sesji z wyniku uruchomienia albo wykazu.
- **`text`:** `string ≤50000 zn.` · wymagany: tak · domyślna: brak (wymagany) · poziom: wszystkie ·
  Treść wiadomości dla agenta.
<!-- /generowane -->

#### `danaco_agent_stop`

Kończy proces agenta i zachowuje jego sesję do wznowienia. Wynik niesie odnośniki resource_link do
stanu i wyniku częściowego agenta.

<!-- generowane: parametry danaco_agent_stop -->
- **`number`:** `integer 1…` · wymagany: tak · domyślna: brak (wymagany) · poziom: wszystkie · Numer
  agenta w tej sesji z wyniku uruchomienia albo wykazu.
<!-- /generowane -->

#### `danaco_agent_list`

Zwraca wykaz agentów uruchomionych przez tę sesję: numer, stan, cel, typ, model, czas, koszt i plik
wyniku. `wait_s` czeka na zmianę stanu; wynik niesie odnośniki do stanu agentów.

<!-- generowane: parametry danaco_agent_list -->
- **`state`:** `enum all/working/finished/failed/stopped/error/starting/ready` · wymagany: nie ·
  domyślna: all · poziom: wszystkie · Filtr stanu agentów: all, working, finished, failed (obejmuje
  stan error) albo stopped.
- **`wait_s`:** `integer 0…600` · wymagany: nie · domyślna: 0 · poziom: wszystkie · Najdłuższy czas
  oczekiwania na zmianę stanu dowolnego agenta tej sesji (s); wykaz wraca po zmianie albo po upływie
  czasu, a 0 zwraca go od razu.
<!-- /generowane -->

### Serwer `danaco-files-mcp`

Narzędzia plikowe z ochroną ścieżek (`mcp_guard.check_path`), odczytem rejestrowanym dla kontroli
zmian (`stale`) i zapisem atomowym. `danaco_read` obsługuje obrazy (blok `image` albo opis,
`DANACO_CODE_CLI_TOOLS_FILES_READ_IMAGE_MODE`) i PDF (tekst albo obrazy stron).

#### `danaco_read`

Czyta plik tekstowy, obraz, PDF lub notatnik i zwraca treść; odczyt jest rejestrowany dla kontroli
zmian. Wynik odczytu obrazu i PDF niesie po treści blok `resource_link` `file://` do pliku
źródłowego (opis „plik źródłowy”); wynik „bez zmian” (`= <etag>`) i odczyt tekstu go nie mają.
Wywołanie z `progressToken` zgłasza postęp: `renderuję stronę i z n` (`pdf_mode=image`),
`czytam i/n: <nazwa>` (odczyt wielu plików) oraz `przetwarzam <nazwa> · hh:mm:ss` (PDF tekstowy
powyżej 5 stron, obraz powyżej 1 MB). `syntax=symbols` zwraca wiersze `<wiersz>: <rodzaj>
<Klasa.metoda>(<argumenty>)` dla klas i funkcji Pythona; dla pozostałych plików wynik jest taki jak
dla `syntax=outline`.

<!-- generowane: parametry danaco_read -->
- **`file_path`:** `string` · wymagany: nie · domyślna: brak (wymagany, gdy paths jest pominięty) ·
  poziom: basic · Ścieżka bezwzględna pliku do odczytu.
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 1 · poziom: basic · Numer pierwszego
  wiersza; 0 oznacza 1.
- **`limit`:** `integer 1…` · wymagany: nie · domyślna: 2000 · poziom: basic · Liczba wierszy do
  odczytu.
- **`pages`:** `string` · wymagany: nie · domyślna: pierwsze 20 stron · poziom: standard · Strony
  PDF (3, 1-5 albo 2,5-7); najwyżej 20 stron.
- **`ranges`:** `array[array]` · wymagany: nie · domyślna: brak · poziom: standard · Przedziały
  wierszy [[od, do], ...]; najwyżej 50.
- **`tail`:** `integer 1…` · wymagany: nie · domyślna: brak · poziom: standard · Liczba ostatnich
  wierszy pliku.
- **`around`:** `object` · wymagany: nie · domyślna: brak · poziom: standard · Okolice trafień
  {pattern: wyrażenie regularne, context: 0–100, domyślnie 3}.
- **`paths`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Dodatkowe pliki
  do odczytu; razem z file_path najwyżej 20.
- **`syntax`:** `enum outline/symbols` · wymagany: nie · domyślna: brak · poziom: standard · Wartość
  outline zwraca zarys pliku; symbols zwraca wyłącznie listę funkcji i klas Pythona z numerami
  wierszy (bez treści).
- **`symbol`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Funkcja lub klasa
  Pythona do odczytu (Klasa.metoda).
- **`header_only`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca tylko
  rozmiar, sha256, EOL, kodowanie i liczbę wierszy.
- **`numbers`:** `boolean` · wymagany: nie · domyślna: true · poziom: standard · Dodaje numery
  wierszy.
- **`max_chars`:** `integer 200…10000` · wymagany: nie · domyślna: 10000 · poziom: standard ·
  Najwyższa liczba znaków wyniku.
- **`max_columns`:** `integer 20…` · wymagany: nie · domyślna: 4000 · poziom: full · Najwyższa
  liczba znaków w wierszu; reszta jest obcinana.
- **`outline_first`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca zarys
  pliku, gdy wywołanie nie ma selektora, offset ani limit.
- **`json_path`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Ścieżka w pliku
  JSON (a.b[0].c).
- **`json_depth`:** `integer 0…20` · wymagany: nie · domyślna: brak · poziom: standard · Głębokość
  podglądu JSON; 1 pokazuje klucze najwyższego poziomu.
- **`diff_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Początek sha256
  poprzedniego odczytu albo last; wynik zawiera diff względem tego odczytu.
- **`known`:** `object` · wymagany: nie · domyślna: brak · poziom: standard · Znane sha256 plików
  {ścieżka: początek sha256, co najmniej 6 znaków}; plik zgodny daje wiersz = zamiast treści (odczyt
  wielu plików).
- **`pdf_mode`:** `enum text/image` · wymagany: nie · domyślna: text · poziom: standard · Tryb PDF:
  text albo image (strony jako obrazy, najwyżej 3).
- **`encoding`:** `string` · wymagany: nie · domyślna: wykrywane (utf-8, cp1250, iso-8859-2) ·
  poziom: full · Kodowanie pliku (nazwa kodeka Pythona).
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony limit
  tokenów wyniku; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
<!-- /generowane -->

#### `danaco_glob`

Wyszukuje pliki i katalogi po wzorcu glob i zwraca ścieżki posortowane (domyślnie od najnowszych).

Widok `view=sizes` zwraca jeden wiersz na katalog (`<rozmiar> <liczba plików>  <ścieżka wg path_style>`, od największych;
głębokość agregacji określa `group_depth`, domyślnie 1) i wiersz końcowy `razem: <rozmiar> w <n> plikach`; sumy obejmują tylko
pliki pasujące do wzorca i filtrów, `count_only` zwraca sam wiersz `razem`, a `type=d` jest odrzucane. Wiersz `razem` kończy
ostatnią stronę (`limit`, `offset`, `cursor` działają na wierszach katalogów). Przy wywołaniu z `_meta.progressToken` przeszukiwanie
wysyła powiadomienia postępu `przeszukuję · <n> wpisów · <m> trafień · <hh:mm:ss>`.

<!-- generowane: parametry danaco_glob -->
- **`pattern`:** `string` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Wzorzec
  glob: *, ** (podkatalogi), ?, [abc], {a,b}.
- **`path`:** `string` · wymagany: nie · domyślna: katalog roboczy · poziom: basic · Katalog
  startowy wyszukiwania.
- **`sort`:** `enum mtime/name/size` · wymagany: nie · domyślna: mtime · poziom: standard · Klucz
  sortowania: mtime, name albo size.
- **`order`:** `enum asc/desc` · wymagany: nie · domyślna: desc dla mtime i size, asc dla name ·
  poziom: standard · Kierunek sortowania: asc albo desc.
- **`limit`:** `integer 1…` · wymagany: nie · domyślna: 1000 · poziom: standard · Najwyższa liczba
  wpisów na stronie.
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba pominiętych
  wpisów.
- **`type`:** `enum f/d/l` · wymagany: nie · domyślna: f · poziom: standard · Typ wpisu: f (plik), d
  (katalog) albo l (dowiązanie).
- **`max_depth`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Największa
  głębokość podkatalogów; 0 oznacza brak limitu.
- **`newer_than`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Tylko wpisy
  nowsze niż: data ISO, czas względny (2h, 7d) albo ścieżka pliku wzorcowego.
- **`older_than`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Tylko wpisy
  starsze niż: data ISO, czas względny (2h, 7d) albo ścieżka pliku wzorcowego.
- **`include_hidden`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Uwzględnia
  wpisy ukryte (nazwa z kropką).
- **`respect_gitignore`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Pomija
  pliki z .gitignore (tylko type f).
- **`exclude`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Wzorce
  wykluczeń w składni gitignore; najwyżej 50.
- **`count_only`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca samą
  liczbę wpisów.
- **`group_by`:** `enum dir/ext/none` · wymagany: nie · domyślna: brak · poziom: standard · Liczniki
  zamiast listy: dir albo ext; none zwraca listę.
- **`group_depth`:** `integer 1…20` · wymagany: nie · domyślna: 1 · poziom: standard · Głębokość
  grupowania katalogów.
- **`columns`:** `array[string]` · wymagany: nie · domyślna: same ścieżki · poziom: standard ·
  Kolumny po ścieżce: size, mtime, mode, type, lines.
- **`path_style`:** `enum absolute/relative/factored` · wymagany: nie · domyślna: absolute · poziom:
  standard · Ścieżki: absolute, relative albo factored (wspólny prefiks raz).
- **`view`:** `enum list/tree/sizes` · wymagany: nie · domyślna: list · poziom: standard · Widok:
  list, tree (drzewo z licznikami) albo sizes (drzewo katalogów z sumą rozmiarów i liczbą plików do
  głębokości group_depth, od największych).
- **`exclude_preset`:** `array[string]` · wymagany: nie · domyślna: vcs · poziom: standard · Zestawy
  wykluczeń: vcs, deps, build, cache albo none.
- **`min_size`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Najmniejszy rozmiar
  pliku (10k, 2M, 1G).
- **`max_size`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Największy rozmiar
  pliku (10k, 2M, 1G).
- **`name_regex`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Wyrażenie regularne
  nazwy pliku; najwyżej 1000 znaków.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony limit
  tokenów wyniku; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
- **`cursor`:** `string` · wymagany: nie · domyślna: od początku · poziom: standard · Wartość cursor
  lub next_cursor z poprzedniego wyniku.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
<!-- /generowane -->

#### `danaco_grep`

Przeszukuje treść plików wyrażeniem regularnym (ripgrep) i zwraca pliki, liczby albo dopasowane
wiersze. Przy output_mode=files_with_matches wynik niesie odnośniki resource_link do plików (do
DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX).

<!-- generowane: parametry danaco_grep -->
- **`pattern`:** `string` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Wyrażenie
  regularne ripgrep do wyszukania; najwyżej 5000 znaków.
- **`path`:** `string` · wymagany: nie · domyślna: katalog roboczy · poziom: basic · Plik lub
  katalog do przeszukania.
- **`glob`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Filtr nazw plików w
  składni glob (*.py).
- **`type`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Typ plików ripgrep (rg
  --type-list).
- **`output_mode`:** `enum content/files_with_matches/count` · wymagany: nie · domyślna:
  files_with_matches · poziom: basic · Wynik: files_with_matches (pliki), content (wiersze) albo
  count (liczby).
- **`-A`:** `integer 0…` · wymagany: nie · domyślna: wartość -C (0) · poziom: basic · Wiersze
  kontekstu po trafieniu, 0–100; tylko output_mode=content.
- **`-B`:** `integer 0…` · wymagany: nie · domyślna: wartość -C (0) · poziom: basic · Wiersze
  kontekstu przed trafieniem, 0–100; tylko output_mode=content.
- **`-C`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Wiersze kontekstu przed i
  po trafieniu, 0–100; tylko output_mode=content.
- **`-i`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Ignoruje wielkość liter.
- **`-n`:** `boolean` · wymagany: nie · domyślna: true · poziom: basic · Numeruje wiersze; tylko
  output_mode=content.
- **`multiline`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Dopuszcza
  dopasowanie przez granice wierszy.
- **`head_limit`:** `integer 0…` · wymagany: nie · domyślna: 1000 · poziom: basic · Najwyższa liczba
  wierszy wyniku na stronie; 0 oznacza brak limitu.
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Liczba pominiętych
  wierszy wyniku.
- **`fixed_strings`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Traktuje
  pattern jako tekst dosłowny.
- **`sort`:** `enum path/mtime` · wymagany: nie · domyślna: kolejność ripgrep · poziom: standard ·
  Kolejność plików: path albo mtime.
- **`max_columns`:** `integer 20…` · wymagany: nie · domyślna: 500 · poziom: standard · Najwyższa
  liczba znaków w wierszu wyniku; dłuższy wiersz jest obcinany.
- **`max_count_per_file`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard ·
  Najwyższa liczba trafień w jednym pliku; 0 oznacza brak limitu.
- **`files_without_match`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca
  pliki bez trafień.
- **`adaptive`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca liczniki
  zamiast treści, gdy trafień jest więcej niż 50.
- **`count_by`:** `enum file/dir/ext` · wymagany: nie · domyślna: brak · poziom: standard · Liczniki
  grupowane według file, dir albo ext.
- **`dedupe_lines`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwija
  identyczne wiersze z liczbą wystąpień.
- **`only_matching`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca same
  dopasowane fragmenty; tylko output_mode=content.
- **`trim`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Usuwa białe znaki z
  początku i końca wierszy.
- **`enclosing`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Dodaje nazwę
  obejmującej funkcji lub klasy Pythona.
- **`replace`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Szablon zamiany z
  grupami $1; podgląd w output_mode=content, bez zapisu.
- **`paths`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Dodatkowe pliki
  do przeszukania; najwyżej 200.
- **`threads`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Liczba wątków ripgrep;
  0 oznacza wybór automatyczny.
- **`max_filesize`:** `string` · wymagany: nie · domyślna: 10M · poziom: full · Największy
  przeszukiwany plik w formacie 10M.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony limit
  tokenów wyniku; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
- **`cursor`:** `string` · wymagany: nie · domyślna: od początku · poziom: standard · Wartość cursor
  lub next_cursor z poprzedniego wyniku.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
<!-- /generowane -->

#### `danaco_stat`

Zwraca metadane wielu ścieżek bez czytania treści: istnienie, typ, rozmiar, czas, skrót.
Wynik niesie odnośniki resource_link do istniejących plików spoza listy chronionej.

<!-- generowane: parametry danaco_stat -->
- **`paths`:** `array[string]` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Ścieżki
  do sprawdzenia; najwyżej 200.
- **`columns`:** `array[string]` · wymagany: nie · domyślna: type, size, mtime · poziom: basic ·
  Kolumny: exists, type, size, mtime, mode, account, symlink, sha256, lines, encoding, eol,
  protected.
- **`hash`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Dodaje sha256 plików.
- **`known`:** `object` · wymagany: nie · domyślna: brak · poziom: basic · Znane sha256 {ścieżka:
  początek sha256}; plik zgodny ma w wierszu =.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
<!-- /generowane -->

#### `danaco_write`

Zapisuje plik atomowo: tworzy, nadpisuje albo dopisuje treść na końcu lub na początku. Wynik niesie odnośnik resource_link do zapisanego pliku i do kopii (backup=true).

<!-- generowane: parametry danaco_write -->
- **`file_path`:** `string` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Ścieżka
  pliku do zapisu.
- **`content`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Treść do zapisania;
  wyklucza content_from.
- **`mode`:** `enum create/overwrite/append/prepend` · wymagany: nie · domyślna: overwrite · poziom:
  basic · Tryb zapisu: create, overwrite, append albo prepend.
- **`expect_sha256`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Oczekiwany sha256
  pliku (8–64 znaki szesnastkowe); niezgodny odrzuca zapis.
- **`mkdir_parents`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Tworzy
  brakujące katalogi nadrzędne.
- **`mode_octal`:** `string` · wymagany: nie · domyślna: prawa istniejącego pliku; nowy plik 0666
  bez bitów umask · poziom: basic · Prawa pliku w zapisie ósemkowym (0644).
- **`eol`:** `enum keep/lf/crlf` · wymagany: nie · domyślna: keep (CRLF tylko, gdy istniejący plik
  używa CRLF) · poziom: basic · Końce wierszy treści: keep, lf albo crlf.
- **`skip_if_identical`:** `boolean` · wymagany: nie · domyślna: true · poziom: standard · Pomija
  zapis, gdy treść jest identyczna z plikiem.
- **`content_from`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Ścieżka pliku z
  treścią do zapisania; wyklucza content.
- **`diff`:** `enum none/stat/unified` · wymagany: nie · domyślna: stat (unified przy dry_run=true)
  · poziom: standard · Diff w wyniku: none, stat albo unified.
- **`validate`:** `enum off/warn/reject` · wymagany: nie · domyślna: warn · poziom: standard ·
  Kontrola składni json, toml, xml i py: off, warn albo reject.
- **`dry_run`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca diff,
  walidację i rozmiar bez zapisu.
- **`encoding`:** `enum utf-8/base64/cp1250/iso-8859-2` · wymagany: nie · domyślna: kodowanie
  istniejącego pliku, a dla nowego utf-8 · poziom: full · Kodowanie treści: utf-8, base64, cp1250
  albo iso-8859-2.
- **`backup`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Zapisuje kopię
  nadpisywanego pliku w katalogu kopii.
- **`final_newline`:** `enum keep/add/strip` · wymagany: nie · domyślna: keep · poziom: full ·
  Końcowy znak końca wiersza: keep, add albo strip.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Cel wywołania
  (jedno zdanie, do 160 znaków).
<!-- /generowane -->

#### `danaco_edit`

Edytuje plik: zamienia fragment, zastępuje zakres wierszy albo wstawia tekst; zapis atomowy.
Wynik niesie odnośnik resource_link do zmienionego pliku (i kopii przy backup=true).

<!-- generowane: parametry danaco_edit -->
- **`file_path`:** `string` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Ścieżka
  pliku do edycji.
- **`old_string`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Fragment do
  zastąpienia; pusty napis w nieistniejącym pliku tworzy plik.
- **`new_string`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Tekst zastępczy;
  pusty napis usuwa fragment.
- **`replace_all`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Zastępuje
  wszystkie dopasowania old_string; wyklucza occurrence.
- **`dry_run`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Zwraca diff bez
  zapisu.
- **`expect_sha256`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Oczekiwany sha256
  pliku (8–64 znaki szesnastkowe); niezgodny odrzuca zmianę.
- **`occurrence`:** `integer 1…` · wymagany: nie · domyślna: brak · poziom: basic · Numer
  dopasowania do zastąpienia; wyklucza replace_all.
- **`regex`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Traktuje old_string
  jako wyrażenie regularne, a new_string może zawierać grupy; wyklucza whitespace.
- **`expected_count`:** `integer 1…` · wymagany: nie · domyślna: brak · poziom: basic · Wymagana
  liczba dopasowań; inna liczba odrzuca zmianę.
- **`diff`:** `enum none/stat/unified` · wymagany: nie · domyślna: stat (unified przy dry_run=true)
  · poziom: standard · Diff w wyniku: none, stat albo unified.
- **`context_lines`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba
  wierszy kontekstu wokół zmiany w wyniku, 0–50.
- **`line_range`:** `array[integer] ≤2` · wymagany: nie · domyślna: brak · poziom: standard · Zakres
  wierszy [od, do] zastępowany przez new_string.
- **`insert_after`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Wiersz kotwicy,
  po którym wstawiany jest new_string.
- **`insert_before`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Wiersz
  kotwicy, przed którym wstawiany jest new_string.
- **`at_line`:** `integer 1…` · wymagany: nie · domyślna: brak · poziom: standard · Numer wiersza:
  pozycja wstawienia albo zawężenie kotwicy.
- **`in_lines`:** `array[integer] ≤2` · wymagany: nie · domyślna: cały plik · poziom: standard ·
  Zakres wierszy [od, do], w którym szukany jest old_string.
- **`whitespace`:** `enum exact/trailing/indent/normalize` · wymagany: nie · domyślna: exact ·
  poziom: standard · Tolerancja białych znaków: exact, trailing, indent albo normalize.
- **`undo`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Identyfikator undo z
  wyniku edycji; przywraca poprzednią treść.
- **`on_missing`:** `enum error/skip` · wymagany: nie · domyślna: error · poziom: standard ·
  Zachowanie przy braku dopasowania: error albo skip.
- **`validate`:** `enum off/warn/reject` · wymagany: nie · domyślna: warn · poziom: standard ·
  Kontrola składni json, toml, xml i py: off, warn albo reject.
- **`apply`:** `enum sequential/independent` · wymagany: nie · domyślna: sequential · poziom: full ·
  Semantyka edits: sequential (po kolei) albo independent (na tekście wyjściowym).
- **`whole_word`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Dopasowuje
  wyłącznie całe słowa.
- **`backup`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Zapisuje kopię pliku
  przed zmianą w katalogu kopii.
- **`edits`:** `array[object] ≤200` · wymagany: nie · domyślna: brak · poziom: basic · Zmiany
  wykonywane transakcyjnie (wszystkie albo żadna); wyklucza pola pojedynczej zmiany.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Cel wywołania
  (jedno zdanie, do 160 znaków).
<!-- /generowane -->

#### `danaco_notebook_edit`

Odczytuje i zmienia notebook Jupyter (nbformat 4): komórki, wyjścia, eksport; zapis atomowy.
Wynik działań zmieniających i eksportu niesie odnośnik resource_link do pliku.

<!-- generowane: parametry danaco_notebook_edit -->
- **`file_path`:** `string` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Ścieżka
  pliku .ipynb.
- **`action`:** `enum read/replace/insert/delete/move/clear_outputs/normalize/export/copy/ops` ·
  wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Operacja: read, replace, insert,
  delete, move, copy, clear_outputs, normalize, export albo ops.
- **`cell_id`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Identyfikator komórki
  (litery, cyfry, _ i -; do 64 znaków).
- **`index`:** `integer 0…` · wymagany: nie · domyślna: brak · poziom: basic · Numer komórki od 0;
  dla insert pozycja nowej komórki.
- **`new_index`:** `integer 0…` · wymagany: nie · domyślna: brak (copy wstawia po oryginale) ·
  poziom: basic · Docelowa pozycja komórki dla move i copy.
- **`cell_type`:** `enum code/markdown/raw` · wymagany: nie · domyślna: code przy insert · poziom:
  basic · Typ komórki: code, markdown albo raw.
- **`source`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Nowa treść komórki.
- **`view`:** `enum full/outline` · wymagany: nie · domyślna: full · poziom: standard · Widok
  odczytu: full albo outline (zarys).
- **`index_range`:** `array[integer] ≤2` · wymagany: nie · domyślna: wszystkie komórki · poziom:
  standard · Zakres numerów komórek [od, do] w odczycie.
- **`cell_ids`:** `array[string]` · wymagany: nie · domyślna: wszystkie komórki · poziom: standard ·
  Identyfikatory komórek do odczytu.
- **`outputs`:** `enum none/summary/text/full` · wymagany: nie · domyślna: summary · poziom:
  standard · Wyjścia w odczycie: none, summary, text albo full.
- **`find`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Tekst wyszukiwany w
  źródłach komórek przy odczycie; zwraca tylko komórki zawierające tekst.
- **`source_max_chars`:** `integer 0…` · wymagany: nie · domyślna: 2000 · poziom: standard ·
  Najwyższa liczba znaków źródła komórki w odczycie; 0 oznacza brak limitu.
- **`ops`:** `array[object] ≤200` · wymagany: nie · domyślna: brak · poziom: standard · Operacje
  wykonywane w jednym zapisie, gdy action=ops.
- **`expect_sha256`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Oczekiwany
  sha256 pliku (8–64 znaki szesnastkowe); niezgodny odrzuca zmianę.
- **`export_format`:** `enum py/md` · wymagany: nie · domyślna: py · poziom: standard · Format
  eksportu: py albo md.
- **`syntax_check`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Sprawdza składnię
  zmienionych komórek code.
- **`dry_run`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Zwraca podgląd zmiany
  bez zapisu.
- **`backup`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Zapisuje kopię pliku
  przed zmianą w katalogu kopii.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony limit
  tokenów wyniku; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Cel wywołania
  (jedno zdanie, do 160 znaków).
<!-- /generowane -->

### Serwer `danaco-shell-mcp`

Powłoka bash na hoście sesji: na pierwszym planie z limitem czasu albo w tle. Zadania w tle
obsługuje `danaco_shell_job`. Wynik zadania w tle zaczyna się wierszem `JOB job-N`.

#### `danaco_shell`

Wykonuje polecenie bash na hoście sesji.

<!-- generowane: parametry danaco_shell -->
- **`command`:** `string ≤100000 zn.` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic ·
  Polecenie bash do wykonania.
- **`cwd`:** `string` · wymagany: nie · domyślna: katalog zapamiętany z poprzedniego wywołania ·
  poziom: basic · Katalog roboczy wywołania.
- **`timeout_s`:** `integer 1…86400` · wymagany: nie · domyślna: 120; z background=true brak timeout
  · poziom: basic · Timeout w sekundach; po przekroczeniu kod wyjścia 124.
- **`background`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Uruchamia
  polecenie jako job w tle i od razu zwraca jobId.
- **`stdin`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Tekst przekazany
  poleceniu na standardowe wejście, do 1000000 znaków.
- **`env`:** `object` · wymagany: nie · domyślna: brak · poziom: basic · Dodatkowe zmienne
  środowiska {nazwa: wartość} z listy dozwolonej (DANACO_SESSION, TMPDIR); bez poświadczeń.
- **`max_output_chars`:** `integer 0…10000` · wymagany: nie · domyślna: 4000 · poziom: basic ·
  Najwyższa liczba znaków wyjścia w wyniku (początek i koniec).
- **`tail`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Zwraca tylko koniec
  wyjścia; równoważne output=tail, gdy output jest pominięty.
- **`merge_stderr`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Zapisuje stderr
  razem ze stdout w kolejności zdarzeń.
- **`description`:** `string ≤200 zn.` · wymagany: nie · domyślna: brak · poziom: basic · Krótki
  opis polecenia; służy jako label, gdy label jest pominięty.
- **`output`:** `enum auto/head_tail/head/tail/stderr/errors/summary/none` · wymagany: nie ·
  domyślna: auto · poziom: standard · Tryb wyjścia w wyniku: auto, head_tail, head, tail, stderr,
  errors, summary albo none.
- **`output_filter`:** `string ≤500 zn.` · wymagany: nie · domyślna: brak · poziom: standard ·
  Wyrażenie regularne; wynik zawiera tylko pasujące wiersze.
- **`filter_context`:** `integer 0…20` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba
  wierszy kontekstu wokół trafień output_filter.
- **`dedupe_lines`:** `boolean` · wymagany: nie · domyślna: true · poziom: standard · Zwija kolejne
  identyczne wiersze do postaci wiersz (×N).
- **`quiet_on_success`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Przy
  kodzie wyjścia 0 zwraca tylko wiersz OK bez wyjścia.
- **`label`:** `string ≤80 zn.` · wymagany: nie · domyślna: początek description · poziom: standard
  · Etykieta job widoczna na liście i w dzienniku.
- **`stdin_file`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Plik przekazany
  poleceniu na standardowe wejście.
- **`max_mem_mb`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Limit pamięci
  wirtualnej polecenia w MB; 0 oznacza brak limitu.
- **`max_cpu_s`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Limit CPU polecenia w
  sekundach; 0 oznacza brak limitu.
- **`nice`:** `integer 0…19` · wymagany: nie · domyślna: 0 · poziom: full · Obniżenie priorytetu
  polecenia (nice), 0–19.
- **`progress_regex`:** `string ≤200 zn.` · wymagany: nie · domyślna: wartość
  DANACO_CODE_CLI_TOOLS_SHELL_PROGRESS_REGEX (pusta = wyłączone) · poziom: standard · Wyrażenie regularne z
  grupą 1 liczbową, przykład: (\d+)%; ostatnie trafienie w wyjściu daje procent postępu w
  powiadomieniu postępu i w wierszu stanu zadania.
- **`notify`:** `enum none/exit/error` · wymagany: nie · domyślna: wartość
  DANACO_CODE_CLI_TOOLS_SHELL_JOBS_NOTIFY (exit) · poziom: standard · Z background=true: powiadomienie dziennika
  do klienta po zakończeniu zadania: exit (zawsze), error (tylko kod wyjścia różny od zera) albo
  none.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony limit
  tokenów wyniku; 0 wyłącza.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Cel wywołania
  (jedno zdanie, do 160 znaków).
<!-- /generowane -->

#### `danaco_shell_job`

Obsługuje zadania w tle uruchomione przez `danaco_shell`: stan, wyjście przyrostowe, zatrzymanie,
ponowienie i sprzątanie.

<!-- generowane: parametry danaco_shell_job -->
- **`action`:** `enum status/output/stop/list/rerun/purge/wait_any` · wymagany: tak · domyślna: brak
  (wymagany) · poziom: basic · Operacja: status, output, stop, list, rerun albo purge. Wartość
  wait_any czeka do wait_s na zakończenie dowolnego zadania w tle tej sesji i zwraca jego wynik jak
  status; bez zadań w toku zwraca OK 0.
- **`job_id`:** `string` · wymagany: nie · domyślna: ostatni job w tle; stop i rerun wymagają
  wartości · poziom: basic · Identyfikator job w formacie job-N.
- **`since`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Bajt, od którego czytać
  oba strumienie wyjścia; przy czytaniu przyrostowym służy cursor.
- **`wait_s`:** `integer 0…120` · wymagany: nie · domyślna: 0; z wait_for lub until 120 · poziom:
  basic · Sekundy oczekiwania na zdarzenie.
- **`max_output_chars`:** `integer 0…10000` · wymagany: nie · domyślna: 4000 · poziom: basic ·
  Najwyższa liczba znaków wyjścia w wyniku.
- **`wait_for`:** `string ≤500 zn.` · wymagany: nie · domyślna: brak · poziom: standard · Wyrażenie
  regularne; czeka na wiersz od cursor lub since i zwraca pasujące wiersze.
- **`until`:** `enum exit/output/any` · wymagany: nie · domyślna: exit przy status, any przy output
  · poziom: standard · Zdarzenie kończące oczekiwanie: exit, output albo any.
- **`output`:** `enum auto/head_tail/head/tail/stderr/errors/summary/none` · wymagany: nie ·
  domyślna: auto · poziom: standard · Tryb wyjścia w wyniku: auto, head_tail, head, tail, stderr,
  errors, summary albo none.
- **`output_filter`:** `string ≤500 zn.` · wymagany: nie · domyślna: brak · poziom: standard ·
  Wyrażenie regularne; wynik zawiera tylko pasujące wiersze.
- **`filter_context`:** `integer 0…20` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba
  wierszy kontekstu wokół trafień output_filter.
- **`dedupe_lines`:** `boolean` · wymagany: nie · domyślna: true · poziom: standard · Zwija kolejne
  identyczne wiersze do postaci wiersz (×N).
- **`signal`:** `enum TERM/INT/HUP/KILL` · wymagany: nie · domyślna: TERM · poziom: standard ·
  Sygnał dla action=stop: TERM, INT, HUP albo KILL.
- **`grace_s`:** `number 0…60` · wymagany: nie · domyślna: 5 · poziom: standard · Sekundy zwłoki
  przed wysłaniem KILL przy action=stop.
- **`older_than_s`:** `integer 0…` · wymagany: nie · domyślna: 0 (wszystkie zakończone) · poziom:
  full · Dla action=purge: usuwa zakończone job starsze niż podana liczba sekund.
- **`progress_regex`:** `string ≤200 zn.` · wymagany: nie · domyślna: wartość zapisana przy starcie
  zadania albo DANACO_CODE_CLI_TOOLS_SHELL_PROGRESS_REGEX (bez dopisku w wierszu stanu) · poziom: standard · Dla
  status i output: wyrażenie regularne z grupą 1 liczbową, przykład: (\d+)%; ostatnie trafienie w
  wyjściu zadania daje procent na końcu wiersza stanu i w powiadomieniu postępu.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony limit
  tokenów wyniku; 0 wyłącza.
- **`cursor`:** `string` · wymagany: nie · domyślna: od początku · poziom: standard · Wartość cursor
  lub next_cursor z poprzedniego wyniku.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
<!-- /generowane -->

### Serwer `danaco-web-mcp`

Pobieranie stron i danych spod adresów http i https z kontrolą adresów (kod `ssrf_blocked`),
pamięcią podręczną i konwersją do markdown.

#### `danaco_web_fetch`

Pobiera stronę lub dane spod adresu http/https i zwraca treść jako markdown, tekst, nagłówki HTTP,
odnośniki albo metadane. `result_format=tables` zwraca tabele HTML jako tabele markdown.

<!-- generowane: parametry danaco_web_fetch -->
- **`url`:** `string` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Adres http lub
  https do pobrania.
- **`method`:** `enum GET/HEAD` · wymagany: nie · domyślna: GET · poziom: basic · Metoda: GET albo
  HEAD (HEAD wymaga result_format headers lub meta; domyślnie headers).
- **`result_format`:** `enum markdown/text/raw/headers/links/headings/meta/tables` · wymagany: nie ·
  domyślna: markdown · poziom: basic · Wynik: markdown/text/raw/headers/links/headings/meta/tables.
- **`table`:** `integer 1…` · wymagany: nie · domyślna: wszystkie · poziom: standard · Numer tabeli
  (od 1) przy result_format=tables.
- **`main_only`:** `boolean` · wymagany: nie · domyślna: true · poziom: basic · Zwraca tylko treść
  główną, bez nawigacji, stopek i skryptów.
- **`links`:** `enum inline/list/none` · wymagany: nie · domyślna: inline · poziom: standard ·
  Odnośniki: inline (w tekście), list (przypisy) albo none (usunięte).
- **`images`:** `enum drop/alt` · wymagany: nie · domyślna: alt · poziom: standard · Obrazy: drop
  (pominięte) albo alt (tekst alternatywny).
- **`section`:** `string` · wymagany: nie · domyślna: cała strona · poziom: standard · Tekst
  nagłówka sekcji do zwrócenia; reszta strony jest pomijana.
- **`find`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Wyrażenie regularne (do
  300 znaków); wynik zawiera tylko pasujące akapity z kontekstem.
- **`find_context`:** `integer 0…10` · wymagany: nie · domyślna: 1 · poziom: standard · Liczba
  akapitów kontekstu wokół trafienia find.
- **`json_path`:** `string` · wymagany: nie · domyślna: cała treść · poziom: standard · Wycinek
  treści JSON (items[0].name albo data[*].id).
- **`outline_first`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca zarys
  z nagłówkami zamiast treści strony.
- **`max_bytes`:** `integer 200…9700` · wymagany: nie · domyślna: 9500 · poziom: basic · Największy
  fragment wyniku w bajtach UTF-8; dalszą część zwraca wywołanie z offset.
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Początek fragmentu
  wyniku w bajtach UTF-8.
- **`timeout_s`:** `number 1…300` · wymagany: nie · domyślna: 30 · poziom: basic · Timeout pobrania
  w sekundach.
- **`follow_redirects`:** `boolean` · wymagany: nie · domyślna: true · poziom: basic · Podąża za
  przekierowaniami z ponowną kontrolą hosta.
- **`cache`:** `enum use/revalidate/bypass/only` · wymagany: nie · domyślna: use · poziom: standard
  · Pamięć podręczna: use, revalidate (zawsze warunkowe GET), bypass albo only (bez sieci; bez wpisu
  błąd not_found).
- **`retries`:** `integer 0…5` · wymagany: nie · domyślna: 1 · poziom: standard · Liczba retry po
  błędzie sieci, 429 i 5xx.
- **`links_filter`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Wyrażenie
  regularne zawężające odnośniki przy result_format=links.
- **`same_host`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Przy
  result_format=links zwraca tylko odnośniki do tego samego hosta.
- **`charset`:** `string` · wymagany: nie · domyślna: wykrywane · poziom: full · Wymuszone kodowanie
  znaków treści (iso-8859-2).
- **`headers`:** `object` · wymagany: nie · domyślna: brak · poziom: standard · Dodatkowe nagłówki
  żądania {nazwa: wartość} z listy dozwolonej.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony limit
  tokenów wyniku; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
<!-- /generowane -->

### Serwer `danaco-tasks-mcp`

Zadania sesji (magazyn JSON w katalogu `DANACO_CODE_CLI_TOOLS_TASKS_DIR`, tablica `tasks.md` w katalogu wyników)
i raport sesji. Nazwy pól wejścia zadań są zgodne z wbudowanymi narzędziami zadań Code CLI
(tworzenie, odczyt, lista i aktualizacja zadania). Pole `progress` (postęp zadania w procentach, 0–100;
100 nie zmienia statusu) jest przechowywane w magazynie, zapisywane w kopii natywnej jako
`metadata.progress` i widoczne w danych `format=json`; przy `DANACO_CODE_CLI_TOOLS_TASKS_PROGRESS_BAR=1` widoki
list, board i tree dopisują na końcu wiersza pasek `[████░░░░░░] 40 %`, a widok summary wiersz
`Postęp: <k> zadań z postępem, średnio <n> %`.

#### `danaco_task_create`

Tworzy zadanie albo wsad zadań (pole `tasks`) na liście sesji z zależnościami, priorytetem, tagami i
wykonawcą. Wsad jest atomowy: błąd w jednym zadaniu nie tworzy żadnego; zależność tworząca cykl jest
odrzucana.

<!-- generowane: parametry danaco_task_create -->
- **`subject`:** `string ≤300 zn.` · wymagany: nie · domyślna: brak (wymagany, gdy tasks jest
  pominięty) · poziom: basic · Temat zadania w trybie pojedynczym.
- **`description`:** `string ≤20000 zn.` · wymagany: nie · domyślna: brak · poziom: basic · Opis
  zadania: zakres i kryterium wykonania.
- **`activeForm`:** `string ≤400 zn.` · wymagany: nie · domyślna: brak · poziom: basic · Forma
  czynna tematu do paska postępu (Piszę testy).
- **`status`:** `enum pending/in_progress/completed/blocked/cancelled` · wymagany: nie · domyślna:
  pending · poziom: basic · Status początkowy zadania.
- **`priority`:** `enum low/normal/high/urgent` · wymagany: nie · domyślna: normal · poziom: basic ·
  Priorytet: low, normal, high albo urgent.
- **`tags`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Tagi zadania
  (najwyżej 20; litery, cyfry, . : / # + @ -).
- **`blockedBy`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Numery zadań
  blokujących (to zadanie czeka na ich zamknięcie).
- **`blocks`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Numery zadań
  czekających na zamknięcie tego zadania.
- **`owner`:** `string ≤80 zn.` · wymagany: nie · domyślna: brak · poziom: basic · <!-- nazwy-ok -->
  Przypisanie zadania: numer agenta albo nazwa adresata; pusty napis usuwa
  przypisanie.
- **`metadata`:** `object` · wymagany: nie · domyślna: brak · poziom: basic · Dane dodatkowe (obiekt
  JSON) do 8192 znaków; w zmianie null usuwa klucz.
- **`ref`:** `string ≤31 zn.` · wymagany: nie · domyślna: brak · poziom: standard · Lokalna nazwa
  zadania we wsadzie (litera, potem litery, cyfry, _ . -).
- **`tasks`:** `array[object] ≤200` · wymagany: nie · domyślna: brak · poziom: standard · Wsad do
  200 zadań z polami jak w trybie pojedynczym.
- **`dedupe`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca istniejące
  otwarte zadanie o tym samym temacie zamiast kopii.
- **`done_when`:** `string ≤400 zn.` · wymagany: nie · domyślna: brak · poziom: standard · Kryterium
  ukończenia widoczne w karcie zadania.
- **`due`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Termin RRRR-MM-DD albo
  RRRR-MM-DDTGG:MM.
- **`estimate_min`:** `integer 0…` · wymagany: nie · domyślna: brak · poziom: standard · Szacunek
  pracy w minutach.
- **`parent_id`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Numer zadania
  nadrzędnego (widok tree).
- **`progress`:** `integer 0…100` · wymagany: nie · domyślna: brak · poziom: standard · Postęp
  zadania w procentach (0–100); 100 nie zmienia statusu. Widoczny w tablicy tasks.md i w widokach
  list, board, tree jako pasek.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Cel wywołania
  (jedno zdanie, do 160 znaków).
<!-- /generowane -->

#### `danaco_task_get`

Zwraca kartę zadania: pola, opis, blokady i ostatnie wpisy historii zmian. Karta zadania z polem progress ma wiersz postępu;
wynik niesie odnośniki resource_link do kart zadań.

<!-- generowane: parametry danaco_task_get -->
- **`taskId`:** `string` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Numer zadania
  (do 9 cyfr).
- **`ids`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Dodatkowe numery
  zadań w tym samym wywołaniu.
- **`history`:** `enum none/last/full` · wymagany: nie · domyślna: last · poziom: standard · Zakres
  historii: none, last (ostatni wpis) albo full.
- **`since_rev`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Zwraca wpisy
  historii nowsze niż podana rewizja zadania; 0 wyłącza filtr.
- **`with_blockers`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Dopisuje
  status i temat zadań blokujących.
- **`description_max_chars`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Ucina
  opis do podanej liczby znaków; 0 oznacza brak ucięcia.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
<!-- /generowane -->

#### `danaco_task_list`

Wypisuje zadania sesji z filtrami oraz widokami list, summary, board i tree.

<!-- generowane: parametry danaco_task_list -->
- **`status`:** `enum pending/in_progress/completed/blocked/cancelled/open/all` · wymagany: nie ·
  domyślna: all · poziom: basic · Filtr statusu: wartość statusu, open (pending, in_progress,
  blocked) albo all.
- **`owner`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Filtr <!-- nazwy-ok -->
  po przypisaniu zadania: numer agenta albo nazwa adresata.
- **`tag`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Filtr tagu: dokładna nazwa
  tagu.
- **`view`:** `enum list/summary/board/tree/timeline` · wymagany: nie · domyślna: list · poziom:
  standard · Widok: list, summary, board, tree albo timeline (zadania według terminu due: po
  terminie, dziś, ten tydzień, później, bez terminu, z sumą estimate_min na grupę).
- **`ready`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca tylko zadania
  pending bez otwartych zadań blokujących.
- **`include_done`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Pokazuje
  także zadania zamknięte ponad 7 dni temu.
- **`sort`:** `enum priority/updated/created/id` · wymagany: nie · domyślna: id · poziom: standard ·
  Sortowanie: priority, updated, created albo id.
- **`order`:** `enum asc/desc` · wymagany: nie · domyślna: asc · poziom: standard · Kierunek
  sortowania: asc albo desc.
- **`group_by`:** `enum status/owner/tag/priority` · wymagany: nie · domyślna: <!-- nazwy-ok -->
  brak · poziom: standard · Grupowanie widoku list: status, przypisanie, tag albo
  priority.
- **`search`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Tekst szukany w
  temacie, opisie i tagach (bez wielkości liter).
- **`overdue`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca tylko
  otwarte zadania po terminie due.
- **`changed_since`:** `integer 0…` · wymagany: nie · domyślna: brak · poziom: standard · Zwraca
  zadania zmienione po rewizji magazynu (pole rev wyniku).
- **`limit`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Rozmiar strony widoku
  list, 0–10000; 0 oznacza brak podziału.
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba pominiętych
  zadań widoku list.
- **`parent_id`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Tylko podzadania
  podanego zadania.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony limit
  tokenów wyniku; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
- **`cursor`:** `string` · wymagany: nie · domyślna: od początku · poziom: standard · Wartość cursor
  lub next_cursor z poprzedniego wyniku.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
<!-- /generowane -->

Widok `timeline` grupuje zadania wg daty `due` (UTC) w kolejności: po terminie, dziś, ten tydzień (do niedzieli
włącznie), później, bez terminu. Nagłówek grupy ma postać `== <grupa> (<liczba>) · <suma estimate_min> min ==` (suma
pomijana, gdy 0); wiersze jak w widoku `list`, w grupie rosnąco wg `due`, potem wg `sort`. `limit`, `offset` i `cursor`
liczą wiersze zadań (nagłówki nie), a strona z kolejną częścią kończy się wierszem `…[+<n>L, cursor=<kursor>]`.
`group_by` z `timeline` kończy się błędem `invalid_argument`; `format=json` niesie pole `groups`
(`name`, `count`, `estimate_min`, `tasks`). Wynik bez błędu niesie odnośniki `resource_link`: `danaco://tasks`,
`danaco://session/tasks.md` (gdy plik istnieje) i `danaco://task/<id>` zadań strony wyniku (do
`DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX`).

#### `danaco_task_update`

Zmienia status, pola i zależności jednego lub wielu zadań albo usuwa zadanie (`status=deleted`).
Pole pominięte w wywołaniu nie zmienia wartości zadania; wykaz podaje dla takich pól „domyślna: bez
zmiany”.

<!-- generowane: parametry danaco_task_update -->
- **`taskId`:** `string` · wymagany: tak · domyślna: brak (wymagany) · poziom: basic · Numer
  zmienianego zadania (do 9 cyfr).
- **`ids`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Dodatkowe numery
  zadań zmienianych tak samo.
- **`status`:** `enum pending/in_progress/completed/blocked/cancelled/deleted` · wymagany: nie ·
  domyślna: bez zmiany · poziom: basic · Nowy status; deleted usuwa zadanie.
- **`subject`:** `string ≤300 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: basic · Nowy
  temat (jedno zadanie).
- **`description`:** `string ≤20000 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: basic ·
  Nowy opis (jedno zadanie).
- **`activeForm`:** `string ≤400 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: basic · Nowa
  forma czynna tematu.
- **`priority`:** `enum low/normal/high/urgent` · wymagany: nie · domyślna: bez zmiany · poziom:
  standard · Priorytet: low, normal, high albo urgent.
- **`owner`:** `string ≤80 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: <!-- nazwy-ok -->
  basic · Nowe przypisanie zadania; pusty napis usuwa przypisanie.
- **`metadata`:** `object` · wymagany: nie · domyślna: bez zmiany · poziom: basic · Dane dodatkowe
  (obiekt JSON) do 8192 znaków; null usuwa klucz.
- **`tags`:** `array[string]` · wymagany: nie · domyślna: bez zmiany · poziom: basic · Nowa pełna
  lista tagów.
- **`add_tags`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Tagi do
  dopisania.
- **`remove_tags`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Tagi do
  usunięcia.
- **`addBlockedBy`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Numery
  zadań blokujących do dodania.
- **`removeBlockedBy`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard ·
  Numery zadań blokujących do usunięcia.
- **`addBlocks`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Numery zadań
  czekających na to zadanie, do dodania.
- **`removeBlocks`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Numery
  zadań czekających na to zadanie, do usunięcia.
- **`comment`:** `string ≤400 zn.` · wymagany: nie · domyślna: brak · poziom: standard · Komentarz
  do historii zadania.
- **`done_summary`:** `string ≤300 zn.` · wymagany: nie · domyślna: brak · poziom: standard ·
  Podsumowanie ukończenia do 300 znaków.
- **`expect_rev`:** `integer 0…` · wymagany: nie · domyślna: brak · poziom: standard · Oczekiwana
  rewizja zadania (jedno zadanie); inna rewizja odrzuca zmianę.
- **`done_when`:** `string ≤400 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: full · Nowe
  kryterium ukończenia.
- **`due`:** `string` · wymagany: nie · domyślna: bez zmiany · poziom: full · Termin RRRR-MM-DD albo
  RRRR-MM-DDTGG:MM.
- **`estimate_min`:** `integer 0…` · wymagany: nie · domyślna: bez zmiany · poziom: full · Szacunek
  pracy w minutach, od 0.
- **`parent_id`:** `string` · wymagany: nie · domyślna: bez zmiany · poziom: standard · Numer
  zadania nadrzędnego (widok tree).
- **`progress`:** `integer 0…100` · wymagany: nie · domyślna: bez zmiany · poziom: standard · Nowy
  postęp zadania w procentach, 0–100; 100 nie zmienia statusu, a status completed nie zmienia
  postępu.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Cel wywołania
  (jedno zdanie, do 160 znaków).
<!-- /generowane -->

#### `danaco_report`

Składa raport sesji (wykonane, problemy, decyzje, następne) z dziennika aktywności i zadań bez
udziału modelu. Wpisy ręczne i nagłówek raportu leżą w podkatalogu `reports/` katalogu wyników
sesji. `action=activity` wypisuje zdarzenia dziennika aktywności (wiersze jak w `activity.md`;
filtry `statuses`, `tools`, `limit`; starsze zdarzenia przez `cursor`), a `action=export` zapisuje
raport do pliku `reports/report.<md|html|json>` (`export_format`, domyślnie
`DANACO_CODE_CLI_TOOLS_CORE_REPORT_EXPORT_FORMAT`) i zwraca odnośnik `resource_link`.

<!-- generowane: parametry danaco_report -->
- **`action`:** `enum add/show/render/stats/config/activity/export` · wymagany: tak · domyślna: brak
  (wymagany) · poziom: basic · Operacja raportu: add, show, render, stats, config, activity
  (zdarzenia dziennika) albo export (zapis raportu do pliku w reports/ i odnośnik).
- **`title`:** `string ≤120 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: standard · Tytuł
  raportu zapisywany przy add.
- **`summary`:** `string ≤600 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: standard ·
  Streszczenie raportu zapisywane przy add.
- **`items`:** `array[object] ≤50` · wymagany: nie · domyślna: brak · poziom: basic · Wpisy dla add
  {kind: done, problem, decision albo next; text; ref opcjonalny}.
- **`scope`:** `enum session/today/all` · wymagany: nie · domyślna: session · poziom: standard ·
  Zakres danych: session, today albo all.
- **`since`:** `string` · wymagany: nie · domyślna: bez granicy · poziom: standard · Dolna granica
  czasu UTC w formacie RRRR-MM-DD albo RRRR-MM-DDTGG:MM:SSZ.
- **`statuses`:** `array[string] ≤8` · wymagany: nie · domyślna: wszystkie · poziom: standard · Dla
  activity: stany dziennika do pokazania (ok, unchanged, error, denied, limit, running, exited,
  stopped); najwyżej 8.
- **`tools`:** `array[string] ≤30` · wymagany: nie · domyślna: wszystkie · poziom: standard · Dla
  activity: nazwy narzędzi z przedrostkiem danaco_ albo bez; najwyżej 30.
- **`limit`:** `integer 1…500` · wymagany: nie · domyślna: 50 · poziom: standard · Dla activity:
  liczba ostatnich zdarzeń, 1–500.
- **`export_format`:** `enum md/html/json` · wymagany: nie · domyślna: wartość
  DANACO_CODE_CLI_TOOLS_CORE_REPORT_EXPORT_FORMAT (md) · poziom: standard · Dla export: postać pliku raportu
  (md, html albo json).
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony limit
  tokenów wyniku; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
- **`cursor`:** `string` · wymagany: nie · domyślna: od początku · poziom: standard · Wartość cursor
  lub next_cursor z poprzedniego wyniku.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w wyniku tylko ścieżka i podgląd.
<!-- /generowane -->

#### `danaco_status`

Zwraca pulpit sesji w jednym wywołaniu: zadania, zadania powłoki w tle, agentów, ostatnie zdarzenia
dziennika, katalog wyników i ostrzeżenia. Dane pochodzą wyłącznie z `session_summary.build` (ten sam
obiekt co plik `session.json`), a etag nie zmienia się od własnych wywołań narzędzia, więc
`unchanged_since` daje tanie odpytywanie. Przełącznik: `DANACO_CODE_CLI_TOOLS_CORE_STATUS_ENABLED`.

<!-- generowane: parametry danaco_status -->
- **`sections`:** `array[string] ≤6` · wymagany: nie · domyślna: wszystkie · poziom: basic · Sekcje
  pulpitu do zwrócenia: tasks, jobs, agents, activity, results, warnings; najwyżej 6.
- **`activity_lines`:** `integer 0…50` · wymagany: nie · domyślna: 10 · poziom: basic · Liczba
  ostatnich wierszy dziennika aktywności w sekcji activity.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Format tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta: none, min albo full.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje wynik bez treści.
<!-- /generowane -->

### Serwer `danaco-vm-windows`

Serwer maszyn wirtualnych puli windows (Windows 11, PowerShell w `C:\praca`): plik uruchomienia
`danaco-vm-windows-mcp.py` wywołuje `danaco-vm-mcp.py windows`. Backend: polecenie
`danaco-vm [--zadanie ID] windows <operacja>`. Zasady wspólne serwerów maszyn wirtualnych opisuje
sekcja serwera `danaco-vm-design-studio`.

<!-- generowane: narzędzia danaco-vm-windows -->
- **`info`:** pola: `include_skill`
- **`status`:** pola: `job`
- **`start`:** pola: `job`, `wait_s`
- **`stop`:** pola: `job`
- **`exec`:** pola: `job`, `command` (wymagane), `timeout_s`, `desktop`
- **`upload`:** pola: `job`, `source_dir` (wymagane), `replace`
- **`get`:** pola: `job`, `paths` (wymagane), `target_dir` (wymagane)
- **`screenshot`:** pola: `job`, `path`
- **`input`:** pola: `job`, `actions` (wymagane)
<!-- /generowane -->

### Serwer `danaco-vm-android`

Serwer maszyn wirtualnych puli android (Android 15, powłoka urządzenia z uprawnieniami root):
plik uruchomienia `danaco-vm-android-mcp.py` wywołuje `danaco-vm-mcp.py android`; `start` przyjmuje
profil `phone` albo `tablet`.

<!-- generowane: narzędzia danaco-vm-android -->
- **`info`:** pola: `include_skill`
- **`status`:** pola: `job`
- **`start`:** pola: `job`, `wait_s`, `profile`
- **`stop`:** pola: `job`
- **`exec`:** pola: `job`, `command` (wymagane), `timeout_s`
- **`upload`:** pola: `job`, `source_dir` (wymagane), `replace`
- **`get`:** pola: `job`, `paths` (wymagane), `target_dir` (wymagane)
- **`screenshot`:** pola: `job`, `path`
- **`input`:** pola: `job`, `actions` (wymagane)
- **`install`:** pola: `job`, `file` (wymagane)
- **`run`:** pola: `job`, `package` (wymagane), `activity`
- **`ui`:** pola: `job`
- **`logcat`:** pola: `job`, `package`, `lines`, `filter`
<!-- /generowane -->

### Serwer `danaco-vm-linux`

Serwer maszyn wirtualnych puli linux (Debian 13 bez grafiki, `sudo` bez hasła w maszynie, `bash` w
`/home/danaco/praca`): plik uruchomienia `danaco-vm-linux-mcp.py` wywołuje `danaco-vm-mcp.py
linux`. Maszyna nie ma ekranu, więc brak narzędzi `screenshot` i `input`.

<!-- generowane: narzędzia danaco-vm-linux -->
- **`info`:** pola: `include_skill`
- **`status`:** pola: `job`
- **`start`:** pola: `job`, `wait_s`
- **`stop`:** pola: `job`
- **`exec`:** pola: `job`, `command` (wymagane), `timeout_s`
- **`upload`:** pola: `job`, `source_dir` (wymagane), `replace`
- **`get`:** pola: `job`, `paths` (wymagane), `target_dir` (wymagane)
<!-- /generowane -->

### Serwer `danaco-vm-design-studio`

Serwer sandboksów projektowych (pula design-studio, `bash` w `/praca`, profile `graphics`, `web`,
`3d`, `animation`, `video`): plik uruchomienia `danaco-vm-design-studio-mcp.py` wywołuje
`danaco-vm-mcp.py design-studio`. `start` wymaga pól `profile` i `project`; przy kilku otwartych
sandboksach pole `profile` wskazuje właściwy.

Zasady wspólne serwerów maszyn wirtualnych (wersja serwera 1.1.0):

- **sesja:** każda sesja startuje z czystego wzorca i po `stop` znika cała; wyniki należy pobrać
  narzędziem `get` przed `stop`
- **skill maszyny:** przed pierwszym `start` i `exec` w sesji należy odczytać skill narzędziem
  `info` (`include_skill` = true); bez tego hook blokuje polecenie
- **pole `job`:** wskazuje sesję (`--zadanie`); domyślnie to 8 pierwszych znaków identyfikatora
  sesji Code CLI
- **wynik:** przy kodzie wyjścia różnym od 0 wynik zaczyna się wierszem `kod wyjścia: N` i ma
  `isError`; wynik dłuższy niż 10000 znaków trafia w całości do pliku w `$TMPDIR`
- **rdzeń:** serwery działają na `mcp_core.Server` (powiadomienia, dziennik, zasoby sesji,
  odnośniki `resource_link`), narzędzia nie mają pól wspólnych rdzenia; pliki serwerów nie czytają
  własnych zmiennych `DANACO_CODE_CLI_TOOLS_…`, a zmienne rdzenia (`DANACO_CODE_CLI_TOOLS_CORE_…`) działają jak w pozostałych
  serwerach
- **nazwy:** narzędzia nie mają przedrostka `danaco_` (nazwy wpisane w uprawnieniach kont)

<!-- generowane: narzędzia danaco-vm-design-studio -->
- **`info`:** pola: `include_skill`
- **`status`:** pola: `job`, `profile`
- **`start`:** pola: `job`, `wait_s`, `profile` (wymagane), `project` (wymagane)
- **`stop`:** pola: `job`, `profile`
- **`exec`:** pola: `job`, `command` (wymagane), `timeout_s`, `profile`
- **`upload`:** pola: `job`, `source_dir` (wymagane), `replace`, `profile`
- **`get`:** pola: `job`, `paths` (wymagane), `target_dir` (wymagane), `profile`
- **`screenshot`:** pola: `job`, `path`, `profile`
- **`input`:** pola: `job`, `actions` (wymagane), `profile`
- **`sheet`:** pola: `job`, `target`, `state`, `file`, `wait_s`, `profile`
- **`render`:** pola: `job`, `path`, `list`, `all`, `wait_s`, `cancel_id`, `fetch_id`, `target_dir`,
  `samples`, `resolution`, `frames`, `format`, `quality`, `fps`, `crf`, `profile`
- **`preview`:** pola: `job`, `profile`
- **`profile`:** pola: `job`, `new_profile` (wymagane), `profile`
<!-- /generowane -->

---

## 5. Przepływy danych

### Wywołanie narzędzia

Serwer przyjmuje komunikaty JSON-RPC z wejścia i odpowiada na wyjściu; każde wywołanie `tools/call`
pracuje w osobnym wątku, a zapis odpowiedzi chroni `OUTPUT_LOCK`. Dla narzędzia własnego
(`ToolSpec`) rdzeń wykonuje:

- walidację argumentów względem schematu poziomu (błąd: `Błąd argumentów: …`, `isError: true`);
- wywołanie obsługi narzędzia (narzędzia dotykające systemu plików wołają `mcp_guard.check_path`
  przed otwarciem pliku);
- zbudowanie koperty wyniku i renderowanie tekstu (`render_text`);
- ucięcie wyniku powyżej progu z zapisem nadwyżki do pliku;
- zapis zdarzenia do dziennika aktywności i koperty do `structured.jsonl`;
- w trakcie obsługi serwer może wysyłać powiadomienia postępu (`notifications/progress`), gdy
  wywołanie niesie `_meta.progressToken`.

### Formaty wyniku

Tekst wyniku narzędzi własnych składa rdzeń (`render_text`); zawiera wyłącznie treść istotną, bez
powtórzeń wejścia, ozdobników i metadanych technicznych.

- **`OK <wynik>`:** potwierdzenie sukcesu; przykłady: `OK 3` (numer zadania), `OK purge 2`,
  `OK <czas> <liczba>L` (powłoka); przy `verbosity=quiet` jedyna treść
- **`ERR <kod>: <komunikat>`:** błąd narzędzia; `<kod>` pochodzi z zamkniętej listy kodów błędów
  (rozdział „Diagnostyka i usuwanie awarii”); komunikat ma najwyżej 400 znaków
- **`hint: <poprawne wywołanie>`:** wiersz po `ERR` albo po wyniku, najwyżej 200 znaków; podaje
  gotową poprawną postać wywołania
- **`JOB job-N …`:** zadanie powłoki uruchomione w tle (`danaco_shell` z `background=true`,
  `danaco_shell_job` z `action=rerun`)
- **`warn: <tekst>`:** ostrzeżenie niebędące błędem; przykład: niezapisany raport; najwyżej 190
  znaków
- **`unblocked: <numery>`:** zadania odblokowane zmianą (`danaco_task_update`)
- **`= <etag>`:** odpowiedź „bez zmian” na `unchanged_since` zgodny z etagiem
- **`…[+<N>L, plik=<ścieżka>]`:** ostatni wiersz wyniku uciętego powyżej progu; reszta leży w pliku
- **`@ <narzędzie> <czas>ms etag=<etag> cached=<0 albo 1>`:** wiersz nagłówkowy przy
  `verbosity=verbose`
- **`resource_link`:** blok `content` po tekście z odnośnikiem do pliku wyniku (nadwyżka, save_to,
  zapisany plik, wyjście zadania); pola `uri`, `name`, `mimeType`, `description` (do 80 znaków);
  wyłącza go `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS=0`

Odpowiedź z błędem lub z wynikiem niosącym kod wyjścia różny od zera (`danaco_shell`) ma
`isError: true`.

**Powiadomienia do klienta.** Poza wynikiem serwer wysyła powiadomienia JSON-RPC, które nie
zmieniają tekstu wyniku: `notifications/progress` (postęp wywołania z `progressToken`) i
`notifications/message` (dziennik serwera, zdolność `logging` w odpowiedzi `initialize`). Zdolność
`logging` jest deklarowana, gdy `DANACO_CODE_CLI_TOOLS_CORE_LOG_NOTIFY_LEVEL` jest inna niż `off`; przy `off`
odpowiedź `initialize` jest taka jak bez tej funkcji. Metoda `logging/setLevel` (`params.level`:
`debug`, `info`, `notice`, `warning`, `error`, `critical`, `alert`, `emergency`) zwraca `{}` i ustawia
poziom do końca procesu serwera; poziom ma pierwszeństwo przed zmienną, nieznany poziom daje błąd
`-32602`, a przy `off` metoda zwraca `{}` i jest ignorowana. Powiadomienie ma pola `level`, `logger`
i `data` (po `mask`, najwyżej 600 znaków) i nie jest zapisywane do żadnego pliku; przed `initialize`
i po zamknięciu wejścia serwer go nie wysyła. Loggery:
- **`danaco.activity`:** zdarzenie dziennika aktywności zapisane w tym procesie; `data` to wiersz
  `activity.md` z wierszami przyczyny (poziomy: rozdział „Cykl życia”, sekcja „Stany dziennika aktywności”); domyślnie
  (`warning`) dochodzą stany `denied`, `limit`, `exited` i `error`, a poziom `info` włącza lustro
  wszystkich wierszy
- **`danaco.guard`:** poziom `notice`; `zamaskowano: <rodzaje>` po zamaskowaniu poświadczeń w wyniku
  (bez wartości)
- **`danaco.shell`:** zakończenie zadania w tle (`info` przy kodzie 0, `warning` przy innym) w
  postaci `job-N zakończony: kod K, HH:MM:SS, N wierszy`; zastępuje wiersz `danaco.activity` tego
  zdarzenia (bez dubletu) i nie powstaje przy `DANACO_CODE_CLI_TOOLS_SHELL_JOBS_DIGEST=0`
- **`danaco.agents`:** zmiany stanu agentów w tle (dodaje serwer agentów)

### Próg wyniku i zapis nadwyżki

Code CLI odrzuca wynik dłuższy niż limit `MAX_MCP_OUTPUT_TOKENS`; rdzeń sam zapisuje nadwyżkę do
pliku. Próg w znakach = `MAX_MCP_OUTPUT_TOKENS` (bez zmiennej 25000) ×
`DANACO_CODE_CLI_TOOLS_CORE_CHARS_PER_TOKEN` (2,0) × (100 − `DANACO_CODE_CLI_TOOLS_CORE_RESULT_MARGIN_PCT`)/100 (20), nie
więcej niż `DANACO_CODE_CLI_TOOLS_CORE_RESULT_MAX_CHARS` (10000) i nie mniej niż 500; dla
`MAX_MCP_OUTPUT_TOKENS=4000` próg wynosi 6400 znaków. Wynik `danaco_programs_run` zwraca stdout i
stderr po najwyżej 4000 znaków. Plik z nadwyżką ma prawa 0600 i jest usuwany po 2 dobach; komunikat
o ucięciu podaje nazwę narzędzia odczytu z `DANACO_CODE_CLI_TOOLS_CORE_READ_TOOL` (domyślnie
`mcp__danaco-files-mcp__danaco_read`).

### Katalog wyników

Zmienna `DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR` (domyślnie `$TMPDIR/danaco-tools/activity`) wskazuje katalog
wyników czytany przez Danaco Official. Dla każdej sesji powstaje w nim katalog `<sesja>/` (znaki
spoza `A-Za-z0-9._-` zastępuje `_`; sesja bez identyfikatora: `bez-sesji`) o układzie:

```
<sesja>/
├── activity.jsonl
├── activity.md
├── structured.jsonl
├── session.json
├── session.json.lock
├── tasks.md
├── reports/
│   ├── items.jsonl
│   └── meta.json
└── files/
```

- **`activity.jsonl`:** jedno zdarzenie JSON na wywołanie narzędzia (do 1000 bajtów na wiersz)
- **`activity.md`:** te same zdarzenia jako wiersze czytelne
  `<HH:MM:SS>Z <STATUS:10> <narzędzie:13> <cel> — <digest> [<czas>]` (do 200 znaków) i najwyżej
  `DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_VIEW_DETAIL_LINES` wierszy `  > przyczyna` dla stanów `error`, `denied`,
  `limit`, `exited`; `<narzędzie:13>` to nazwa bez prefiksu `danaco_` (kolumna ma 13 znaków, dłuższa
  nazwa nie jest ucinana)
- **`structured.jsonl`:** pełna koperta wyniku na wywołanie: `request_id` JSON-RPC, `tool`,
  `session`, `status`, `seq` wiersza dziennika, `data`; poświadczenia zamaskowane, napisy przycięte
  do 4000 znaków; plik nie powstaje przy `DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_LEVEL=off` ani
  `DANACO_CODE_CLI_TOOLS_CORE_ENABLED=0`
- **`session.json`:** pulpit sesji dla aplikacji desktop (prawa 0660, zapis atomowy), odświeżany po
  każdym zdarzeniu dziennika, zmianie magazynu zadań i zmianie stanu zadania w tle; każdy zapis buduje
  cały obraz z plików sesji (nie z pamięci procesu), więc serwery jednej sesji nie nadpisują
  się wzajemnie — zapisy szereguje `flock` na pliku `session.json.lock`; zapisy w oknie 500 ms łączą się
  w jeden, a serwer zapisuje obraz końcowy przy zamknięciu. Plik nie powstaje przy
  `DANACO_CODE_CLI_TOOLS_CORE_SESSION_SUMMARY=0` ani `DANACO_CODE_CLI_TOOLS_CORE_ENABLED=0`. Struktura
  (`schema_version` 1):
  - `generated_at`, `session`, `account` (`DANACO_ACCOUNT` albo konto procesu), `server` (serwer
    piszący)
  - `counters`: `calls`, `ok`, `unchanged`, `error`, `denied`, `limit`, `exited`, `stopped`,
    `masked`, `truncated`, `partial` — z całego `activity.jsonl` sesji, liczone przyrostowo; przy pliku
    większym niż 20 MB liczone są ostatnie 20 MB i `partial` ma wartość `true`; `calls` to zdarzenia
    końcowe (bez stanu `running`), `masked` liczy zdarzenia ze szczegółem `zamaskowano: …` (dziennik
    przechowuje szczegóły tylko dla stanów `error`, `denied`, `limit`, `exited`), `truncated` zdarzenia
    z polem `truncated`
  - `running`: `tool`, `target`, `since`, `progress_pct` (zdarzenia `running` bez zdarzenia
    zakończenia o tym samym `corr` albo `ref`)
  - `tasks`: `total`, `open`, `pending`, `in_progress`, `blocked`, `ready`, `done`, `cancelled`,
    `overdue`
  - `jobs`: `id`, `label`, `state`, `since`, `exit_code`, `progress_pct`, `last_progress` (najwyżej
    80 znaków); `agents`: `number`, `state`, `type`, `model`, `started_at`, `cost_usd`, `turns`,
    `last_step` (najwyżej 120 znaków; tylko wpisy rejestru tej sesji, bez treści zadania)
  - `last_events` (ostatnie 10 wierszy `activity.md`), `results_dir`, `results` (`files`, `reports`,
    `overflow`: liczby plików), `warnings` (np. `guard_source=fallback`, `wyniki ucięte: 2`, `zadania
    po terminie: 1`)

  Wszystkie napisy mają najwyżej 200 znaków i przechodzą przez `mask`. Brakujące źródło (np. magazyn
  zadań) daje zera albo pustą listę.
- **`tasks.md`:** tablica zadań sesji (zapisywana przy `DANACO_CODE_CLI_TOOLS_TASKS_BOARD_SYNC=1`); gdy choć jedno
  zadanie ma pole `progress` i `DANACO_CODE_CLI_TOOLS_TASKS_PROGRESS_BAR=1`, wiersz takiego zadania ma wpis
  `Postęp [████░░░░░░] 40 %` (tablica bez postępów jest bez zmian)
- **`reports/`:** wpisy ręczne (`items.jsonl`) i nagłówek (`meta.json`) raportu sesji oraz pliki
  eksportu `danaco_report action=export` (`report.md`, `report.html`, `report.json`; kolejny eksport
  tej samej postaci nadpisuje plik, a `report.md` jest też plikiem autozapisu)
- **`files/`:** pliki zapisane przez pole `save_to` ze ścieżką względną

Pole `save_to`: ścieżka względna wskazuje plik w `files/` (po rozwiązaniu nie może z niego wyjść,
także przez dowiązanie); ścieżka bezwzględna jest dozwolona wyłącznie w korzeniach z
`DANACO_CODE_CLI_TOOLS_CORE_SAVE_TO_ROOTS` i w katalogu wyników; każda ścieżka przechodzi
`mcp_guard.check_path`. Plik ma prawa 0660 (katalogi 0770) i jest tworzony atomowo; kolizja nazwy
daje sufiks `-2`, `-3` (z `DANACO_CODE_CLI_TOOLS_CORE_SAVE_TO_OVERWRITE=1` plik jest nadpisywany). Odpowiedź
podaje `saved_to`, rozmiar, skrót i pierwsze `DANACO_CODE_CLI_TOOLS_CORE_SAVE_PREVIEW_LINES` wierszy podglądu.

### Zasoby sesji

Przy `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES=1` (domyślnie) każdy serwer deklaruje w `initialize` zdolność
`resources` (`subscribe` i `listChanged` równe `true`) i obsługuje metody `resources/list`,
`resources/templates/list`, `resources/read`, `resources/subscribe` i `resources/unsubscribe`
(bez stronicowania, najwyżej 500 pozycji; nadwyżka jest ucinana, a opis pozycji dostaje dopisek
„(pierwsze 500)”). Przy `0` odpowiedź `initialize` jest taka jak dawniej, metody `resources/*` zwracają
błąd metody nieznanej (`-32601`), a odnośniki `resource_link` wskazują adresy `file://`. Serwer
emituje adres `danaco://` tylko do zasobu, który sam obsługuje w `resources/read`. Zasoby wspólne
rejestruje rdzeń w każdym serwerze (przy starcie, przed `initialize`); zasoby właściwe dla obszaru
rejestrują serwery tego obszaru i tylko one emitują do nich odnośniki.

Zasoby wspólne rdzenia (serwer: każdy; zapis: adres · treść · typ · subskrypcja):

- **`danaco://overflow/{nazwa}`:** plik nadwyżki wyniku (nazwa bez `/` i `..`) · `text/plain` · bez
  subskrypcji
- **`danaco://session/activity.md`:** `<sesja>/activity.md`, wykazywany gdy plik istnieje ·
  `text/markdown` · subskrypcja
- **`danaco://session/activity.jsonl`:** `<sesja>/activity.jsonl` · `application/x-ndjson` · bez
  subskrypcji
- **`danaco://session/tasks.md`:** `<sesja>/tasks.md` · `text/markdown` · subskrypcja
- **`danaco://session/session.json`:** `<sesja>/session.json` · `application/json` · subskrypcja
- **`danaco://session/status`:** stan sesji z `session_summary.build()` w renderze Markdown
  `status_tool.render_markdown` (jak `danaco_status` z `format=markdown`; gdy modułu renderu nie da się
  załadować, treść `session.json` w bloku kodu) · `text/markdown` · subskrypcja
- **`danaco://session/report.md`:** ostatni plik w `reports/` (eksport `md`, inaczej `report.md`) ·
  `text/markdown` · subskrypcja
- **`danaco://session/files/{ścieżka}`:** plik z `files/` sesji, rekurencyjnie (ścieżka względna bez
  `..`, bez wyjścia z `files/` także przez dowiązanie) · wg rozszerzenia · bez subskrypcji

Zasoby serwera `danaco-agents-mcp` (tylko ten serwer; adresy w wykazie dotyczą wyłącznie agentów tej
sesji, a numer spoza sesji daje `-32002` bez ujawniania, czy istnieje u innej sesji; `{number}` to
same cyfry, inaczej `-32602`):

- **`danaco://agent/{number}/status`:** stan agenta z wpisu rejestru (numer, stan, typ, rola, model,
  cel, start, koniec, czas, koszt, tury, tokeny, ostatni krok; bez treści zadania) · `text/markdown` ·
  subskrypcja
- **`danaco://agent/{number}/result`:** plik `wynik.txt` agenta w stanie `finished`, `error` albo
  `stopped` (wykazywany, gdy plik istnieje) · `text/plain` · subskrypcja
- **`danaco://agents`:** wykaz agentów sesji jak `danaco_agent_list {}` · `text/markdown` · bez
  subskrypcji

Zasoby serwera `danaco-tasks-mcp` (rejestrowane przy starcie, przed `initialize`; zapis: adres · wykaz ·
odczyt · typ · subskrypcja):

- **`danaco://task/{id}`:** zadania otwarte i zamknięte w ciągu `DANACO_CODE_CLI_TOOLS_TASKS_LIST_DONE_DAYS` dni ·
  tekst karty jak `danaco_task_get {taskId, history: "last"}` · `text/markdown` · subskrypcja (`updated` po
  zmianie tego zadania); `{id}` to od 1 do 9 cyfr, inny napis daje `-32602`, brak zadania `-32002`
  (`ERR not_found`)
- **`danaco://tasks`:** adres stały · tekst jak `danaco_task_list {}` (format domyślny, `compact`) ·
  `text/plain` · subskrypcja (`updated` po każdym zapisie magazynu zadań)

Powiadomienia `updated` tego serwera wychodzą z haków własnego procesu, bez czekania na obserwatora
czasu modyfikacji: po zapisie magazynu zadań (`danaco://tasks`, `danaco://task/<id>` zmienionych albo
usuniętych zadań oraz — przy `DANACO_CODE_CLI_TOOLS_TASKS_BOARD_SYNC=1` — `danaco://session/tasks.md`) i po zapisie
raportu przy `DANACO_CODE_CLI_TOOLS_CORE_REPORT_AUTOSAVE=1` (dopisanie wpisów `danaco_report action=add`, autozapis
`action=render`: `danaco://session/report.md`). Zasoby katalogu wyników sesji serwer zadań nie
rejestruje drugi raz: obsługuje je rdzeń.

Zasoby serwera `danaco-shell-mcp` (`{id}` musi mieć postać `job-N`, inaczej `-32602`; nieznane
zadanie daje `-32002`; wykaz obejmuje zadania w tle bieżącej sesji):

- **`danaco://job/{id}/stdout`:** plik stdout zadania (maskowanie i limit jak wyżej) · `text/plain` ·
  bez subskrypcji
- **`danaco://job/{id}/stderr`:** plik stderr zadania · `text/plain` · bez subskrypcji
- **`danaco://job/{id}/status`:** wiersz stanu jak `danaco_shell_job` z `action=status` · `text/plain` ·
  subskrypcja; `notifications/resources/updated` wychodzi przy starcie, zakończeniu i zatrzymaniu
  zadania oraz po przejściu w stan `STALL`
- **`danaco://jobs`:** wykaz zadań jak `danaco_shell_job` z `action=list` · `text/plain` · bez
  subskrypcji

Odczyt `resources/read` przechodzi tę samą ochronę ścieżek (`mcp_guard.check_path`), maskowanie
(`mcp_guard.mask_result` dla `text/*`, `application/json` i `application/x-ndjson`) i dziennik
aktywności (`tool: resource`, `kind: read`, `target: <adres>`) co `danaco_read`. Zasób większy niż
`DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES` (1 MiB) jest ucinany do pełnego wiersza z dopiskiem
`…[+<N> bajtów, plik=<ścieżka>]`. Kody błędów: `-32002` (`ERR not_found` i `ERR protected_path`),
`-32602` (adres nieprawidłowy, np. `..`), `-32603` (błąd wewnętrzny). Subskrypcja nieistniejącego
adresu nie jest błędem. Powiadomienie `notifications/resources/updated {"uri"}` wychodzi tylko dla
adresu subskrybowanego, najczęściej co 500 ms dla tego samego adresu (ostatnia zmiana w oknie jest
wysyłana z opóźnieniem); po zamknięciu wejścia serwer nic nie wysyła. Zmiany własnego procesu zgłaszają
dziennik aktywności i pulpit sesji; zmiany dokonane przez inne procesy sesji wykrywa wątek
sprawdzający czas modyfikacji plików co 2 s, uruchamiany dopiero przy pierwszej subskrypcji
`danaco://session/*`. Odczyt zasobu `activity.*`, `session.json` albo `status` nie wyzwala
powiadomienia o tym samym zasobie (wyciszenie na 3 s). Wykaz uzupełniają serwery obszarów
(`danaco://task/{id}`, `danaco://job/…`, `danaco://agent/…`, `danaco://programs/…`).

Zasoby serwera `danaco-programs-mcp` (rejestruje je ten serwer przy starcie, przed `initialize`,
niezależnie od `DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS`; zapis: adres · treść · typ · subskrypcja):

- **`danaco://programs/catalog`:** wykaz kategorii (ten sam wykaz co w instrukcji serwera) i wykaz programów (programy
  każdej kategorii przydziału, jak `danaco_programs_catalog` z `category`), do
  `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES` · `text/markdown` · bez subskrypcji
- **`danaco://programs/skill/{nazwa}`:** `catalog/skills/<katalog>/SKILL.md` skilla z przydziału
  (nazwy jak w `prompts/list`; ochrona ścieżek i maskowanie jak w każdym zasobie; skill spoza
  przydziału daje `-32002` `ERR not_found`) · `text/markdown` · bez subskrypcji
- **`danaco://programs/vms`:** wykaz maszyn wirtualnych jak wynik `danaco_vm_catalog` bez `pool` ·
  `text/markdown` · bez subskrypcji

### Pola zdarzenia dziennika aktywności

Pole `status` zdarzenia w `activity.jsonl` opisuje sekcja „Stany dziennika aktywności” rozdziału „Cykl życia”. Pozostałe pola zdarzenia: `v`, `seq`,
`ts`, `session`, `agent`, `tool`, `kind` (`read`, `write`, `exec`, `net`, `task`, `report`),
`phase`, `target`, `digest`, `elapsed_ms`, `ref`, `corr`, `parent`, `note`, `detail`, `exit_code`,
`truncated` (tylko wartość `true`, gdy tekst wyniku ucięto do limitu); pola puste są pomijane.

### Rejestr agentów i dane podglądu

Rejestr agentów leży w `/<serwer>/danaco-cache/system/background-agents/` (katalog 1777 zakłada wpis
tmpfiles): jeden plik `<konto>.<sesja>.<numer>.json` na agenta (stan, cel, zużycie,
`parent_session`, rola `background`; bez treści zadania i bez tokenów), plik `.lock` (rezerwacja
miejsca w pułapie łącznym) i `preview.json`.

Dane podglądu dla aplikacji desktop zapisuje plik `preview.json` (0640, grupa `danaco-official`),
wyłącznie usługa `danaco-agents-preview`
(`python3 /danaco-nexus/danaco-programs/agents/danaco-mcp/agent_registry.py publish`,
odświeżanie co 2 s; `publish --once` zapisuje jednorazowo, `agent_registry.py preview` wypisuje dane
bez zapisu). Usługa scala wpisy rejestru z widokiem sesji bramy API
(`/run/danaco-api-gateway/sessions.json`) i dopisuje konto z puli oraz liczniki żądań i tokenów.

Struktura `preview.json`:

```
schema_version
generated_at
total_limit
totals{running, agents, cost_usd}
sessions[]
  session, account, role, profile
  gateway
  agents[]
    number, agent_id, type, team_role, model, goal
    state, started_at, ended_at, last_step, model_account
    usage{cost_usd, turns, input_tokens, output_tokens,
          cache_read_tokens, cache_write_tokens}
    gateway{pool_account, model, requests, errors,
            input_tokens, output_tokens, cache_read_tokens,
            cache_write_tokens, first_seen, last_seen,
            last_status}
```

Sekcja `gateway` ma wartość `null` bez odczytu widoku bramy.

---

## 6. Bezpieczeństwo

- **Ochrona ścieżek:** każde narzędzie dotykające systemu plików woła
  `mcp_guard.check_path(op, path)` przed otwarciem pliku. Lista chroniona pochodzi z `secrets_guard`
  (katalog guardów z `DANACO_CODE_CLI_TOOLS_CORE_GUARDS_DIR`, a w drugiej kolejności
  `<korzeń konfiguracji>/danaco-server-config/guards`; korzeń to `DANACO_CONFIG_ROOT`, a bez niej
  `/danaco-nexus/danaco-config`), uzupełnionego o
  `DANACO_CODE_CLI_TOOLS_FILES_PATHS_PROTECTED` (dwukropki) i katalogi `.gnupg`. Bez `secrets_guard` działa
  lista awaryjna (`.sekrety`, `.ssh`, `.gnupg`), a `mcp_guard.status()` i pierwszy wpis dziennika
  (`guard_source`) to zgłaszają. Ścieżka jest rozwiązywana (`~`, względna wobec katalogu roboczego,
  `..`, `realpath`) i sprawdzana w postaci leksykalnej oraz rozwiązanej.
- **Maskowanie poświadczeń:** `mask()` zastępuje bloki kluczy prywatnych, nagłówki
  `Authorization`/`Bearer`, znane formaty kluczy (JWT, `ghp_`, `sk-`, `AKIA`, `xox`) i pary
  `NAZWA=wartość` dla nazw z fragmentami poświadczeń znacznikiem `[ZAMASKOWANO]`; to heurystyka,
  która nie zastępuje blokady ścieżek.
- **Dziennik bezpieczeństwa:** plik `DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE` (JSONL, 0600) zawiera skrót ścieżki
  i decyzję, nigdy treść.
- **Maskowanie wyników:** treść wyników `danaco_read`, `danaco_grep`, `danaco_shell`,
  `danaco_shell_job` i `danaco_web_fetch` przechodzi przez `mcp_guard.mask_result`: bloki kluczy
  prywatnych, nagłówki `Authorization`, tokeny `Bearer` i dostawców, dane w adresach URL, hasła w
  poleceniach, nagłówki z kluczem oraz wartości zmiennych o nazwach z poświadczeniem (dłuższe niż 16
  znaków) zastępuje zapis `[ZAMASKOWANO: <rodzaj>]`. Rodzaje (bez wartości) trafiają do dziennika
  bezpieczeństwa (zdarzenie `masked`) i do szczegółów zdarzenia w dzienniku aktywności. Filtr
  wyłącza wyłącznie `DANACO_CODE_CLI_TOOLS_CORE_MASK_RESULTS=0`; głowa `DANACO_CODE_CLI_TOOLS_CORE_ENABLED` nie
  ma na niego wpływu.
- **Zasoby MCP:** `resources/read` przechodzi tę samą ochronę ścieżek, maskowanie i dziennik co
  `danaco_read`; nazwa pliku nadwyżki i ścieżka w `danaco://session/files/` nie mogą zawierać `..`
  ani wychodzić z katalogu (także przez dowiązanie symboliczne)
- **Kontrola adresów sieci:** `danaco_web_fetch` odrzuca adresy lokalne i prywatne oraz hosty z
  `DANACO_CODE_CLI_TOOLS_WEB_HOSTS_DENIED` kodem `ssrf_blocked`; `DANACO_CODE_CLI_TOOLS_WEB_LOCAL_ALLOWED=1` zdejmuje
  kontrolę adresów lokalnych i prywatnych.
- **Środowisko procesów:** serwer i polecenia `danaco_programs_run` dostają zmienne z listy
  dozwolonej; zmienne z poświadczeniami nie przechodzą (rozdział „Architektura”).
- **Rejestr agentów:** pliki rejestru nie zawierają treści zadania ani tokenów; serwery MCP nie
  czytają danych bramy API.
- **Prawa plików:** plik nadwyżki wyniku 0600, dziennik bezpieczeństwa 0600, pliki `save_to` 0660
  (katalogi 0770), `preview.json` 0640 (grupa `danaco-official`).

---

## 7. Cykl życia

### Agent w tle

- **Stany agenta:** `starting`, `working`, `ready`, `finished`, `error`, `stopped`
- **Uruchomienie:** `danaco_agent_start` rezerwuje pozycję w pułapie łącznym i zakłada wpis w
  rejestrze
- **Wiadomość:** `danaco_agent_send` — działający agent dostaje wiadomość przy najbliższym kroku,
  zakończony zostaje wznowiony
- **Zatrzymanie:** `danaco_agent_stop` kończy proces agenta i zachowuje jego sesję do wznowienia
- **Wynik:** `danaco_agent_result` skraca wynik do 40 wierszy i 4000 znaków (`full=true`: najwyżej
  10000 znaków); całość leży w `wynik.txt` w katalogu agenta
- **Powiadomienie:** zmiana stanu agenta jest wysyłana do klienta jako `notifications/message`
  (logger `danaco.agents`) zgodnie z polem `notify`; `danaco_agent_start` zapisuje je we wpisie
  rejestru (`none`, `finish` albo `error`; bez pola `notify` w wywołaniu obowiązuje
  `DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY`, domyślnie `finish`), a wpis bez pola czyta się jak wartość domyślną

### Zadanie powłoki w tle

Zadanie uruchomione przez `danaco_shell` z `background=true` ma identyfikator `job-N`, katalog
`DANACO_CODE_CLI_TOOLS_SHELL_JOBS_DIR` (wyjście, stan, postęp) i etykietę stanu `STALL` po
`DANACO_CODE_CLI_TOOLS_SHELL_JOBS_STALL_S` sekundach bez wyjścia. `danaco_shell_job` z `action=purge` usuwa
zakończone zadania starsze niż `DANACO_CODE_CLI_TOOLS_SHELL_JOBS_KEEP_DAYS` dni. Pole `notify` zadania (`none`,
`exit`, `error`; domyślnie `DANACO_CODE_CLI_TOOLS_SHELL_JOBS_NOTIFY`) wybiera, czy zakończenie zadania daje
powiadomienie dziennika do klienta, a pole `progress_regex` (domyślnie
`DANACO_CODE_CLI_TOOLS_SHELL_PROGRESS_REGEX`) wydobywa z wyjścia procent postępu, który trafia do powiadomień
postępu polecenia i do pola `progress_pct` stanu zadania (`meta.json` zapisuje oba pola, a procent
liczy się z końca wyjścia zadania). Przy polu `progress_regex` wiersz stanu zadania kończy się
procentem postępu. `danaco_shell_job` z `action=wait_any` czeka do `wait_s` na zakończenie
dowolnego zadania w tle i zwraca jego stan jak `status`; bez zakończenia zwraca `OK 0` i wiersz
`w toku: job-N, …`. Wyniki `danaco_shell_job` niosą odnośniki `danaco://job/<id>/stdout`, `stderr`
i `status` (`list`: `danaco://jobs` i `status` każdego zadania; `stop`: `status`; `purge`:
`danaco://jobs`).

### Stany dziennika aktywności

Pole `status` zdarzenia w `activity.jsonl`; kolumna statusu w `activity.md` ma 10 znaków. Stany
`exited` i `stopped` nie są błędami narzędzia; wynik narzędzia po kodzie wyjścia różnym od zera ma
nadal `isError: true`. Poziom powiadomienia `notifications/message` (rozdział „Przepływy danych”): `error` ma poziom
`error`; `denied`, `limit` i `exited` mają poziom `warning`; `stopped`, `ok`, `unchanged` i `running`
mają poziom `info`.

- **`ok`:** etykieta: `OK` · wywołanie zakończone powodzeniem
- **`unchanged`:** etykieta: `BEZ ZMIAN` · odpowiedź na `unchanged_since` zgodny z etagiem
- **`error`:** etykieta: `BŁĄD` · błąd narzędzia (kody poza `denied` i `limit`)
- **`denied`:** etykieta: `ODMOWA` · kody `protected_path`, `disabled`, `ssrf_blocked`, `permission`
- **`limit`:** etykieta: `LIMIT` · kody `limit`, `too_large`, `timeout`
- **`running`:** etykieta: `W TOKU` · początek długiej operacji (`exec`, `net`) po
  `DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_VIEW_START_AFTER_MS`
- **`exited`:** etykieta: `KOD n` · zadanie zakończone kodem wyjścia różnym od zera; kod w polu
  `exit_code`
- **`stopped`:** etykieta: `ZATRZYMANO` · zadanie zatrzymane na żądanie

Dziennik starszy niż `DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_KEEP_DAYS` dni jest usuwany przy zapisie.

---

## 8. Eksploatacja i utrzymanie

### Uruchomienie

Serwer uruchamia się jako proces stdio; klient wysyła `initialize`, `notifications/initialized` i
`tools/list`. Przykład dla serwera programów (po jednym obiekcie JSON na wiersz, odpowiedź na
`tools/list` ma `id` równy 2):

```bash
cd /danaco-nexus/danaco-programs/agents/danaco-mcp
M1='{"jsonrpc":"2.0","id":1,"method":"initialize",'
M1+='"params":{"protocolVersion":"2025-06-18",'
M1+='"capabilities":{},"clientInfo":'
M1+='{"name":"reczny","version":"1"}}}'
M2='{"jsonrpc":"2.0","method":"notifications/initialized"}'
M3='{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
printf '%s\n' "$M1" "$M2" "$M3" \
  | env -i PYTHONDONTWRITEBYTECODE=1 \
    /usr/bin/python3 -I danaco-programs-mcp.py
```

Kod wyjścia serwera po zamknięciu wejścia wynosi `0`.

### Plik servers.tsv

Plik `/danaco-nexus/danaco-programs/agents/danaco-mcp/servers.tsv` wymienia serwery; kolumny
rozdziela tabulator (nazwa serwera, plik w katalogu):

```
Nazwa                    Plik
-----------------------  -------------------------------
danaco-programs-mcp      danaco-programs-mcp.py
danaco-agents-mcp        danaco-agents-mcp.py
danaco-files-mcp         danaco-files-mcp.py
danaco-shell-mcp         danaco-shell-mcp.py
danaco-web-mcp           danaco-web-mcp.py
danaco-tasks-mcp         danaco-tasks-mcp.py
danaco-vm-windows        danaco-vm-windows-mcp.py
danaco-vm-android        danaco-vm-android-mcp.py
danaco-vm-linux          danaco-vm-linux-mcp.py
danaco-vm-design-studio  danaco-vm-design-studio-mcp.py
```

Nazwa serwera daje prefiks narzędzi `mcp__<serwer>__…`. Kolejny serwer dopisuje się wierszem
`nazwa<TAB>plik` w `servers.tsv`.

### Wdrożenie

Serwery z `servers.tsv` trafiają do sesji wyłącznie z pliku uruchomienia profilu (`launch.json`,
sekcja `mcp_servers`, render profilu w `/danaco-nexus/danaco-config/danaco-code-cli-config`);
launcher podaje je przez `--mcp-config`. Skrypt
`/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/danaco-mcp-deploy` porównuje pliki
uruchomienia profili głównych kont `danaco-official` i `danaco-agent` z `servers.tsv`:

- **`/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/danaco-mcp-deploy --check`:**
  porównanie bez zmian; zgłasza różnice i rejestracje zakresu user w `.claude.json` katalogu
  konfiguracji konta · kod wyjścia: `0` bez różnic, `1` przy różnicach
- **`sudo /danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/danaco-mcp-deploy`:** usuwa
  rejestracje zakresu user na bieżącym serwerze · kod wyjścia: `0` po wykonaniu, `1` bez uprawnień
  roota
- **`--server danaco-nexus` albo `--server danaco-server`:** wskazuje serwer (domyślnie nazwa hosta)
  · kod wyjścia: `64` dla innej nazwy
- **`--accounts`:** lista kont profili głównych rozdzielona spacjami (domyślnie
  `danaco-official danaco-agent`)
- **`--account-config KATALOG`:** katalog próbny z plikami `launch.json` i `.claude.json` zamiast
  kont (bez roota)

Plik `launch.json` profilu głównego konta skrypt wyszukuje w kolejności: dawny układ
`/danaco-nexus/danaco-services/danaco-code-cli/profiles/danaco-official/<konto>/launch.json`, a gdy
go nie ma, wdrożony układ `/etc/danaco/<konto>/danaco-official/<konto>/launch.json` (czytany przez
`sudo -n`). Gdy nie istnieje żaden z nich, porównanie zgłasza wpis `null`.

### Zmienna środowiska serwera DANACO_CONFIG_ROOT

Kod katalogu leży poza repozytorium konfiguracji (hooki trybów pracy, guardy, wykaz zmiennych Code CLI),
dlatego położenie tego repozytorium wyznacza `mcp_environment.config_root()`:

- **`DANACO_CONFIG_ROOT`:** zmienna środowiska serwera (tekst, ścieżka bezwzględna) · domyślnie
  `/<serwer>/danaco-config`, gdzie `<serwer>` to nazwa hosta bez domeny (`mcp_environment.server_name()`,
  na serwerze `danaco-nexus` `/danaco-nexus/danaco-config`) · wskazuje korzeń repozytorium konfiguracji, z którego
  `background_agents.py` czyta `danaco-server-config/hooks/work-mode` (skrypty, `agents.json`, `roles.json`),
  a `mcp_guard.py` guardy z `danaco-server-config/guards` (obok kandydata `DANACO_CODE_CLI_TOOLS_CORE_GUARDS_DIR`); testy
  czytają z niego także hooki, guardy i `danaco-code-cli-config/variables/code-cli-variables.json`
- Zmienna nie należy do rodziny `DANACO_CODE_CLI_TOOLS_*` ani `DANACO_CODE_CLI_TOOLS_*`: nie jest zmienną sterującą narzędzi,
  nie występuje w wykazie `code-cli-variables.json` i nie ma jej w regionie generowanym poniżej. Przechodzi przez
  filtr środowiska serwera (prefiks `DANACO_`).

### Zmienne sterujące

Wykaz zawiera wszystkie zmienne `DANACO_CODE_CLI_TOOLS_*` i `DANACO_CODE_CLI_TOOLS_*` czytane w kodzie katalogu
(155). Wartość domyślna pochodzi z kodu. `$TMPDIR` oznacza zmienną środowiska serwera (na kontach
Danaco `/danaco-nexus/danaco-cache/accounts/<konto>/tmp`; `/tmp`, gdy zmiennej brak), a
`$DANACO_SESSION` katalog sesji Danaco Code CLI. Wartości logiczne zapisuje się jako `1` i `0`,
listy rozdziela przecinkami albo dwukropkami (`…_PATHS_PROTECTED`, `…_SAVE_TO_ROOTS`).

Każda pozycja zawiera po nazwie zmiennej, rozdzielone znakiem „ · ”: typ, wartość domyślną,
dozwolone wartości i opis. Region między znacznikami `<!-- generowane: zmienne -->` i
`<!-- /generowane -->` odtwarza polecenie z rozdziału „Weryfikacja i kryteria odbioru” z wykazu
`/danaco-nexus/danaco-config/danaco-code-cli-config/variables/code-cli-variables.json`; test
porównuje nazwy zmiennych z kodem i z wykazem.

<!-- generowane: zmienne -->
- **`DANACO_CODE_CLI_TOOLS_CORE_ENABLED`:** typ: przełącznik · domyślna: `1 (grupa włączona)` ·
  dozwolone: `1`, `0` · Głowa grupy: włącza wspólne funkcje rdzenia serwerów MCP Danaco (wiersze
  aktywności w oknie aplikacji oraz narzędzia danaco_report i danaco_status); przy `0` wszystkie są
  wyłączone.
- **`DANACO_CODE_CLI_TOOLS_FILES_ENABLED`:** typ: przełącznik · domyślna: `1 (grupa włączona)` ·
  dozwolone: `1`, `0` · Głowa grupy: włącza narzędzia obszaru pliki serwerów MCP Danaco; przy `0`
  narzędzia obszaru zwracają błąd „obszar wyłączony”.
- **`DANACO_CODE_CLI_TOOLS_SHELL_ENABLED`:** typ: przełącznik · domyślna: `1 (grupa włączona)` ·
  dozwolone: `1`, `0` · Głowa grupy: włącza narzędzia obszaru powłoka serwerów MCP Danaco; przy `0`
  narzędzia obszaru zwracają błąd „obszar wyłączony”.
- **`DANACO_CODE_CLI_TOOLS_TASKS_ENABLED`:** typ: przełącznik · domyślna: `1 (grupa włączona)` ·
  dozwolone: `1`, `0` · Głowa grupy: włącza narzędzia obszaru zadania serwerów MCP Danaco; przy `0`
  narzędzia obszaru zwracają błąd „obszar wyłączony”.
- **`DANACO_CODE_CLI_TOOLS_WEB_ENABLED`:** typ: przełącznik · domyślna: `1 (grupa włączona)` ·
  dozwolone: `1`, `0` · Głowa grupy: włącza narzędzia obszaru sieć serwerów MCP Danaco; przy `0`
  narzędzia obszaru zwracają błąd „obszar wyłączony”.
- **`DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_KEEP_DAYS`:** typ: liczba · domyślna: `14` · dozwolone: liczba ≥ 1 ·
  Liczba dni przechowywania dziennika aktywności; starsze wpisy są usuwane.
- **`DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_LEVEL`:** typ: tekst · domyślna: `all` · dozwolone: `off`, `mutations`,
  `all` · Zakres dziennika aktywności: `off` wyłącza, `mutations` zapisuje operacje zmieniające,
  `all` zapisuje wszystkie.
- **`DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_VIEW`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` ·
  Wiersze aktywności narzędzi widoczne w oknie aplikacji.
- **`DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_VIEW_BLOCK`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0` ·
  1 = wiersz aktywności jest dołączany do wyniku narzędzia jako blok dla użytkownika.
- **`DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_VIEW_BLOCK_ON`:** typ: tekst · domyślna: `all` · dozwolone: `all`,
  `errors`, `mutations` · Które zdarzenia dołączają wiersz aktywności do wyniku jako blok dla
  użytkownika (przy ACTIVITY_VIEW_BLOCK=1): wszystkie, tylko error/denied/limit/exited albo tylko
  operacje zmieniające.
- **`DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_VIEW_DETAIL_LINES`:** typ: liczba · domyślna: `3` · dozwolone: liczba ≥
  0 · Największa liczba wierszy przyczyny pod wierszem aktywności zakończonym błędem, odmową lub
  limitem.
- **`DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_VIEW_START_AFTER_MS`:** typ: liczba · domyślna: `2000` · dozwolone:
  liczba ≥ 0 · Po ilu milisekundach narzędzie powłoki lub sieci zapisuje wiersz stanu trwającego
  wywołania; 0 wyłącza wiersz.
- **`DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_VIEW_TARGET_MAX`:** typ: liczba · domyślna: `120` · dozwolone: liczba ≥
  1 · Najdłuższy cel operacji (ścieżka, adres, polecenie) w wierszu aktywności, w znakach.
- **`DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE`:** typ: tekst · domyślna: `$TMPDIR/danaco-tools/audit.jsonl` ·
  dozwolone: ścieżka pliku · Plik dziennika wywołań narzędzi (JSON w wierszach: czas UTC, sesja,
  narzędzie, skrót ścieżki, decyzja).
- **`DANACO_CODE_CLI_TOOLS_CORE_BUDGET_TOKENS`:** typ: liczba · domyślna: `0` · dozwolone: liczba ≥ 0 · Domyślny
  pułap tokenów odpowiedzi narzędzia; 0 oznacza brak pułapu. Obszar nadpisuje go zmienną
  DANACO_CODE_CLI_TOOLS_<OBSZAR>_BUDGET_TOKENS.
- **`DANACO_CODE_CLI_TOOLS_CORE_CACHE_DIR`:** typ: tekst · domyślna: `$TMPDIR/danaco-tools/cache` · dozwolone:
  ścieżka katalogu · Katalog dyskowej pamięci podręcznej wyników narzędzi.
- **`DANACO_CODE_CLI_TOOLS_CORE_CACHE_MAX_MB`:** typ: liczba · domyślna: `64` · dozwolone: liczba ≥ 0 ·
  Najwyższy rozmiar dyskowej pamięci podręcznej w megabajtach.
- **`DANACO_CODE_CLI_TOOLS_CORE_CHARS_PER_TOKEN`:** typ: liczba · domyślna: `2.0` · dozwolone: liczba > 0 ·
  Szacunek liczby znaków przypadającej na token, z którego wynika sufit znaków wyniku narzędzia
  (MAX_MCP_OUTPUT_TOKENS).
- **`DANACO_CODE_CLI_TOOLS_CORE_CLEAN_STRICT`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  wynik narzędzia nie powtarza pól wejścia, których schemat wyniku nie deklaruje.
- **`DANACO_CODE_CLI_TOOLS_CORE_CURSOR_MAX`:** typ: liczba · domyślna: `32` · dozwolone: liczba ≥ 1 · Najwyższa
  liczba migawek stronicowania (cursor) przechowywanych przez jeden proces serwera.
- **`DANACO_CODE_CLI_TOOLS_CORE_CURSOR_TTL_S`:** typ: liczba · domyślna: `300` · dozwolone: liczba ≥ 1 · Czas
  ważności migawki stronicowania (cursor) w sekundach.
- **`DANACO_CODE_CLI_TOOLS_CORE_DEDUPE`:** typ: tekst · domyślna: `explicit` · dozwolone: `off`, `explicit`,
  `auto` · Powtórzony wynik: `off` zawsze pełny, `explicit` skrócony na żądanie (unchanged_since),
  `auto` skrócony w oknie DEDUPE_WINDOW_S.
- **`DANACO_CODE_CLI_TOOLS_CORE_DEDUPE_WINDOW_S`:** typ: liczba · domyślna: `600` · dozwolone: liczba ≥ 1 · Okno
  w sekundach, w którym tryb `auto` zastępuje powtórzony wynik informacją „bez zmian”.
- **`DANACO_CODE_CLI_TOOLS_CORE_DIGEST_MAX_CHARS`:** typ: liczba · domyślna: `280` · dozwolone: liczba ≥ 1 ·
  Najdłuższy skrót wyniku w dzienniku aktywności, w znakach.
- **`DANACO_CODE_CLI_TOOLS_CORE_ECHO_INPUT`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0` · 1 =
  wynik powtarza pola wejścia (diagnostyka).
- **`DANACO_CODE_CLI_TOOLS_CORE_ERRORS`:** typ: tekst · domyślna: `compact` · dozwolone: `compact`, `verbose` ·
  Postać błędu narzędzia: zwarta (kod, komunikat, podpowiedź) albo rozszerzona.
- **`DANACO_CODE_CLI_TOOLS_CORE_ETAG_LEN`:** typ: liczba · domyślna: `12` · dozwolone: `4..64` · Długość skrótu
  etag w znakach.
- **`DANACO_CODE_CLI_TOOLS_CORE_FORMAT`:** typ: tekst · domyślna: `text` · dozwolone: `text`, `json`,
  `markdown`, `compact` · Domyślna postać tekstu wyniku. Obszar nadpisuje ją zmienną
  DANACO_CODE_CLI_TOOLS_<OBSZAR>_FORMAT.
- **`DANACO_CODE_CLI_TOOLS_CORE_GUARDS_DIR`:** typ: tekst · domyślna: `danaco-server-config/guards` · dozwolone:
  ścieżka katalogu · Katalog guardów (secrets_guard.py), z którego narzędzia czytają listę ścieżek
  chronionych.
- **`DANACO_CODE_CLI_TOOLS_CORE_LOG_NOTIFY_LEVEL`:** typ: tekst · domyślna: `warning` · dozwolone: `off`,
  `error`, `warning`, `notice`, `info` · Najniższy poziom zdarzeń dziennika aktywności wysyłanych
  klientowi jako notifications/message; off wyłącza kanał.
- **`DANACO_CODE_CLI_TOOLS_CORE_MASK_RESULTS`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  treść wyników przechodzi maskowanie poświadczeń (mcp_guard.mask_result) niezależnie od głowy
  DANACO_CODE_CLI_TOOLS_CORE_ENABLED.
- **`DANACO_CODE_CLI_TOOLS_CORE_META`:** typ: tekst · domyślna: `min` · dozwolone: `none`, `min`, `full` ·
  Zakres bloku meta w wyniku. Obszar nadpisuje go zmienną DANACO_CODE_CLI_TOOLS_<OBSZAR>_META.
- **`DANACO_CODE_CLI_TOOLS_CORE_PROGRESS`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 = serwer
  wysyła powiadomienia postępu (notifications/progress) klientowi, który podał progressToken.
- **`DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS`:** typ: liczba · domyślna: `1000` · dozwolone: liczba ≥ 0 ·
  Po ilu milisekundach trwania wywołania wysyłane jest pierwsze powiadomienie postępu.
- **`DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS`:** typ: liczba · domyślna: `1000` · dozwolone: liczba ≥
  100 · Najmniejszy odstęp między kolejnymi powiadomieniami postępu jednego wywołania.
- **`DANACO_CODE_CLI_TOOLS_CORE_READ_TOOL`:** typ: tekst · domyślna: `mcp__danaco-files-mcp__danaco_read` ·
  dozwolone: nazwa narzędzia · Nazwa narzędzia odczytu podawana w komunikatach o przelewie wyniku do
  pliku.
- **`DANACO_CODE_CLI_TOOLS_CORE_REPORT_AUTOSAVE`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  raport sesji jest zapisywany do pliku przy każdym wywołaniu danaco_report z zakresem sesji.
- **`DANACO_CODE_CLI_TOOLS_CORE_REPORT_ENABLED`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  serwer danaco-tasks-mcp udostępnia narzędzie danaco_report.
- **`DANACO_CODE_CLI_TOOLS_CORE_REPORT_EXPORT_FORMAT`:** typ: tekst · domyślna: `md` · dozwolone: `md`, `html`,
  `json` · Domyślna postać pliku zapisywanego przez danaco_report action=export.
- **`DANACO_CODE_CLI_TOOLS_CORE_REPORT_MAX_LINES`:** typ: liczba · domyślna: `40` · dozwolone: liczba ≥ 1 ·
  Największa liczba wierszy raportu sesji w wyniku danaco_report.
- **`DANACO_CODE_CLI_TOOLS_CORE_RESOURCES`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  serwery udostępniają zasoby sesji (resources/list, resources/read, subskrypcje) pod adresami
  danaco://.
- **`DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES`:** typ: liczba · domyślna: `1048576` · dozwolone: liczba ≥
  1024 · Największy zasób zwracany w całości przez resources/read; większy jest ucinany z wierszem o
  nadwyżce.
- **`DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR`:** typ: tekst · domyślna: `$TMPDIR/danaco-tools/activity` ·
  dozwolone: ścieżka katalogu · Korzeń wyników widocznych dla Danaco Official: dziennik aktywności,
  tablica zadań, raporty i pliki save_to.
- **`DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  wynik narzędzia niesie po bloku tekstowym bloki resource_link do plików wyniku (nadwyżka, save_to,
  zapisane pliki, wyjścia zadań).
- **`DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX`:** typ: liczba · domyślna: `20` · dozwolone: liczba ≥ 1 ·
  Największa liczba bloków resource_link w jednym wyniku.
- **`DANACO_CODE_CLI_TOOLS_CORE_RESULT_MARGIN_PCT`:** typ: liczba · domyślna: `20` · dozwolone: `0..90` ·
  Margines w procentach odejmowany od sufitu znaków wyniku wyliczonego z limitu tokenów.
- **`DANACO_CODE_CLI_TOOLS_CORE_RESULT_MAX_CHARS`:** typ: liczba · domyślna: `10000` · dozwolone: liczba ≥ 500 ·
  Najwyższy sufit znaków wyniku narzędzia; nadwyżka trafia do pliku.
- **`DANACO_CODE_CLI_TOOLS_CORE_SAVE_PREVIEW_LINES`:** typ: liczba · domyślna: `10` · dozwolone: liczba ≥ 0 ·
  Liczba wierszy podglądu w wyniku po zapisie save_to.
- **`DANACO_CODE_CLI_TOOLS_CORE_SAVE_TO_OVERWRITE`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0` · 1
  = save_to nadpisuje istniejący plik.
- **`DANACO_CODE_CLI_TOOLS_CORE_SAVE_TO_ROOTS`:** typ: lista · domyślna: `tylko RESULTS_DIR` · dozwolone:
  ścieżki rozdzielone dwukropkami · Dodatkowe katalogi, w których wolno zapisywać pliki save_to.
- **`DANACO_CODE_CLI_TOOLS_CORE_SAVINGS_STATS`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  blok meta (zakres full) zawiera oszacowanie zaoszczędzonych tokenów.
- **`DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_COMPACT`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  skrócone opisy pól wspólnych w schemacie narzędzi (oszczędność tokenów schematu).
- **`DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL`:** typ: tekst · domyślna: `standard` · dozwolone: `basic`,
  `standard`, `full` · Które pola wspólne schemat narzędzi udostępnia modelowi.
- **`DANACO_CODE_CLI_TOOLS_CORE_SESSION_SUMMARY`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  katalog wyników sesji ma plik session.json z pulpitem sesji odświeżanym po każdym zdarzeniu.
- **`DANACO_CODE_CLI_TOOLS_CORE_STATUS_ENABLED`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  serwer danaco-tasks-mcp udostępnia narzędzie danaco_status.
- **`DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0` · 1
  = odpowiedź niesie structuredContent i outputSchema; wtedy Code CLI podaje modelowi dane
  strukturalne zamiast tekstu.
- **`DANACO_CODE_CLI_TOOLS_CORE_TEXT_MODE`:** typ: tekst · domyślna: `render` · dozwolone: `render`, `summary` ·
  `summary` zastępuje tekst wyniku jednym zdaniem; dane pozostają w structuredContent.
- **`DANACO_CODE_CLI_TOOLS_CORE_VERBOSITY`:** typ: tekst · domyślna: `normal` · dozwolone: `quiet`, `normal`,
  `verbose` · Domyślna szczegółowość wyniku. Obszar nadpisuje ją zmienną
  DANACO_CODE_CLI_TOOLS_<OBSZAR>_VERBOSITY.
- **`DANACO_CODE_CLI_TOOLS_FILES_BACKUP`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0` · 1 = kopia
  pliku przed zapisem lub edycją (danaco_write, danaco_edit, danaco_notebook_edit); pole backup
  wywołania ma pierwszeństwo.
- **`DANACO_CODE_CLI_TOOLS_FILES_BACKUP_DIR`:** typ: tekst · domyślna: `FILES_STATE_DIR/backups` · dozwolone:
  ścieżka katalogu · Katalog kopii pliku tworzonych przed zapisem lub edycją.
- **`DANACO_CODE_CLI_TOOLS_FILES_EDIT_BATCH`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  danaco_edit przyjmuje pole edits (edycja wielu fragmentów w jednej transakcji).
- **`DANACO_CODE_CLI_TOOLS_FILES_EDIT_CONTEXT_LINES`:** typ: liczba · domyślna: `0` · dozwolone: `0..50` ·
  Liczba wierszy kontekstu zmiany w wyniku danaco_edit.
- **`DANACO_CODE_CLI_TOOLS_FILES_EDIT_DIFF`:** typ: tekst · domyślna: `stat` · dozwolone: `none`, `stat`,
  `unified` · Domyślna postać różnicy w wyniku danaco_edit.
- **`DANACO_CODE_CLI_TOOLS_FILES_EDIT_UNDO_KEEP`:** typ: liczba · domyślna: `20` · dozwolone: liczba ≥ 0 ·
  Liczba migawek pliku przechowywanych do cofnięcia edycji.
- **`DANACO_CODE_CLI_TOOLS_FILES_EDIT_VALIDATE`:** typ: tekst · domyślna: `warn` · dozwolone: `off`, `warn`,
  `reject` · Walidacja składni po edycji: `warn` ostrzega, `reject` odrzuca zmianę.
- **`DANACO_CODE_CLI_TOOLS_FILES_EDIT_WHITESPACE`:** typ: tekst · domyślna: `exact` · dozwolone: `exact`,
  `trailing`, `indent`, `normalize` · Tolerancja białych znaków przy dopasowaniu old_string.
- **`DANACO_CODE_CLI_TOOLS_FILES_GLOB_EXCLUDE_DEFAULT`:** typ: lista · domyślna: `vcs` · dozwolone: nazwy
  katalogów rozdzielone przecinkami · Domyślne wykluczenia danaco_glob.
- **`DANACO_CODE_CLI_TOOLS_FILES_GLOB_MAX_RESULTS`:** typ: liczba · domyślna: `1000` · dozwolone: liczba ≥ 1 ·
  Największa liczba wpisów w wyniku danaco_glob.
- **`DANACO_CODE_CLI_TOOLS_FILES_GLOB_TIMEOUT_S`:** typ: liczba · domyślna: `30` · dozwolone: liczba ≥ 1 · Limit
  czasu przeszukiwania danaco_glob w sekundach.
- **`DANACO_CODE_CLI_TOOLS_FILES_GREP_BACKEND`:** typ: tekst · domyślna: `rg` · dozwolone: nazwa programu ·
  Program wyszukujący dla danaco_grep.
- **`DANACO_CODE_CLI_TOOLS_FILES_GREP_COUNT_FIRST_MAX`:** typ: liczba · domyślna: `50` · dozwolone: liczba ≥ 0 ·
  Próg trybu adaptive danaco_grep: powyżej tylu dopasowań wynik zawiera liczby zamiast wierszy; 0
  wyłącza.
- **`DANACO_CODE_CLI_TOOLS_FILES_GREP_MAX_FILESIZE`:** typ: tekst · domyślna: `10M` · dozwolone: rozmiar z
  przyrostkiem (przykład: 10M) · Największy rozmiar pliku przeszukiwanego przez danaco_grep.
- **`DANACO_CODE_CLI_TOOLS_FILES_GREP_MAX_LINE_CHARS`:** typ: liczba · domyślna: `500` · dozwolone: liczba ≥ 1 ·
  Największa długość wiersza w wyniku danaco_grep, w znakach.
- **`DANACO_CODE_CLI_TOOLS_FILES_GREP_MAX_MATCHES`:** typ: liczba · domyślna: `1000` · dozwolone: liczba ≥ 1 ·
  Największa liczba dopasowań w wyniku danaco_grep.
- **`DANACO_CODE_CLI_TOOLS_FILES_GREP_THREADS`:** typ: liczba · domyślna: `0` · dozwolone: liczba ≥ 0 · Liczba
  wątków programu wyszukującego; 0 oznacza dobór automatyczny.
- **`DANACO_CODE_CLI_TOOLS_FILES_GREP_TIMEOUT_S`:** typ: liczba · domyślna: `60` · dozwolone: liczba ≥ 1 · Limit
  czasu wyszukiwania danaco_grep w sekundach.
- **`DANACO_CODE_CLI_TOOLS_FILES_MAX_BYTES`:** typ: liczba · domyślna: `10485760` · dozwolone: liczba ≥ 1 ·
  Największy rozmiar zapisu lub pliku po edycji w bajtach.
- **`DANACO_CODE_CLI_TOOLS_FILES_NOTEBOOK_OUTPUTS`:** typ: tekst · domyślna: `summary` · dozwolone: `none`,
  `summary`, `text`, `full` · Domyślny tryb wyjść komórek w odczycie notatnika.
- **`DANACO_CODE_CLI_TOOLS_FILES_NOTEBOOK_SOURCE_MAX_CHARS`:** typ: liczba · domyślna: `2000` · dozwolone:
  liczba ≥ 1 · Najdłuższe źródło komórki w odczycie notatnika, w znakach.
- **`DANACO_CODE_CLI_TOOLS_FILES_NOTEBOOK_SYNTAX_CHECK`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`,
  `0` · 1 = kontrola składni komórek kodu przy zapisie notatnika.
- **`DANACO_CODE_CLI_TOOLS_FILES_PATHS_PROTECTED`:** typ: lista · domyślna: `pusta (lista z secrets_guard)` ·
  dozwolone: ścieżki rozdzielone dwukropkami · Dodatkowe ścieżki chronione przed odczytem i zapisem;
  uzupełniają listę guarda sekretów.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_ENCODING_FALLBACK`:** typ: lista · domyślna: `utf-8,cp1250,iso-8859-2` ·
  dozwolone: kodowania rozdzielone przecinkami · Kolejność prób dekodowania pliku tekstowego.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_FULL_MAX_BYTES`:** typ: liczba · domyślna: `67108864` · dozwolone: liczba
  ≥ 1 · Największy plik wczytywany w całości przez danaco_read, w bajtach.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_IMAGE_MAX_BYTES`:** typ: liczba · domyślna: `3500000` · dozwolone: liczba
  ≥ 1 · Największy rozmiar obrazu przekazywanego modelowi po przygotowaniu, w bajtach.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_IMAGE_MAX_DIM`:** typ: liczba · domyślna: `2000` · dozwolone: liczba ≥ 1 ·
  Największy wymiar obrazu przekazywanego modelowi, w pikselach.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_IMAGE_MODE`:** typ: tekst · domyślna: `block` · dozwolone: `block`,
  `describe` · Postać odczytu obrazu: blok obrazu dla modelu albo opis tekstowy.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_MAX_CHARS`:** typ: liczba · domyślna: `10000` · dozwolone: `200..10000` ·
  Największa liczba znaków wyniku danaco_read; nadwyżka trafia do pliku.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_MAX_COLUMNS`:** typ: liczba · domyślna: `4000` · dozwolone: liczba ≥ 1 ·
  Największa długość wiersza w odczycie, w znakach.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_MAX_LINES`:** typ: liczba · domyślna: `2000` · dozwolone: liczba ≥ 1 ·
  Liczba wierszy odczytu, gdy wywołanie nie podaje limit.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_NUMBERS`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` ·
  Domyślna numeracja wierszy w odczycie.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_OUTLINE_THRESHOLD`:** typ: liczba · domyślna: `0` · dozwolone: liczba ≥ 0
  · Próg liczby wierszy, od którego odczyt zwraca zarys pliku; 0 wyłącza.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_PDF_IMAGE_PAGES`:** typ: liczba · domyślna: `3` · dozwolone: liczba ≥ 0 ·
  Największa liczba stron PDF przekazywanych modelowi jako obrazy.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_PDF_MAX_PAGES`:** typ: liczba · domyślna: `20` · dozwolone: liczba ≥ 1 ·
  Największa liczba stron PDF czytanych w jednym wywołaniu.
- **`DANACO_CODE_CLI_TOOLS_FILES_READ_SNAPSHOT_MAX_KB`:** typ: liczba · domyślna: `256` · dozwolone: liczba ≥ 0
  · Największy rozmiar migawki treści zapamiętanej do porównania diff_since, w kilobajtach; 0
  wyłącza.
- **`DANACO_CODE_CLI_TOOLS_FILES_ROOTS_ALLOWED`:** typ: lista · domyślna: `pusta (bez ograniczenia)` ·
  dozwolone: ścieżki rozdzielone dwukropkami · Katalogi, w których wolno zapisywać; poza nimi
  danaco_write i danaco_edit odmawiają.
- **`DANACO_CODE_CLI_TOOLS_FILES_STALE_CHECK`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  odmowa zapisu lub edycji pliku zmienionego po odczycie w sesji.
- **`DANACO_CODE_CLI_TOOLS_FILES_STATE_DIR`:** typ: tekst · domyślna: `$TMPDIR/danaco-tools/files-state` ·
  dozwolone: ścieżka katalogu · Katalog rejestru odczytów sesji (skróty, migawki, kopie).
- **`DANACO_CODE_CLI_TOOLS_FILES_WRITE_DIFF`:** typ: tekst · domyślna: `stat` · dozwolone: `none`, `stat`,
  `unified` · Domyślna postać różnicy w wyniku danaco_write.
- **`DANACO_CODE_CLI_TOOLS_FILES_WRITE_SKIP_IDENTICAL`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0`
  · 1 = zapis identycznej treści jest pomijany.
- **`DANACO_CODE_CLI_TOOLS_FILES_WRITE_VALIDATE`:** typ: tekst · domyślna: `warn` · dozwolone: `off`, `warn`,
  `reject` · Walidacja składni po zapisie: `warn` ostrzega, `reject` odrzuca zapis.
- **`DANACO_CODE_CLI_TOOLS_PROGRAMS_ASSIGNMENT_RELOAD`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0`
  · 1 = serwer programów przeładowuje przydział po zmianie pliku DANACO_ASSIGNMENT i wysyła
  notifications/tools/list_changed.
- **`DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  serwer danaco-programs-mcp udostępnia skille z przydziału jako prompty MCP (polecenia ukośnikowe
  klienta).
- **`DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS_MAX`:** typ: liczba · domyślna: `100` · dozwolone: liczba ≥ 1 ·
  Największa liczba promptów na liście prompts/list.
- **`DANACO_CODE_CLI_TOOLS_PROGRAMS_RUN_PREVIEW_IMAGES`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`,
  `0` · 1 = wynik danaco_programs_run dołącza pierwszy obraz z plików wyniku jako blok image.
- **`DANACO_CODE_CLI_TOOLS_SHELL_COLLAPSE_CR`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` ·
  Zwijanie przerysowań wiersza (znak powrotu karetki) w wyjściu polecenia.
- **`DANACO_CODE_CLI_TOOLS_SHELL_COLLAPSE_REPEATS`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` ·
  Zwijanie powtórzonych wierszy w wyjściu polecenia.
- **`DANACO_CODE_CLI_TOOLS_SHELL_ENV_ALLOWED`:** typ: lista · domyślna: `DANACO_SESSION,TMPDIR` · dozwolone:
  nazwy zmiennych rozdzielone przecinkami · Zmienne środowiska przekazywane poleceniom potomnym
  ponad zestaw systemowy; nazwy z poświadczeniami są odrzucane.
- **`DANACO_CODE_CLI_TOOLS_SHELL_FOREGROUND`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 0 =
  danaco_shell przyjmuje wyłącznie polecenia w tle (background).
- **`DANACO_CODE_CLI_TOOLS_SHELL_JOBS_DIGEST`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  zakończenie zadania w tle trafia do dziennika aktywności.
- **`DANACO_CODE_CLI_TOOLS_SHELL_JOBS_DIR`:** typ: tekst · domyślna: `$TMPDIR/danaco-tools/shell-jobs` ·
  dozwolone: ścieżka katalogu · Katalog zadań powłoki (wyjście, postęp i stan zadania).
- **`DANACO_CODE_CLI_TOOLS_SHELL_JOBS_KEEP_DAYS`:** typ: liczba · domyślna: `2` · dozwolone: liczba ≥ 0 · Po ilu
  dobach sprzątane są zakończone zadania.
- **`DANACO_CODE_CLI_TOOLS_SHELL_JOBS_MAX`:** typ: liczba · domyślna: `8` · dozwolone: liczba ≥ 1 · Największa
  liczba jednocześnie działających zadań w tle.
- **`DANACO_CODE_CLI_TOOLS_SHELL_JOBS_NOTIFY`:** typ: tekst · domyślna: `exit` · dozwolone: `none`, `exit`,
  `error` · Domyślne powiadomienie dziennika do klienta po zakończeniu zadania w tle: exit (zawsze),
  error (tylko kod wyjścia różny od zera) albo none; pole notify ma pierwszeństwo.
- **`DANACO_CODE_CLI_TOOLS_SHELL_JOBS_STALL_S`:** typ: liczba · domyślna: `300` · dozwolone: liczba ≥ 0 · Czas
  bez wyjścia i postępu, po którym zadanie w tle jest oznaczane jako zawieszone; 0 wyłącza.
- **`DANACO_CODE_CLI_TOOLS_SHELL_JOBS_WAIT_MAX_S`:** typ: liczba · domyślna: `120` · dozwolone: liczba ≥ 0 ·
  Najdłuższe oczekiwanie (wait_s) w jednym wywołaniu danaco_shell_job.
- **`DANACO_CODE_CLI_TOOLS_SHELL_JOB_PROGRESS`:** typ: tekst · domyślna: `ustawiana przez serwer` · dozwolone:
  ścieżka pliku · Zmienna ustawiana przez serwer w środowisku zadania: plik postępu, do którego
  polecenie może dopisywać wiersze.
- **`DANACO_CODE_CLI_TOOLS_SHELL_LIMIT_CPU_S`:** typ: liczba · domyślna: `0` · dozwolone: liczba ≥ 0 · Sufit
  limitu czasu procesora polecenia w sekundach; 0 oznacza brak sufitu.
- **`DANACO_CODE_CLI_TOOLS_SHELL_LIMIT_MEM_MB`:** typ: liczba · domyślna: `0` · dozwolone: liczba ≥ 0 · Sufit
  limitu pamięci polecenia w megabajtach; 0 oznacza brak sufitu.
- **`DANACO_CODE_CLI_TOOLS_SHELL_OUTPUT_HEAD_RATIO`:** typ: liczba · domyślna: `0.375` · dozwolone: `0.05..0.95`
  · Udział początku wyjścia w obciętym wyniku.
- **`DANACO_CODE_CLI_TOOLS_SHELL_OUTPUT_MAX_CHARS`:** typ: liczba · domyślna: `4000` · dozwolone: liczba ≥ 0 ·
  Domyślna liczba znaków wyjścia w odpowiedzi; pełne wyjście zostaje w plikach zadania.
- **`DANACO_CODE_CLI_TOOLS_SHELL_OUTPUT_MODE`:** typ: tekst · domyślna: `auto` · dozwolone: `auto`, `head_tail`,
  `head`, `tail`, `stderr`, `errors`, `summary`, `none` · Domyślny sposób skracania wyjścia
  polecenia.
- **`DANACO_CODE_CLI_TOOLS_SHELL_PROGRESS_REGEX`:** typ: tekst · domyślna: `pusta (wyłączone)` · dozwolone:
  wyrażenie regularne z grupą 1 liczbową · Domyślne wyrażenie wydobywające procent postępu z wyjścia
  polecenia (pole progress_regex ma pierwszeństwo).
- **`DANACO_CODE_CLI_TOOLS_SHELL_QUIET_ON_SUCCESS`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0` · 1
  = polecenie zakończone kodem 0 zwraca potwierdzenie bez wyjścia.
- **`DANACO_CODE_CLI_TOOLS_SHELL_STRIP_ANSI`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` ·
  Usuwanie sekwencji sterujących ANSI z wyjścia polecenia.
- **`DANACO_CODE_CLI_TOOLS_SHELL_TIMEOUT_DEFAULT_S`:** typ: liczba · domyślna: `120` · dozwolone: liczba ≥ 1 ·
  Domyślny limit czasu polecenia w sekundach.
- **`DANACO_CODE_CLI_TOOLS_SHELL_TIMEOUT_MAX_S`:** typ: liczba · domyślna: `86400` · dozwolone: liczba ≥ 1 ·
  Najwyższy dopuszczalny timeout_s polecenia.
- **`DANACO_CODE_CLI_TOOLS_SHELL_USAGE`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 = blok
  meta zawiera zużycie zasobów przez polecenie.
- **`DANACO_CODE_CLI_TOOLS_TASKS_AUTO_UNBLOCK`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  zmiana statusu zadania zgłasza zadania, które przestały być zablokowane.
- **`DANACO_CODE_CLI_TOOLS_TASKS_BOARD_SYNC`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  każda zmiana zadań aktualizuje tablicę tasks.md w katalogu wyników sesji.
- **`DANACO_CODE_CLI_TOOLS_TASKS_DEDUPE`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0` · Domyślna
  wartość pola dedupe w danaco_task_create (pominięcie zadania o tym samym temacie).
- **`DANACO_CODE_CLI_TOOLS_TASKS_DIR`:** typ: tekst · domyślna: `$DANACO_SESSION/tasks` · dozwolone: ścieżka
  katalogu · Katalog stanu zadań sesji.
- **`DANACO_CODE_CLI_TOOLS_TASKS_HISTORY_KEEP`:** typ: liczba · domyślna: `50` · dozwolone: liczba ≥ 1 · Liczba
  wpisów historii zmian przechowywanych dla jednego zadania.
- **`DANACO_CODE_CLI_TOOLS_TASKS_LIST_DONE_DAYS`:** typ: liczba · domyślna: `7` · dozwolone: liczba ≥ 0 ·
  Ukończone zadania starsze niż tyle dni są pomijane na liście (z licznikiem).
- **`DANACO_CODE_CLI_TOOLS_TASKS_LIST_FORMAT`:** typ: tekst · domyślna: `compact` · dozwolone: `text`,
  `compact`, `markdown` · Domyślna postać listy zadań.
- **`DANACO_CODE_CLI_TOOLS_TASKS_MAX`:** typ: liczba · domyślna: `500` · dozwolone: liczba ≥ 1 · Największa
  liczba zadań w jednej sesji.
- **`DANACO_CODE_CLI_TOOLS_TASKS_NATIVE_DIR`:** typ: tekst · domyślna: `$CLAUDE_CONFIG_DIR/tasks` · dozwolone:
  ścieżka katalogu · Katalog kopii zadań w układzie Code CLI (widoczność zadań w oknie aplikacji).
- **`DANACO_CODE_CLI_TOOLS_TASKS_NATIVE_SYNC`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  każda zmiana zadań jest kopiowana do katalogu NATIVE_DIR (widoczność zadań w oknie aplikacji).
- **`DANACO_CODE_CLI_TOOLS_TASKS_PROGRESS_BAR`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  widoki zadań i tablica tasks.md pokazują pasek postępu przy zadaniach z polem progress.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_BATCH`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0` · 1 =
  danaco_web_fetch przyjmuje pole urls (pobranie wielu adresów).
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_BATCH_MAX`:** typ: liczba · domyślna: `8` · dozwolone: liczba ≥ 1 ·
  Największa liczba adresów w jednym pobraniu wsadowym.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_CACHE_TTL_S`:** typ: liczba · domyślna: `900` · dozwolone: liczba ≥ 0 ·
  Czas ważności pamięci podręcznej pobrań w sekundach; 0 wyłącza.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_COMPRESSION`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` ·
  Żądanie skompresowanej odpowiedzi (gzip, deflate).
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_IMAGES`:** typ: tekst · domyślna: `alt` · dozwolone: `drop`, `alt` · Obrazy
  na stronie: `drop` pomija, `alt` zostawia tekst alternatywny.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_LINKS`:** typ: tekst · domyślna: `inline` · dozwolone: `inline`, `list`,
  `none` · Odnośniki na stronie: w treści, w osobnej liście albo pominięte.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_MAIN_ONLY`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  wynik zawiera treść główną strony bez nawigacji i stopki.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_MAX_BYTES`:** typ: liczba · domyślna: `2097152` · dozwolone: liczba ≥ 1 ·
  Największa liczba bajtów pobieranych z jednego adresu.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_OUTLINE_THRESHOLD`:** typ: liczba · domyślna: `0` · dozwolone: liczba ≥ 0 ·
  Próg znaków, od którego pobranie zwraca zarys strony; 0 wyłącza.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_PAGE_BYTES`:** typ: liczba · domyślna: `9500` · dozwolone: `200..9700` ·
  Rozmiar jednej strony wyniku pobrania w bajtach.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_RETRIES`:** typ: liczba · domyślna: `1` · dozwolone: liczba ≥ 0 · Liczba
  powtórzeń pobrania po błędzie połączenia.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_REVALIDATE`:** typ: przełącznik · domyślna: `1` · dozwolone: `1`, `0` · 1 =
  po wygaśnięciu pamięci podręcznej wysyłane jest żądanie warunkowe.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_TIMEOUT_S`:** typ: liczba · domyślna: `30` · dozwolone: liczba > 0 ·
  Domyślny limit czasu pobrania w sekundach.
- **`DANACO_CODE_CLI_TOOLS_WEB_FETCH_USER_AGENT`:** typ: tekst · domyślna: `DanacoAgent/1.0` · dozwolone:
  nagłówek User-Agent · Nagłówek User-Agent wysyłany przy pobraniu.
- **`DANACO_CODE_CLI_TOOLS_WEB_HOSTS_DENIED`:** typ: lista · domyślna: `pusta` · dozwolone: hosty rozdzielone
  przecinkami · Hosty zawsze odrzucane przez danaco_web_fetch.
- **`DANACO_CODE_CLI_TOOLS_WEB_LOCAL_ALLOWED`:** typ: przełącznik · domyślna: `0` · dozwolone: `1`, `0` · 1 =
  zdejmuje ochronę SSRF dla adresów prywatnych, lokalnych i adresów metadanych.
- **`DANACO_CODE_CLI_TOOLS_WEB_PROGRESS_MIN_BYTES`:** typ: liczba · domyślna: `262144` · dozwolone: liczba ≥ 0 ·
  Od ilu bajtów pobrania danaco_web_fetch wysyła powiadomienia postępu; 0 oznacza zawsze.
<!-- /generowane -->

### Sprzątanie

- **Zadania `danaco_programs_run`:** katalogi w
  `/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>/{input,output}` (poza
  skrzynką `danaco-cloud`) czyszczą tmpfiles po 7 dniach
- **Rejestr agentów:** wpisy agentów zakończonych starsze niż 24 godziny usuwa rezerwacja kolejnego
  agenta; katalogi `<sesja>/` agentów starsze niż 14 dni usuwa się przez `rm` (kosz)
- **Kopia katalogu programów na danaco-server:** leży w `.cache/danaco-programs` w katalogu domowym
  konta; serwer odświeża ją sam
- **Dzienniki aktywności:** starsze niż `DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_KEEP_DAYS` dni usuwa zapis nowego
  zdarzenia
- **Zadania powłoki w tle:** zakończone i starsze niż `DANACO_CODE_CLI_TOOLS_SHELL_JOBS_KEEP_DAYS` dni usuwa
  `danaco_shell_job` z `action=purge` oraz kolejne uruchomienie zadania
- **Pamięć podręczna Pythona:** katalog `__pycache__/` jest wyłączony z repozytorium

---

## 9. Elementy zależne

- **Sesje Danaco Code CLI:** konta `danaco-official` i `danaco-agent` na obu serwerach
- **Profile Danaco Code CLI:** `/danaco-nexus/danaco-config/danaco-code-cli-config`, sekcje
  `mcp_servers` i `programs`
- **Hook `danaco-programs-hook`:** zalicza `danaco_programs_describe` i `danaco_vm_catalog` z polem
  `pool`; zalicza po nazwie narzędzia w wywołaniu klienta (PostToolUse), więc nie zalicza
  `prompts/get` — skill odczytany jako prompt nie zwalnia z odczytu karty programu
  narzędziem `danaco_programs_describe`
- **Hook trybów pracy:** `/danaco-nexus/danaco-config/danaco-server-config/hooks/work-mode`
  importuje `background_agents.py`
- **Aplikacja desktop:** odczyt `preview.json` i katalogu wyników
- **Skrypt wdrożenia:**
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/danaco-mcp-deploy`
- **Kontrola `danaco-config-drift-check`:** monitor configuration drift (rozbieżność plików na
  serwerze względem wzorca w repozytorium)

---

## 10. Diagnostyka i usuwanie awarii

### Kody błędów

Lista zamknięta w `ERROR_CODES`
(`/danaco-nexus/danaco-programs/agents/danaco-mcp/mcp_core.py`). Kod spoza listy jest
zastępowany kodem `internal`.

- **`not_found`:** plik, ścieżka, zadanie albo zasób nie istnieje
- **`protected_path`:** ścieżka chroniona przez `mcp_guard` (sekrety, `.ssh`, `.gnupg`,
  `DANACO_CODE_CLI_TOOLS_FILES_PATHS_PROTECTED`)
- **`stale`:** plik zmienił się od odczytu albo skrót, rewizja lub zakres wierszy jest nieaktualny
- **`no_match`:** brak dopasowania wzorca albo fragmentu
- **`ambiguous`:** więcej dopasowań, niż dopuszcza wywołanie
- **`too_large`:** plik albo wynik przekracza limit rozmiaru
- **`binary`:** plik binarny, którego operacja nie obsługuje
- **`timeout`:** przekroczony limit czasu operacji
- **`cursor_expired`:** kursor wygasł (czas życia `DANACO_CODE_CLI_TOOLS_CORE_CURSOR_TTL_S`) albo nie istnieje
- **`disabled`:** obszar, narzędzie albo funkcja jest wyłączona (zmienna `..._ENABLED=0` albo lista
  narzędzi konta)
- **`invalid_argument`:** argument jest nieprawidłowy albo spoza schematu
- **`limit`:** przekroczony limit liczby albo rozmiaru (przykład: liczba zadań)
- **`ssrf_blocked`:** adres odrzucony przez kontrolę sieci (`danaco_web_fetch`)
- **`permission`:** brak uprawnień systemu plików
- **`exists`:** cel już istnieje
- **`loop`:** pętla dowiązań albo przekierowań
- **`network`:** błąd połączenia, DNS, TLS albo przekroczenie limitu czasu sieci
- **`internal`:** wyłącznie nieprzewidziany wyjątek narzędzia

### Objawy i diagnoza

- **`Błąd argumentów: …`** — przyczyna: pole spoza schematu poziomu albo wartość spoza zakresu;
  diagnoza: komunikat podaje poziom schematu, na którym pole jest dostępne; naprawa: ustawienie
  `DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL` na ten poziom albo usunięcie pola
- **Katalog programów pusty z ostrzeżeniem w instrukcji serwera** — przyczyna: zmienna
  `DANACO_ASSIGNMENT` wskazuje plik nieczytelny albo niepoprawny; diagnoza: odczyt pliku przydziału;
  naprawa: poprawny plik z `categories`, `programs`, `all`
- **`Polecenie używa programów spoza przydziału tego profilu: …`** — przyczyna: nazwa programu spoza
  przydziału w poleceniu `danaco_programs_run`; diagnoza: sekcja `programs` pliku `tools.json`
  profilu
- **Kod `protected_path`** — przyczyna: ścieżka na liście chronionej; diagnoza: dziennik
  bezpieczeństwa `DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE` i `mcp_guard.status()`; lista awaryjna (`.sekrety`,
  `.ssh`, `.gnupg`) oznacza brak `secrets_guard` (pole `guard_source` pierwszego wpisu)
- **Kod `stale`** — przyczyna: plik zmienił się od odczytu; naprawa: ponowny odczyt przed zapisem;
  `DANACO_CODE_CLI_TOOLS_FILES_STALE_CHECK=0` wyłącza kontrolę
- **Kod `cursor_expired`** — przyczyna: kursor starszy niż `DANACO_CODE_CLI_TOOLS_CORE_CURSOR_TTL_S` albo
  nieistniejący; naprawa: ponowne wywołanie bez kursora
- **Kod `disabled`** — przyczyna: obszar wyłączony zmienną
  `DANACO_CODE_CLI_TOOLS_<OBSZAR>_ENABLED=0` albo narzędzie spoza listy filtra konta
- **Kod `ssrf_blocked`** — przyczyna: adres lokalny, prywatny albo z `DANACO_CODE_CLI_TOOLS_WEB_HOSTS_DENIED`
- **Odrzucenie 1001. agenta** — przyczyna: pułap 1000 agentów pracujących na serwerze; diagnoza:
  `danaco_agent_list` i pliki rejestru agentów
- **Wynik ucięty z wierszem `…[+<N>L, plik=<ścieżka>]`** — przyczyna: wynik powyżej progu; naprawa:
  odczyt pliku z nadwyżką narzędziem z `DANACO_CODE_CLI_TOOLS_CORE_READ_TOOL`
- **Wiersze `lint` w dzienniku bezpieczeństwa** — przyczyna: ramka wyniku z echem wejścia albo
  wierszem sterującym; skutek: odpowiedź nie jest blokowana
- **Zdarzenia `STALL` zadania w tle** — przyczyna: brak wyjścia dłuższy niż
  `DANACO_CODE_CLI_TOOLS_SHELL_JOBS_STALL_S`; diagnoza: `danaco_shell_job` ze stanem zadania

---

## 11. Weryfikacja i kryteria odbioru

Katalog roboczy poleceń: `/danaco-nexus/danaco-programs/agents/danaco-mcp` (pytest 9, Python
3.13).

Wszystkie testy:

```bash
cd /danaco-nexus/danaco-programs/agents/danaco-mcp
export PYTHONDONTWRITEBYTECODE=1
pytest -q -p no:cacheprovider tests
```

Kod wyjścia `0` oznacza komplet zaliczony. Testy czytają hooki trybów pracy, guardy i wykaz zmiennych
Code CLI z repozytorium konfiguracji: korzeń wskazuje zmienna środowiska `DANACO_CONFIG_ROOT`
(rozdział „Eksploatacja i utrzymanie”), a bez niej `/danaco-nexus/danaco-config`. Do przebiegu na innej gałęzi tego
repozytorium służy `export DANACO_CONFIG_ROOT=<korzeń>` przed poleceniem. Test zgodności tego
dokumentu z kodem:

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
cd "$R"
export PYTHONDONTWRITEBYTECODE=1
pytest -q -p no:cacheprovider \
  "$R/tests/test_readme_contract.py"
```

Test porównuje z `tools/list` (poziomy `basic`, `standard`, `full` każdego serwera z `servers.tsv`)
nazwy 26 narzędzi stałych i wiersz po wierszu wykazy parametrów, wykazy narzędzi i pól czterech
serwerów maszyn wirtualnych (42 narzędzia) oraz pojedyncze pole `query` narzędzi kategorii
(`danaco_programs_<kategoria>`, 16 na danaco-nexus), z kodem katalogu listę 155 zmiennych, z
`mcp_core.ERROR_CODES` listę kodów błędów, z `activity.STATUS_LABELS` stany dziennika, a z
`mcp_core.COMMON_MATRIX` macierz pól wspólnych z rozdziału „Architektura”; sprawdza też, że README nie zawiera
nierozwiniętego szablonu nazw zmiennych (nazwa z podwójnym podkreślnikiem po `DANACO_CODE_CLI_TOOLS`) ani
oczekiwanych niezaliczonych testów w kryterium „Wszystkie testy”.

Odtworzenie regionów parametrów po zmianie schematu narzędzia (zapis w README):

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
python3 "$R/tests/test_readme_contract.py" --write
```

Wypisanie regionów parametrów i listy zmiennych na standardowe wyjście bez zapisu:

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
cd "$R"
export PYTHONDONTWRITEBYTECODE=1 DANACO_CODE_CLI_README_DUMP=1
pytest -q -s -p no:cacheprovider -k dump \
  "$R/tests/test_readme_contract.py"
```

Kryteria odbioru:

- **Zgodność README z kodem:** polecenie z drugiego bloku tego rozdziału · wynik oczekiwany:
  `11 passed, 1 skipped`
- **Wszystkie testy:** polecenie z pierwszego bloku tego rozdziału · wynik oczekiwany:
  `1930 passed, 17 skipped, 0 failed`; kod wyjścia `0`
- **Wykaz plików:**
  `/usr/local/sbin/danaco-directory-check --no-report --scope /danaco-nexus/danaco-programs/agents/danaco-mcp`
  · wynik oczekiwany: `spoza wykazu 0`, `wpisy bez pliku 0`, `opisy niepełne 0`
- **Standard README:**
  `/usr/local/sbin/danaco-directory-check --scope /danaco-nexus/danaco-programs/agents/danaco-mcp --report PLIK`
  · wynik oczekiwany: sekcja „Opisy niezgodne ze standardem README” pliku `PLIK` nie zawiera ścieżki
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/README.md`

---

## 12. Rejestr zmian

Nie dotyczy: katalog nie jest odrębnym elementem z rejestrem zmian, a historię zmian prowadzi
repozytorium git. Katalog został przeniesiony z repozytorium danaco-config (ostatni stan tam:
`49d47f23`); historia została zachowana przez `git subtree` (417 commitów osiągalnych z `5659b9c6`).
Historię pliku sprzed przeniesienia pokazuje `git log 5659b9c6 -- <plik>` ze ścieżką względem dawnego korzenia
(np. `mcp_guard.py`, bez prefiksu `agents/danaco-mcp/`); `git log --follow` nie przechodzi przez scalenie subtree.

---

## Cel

Katalog zawiera kod dziesięciu serwerów MCP narzędzi Danaco (programy, agenci w tle, pliki, powłoka,
sieć, zadania i cztery pule maszyn wirtualnych), wspólny rdzeń, warstwę ochrony ścieżek, skrypt kontroli
wdrożenia i testy. Leży w szafce programów `/danaco-nexus/danaco-programs/agents`; repozytorium
konfiguracji (hooki, guardy, wykaz zmiennych) pozostaje poza nim, a jego położenie wyznacza
`DANACO_CONFIG_ROOT`.

## Kto korzysta

Danaco Code CLI uruchamia serwery z pliku `launch.json` profilu (plik `servers.tsv` wskazuje programy).
Agenci Danaco Official zmieniają kod i dokumentację, administrator uruchamia testy i kontrolę wdrożenia
(`deploy/danaco-mcp-deploy --check`).

## Wykaz

Pełny wykaz plików i katalogów stoi w rozdziale „Struktura zawartości”; skrót według grup:

- `danaco-*-mcp.py` — programy startowe serwerów MCP (jeden plik na serwer, wspólny serwer maszyn wirtualnych `danaco-vm-mcp.py`) · tworzy: danaco-official · trwały: tak
- `servers.tsv` — wykaz serwerów MCP: nazwa i plik · tworzy: danaco-official · trwały: tak
- `mcp_*.py` — rdzeń serwerów MCP: protokół, środowisko i położenie repozytorium konfiguracji, ochrona ścieżek, powiadomienia, zasoby · tworzy: danaco-official · trwały: tak
- `deploy/` — kontrola rejestracji serwerów w profilach kont; własny opis w `deploy/README.md` · tworzy: danaco-official · trwały: tak
- `tests/` — testy, zrzuty wyników i dane testowe; własny opis w `tests/README.md` · tworzy: danaco-official · trwały: tak
- `README.md` — ten opis · tworzy: danaco-official · trwały: tak

## Sprzątanie

Katalog podlega wersjonowaniu w git: zmiany wchodzą przez commit, a plików nie usuwa się poza gitem.
Wyniki testów i pliki robocze trafiają do `$TMPDIR`, nie do tego katalogu. Przy `PYTHONDONTWRITEBYTECODE=1`
nie powstają katalogi `__pycache__`; powstałe usuwa się przez `rm -rf` z pełną ścieżką. Nowy plik dopisuje
się do wykazu w rozdziale „Struktura zawartości”.

---

*Koniec dokumentu. Danaco MCP Programs Config — serwery MCP narzędzi Danaco, 2026-11-03.*

---
*Autoryzował: oczekuje na zatwierdzenie Danaco Official.*
*© 2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone — Dariusz Naharnowicz.*
*Warunki korzystania: `/danaco-nexus/danaco-services/LICENSE.md`. Kontakt: support@danaco-group.pl*
