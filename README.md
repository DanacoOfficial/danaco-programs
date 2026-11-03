# Danaco MCP Programs Config — serwery MCP narzędzi Danaco

| | |
|---|---|
| **Nazwa** | Danaco MCP Programs Config — serwery MCP narzędzi Danaco |
| **Grupa** | Danaco Config / Danaco MCP Programs Config |
| **Opis** | Katalog serwerów MCP narzędzi Danaco: sześć serwerów stdio<br>(JSON-RPC 2.0, biblioteka standardowa Pythona) z 25 narzędziami<br>programów, agentów w tle, plików, powłoki, sieci i zadań.<br>Wspólny rdzeń zapisuje dziennik aktywności i katalog wyników,<br>a warstwa ochrony odrzuca ścieżki chronione i maskuje<br>poświadczenia. Serwery trafiają do sesji wyłącznie z pliku<br>uruchomienia profilu Danaco Code CLI (launch.json), a zgodność<br>opisu z kodem sprawdza test README. |
| **Producent** | Danaco Holding Group Sp. z o.o. |
| **Twórca** | Dariusz Naharnowicz |
| **Data** | 2026-11-03 |

**Identyfikacja dokumentu**

| | |
|---|---|
| **Ścieżka** | `/danaco-nexus/danaco-config/danaco-mcp-programs-config` |
| **Zależności** | `/danaco-nexus/danaco-config/danaco-mcp-programs-config/servers.tsv`<br>`/usr/bin/python3` (biblioteka standardowa, bez pakietów zewnętrznych)<br>`/danaco-nexus/danaco-programs/catalog` (katalog programów)<br>`/danaco-nexus/danaco-config/danaco-code-cli-config` (profile i `launch.json`)<br>`/danaco-nexus/danaco-config/danaco-server-config/hooks/work-mode/agents.json` (modele i limity agentów) |
| **Dokumenty powiązane** | `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/README.md`<br>`/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/README.md` |
| **Źródła normatywne** | `/danaco-nexus/danaco-config/danaco-mcp-programs-config/servers.tsv`<br>`/danaco-nexus/danaco-config/danaco-mcp-programs-config/mcp_core.py` (`ERROR_CODES`, `COMMON_MATRIX`)<br>`/danaco-nexus/danaco-config/danaco-mcp-programs-config/activity.py` (`STATUS_LABELS`)<br>odpowiedź `tools/list` każdego serwera z `servers.tsv` |
| **Zasada nadrzędna** | przy rozbieżności rozstrzygają odpowiedź `tools/list` i kod katalogu, które sprawdza test `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_readme_contract.py` |
| **Zapisał** | `Danaco Agent [danaco-agent-5-0] w Danaco Code CLI, 2026-11-03` |
| **Autoryzował** | `Danaco Official, 2026-11-03` |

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

Katalog `/danaco-nexus/danaco-config/danaco-mcp-programs-config` zawiera 6 serwerów MCP (stdio,
JSON-RPC 2.0, tylko biblioteka standardowa Pythona) z 25 narzędziami: 15 własnych narzędzi
plikowych, powłoki, sieci, zadań i raportu oraz 5 narzędzi programów i 5 narzędzi agentów w tle.
Serwery trafiają do sesji wyłącznie z pliku uruchomienia profilu (`launch.json`, sekcja
`mcp_servers`).

Serwery katalogu:

- **`danaco-programs-mcp`:** plik
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-programs-mcp.py` · narzędzia (5):
  `danaco_programs_search`, `danaco_programs_catalog`, `danaco_programs_describe`,
  `danaco_programs_run`, `danaco_vm_catalog`
- **`danaco-agents-mcp`:** plik
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-agents-mcp.py` · narzędzia (5):
  `danaco_agent_start`, `danaco_agent_result`, `danaco_agent_send`, `danaco_agent_stop`,
  `danaco_agent_list`
- **`danaco-files-mcp`:** plik
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-files-mcp.py` · narzędzia (7):
  `danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_stat`, `danaco_write`, `danaco_edit`,
  `danaco_notebook_edit`
- **`danaco-shell-mcp`:** plik
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-shell-mcp.py` · narzędzia (2):
  `danaco_shell`, `danaco_shell_job`
- **`danaco-web-mcp`:** plik
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-web-mcp.py` · narzędzia (1):
  `danaco_web_fetch`
- **`danaco-tasks-mcp`:** plik
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/danaco-tasks-mcp.py` · narzędzia (5):
  `danaco_task_create`, `danaco_task_get`, `danaco_task_list`, `danaco_task_update`, `danaco_report`

Narzędzie `danaco_web_search` nie istnieje w żadnym serwerze. Pełna nazwa narzędzia w sesji ma
postać `mcp__<serwer>__<narzędzie>`; przykład: `mcp__danaco-files-mcp__danaco_read`.

Terminy dokumentu:

- **serwer MCP** — proces stdio, który odpowiada na komunikaty JSON-RPC `initialize`, `tools/list` i
  `tools/call` i udostępnia modelowi narzędzia
- **narzędzie** — funkcja serwera z nazwą, schematem wejścia i wynikiem tekstowym wywoływana przez
  model
- **rdzeń** — wspólny kod serwerów w pliku `mcp_core.py` i modułach pomocniczych (rozdział 2)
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
Katalogi `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy` i
`/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests` mają własne pliki README.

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
- **`cache.py`:** `etag`, odpowiedź „bez zmian”, `ContentCache` (LRU w pamięci i na dysku),
  `SnapshotStore` (migawki dla `cursor`)
- **`activity.py`:** digest po polsku, dziennik `activity.jsonl` i `activity.md`
- **`results_output.py`:** katalog wyników sesji i zapis `save_to`

Dwa rodzaje narzędzi w jednym `Server`:

- **Narzędzia serwerów `danaco-programs-mcp` i `danaco-agents-mcp`:** przekazują do rdzenia krotki
  `(obsługa, tytuł, opis, schemat, adnotacje, schemat wyniku)`; ich `tools/list` jest identyczny
  bajt w bajt przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1` (zrzut porównawczy:
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/tools_list_snapshot.py`)
- **Pozostałe narzędzia:** opisuje `ToolSpec`; rdzeń dokłada pola wspólne, buduje kopertę wyniku
  (przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1` także `outputSchema`, wymagane tylko `ok`; pola `meta`,
  `digest`, `saved_to`, `unchanged`, `etag`, `next_cursor`, `error`, `activity`), renderuje tekst
  (`text`, `json`, `markdown`, `compact`; `quiet` i `verbose`; `DCC_TOOLS_CORE_TEXT_MODE=summary`) i
  zapisuje zdarzenie w dzienniku aktywności po każdym wywołaniu

Zasady rdzenia:

- **Hierarchia ustawień:** pole wywołania > `DCC_TOOLS_<OBSZAR>_<PARAMETR>` >
  `DCC_TOOLS_CORE_<PARAMETR>` > wartość domyślna z kodu; nieczytelna wartość zmiennej daje następny
  poziom i wpis ostrzeżenia w dzienniku bezpieczeństwa (bez wartości)
- **Głowy grup:** `DANACO_CODE_CLI_TOOLS_<OBSZAR>_ENABLED` dla obszarów `FILES`, `SHELL`, `WEB`,
  `TASKS`, `CORE` (domyślnie `1`; `0` wyłącza obszar, dla `CORE` także dziennik aktywności i
  zdarzenia widoku); członkowie grupy mają prefiks `DCC_TOOLS_<OBSZAR>_`
- **Wynik narzędzia nowego typu:** `ToolResult.blocks` dodaje bloki `content` (obraz) po bloku
  tekstowym, tylko w odpowiedzi bez błędu; `ToolResult.is_error` ustawia `isError: true` i
  `ok: false` przy wyniku niosącym treść; klucz `unchanged` koperty jest zarezerwowany dla rdzenia;
  zapis `save_to` jest dla hooków celem zapisu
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
  domyślną; pola nie-skalarne (`type: array` albo `type: object`: `ranges`, `edits`, `paths`,
  `tags`, `headers`) mają opis z wartością domyślną, a ich ścieżki plikowe pozostają na wierzchu
  wejścia (hooki czytają tylko pola napisowe i listy napisów); serwery `danaco-programs-mcp` i
  `danaco-agents-mcp` mają pola nie-skalarne wyłącznie `files` i `write_scope`
- **Walidacja:** serwer odrzuca pola spoza schematu i wartości spoza zakresu komunikatem
  `Błąd argumentów: …` (`isError: true`); liczby i wartości logiczne podane napisem przyjmuje
- **Adnotacje:** każde narzędzie ma `title` i `annotations` (`readOnlyHint`, `destructiveHint`,
  `idempotentHint`, `openWorldHint`)
- **Wynik strukturalny:** przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=0` (domyślnie) odpowiedź nie ma
  `structuredContent`, a `tools/list` nie ma `outputSchema`; model dostaje wyłącznie tekst; wartość
  `1` dodaje `structuredContent` i `outputSchema`; pełna koperta wyniku trafia zawsze do dziennika
  `structured.jsonl` (rozdział 5)

### Poziomy schematu

Zmienna `DCC_TOOLS_CORE_SCHEMA_LEVEL` (domyślnie `standard`) wybiera pola widoczne w `tools/list`
dla serwerów `danaco-files-mcp`, `danaco-shell-mcp`, `danaco-web-mcp` i `danaco-tasks-mcp`. Serwery
`danaco-programs-mcp` i `danaco-agents-mcp` mają stały schemat; w ich wykazach parametrów poziom ma
wartość `wszystkie`.

- **`basic`:** pola własne narzędzia oznaczone poziomem `basic` oraz `verbosity`
- **`standard` (domyślny):** `basic` oraz pola `fields`, `format`, `unchanged_since`, `cursor`,
  `save_to` (według macierzy narzędzia) i pola własne oznaczone `standard`
- **`full`:** `standard` oraz pola `meta`, `budget_tokens`, `note` i pola własne oznaczone `full`

Pole spoza widocznego poziomu jest odrzucane komunikatem, który podaje poziom, na którym pole jest
dostępne. Opisy pól wspólnych mają najwyżej 80 znaków (`DCC_TOOLS_CORE_SCHEMA_COMPACT=1`). Przy
kolizji z polem własnym `format` (`danaco_web_fetch`) pole wspólne nazywa się `result_format`.

### Pola wspólne

Rdzeń dokłada do narzędzi własnych pola wspólne według macierzy `COMMON_MATRIX`
(`/danaco-nexus/danaco-config/danaco-mcp-programs-config/mcp_core.py`):

- **`verbosity`:** poziom `basic` · narzędzia: wszystkie narzędzia własne
- **`fields`:** poziom `standard` · narzędzia: `danaco_read`, `danaco_glob`, `danaco_grep`,
  `danaco_stat`, `danaco_shell`, `danaco_shell_job`, `danaco_web_fetch`, `danaco_task_get`,
  `danaco_task_list`, `danaco_report`
- **`format`:** poziom `standard` · narzędzia: wszystkie poza `danaco_write` i `danaco_edit`
- **`meta`:** poziom `full` · narzędzia: wszystkie narzędzia własne
- **`budget_tokens`:** poziom `full` · narzędzia: `danaco_read`, `danaco_glob`, `danaco_grep`,
  `danaco_shell`, `danaco_shell_job`, `danaco_web_fetch`, `danaco_notebook_edit`,
  `danaco_task_list`, `danaco_report`
- **`unchanged_since`:** poziom `standard` · narzędzia: `danaco_read`, `danaco_glob`, `danaco_grep`,
  `danaco_web_fetch`, `danaco_notebook_edit`, `danaco_task_get`, `danaco_task_list`, `danaco_stat`
- **`cursor`:** poziom `standard` · narzędzia: `danaco_glob`, `danaco_grep`, `danaco_shell_job`,
  `danaco_report`, `danaco_task_list`
- **`save_to`:** poziom `standard` · narzędzia: `danaco_glob`, `danaco_grep`, `danaco_read`,
  `danaco_notebook_edit`, `danaco_shell`, `danaco_shell_job`, `danaco_web_fetch`,
  `danaco_task_list`, `danaco_edit`, `danaco_report`
- **`note`:** poziom `full` · narzędzia: `danaco_write`, `danaco_edit`, `danaco_notebook_edit`,
  `danaco_shell`, `danaco_task_create`, `danaco_task_update`

Pełny zestaw pól każdego narzędzia podaje jego wykaz parametrów w rozdziale 4.

### Ujawnianie katalogu w trzech etapach

- **Etap 1:** instrukcja serwera z kategoriami i liczbą programów · limit: 500 znaków opisu na
  kategorię
- **Etap 2:** `danaco_programs_catalog` z `category` zwraca programy kategorii · limit: 250 znaków
  na program
- **Etap 3:** `danaco_programs_describe` zwraca kartę programu i skill · limit: 1500 znaków opisu;
  skill w całości do granicy wyniku

Opis serwera (instrukcja i opisy narzędzi) mieści się w 40000 znaków
(`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH`).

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
(`/danaco-nexus/danaco-config/danaco-mcp-programs-config/mcp_environment.py`;
`CLAUDE_CODE_MCP_ALLOWLIST_ENV=0` zostaje, filtr działa w serwerze), a polecenia
`danaco_programs_run` dziedziczą wyłącznie zestaw systemowy. Zmienne niosące poświadczenia (`TOKEN`,
`SECRET`, `PASSWORD`, `API_KEY`, `AUTH` w nazwie) nie przechodzą nigdy, w tym
`CLAUDE_CODE_MESSAGING_TOKEN`.

Wyjątek dotyczy rodziny zmiennych sterujących narzędzi własnych (`DCC_TOOLS_…`,
`DANACO_CODE_CLI_TOOLS_…`): fragment blokuje zmienną wyłącznie jako cały człon nazwy rozdzielony `_`
(`…_API_KEY`, `…_TOKEN`, `…_PASSWORD`); nazwy z liczbą mnogą (`DCC_TOOLS_CORE_BUDGET_TOKENS`)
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
- `danaco_programs_run` odmawia polecenia (wynik `type: blocked`), w którym któreś słowo (po odcięciu ścieżki) jest nazwą programu katalogu spoza przydziału; wrappery z `aliases` podlegają przydziałowi pozycji głównej; to kontrola komunikatu, a granicę stanowi ścieżka poleceń profilu.

### Filtr narzędzi konta

Głowa `DANACO_CODE_CLI_MAIN_AGENT_<OBSZAR>_TOOLS_FILTER_ENABLED=1` włącza listę
`DCC_MAIN_AGENT_<OBSZAR>_TOOLS_ALLOWED` (nazwy rozdzielone przecinkami; bez głowy lista nie
obowiązuje). Narzędzie spoza listy odmawia przy wywołaniu (kod `disabled`), a `tools/list` zostaje
pełny.

### Limity agentów

- **Na sesję:** `DCC_BACKGROUND_AGENTS_RUNNING_LIMIT` (`limit_jednoczesnych` z `agents.json`)
- **Łącznie na serwerze:** 1000 agentów pracujących we wszystkich sesjach i kontach (`TOTAL_LIMIT` w
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/agent_registry.py`); 1001. agent jest
  odrzucany także przy wznowieniu zakończonego agenta
- **Głębokość 1:** agent w tle nie uruchamia kolejnych agentów w tle (zmienna `DANACO_SUBAGENT=1`
  albo sesja zapisana w rejestrze jako agent)

Lista modeli w polu `model` pochodzi z konfiguracji agentów
(`/danaco-nexus/danaco-config/danaco-server-config/hooks/work-mode/agents.json` oraz zmienna konta
`DCC_BACKGROUND_AGENTS_ALLOWED_MODELS`); serwer przyjmuje nazwę krótką albo pełny identyfikator.

---

## 4. Struktura zawartości

Wykaz plików i katalogów `/danaco-nexus/danaco-config/danaco-mcp-programs-config`:

- `README.md` — ten opis · tworzy: danaco-official · trwały: tak
- `.importlinter` — kontrakt importów: moduły narzędzi nie importują się wzajemnie poza rdzeniem, a rdzeń nie importuje narzędzi (sprawdza go `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_import_contract.py`) · tworzy: danaco-official · trwały: tak
- `servers.tsv` — serwery MCP: nazwa i plik · tworzy: danaco-official · trwały: tak
- `danaco-programs-mcp.py` — serwer MCP programów i maszyn · tworzy: danaco-official · trwały: tak
- `danaco-programs.py` — wywołanie programów katalogu z wiersza poleceń · tworzy: danaco-official · trwały: tak
- `programs_run.py` — elementy narzędzia `run` wspólne dla serwerów katalogu programów: ucięcie i zapis wyjścia oraz konto na nexusie · tworzy: danaco-official · trwały: tak
- `assignment.py` — wczytanie i ocena przydziału programów, normalizacja nazw kategorii · tworzy: danaco-official · trwały: tak
- `mcp_environment.py` — lista dozwolona zmiennych środowiska serwerów MCP i poleceń `danaco_programs_run` · tworzy: danaco-official · trwały: tak
- `danaco-agents-mcp.py` — serwer MCP agentów w tle · tworzy: danaco-official · trwały: tak
- `danaco-agents.py` — wywołanie agentów w tle z wiersza poleceń · tworzy: danaco-official · trwały: tak
- `background_agents.py` — logika agentów w tle: stan, proces w tle (`runner`), wiadomości, wznowienie, widoki poleceń `/zespol-agenci-lista`, `/zespol-agenci-podglad`, `/zespol-agenci-napisz` i powiadomień · tworzy: danaco-official · trwały: tak
- `agent_registry.py` — rejestr agentów wszystkich sesji: pułap łączny, guard głębokości, dane podglądu (`publish` dla usługi `danaco-agents-preview`) · tworzy: danaco-official · trwały: tak
- `agent_display.py` — układ komunikatów o agentach (cel, zadanie, wiadomość, konto z limitem, liczniki); nie czyta tokenów kont · tworzy: danaco-official · trwały: tak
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
- `danaco-tasks-mcp.py` — serwer MCP zadań i raportu: `danaco_task_*`, `danaco_report` · tworzy: danaco-official · trwały: tak
- `tasks_store.py` — magazyn zadań: pola, zależności, historia, rewizje · tworzy: danaco-official · trwały: tak
- `tasks_views.py` — widoki zadań: list, summary, board, tree, tablica `tasks.md` · tworzy: danaco-official · trwały: tak
- `report_tool.py` — składanie raportu sesji z dziennika aktywności i zadań · tworzy: danaco-official · trwały: tak
- `mcp_core.py` — wspólny rdzeń serwerów MCP: protokół, argumenty, zapis nadwyżki wyniku, `ToolSpec`, koperta wyniku, ustawienia · tworzy: danaco-official · trwały: tak
- `mcp_guard.py` — ochrona ścieżek, maskowanie wyjścia i dziennik decyzji · tworzy: danaco-official · trwały: tak
- `cache.py` — `etag`, „bez zmian”, pamięć podręczna LRU, migawki kursora · tworzy: danaco-official · trwały: tak
- `activity.py` — digest po polsku i dziennik aktywności (`activity.jsonl`, `activity.md`) · tworzy: danaco-official · trwały: tak
- `results_output.py` — katalog wyników sesji i zapis `save_to` · tworzy: danaco-official · trwały: tak
<!-- nazwy-ok:start -->
- `deploy/` — kontrola rejestracji serwerów MCP względem profili kont; własny opis w `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/README.md` · tworzy: danaco-official · trwały: tak
- `tests/` — testy serwerów, rdzenia, guarda, kontraktu narzędzi, rejestru, wdrożenia i zgodności README; własny opis w `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/README.md` · tworzy: danaco-official · trwały: tak
<!-- nazwy-ok:end -->
- `__pycache__/` — pamięć podręczna bajtkodu Pythona, wyłączona z repozytorium · tworzy: Python · trwały: nie

### Wykaz narzędzi i parametrów

Wykaz parametrów 25 narzędzi jest generowany z odpowiedzi `tools/list` i porównywany z kodem testem
`/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_readme_contract.py` (rozdział
11). Każda pozycja zawiera po nazwie parametru, rozdzielone znakiem „ · ”: typ, pole „wymagany”,
pole „domyślna”, pole „poziom” i opis:

- **typ:** `enum` podaje dozwolone wartości, `…` zakres liczbowy, `≤N zn.` największą długość
  napisu, `≤N` największą liczbę elementów tablicy
- **domyślna:** `brak` oznacza brak wartości; wartość opisana słowami jest zachowaniem przy
  pominięciu pola
- **poziom:** `basic`, `standard`, `full` albo `wszystkie`

Regiony między znacznikami `<!-- generowane: parametry … -->` i `<!-- /generowane -->` odtwarza
polecenie z rozdziału 11; ręczna edycja regionu jest nadpisywana. Opis pola jest opisem z
`tools/list` z jedną normalizacją: zapisy wprowadzające przykład generator zastępuje zapisem
„przykład:” (lista `EDITORIAL_REPLACEMENTS` w pliku
`/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_readme_contract.py`).

### Serwer `danaco-programs-mcp`

Programy katalogu `/danaco-nexus/danaco-programs/catalog` są udostępniane modelom wyłącznie jako
narzędzia tego serwera. Na danaco-nexus serwer czyta katalog i liczy lokalnie. Na pozostałych
serwerach kopiuje katalog z nexusa, a `danaco_programs_run` wykonuje zadanie na nexusie przez
`ssh danaco-nexus` w katalogu
`/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>` (podkatalogi `input` i
`output`; w poleceniu `$INPUT_DIR` i `$OUTPUT_DIR`).

#### `danaco_programs_search`

Wyszukuje programy i skille katalogu według zadania, tematu albo nazwy; obejmuje wyłącznie programy
z przydziału profilu.

<!-- generowane: parametry danaco_programs_search -->
- **`query`:** `string ≤200 zn.` · wymagany: tak · domyślna: brak · poziom: wszystkie · Słowa
  kluczowe zadania, tematu albo nazwy po polsku lub angielsku.
- **`category`:**
  `enum 3d/ai/audio/code/danaco/data/devops/diagnostics/documents/graphics/images/mobile/security/tests/video/web`
  · wymagany: nie · domyślna: wszystkie kategorie przydziału profilu · poziom: wszystkie · Kategoria
  katalogu, do której należy zawęzić wynik.
- **`kind`:** `enum all/programs/skills` · wymagany: nie · domyślna: all · poziom: wszystkie ·
  Rodzaj wyników: wszystkie, tylko programy albo tylko skille.
- **`limit`:** `integer 1…60` · wymagany: nie · domyślna: 15 · poziom: wszystkie · Najwyższa liczba
  pozycji wyniku.
<!-- /generowane -->

#### `danaco_programs_catalog`

Bez pola `category` zwraca wykaz kategorii, z polem `category` wszystkie programy kategorii.

<!-- generowane: parametry danaco_programs_catalog -->
- **`category`:**
  `enum 3d/ai/audio/code/danaco/data/devops/diagnostics/documents/graphics/images/mobile/security/tests/video/web`
  · wymagany: nie · domyślna: brak; wtedy narzędzie zwraca wykaz kategorii · poziom: wszystkie ·
  Kategoria do otwarcia.
<!-- /generowane -->

#### `danaco_programs_describe`

Zwraca kartę programu i jego skill (`SKILL.md`).

<!-- generowane: parametry danaco_programs_describe -->
- **`name`:** `string ≤120 zn.` · wymagany: tak · domyślna: brak · poziom: wszystkie · Dokładna
  nazwa programu, wrappera albo skilla z wyniku wyszukiwania albo katalogu.
- **`include_skill`:** `boolean` · wymagany: nie · domyślna: true; wartość false wystarcza, gdy
  skill wspólny został odczytany w tej sesji · poziom: wszystkie · Czy dołączyć treść SKILL.md.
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
- **`structuredContent` przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1`:** pola `type`, `message`,
  `exitCode`, `durationMs`, `bytes`, `truncated`, `stdoutPath`, `stderrPath`, `resultsDir`, `files`,
  `job`; pole `type` ma wartość `success` (kod 0 i pobrane wyniki), `timeout` (kod 124), `blocked`
  (program spoza przydziału) albo `error` (pozostałe przypadki)

<!-- generowane: parametry danaco_programs_run -->
- **`command`:** `string ≤20000 zn.` · wymagany: tak · domyślna: brak · poziom: wszystkie ·
  Polecenie bash wykonywane w $OUTPUT_DIR; pliki wejściowe są w $INPUT_DIR.
- **`files`:** `array[string] ≤100` · wymagany: nie · domyślna: brak plików · poziom: wszystkie ·
  Ścieżki plików albo katalogów wysyłanych do $INPUT_DIR.
- **`results_dir`:** `string ≤4096 zn.` · wymagany: nie · domyślna: nexus-results/<zadanie> w
  bieżącym katalogu roboczym · poziom: wszystkie · Katalog, do którego wraca zawartość $OUTPUT_DIR.
- **`timeout_s`:** `integer 10…86400` · wymagany: nie · domyślna: 3600 · poziom: wszystkie · Limit
  czasu polecenia w sekundach.
- **`keep_job`:** `boolean` · wymagany: nie · domyślna: false · poziom: wszystkie · Czy zostawić
  katalog zadania na danaco-nexus po pobraniu wyników.
<!-- /generowane -->

#### `danaco_vm_catalog`

Bez pola `pool` zwraca wykaz maszyn wirtualnych, z polem `pool` szczegóły puli i skill maszyny.
Narzędzie nie podlega przydziałowi programów; pole `pool` przyjmuje też wspólną nazwę pul
`design-studio`.

<!-- generowane: parametry danaco_vm_catalog -->
- **`pool`:**
  `enum windows/android/linux/design-studio-graphics/design-studio-3d/design-studio-video/design-studio`
  · wymagany: nie · domyślna: brak; wtedy narzędzie zwraca wykaz wszystkich maszyn · poziom:
  wszystkie · Pula maszyn albo wspólna nazwa pul do szczegółowego opisu.
- **`include_skill`:** `boolean` · wymagany: nie · domyślna: true. Działa tylko z polem pool ·
  poziom: wszystkie · Czy dołączyć skill maszyny.
<!-- /generowane -->

### Serwer `danaco-agents-mcp`

Agent w tle to osobny proces Danaco Code CLI uruchamiany przez bramę API; konto modelu wybiera
brama.

#### `danaco_agent_start`

Uruchamia agenta w tle. Agent nie widzi rozmowy; `task` jest pełnym zleceniem.

<!-- generowane: parametry danaco_agent_start -->
- **`task`:** `string ≤100000 zn.` · wymagany: tak · domyślna: brak · poziom: wszystkie · Pełne
  zadanie: cel, zakres, zakazy, ścieżki bezwzględne i oczekiwany wynik.
- **`description`:** `string ≤120 zn.` · wymagany: nie · domyślna: początek zadania · poziom:
  wszystkie · Krótki opis celu do wykazu agentów.
- **`type`:** `enum ogolny/orkiestrator/planowanie/rozpoznanie/weryfikator/wykonawca` · wymagany:
  nie · domyślna: typ z roli, bez roli typ domyślny konta · poziom: wszystkie · Typ agenta i jego
  uprawnienia.
- **`role`:** `enum researcher/executor/controller/debugger` · wymagany: nie · domyślna: brak roli ·
  poziom: wszystkie · Rola w zespole z własnymi wartościami domyślnymi.
- **`model`:** `string ≤200 zn.` · wymagany: nie · domyślna: model domyślny konta albo typu ·
  poziom: wszystkie · Model agenta: nazwa krótka albo pełny identyfikator z listy dozwolonej
  (sonnet-5-5, opus-5-5, opus-4-8).
- **`effort`:** `enum low/medium/high/xhigh/max` · wymagany: nie · domyślna: wartość z roli albo
  profilu · poziom: wszystkie · Wysiłek modelu.
- **`directory`:** `string ≤4096 zn.` · wymagany: nie · domyślna: katalog tej sesji · poziom:
  wszystkie · Katalog roboczy agenta jako ścieżka bezwzględna.
- **`max_turns`:** `integer 0…1000` · wymagany: nie · domyślna: 0, czyli wartość z roli albo brak
  limitu · poziom: wszystkie · Limit tur jednego uruchomienia.
- **`budget_usd`:** `number 0…1000.0` · wymagany: nie · domyślna: 0, czyli wartość z roli · poziom:
  wszystkie · Budżet w USD łącznie ze wznowieniami; po przekroczeniu agent zostaje zatrzymany.
- **`write_scope`:** `array[string] ≤10` · wymagany: nie · domyślna: zakres z roli albo konta ·
  poziom: wszystkie · Jedyne katalogi zapisu agenta, rozłączne z zakresami pracujących agentów.
- **`worktree`:** `boolean` · wymagany: nie · domyślna: wartość z roli (executor: true) · poziom:
  wszystkie · Czy agent dostaje własny git worktree na osobnej gałęzi.
<!-- /generowane -->

#### `danaco_agent_result`

Zwraca stan i wynik agenta.

- **Stany:** `starting`, `working`, `ready`, `finished`, `error`, `stopped`
- **Wynik:** skracany do 40 wierszy i 4000 znaków; `full=true` zwraca najwyżej 10000 znaków; całość
  leży w `wynik.txt` w katalogu agenta
- **`structuredContent` przy `DCC_TOOLS_CORE_STRUCTURED_OUTPUT=1`:** pola `number`, `state`, `type`,
  `model`, `description`, `duration`, `costUsd`, `resultPath`, `message`

<!-- generowane: parametry danaco_agent_result -->
- **`number`:** `integer 1…` · wymagany: tak · domyślna: brak · poziom: wszystkie · Numer agenta w
  tej sesji z wyniku uruchomienia albo wykazu agentów.
- **`wait_s`:** `integer 0…1800` · wymagany: nie · domyślna: 0 · poziom: wszystkie · Najdłuższy czas
  oczekiwania na koniec bieżącej tury agenta w sekundach.
- **`full`:** `boolean` · wymagany: nie · domyślna: false, czyli wynik skrócony · poziom: wszystkie
  · Czy zwrócić wynik do granicy odpowiedzi narzędzia.
<!-- /generowane -->

#### `danaco_agent_send`

Przesyła wiadomość agentowi: działający dostaje ją przy najbliższym kroku, zakończony zostaje
wznowiony.

<!-- generowane: parametry danaco_agent_send -->
- **`number`:** `integer 1…` · wymagany: tak · domyślna: brak · poziom: wszystkie · Numer agenta w
  tej sesji z wyniku uruchomienia albo wykazu agentów.
- **`text`:** `string ≤50000 zn.` · wymagany: tak · domyślna: brak · poziom: wszystkie · Treść
  wiadomości dla agenta.
<!-- /generowane -->

#### `danaco_agent_stop`

Kończy proces agenta i zachowuje jego sesję do wznowienia.

<!-- generowane: parametry danaco_agent_stop -->
- **`number`:** `integer 1…` · wymagany: tak · domyślna: brak · poziom: wszystkie · Numer agenta w
  tej sesji z wyniku uruchomienia albo wykazu agentów.
<!-- /generowane -->

#### `danaco_agent_list`

Zwraca wykaz agentów uruchomionych przez tę sesję: numer, stan, cel, typ, model, czas, koszt i plik
wyniku.

<!-- generowane: parametry danaco_agent_list -->
- **`state`:** `enum all/working/finished/failed/stopped` · wymagany: nie · domyślna: all · poziom:
  wszystkie · Filtr stanu agentów.
<!-- /generowane -->

### Serwer `danaco-files-mcp`

Narzędzia plikowe z ochroną ścieżek (`mcp_guard.check_path`), odczytem rejestrowanym dla kontroli
zmian (`stale`) i zapisem atomowym. `danaco_read` obsługuje obrazy (blok `image` albo opis,
`DCC_TOOLS_FILES_READ_IMAGE_MODE`) i PDF (tekst albo obrazy stron).

#### `danaco_read`

Czyta plik tekstowy, obraz, PDF lub notatnik i zwraca treść; odczyt jest rejestrowany dla kontroli
zmian.

<!-- generowane: parametry danaco_read -->
- **`file_path`:** `string` · wymagany: nie · domyślna: brak; wymagana, gdy nie podano paths ·
  poziom: basic · Ścieżka bezwzględna pliku do odczytu.
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 1 · poziom: basic · Numer pierwszego
  wiersza (od 1).
- **`limit`:** `integer 1…` · wymagany: nie · domyślna: 2000 · poziom: basic · Liczba wierszy.
- **`pages`:** `string` · wymagany: nie · domyślna: pierwsze 20 stron · poziom: standard · Strony
  PDF, przykład: 3, 1-5 albo 2,5-7.
- **`ranges`:** `array[array]` · wymagany: nie · domyślna: brak · poziom: standard · Pary [od, do]
  numerów wierszy do odczytu.
- **`tail`:** `integer 1…` · wymagany: nie · domyślna: brak · poziom: standard · Liczba ostatnich
  wierszy.
- **`around`:** `object` · wymagany: nie · domyślna: brak · poziom: standard · Okolice trafień:
  {pattern: wyrażenie, context: liczba wierszy}.
- **`paths`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Dodatkowe pliki
  odczytywane w tym wywołaniu (do 20 łącznie).
- **`syntax`:** `enum outline` · wymagany: nie · domyślna: brak · poziom: standard · Wartość outline
  zwraca zarys pliku zamiast treści.
- **`symbol`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Nazwa funkcji lub
  klasy do odczytu, przykład: Klasa.metoda.
- **`header_only`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca tylko
  rozmiar, skrót, EOL i liczbę wierszy.
- **`numbers`:** `boolean` · wymagany: nie · domyślna: true · poziom: standard · Numeruje wiersze.
- **`max_chars`:** `integer 200…10000` · wymagany: nie · domyślna: 10000 · poziom: standard · Limit
  znaków odpowiedzi (do 10000).
- **`max_columns`:** `integer 20…` · wymagany: nie · domyślna: 4000 · poziom: full · Maksymalna
  długość wiersza.
- **`outline_first`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Duży plik
  bez zakresu zwraca zarys.
- **`json_path`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Ścieżka w JSON,
  przykład: a.b[0].c.
- **`json_depth`:** `integer 0…20` · wymagany: nie · domyślna: brak · poziom: standard · Głębokość
  podglądu JSON.
- **`diff_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Początek sha256
  poprzedniego odczytu albo last.
- **`known`:** `object` · wymagany: nie · domyślna: brak · poziom: standard · Znane skróty plików
  {ścieżka: początek sha256}.
- **`pdf_mode`:** `enum text/image` · wymagany: nie · domyślna: text · poziom: standard · Tryb PDF:
  text albo image.
- **`encoding`:** `string` · wymagany: nie · domyślna: wykrywane automatycznie · poziom: full ·
  Kodowanie pliku, przykład: cp1250.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony pułap
  tokenów odpowiedzi; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje odpowiedź bez treści.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
<!-- /generowane -->

#### `danaco_glob`

Wyszukuje pliki i katalogi po wzorcu glob i zwraca ścieżki posortowane (domyślnie od najnowszych).

<!-- generowane: parametry danaco_glob -->
- **`pattern`:** `string` · wymagany: tak · domyślna: brak · poziom: basic · Wzorzec glob, przykład:
  *.py albo ** dla podkatalogów.
- **`path`:** `string` · wymagany: nie · domyślna: bieżący katalog · poziom: basic · Katalog
  startowy.
- **`sort`:** `enum mtime/name/size` · wymagany: nie · domyślna: mtime · poziom: standard · Klucz
  sortowania.
- **`order`:** `enum asc/desc` · wymagany: nie · domyślna: desc dla mtime i size, asc dla name ·
  poziom: standard · Kierunek sortowania.
- **`limit`:** `integer 1…` · wymagany: nie · domyślna: 1000 · poziom: standard · Maksymalna liczba
  wpisów.
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba pominiętych
  wpisów.
- **`type`:** `enum f/d/l` · wymagany: nie · domyślna: f · poziom: standard · Typ wpisu: f plik, d
  katalog, l dowiązanie.
- **`max_depth`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Maksymalna
  głębokość (0 bez limitu).
- **`newer_than`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Tylko nowsze:
  data ISO, 2h, 7d lub plik wzorcowy.
- **`older_than`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Tylko starsze:
  data ISO, 2h, 7d lub plik wzorcowy.
- **`include_hidden`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Uwzględnia
  wpisy ukryte (z kropką).
- **`respect_gitignore`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Pomija
  pliki z .gitignore (tylko pliki).
- **`exclude`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Wzorce
  wykluczeń w stylu gitignore.
- **`count_only`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca samą
  liczbę wpisów.
- **`group_by`:** `enum dir/ext/none` · wymagany: nie · domyślna: brak · poziom: standard · Liczniki
  zamiast listy: dir, ext albo none (lista).
- **`group_depth`:** `integer 1…20` · wymagany: nie · domyślna: 1 · poziom: standard · Głębokość
  grupowania katalogów.
- **`columns`:** `array[string]` · wymagany: nie · domyślna: same ścieżki · poziom: standard ·
  Dodatkowe kolumny: size, mtime, mode, type, lines.
- **`path_style`:** `enum absolute/relative/factored` · wymagany: nie · domyślna: absolute · poziom:
  standard · Postać ścieżek.
- **`view`:** `enum list/tree` · wymagany: nie · domyślna: list · poziom: standard · Widok: list
  albo tree (drzewo z licznikami).
- **`exclude_preset`:** `array[string]` · wymagany: nie · domyślna: vcs · poziom: standard · Zestawy
  wykluczeń: vcs, deps, build, cache.
- **`min_size`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Najmniejszy rozmiar,
  przykład: 10k.
- **`max_size`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Największy rozmiar,
  przykład: 2M.
- **`name_regex`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Wyrażenie regularne
  nazwy pliku.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony pułap
  tokenów odpowiedzi; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje odpowiedź bez treści.
- **`cursor`:** `string` · wymagany: nie · domyślna: pierwsza strona · poziom: standard · Kursor
  następnej strony z poprzedniej odpowiedzi.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
<!-- /generowane -->

#### `danaco_grep`

Przeszukuje treść plików wyrażeniem regularnym (ripgrep) i zwraca pliki, liczby albo dopasowane
wiersze.

<!-- generowane: parametry danaco_grep -->
- **`pattern`:** `string` · wymagany: tak · domyślna: brak · poziom: basic · Wyrażenie regularne do
  znalezienia.
- **`path`:** `string` · wymagany: nie · domyślna: bieżący katalog · poziom: basic · Plik lub
  katalog do przeszukania.
- **`glob`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Filtr nazw plików,
  przykład: *.py.
- **`type`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Typ plików rg, przykład:
  py, js, md.
- **`output_mode`:** `enum content/files_with_matches/count` · wymagany: nie · domyślna:
  files_with_matches · poziom: basic · Postać wyniku.
- **`-A`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Wiersze kontekstu po
  trafieniu.
- **`-B`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Wiersze kontekstu przed
  trafieniem.
- **`-C`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Wiersze kontekstu wokół
  trafienia.
- **`-i`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Ignoruje wielkość liter.
- **`-n`:** `boolean` · wymagany: nie · domyślna: true · poziom: basic · Numeruje wiersze w
  output_mode=content.
- **`multiline`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Dopasowanie przez
  granice wierszy.
- **`head_limit`:** `integer 0…` · wymagany: nie · domyślna: 1000 · poziom: basic · Maksymalna
  liczba wierszy wyniku (0 bez limitu).
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Liczba pominiętych
  wierszy wyniku.
- **`fixed_strings`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Wzorzec jako
  tekst dosłowny.
- **`sort`:** `enum path/mtime` · wymagany: nie · domyślna: kolejność rg · poziom: standard ·
  Kolejność plików: path albo mtime.
- **`max_columns`:** `integer 20…` · wymagany: nie · domyślna: 500 · poziom: standard · Maksymalna
  długość wiersza wyniku.
- **`max_count_per_file`:** `integer 0…` · wymagany: nie · domyślna: bez limitu · poziom: standard ·
  Maksymalna liczba trafień w pliku.
- **`files_without_match`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca
  pliki bez trafień.
- **`adaptive`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Przy wielu
  trafieniach zwraca liczniki zamiast treści.
- **`count_by`:** `enum file/dir/ext` · wymagany: nie · domyślna: brak · poziom: standard · Liczniki
  grupowane: file, dir albo ext.
- **`dedupe_lines`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwija
  identyczne wiersze z liczbą wystąpień.
- **`only_matching`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Zwraca tylko
  dopasowane fragmenty.
- **`trim`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Usuwa białe znaki z
  początku i końca wierszy.
- **`enclosing`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Dodaje nazwę
  obejmującej funkcji lub klasy Pythona.
- **`replace`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Podgląd zamiany ($1
  grupy), bez zapisu.
- **`paths`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Lista plików do
  przeszukania zamiast path.
- **`threads`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Liczba wątków rg (0
  automatycznie).
- **`max_filesize`:** `string` · wymagany: nie · domyślna: 10M · poziom: full · Największy
  przeszukiwany plik, przykład: 10M.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony pułap
  tokenów odpowiedzi; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje odpowiedź bez treści.
- **`cursor`:** `string` · wymagany: nie · domyślna: pierwsza strona · poziom: standard · Kursor
  następnej strony z poprzedniej odpowiedzi.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
<!-- /generowane -->

#### `danaco_stat`

Zwraca metadane wielu ścieżek bez czytania treści: istnienie, typ, rozmiar, czas, skrót.

<!-- generowane: parametry danaco_stat -->
- **`paths`:** `array[string]` · wymagany: tak · domyślna: brak · poziom: basic · Ścieżki do
  sprawdzenia (do 200).
- **`columns`:** `array[string]` · wymagany: nie · domyślna: type, size, mtime · poziom: basic ·
  Kolumny wyniku.
- **`hash`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Dolicza sha256 plików.
- **`known`:** `object` · wymagany: nie · domyślna: brak · poziom: basic · Znane skróty {ścieżka:
  początek sha256}.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje odpowiedź bez treści.
<!-- /generowane -->

#### `danaco_write`

Zapisuje plik atomowo: tworzy, nadpisuje albo dopisuje treść na końcu lub na początku.

<!-- generowane: parametry danaco_write -->
- **`file_path`:** `string` · wymagany: tak · domyślna: brak · poziom: basic · Ścieżka pliku do
  zapisu; wymagane.
- **`content`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Treść do zapisania;
  alternatywa dla content_from.
- **`mode`:** `enum create/overwrite/append/prepend` · wymagany: nie · domyślna: overwrite · poziom:
  basic · Tryb zapisu: create, overwrite, append albo prepend.
- **`expect_sha256`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Oczekiwany skrót
  sha256 bieżącego pliku; niezgodny odrzuca zapis.
- **`mkdir_parents`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Utworzenie
  brakujących katalogów nadrzędnych.
- **`mode_octal`:** `string` · wymagany: nie · domyślna: prawa istniejącego pliku · poziom: basic ·
  Prawa pliku w zapisie ósemkowym, przykład: 0644.
- **`eol`:** `enum keep/lf/crlf` · wymagany: nie · domyślna: keep (styl istniejącego pliku) ·
  poziom: basic · Końce wierszy treści: keep, lf albo crlf.
- **`skip_if_identical`:** `boolean` · wymagany: nie · domyślna: true · poziom: standard ·
  Pominięcie zapisu, gdy treść jest identyczna z plikiem.
- **`content_from`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Ścieżka pliku,
  z którego pochodzi treść; alternatywa dla content.
- **`diff`:** `enum none/stat/unified` · wymagany: nie · domyślna: stat · poziom: standard · Diff w
  wyniku: none, stat albo unified.
- **`validate`:** `enum off/warn/reject` · wymagany: nie · domyślna: warn · poziom: standard ·
  Kontrola składni json, toml, xml i py: off, warn albo reject.
- **`dry_run`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Podgląd bez
  zapisu: diff, walidacja i rozmiar.
- **`encoding`:** `enum utf-8/base64/cp1250/iso-8859-2` · wymagany: nie · domyślna: kodowanie
  istniejącego pliku · poziom: full · Kodowanie treści: utf-8, base64, cp1250 albo iso-8859-2.
- **`backup`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Kopia nadpisywanego
  pliku w katalogu kopii.
- **`final_newline`:** `enum keep/add/strip` · wymagany: nie · domyślna: keep · poziom: full ·
  Końcowy znak nowej linii: keep, add albo strip.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Jedno zdanie po
  polsku: po co to wywołanie.
<!-- /generowane -->

#### `danaco_edit`

Edytuje plik: zamienia fragment, zastępuje zakres wierszy albo wstawia tekst; zapis atomowy.

<!-- generowane: parametry danaco_edit -->
- **`file_path`:** `string` · wymagany: tak · domyślna: brak · poziom: basic · Ścieżka pliku do
  edycji; wymagane.
- **`old_string`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Fragment do
  zastąpienia.
- **`new_string`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Tekst zastępczy;
  pusty napis usuwa fragment.
- **`replace_all`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Zamiana
  wszystkich dopasowań old_string.
- **`dry_run`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Podgląd diffu bez
  zapisu.
- **`expect_sha256`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Oczekiwany skrót
  sha256 bieżącego pliku; niezgodny odrzuca zmianę.
- **`occurrence`:** `integer 1…` · wymagany: nie · domyślna: brak · poziom: basic · Numer
  dopasowania do zamiany, od 1.
- **`regex`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Traktuje old_string
  jako wyrażenie regularne; new_string może zawierać grupy.
- **`expected_count`:** `integer 1…` · wymagany: nie · domyślna: brak · poziom: basic · Wymagana
  liczba dopasowań; inna liczba odrzuca zmianę.
- **`diff`:** `enum none/stat/unified` · wymagany: nie · domyślna: stat · poziom: standard · Diff w
  wyniku: none, stat albo unified.
- **`context_lines`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba
  wierszy kontekstu wokół zmiany w wyniku.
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
  Semantyka edits: sequential albo independent.
- **`whole_word`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Dopasowanie
  wyłącznie całych słów.
- **`backup`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Kopia pliku przed
  zmianą w katalogu kopii.
- **`edits`:** `array[object] ≤200` · wymagany: nie · domyślna: brak · poziom: basic · Lista zmian
  wykonywanych transakcyjnie: wszystkie albo żadna.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Jedno zdanie po
  polsku: po co to wywołanie.
<!-- /generowane -->

#### `danaco_notebook_edit`

Odczytuje i zmienia notebook Jupyter (nbformat 4): komórki, wyjścia, eksport; zapis atomowy.

<!-- generowane: parametry danaco_notebook_edit -->
- **`file_path`:** `string` · wymagany: tak · domyślna: brak · poziom: basic · Ścieżka notebooka
  .ipynb; wymagane.
- **`action`:** `enum read/replace/insert/delete/move/clear_outputs/normalize/export/copy/ops` ·
  wymagany: tak · domyślna: brak · poziom: basic · Operacja: read, replace, insert, delete, move,
  copy, clear_outputs, normalize, export albo ops.
- **`cell_id`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Identyfikator komórki.
- **`index`:** `integer 0…` · wymagany: nie · domyślna: brak · poziom: basic · Numer komórki od 0;
  dla insert pozycja nowej komórki.
- **`new_index`:** `integer 0…` · wymagany: nie · domyślna: brak (copy wstawia po oryginale) ·
  poziom: basic · Docelowa pozycja komórki dla move i copy.
- **`cell_type`:** `enum code/markdown/raw` · wymagany: nie · domyślna: code przy insert · poziom:
  basic · Typ komórki: code, markdown albo raw.
- **`source`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Nowa treść komórki.
- **`view`:** `enum full/outline` · wymagany: nie · domyślna: full · poziom: standard · Widok
  odczytu: full albo outline (zarys).
- **`index_range`:** `array[integer] ≤2` · wymagany: nie · domyślna: wszystkie · poziom: standard ·
  Zakres numerów komórek [od, do] w odczycie.
- **`cell_ids`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard ·
  Identyfikatory komórek do odczytu.
- **`outputs`:** `enum none/summary/text/full` · wymagany: nie · domyślna: summary · poziom:
  standard · Wyjścia w odczycie: none, summary, text albo full.
- **`find`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Tekst wyszukiwany w
  źródłach komórek przy odczycie.
- **`source_max_chars`:** `integer 0…` · wymagany: nie · domyślna: 2000 · poziom: standard · Limit
  znaków źródła komórki w odczycie; 0 bez limitu.
- **`ops`:** `array[object] ≤200` · wymagany: nie · domyślna: brak · poziom: standard · Operacje
  wykonywane w jednym zapisie, gdy action=ops.
- **`expect_sha256`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Oczekiwany
  skrót sha256 pliku; niezgodny odrzuca zmianę.
- **`export_format`:** `enum py/md` · wymagany: nie · domyślna: py · poziom: standard · Format
  eksportu: py albo md.
- **`syntax_check`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Kontrola składni
  zmienionych komórek code.
- **`dry_run`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Podgląd zmiany bez
  zapisu.
- **`backup`:** `boolean` · wymagany: nie · domyślna: false · poziom: full · Kopia notebooka przed
  zmianą w katalogu kopii.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony pułap
  tokenów odpowiedzi; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje odpowiedź bez treści.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Jedno zdanie po
  polsku: po co to wywołanie.
<!-- /generowane -->

### Serwer `danaco-shell-mcp`

Powłoka bash na hoście sesji: na pierwszym planie z limitem czasu albo w tle. Zadania w tle
obsługuje `danaco_shell_job`. Wynik zadania w tle zaczyna się wierszem `JOB job-N`.

#### `danaco_shell`

Wykonuje polecenie bash na hoście sesji.

<!-- generowane: parametry danaco_shell -->
- **`command`:** `string ≤100000 zn.` · wymagany: tak · domyślna: brak · poziom: basic · Polecenie
  bash do wykonania.
- **`cwd`:** `string` · wymagany: nie · domyślna: katalog zapamiętany z poprzedniego wywołania ·
  poziom: basic · Katalog roboczy tego wywołania.
- **`timeout_s`:** `integer 1…86400` · wymagany: nie · domyślna: 120 (w tle bez limitu) · poziom:
  basic · Limit czasu w sekundach; po przekroczeniu kod 124.
- **`background`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Czy uruchomić w
  tle i od razu zwrócić jobId.
- **`stdin`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Tekst przekazany
  poleceniu na standardowe wejście.
- **`env`:** `object` · wymagany: nie · domyślna: brak · poziom: basic · Dodatkowe zmienne
  środowiska, tylko z listy dozwolonej (bez poświadczeń).
- **`max_output_chars`:** `integer 0…10000` · wymagany: nie · domyślna: 4000 · poziom: basic ·
  Najwyższa liczba znaków wyjścia w odpowiedzi (głowa i ogon).
- **`tail`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Czy pokazać tylko koniec
  wyjścia.
- **`merge_stderr`:** `boolean` · wymagany: nie · domyślna: false · poziom: basic · Czy zapisać
  stderr razem ze stdout w kolejności zdarzeń.
- **`description`:** `string ≤200 zn.` · wymagany: nie · domyślna: brak · poziom: basic · Krótki
  opis polecenia; służy za etykietę zadania.
- **`output`:** `enum auto/head_tail/head/tail/stderr/errors/summary/none` · wymagany: nie ·
  domyślna: auto · poziom: standard · Tryb wyjścia: auto, head_tail, head, tail, stderr, errors,
  summary albo none.
- **`output_filter`:** `string ≤500 zn.` · wymagany: nie · domyślna: brak · poziom: standard ·
  Wyrażenie regularne; w odpowiedzi tylko pasujące wiersze.
- **`filter_context`:** `integer 0…20` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba
  wierszy kontekstu wokół trafień output_filter.
- **`dedupe_lines`:** `boolean` · wymagany: nie · domyślna: true · poziom: standard · Czy zwijać
  kolejne identyczne wiersze do postaci wiersz (×N).
- **`quiet_on_success`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Czy przy
  kodzie 0 zwrócić tylko wiersz OK bez wyjścia.
- **`label`:** `string ≤80 zn.` · wymagany: nie · domyślna: opis · poziom: standard · Etykieta
  zadania widoczna na liście i w dzienniku.
- **`stdin_file`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Plik przekazany
  poleceniu na standardowe wejście.
- **`max_mem_mb`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Limit pamięci
  wirtualnej polecenia w MB; 0 to brak.
- **`max_cpu_s`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Limit czasu procesora
  polecenia w sekundach; 0 to brak.
- **`nice`:** `integer 0…19` · wymagany: nie · domyślna: 0 · poziom: full · Obniżenie priorytetu
  polecenia (nice) od 0 do 19.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony pułap
  tokenów odpowiedzi; 0 wyłącza.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Jedno zdanie po
  polsku: po co to wywołanie.
<!-- /generowane -->

#### `danaco_shell_job`

Obsługuje zadania w tle uruchomione przez `danaco_shell`: stan, wyjście przyrostowe, zatrzymanie,
ponowienie i sprzątanie.

<!-- generowane: parametry danaco_shell_job -->
- **`action`:** `enum status/output/stop/list/rerun/purge` · wymagany: tak · domyślna: brak ·
  poziom: basic · Operacja: status, output, stop, list, rerun albo purge.
- **`job_id`:** `string` · wymagany: nie · domyślna: ostatnie zadanie w tle · poziom: basic ·
  Identyfikator zadania (job-N).
- **`since`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Bajt, od którego czytać
  oba strumienie; przyrostowo służy cursor.
- **`wait_s`:** `integer 0…120` · wymagany: nie · domyślna: 0, a z wait_for lub until 120 · poziom:
  basic · Sekundy oczekiwania na zdarzenie, z sufitem 120.
- **`max_output_chars`:** `integer 0…10000` · wymagany: nie · domyślna: 4000 · poziom: basic ·
  Najwyższa liczba znaków wyjścia w odpowiedzi.
- **`wait_for`:** `string ≤500 zn.` · wymagany: nie · domyślna: brak · poziom: standard · Wyrażenie
  regularne; czeka na wiersz pasujący od cursor lub since i zwraca pasujące.
- **`until`:** `enum exit/output/any` · wymagany: nie · domyślna: any (status czeka na koniec
  zadania) · poziom: standard · Na co czekać: exit, output albo any.
- **`output`:** `enum auto/head_tail/head/tail/stderr/errors/summary/none` · wymagany: nie ·
  domyślna: auto · poziom: standard · Tryb wyjścia: auto, head_tail, head, tail, stderr, errors,
  summary albo none.
- **`output_filter`:** `string ≤500 zn.` · wymagany: nie · domyślna: brak · poziom: standard ·
  Wyrażenie regularne; w odpowiedzi tylko pasujące wiersze.
- **`filter_context`:** `integer 0…20` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba
  wierszy kontekstu wokół trafień filtra.
- **`dedupe_lines`:** `boolean` · wymagany: nie · domyślna: true · poziom: standard · Czy zwijać
  kolejne identyczne wiersze do postaci wiersz (×N).
- **`signal`:** `enum TERM/INT/HUP/KILL` · wymagany: nie · domyślna: TERM · poziom: standard ·
  Sygnał dla akcji stop: TERM, INT, HUP albo KILL.
- **`grace_s`:** `number 0…60` · wymagany: nie · domyślna: 5 · poziom: standard · Sekundy zwłoki
  przed wysłaniem KILL przy stop.
- **`older_than_s`:** `integer 0…` · wymagany: nie · domyślna: 0 (wszystkie zakończone) · poziom:
  full · Dla purge: usuwa zakończone zadania starsze niż tyle sekund.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony pułap
  tokenów odpowiedzi; 0 wyłącza.
- **`cursor`:** `string` · wymagany: nie · domyślna: pierwsza strona · poziom: standard · Kursor
  następnej strony z poprzedniej odpowiedzi.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
<!-- /generowane -->

### Serwer `danaco-web-mcp`

Pobieranie stron i danych spod adresów http i https z kontrolą adresów (kod `ssrf_blocked`),
pamięcią podręczną i konwersją do markdown.

#### `danaco_web_fetch`

Pobiera stronę lub dane spod adresu http/https i zwraca treść jako markdown, tekst, nagłówki HTTP,
odnośniki albo metadane.

<!-- generowane: parametry danaco_web_fetch -->
- **`url`:** `string` · wymagany: tak · domyślna: brak · poziom: basic · Adres http lub https do
  pobrania.
- **`method`:** `enum GET/HEAD` · wymagany: nie · domyślna: GET · poziom: basic · Metoda żądania.
- **`result_format`:** `enum markdown/text/raw/headers/links/headings/meta` · wymagany: nie ·
  domyślna: markdown · poziom: basic · Postać wyniku, przykład: text albo meta.
- **`main_only`:** `boolean` · wymagany: nie · domyślna: true · poziom: basic · Tylko treść główna
  bez nawigacji, stopek i skryptów.
- **`links`:** `enum inline/list/none` · wymagany: nie · domyślna: inline · poziom: standard ·
  Odnośniki w treści: w tekście, jako przypisy albo usunięte.
- **`images`:** `enum drop/alt` · wymagany: nie · domyślna: alt · poziom: standard · Obrazy:
  pominięte albo jako tekst alternatywny.
- **`section`:** `string` · wymagany: nie · domyślna: cała strona · poziom: standard · Tekst
  nagłówka sekcji do zwrócenia; reszta strony jest pomijana.
- **`find`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Wyrażenie regularne;
  wynik zawiera tylko pasujące akapity z kontekstem.
- **`find_context`:** `integer 0…10` · wymagany: nie · domyślna: 1 · poziom: standard · Liczba
  akapitów kontekstu wokół trafienia find.
- **`json_path`:** `string` · wymagany: nie · domyślna: cała odpowiedź · poziom: standard · Wycinek
  odpowiedzi JSON, przykład: items[0].name albo data[*].id.
- **`outline_first`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Dla długiej
  strony zwraca zarys z nagłówkami zamiast treści.
- **`max_bytes`:** `integer 200…9700` · wymagany: nie · domyślna: 9500 · poziom: basic · Największy
  fragment wyniku w bajtach UTF-8; resztę czyta się przez offset.
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: basic · Początek fragmentu
  wyniku w bajtach UTF-8.
- **`timeout_s`:** `number 1…300` · wymagany: nie · domyślna: 30 · poziom: basic · Limit czasu
  pobrania w sekundach.
- **`follow_redirects`:** `boolean` · wymagany: nie · domyślna: true · poziom: basic · Podążanie za
  przekierowaniami z ponowną kontrolą hosta.
- **`cache`:** `enum use/revalidate/bypass/only` · wymagany: nie · domyślna: use · poziom: standard
  · Pamięć podręczna: use, revalidate (zawsze warunkowe GET), bypass albo only.
- **`retries`:** `integer 0…5` · wymagany: nie · domyślna: 1 · poziom: standard · Liczba powtórzeń
  po błędzie sieci, 429 i 5xx.
- **`links_filter`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Wyrażenie
  regularne zawężające odnośniki przy result_format=links.
- **`same_host`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Przy
  result_format=links tylko odnośniki do tego samego hosta.
- **`charset`:** `string` · wymagany: nie · domyślna: wykrywane · poziom: full · Wymuszone kodowanie
  znaków odpowiedzi, przykład: iso-8859-2.
- **`headers`:** `object` · wymagany: nie · domyślna: brak · poziom: standard · Dodatkowe nagłówki
  żądania z listy dozwolonej (Accept, Accept-Language, Referer...).
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony pułap
  tokenów odpowiedzi; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje odpowiedź bez treści.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
<!-- /generowane -->

### Serwer `danaco-tasks-mcp`

Zadania sesji (magazyn JSON w katalogu `DCC_TOOLS_TASKS_DIR`, tablica `tasks.md` w katalogu wyników)
i raport sesji. Nazwy pól wejścia zadań są zgodne z wbudowanymi narzędziami zadań Code CLI
(tworzenie, odczyt, lista i aktualizacja zadania).

#### `danaco_task_create`

Tworzy zadanie albo wsad zadań (pole `tasks`) na liście sesji z zależnościami, priorytetem, tagami i
wykonawcą. Wsad jest atomowy: błąd w jednym zadaniu nie tworzy żadnego; zależność tworząca cykl jest
odrzucana.

<!-- generowane: parametry danaco_task_create -->
- **`subject`:** `string ≤300 zn.` · wymagany: nie · domyślna: brak (wtedy wymagane jest pole tasks)
  · poziom: basic · Temat zadania w trybie pojedynczym.
- **`description`:** `string ≤20000 zn.` · wymagany: nie · domyślna: brak · poziom: basic · Opis
  zadania: zakres i kryterium wykonania.
- **`activeForm`:** `string ≤400 zn.` · wymagany: nie · domyślna: brak · poziom: basic · Forma
  czynna do paska postępu, przykład: Piszę testy.
- **`status`:** `enum pending/in_progress/completed/blocked/cancelled` · wymagany: nie · domyślna:
  pending · poziom: basic · Stan początkowy zadania.
- **`priority`:** `enum low/normal/high/urgent` · wymagany: nie · domyślna: normal · poziom: basic ·
  Priorytet: low, normal, high albo urgent.
- **`tags`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Tagi zadania,
  najwyżej 20 (litery, cyfry, . : / # + @ -).
- **`blockedBy`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Numery zadań,
  na które to zadanie czeka.
- **`blocks`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Numery zadań,
  które czekają na to zadanie.
- **`owner`:** `string ≤80 zn.` · wymagany: nie · domyślna: brak · poziom: basic · <!-- nazwy-ok -->
  Osoba odpowiedzialna za zadanie: numer agenta albo nazwa; pusty napis zdejmuje
  przypisanie.
- **`metadata`:** `object` · wymagany: nie · domyślna: brak · poziom: basic · Dane dodatkowe do 8192
  znaków; w zmianie null usuwa klucz.
- **`ref`:** `string ≤31 zn.` · wymagany: nie · domyślna: brak · poziom: standard · Lokalna nazwa
  zadania we wsadzie, zaczyna się literą.
- **`tasks`:** `array[object] ≤200` · wymagany: nie · domyślna: brak · poziom: standard · Wsad zadań
  z polami jak w trybie pojedynczym.
- **`dedupe`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Czy zwrócić
  istniejące otwarte zadanie o tym samym temacie.
- **`done_when`:** `string ≤400 zn.` · wymagany: nie · domyślna: brak · poziom: standard · Kryterium
  ukończenia widoczne w karcie zadania.
- **`due`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Termin w postaci
  RRRR-MM-DD albo RRRR-MM-DDTGG:MM.
- **`estimate_min`:** `integer 0…` · wymagany: nie · domyślna: brak · poziom: standard · Szacunek
  pracy w minutach.
- **`parent_id`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Numer zadania
  nadrzędnego (widok tree).
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Jedno zdanie po
  polsku: po co to wywołanie.
<!-- /generowane -->

#### `danaco_task_get`

Zwraca kartę zadania: pola, opis, blokady i ostatnie wpisy historii zmian.

<!-- generowane: parametry danaco_task_get -->
- **`taskId`:** `string` · wymagany: tak · domyślna: brak · poziom: basic · Numer zadania.
- **`ids`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Dodatkowe numery
  zadań w tym samym wywołaniu.
- **`history`:** `enum none/last/full` · wymagany: nie · domyślna: last · poziom: standard · Zakres
  historii: none, last albo full.
- **`since_rev`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Zwraca wpisy
  historii nowsze niż ta rewizja.
- **`with_blockers`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Czy dopisać
  stan zadań blokujących.
- **`description_max_chars`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Ucina
  opis do tylu znaków; 0 nie ucina.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje odpowiedź bez treści.
<!-- /generowane -->

#### `danaco_task_list`

Wypisuje zadania sesji z filtrami oraz widokami list, summary, board i tree.

<!-- generowane: parametry danaco_task_list -->
- **`status`:** `enum pending/in_progress/completed/blocked/cancelled/open/all` · wymagany: nie ·
  domyślna: all · poziom: basic · Filtr statusu; open to pending, in_progress i blocked.
- **`owner`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Filtr <!-- nazwy-ok -->
  przypisania: numer agenta albo nazwa.
- **`tag`:** `string` · wymagany: nie · domyślna: brak · poziom: basic · Filtr tagu.
- **`view`:** `enum list/summary/board/tree` · wymagany: nie · domyślna: list · poziom: standard ·
  Widok: list, summary, board albo tree.
- **`ready`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Czy tylko zadania
  pending bez niezakończonych blokad.
- **`include_done`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Czy pokazać
  także dawno zakończone zadania.
- **`sort`:** `enum priority/updated/created/id` · wymagany: nie · domyślna: id · poziom: standard ·
  Sortowanie: priority, updated, created albo id.
- **`order`:** `enum asc/desc` · wymagany: nie · domyślna: asc · poziom: standard · Kierunek
  sortowania.
- **`group_by`:** `enum status/owner/tag/priority` · wymagany: nie · domyślna: <!-- nazwy-ok -->
  brak · poziom: standard · Grupowanie widoku list.
- **`search`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Fragment tematu,
  opisu albo tagu.
- **`overdue`:** `boolean` · wymagany: nie · domyślna: false · poziom: standard · Czy tylko otwarte
  zadania po terminie.
- **`changed_since`:** `integer 0…` · wymagany: nie · domyślna: brak · poziom: standard · Tylko
  zadania zmienione po tej rewizji magazynu.
- **`limit`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Rozmiar strony widoku
  list; 0 oznacza całość.
- **`offset`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: standard · Liczba pominiętych
  zadań widoku list.
- **`parent_id`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Tylko dzieci tego
  zadania.
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony pułap
  tokenów odpowiedzi; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje odpowiedź bez treści.
- **`cursor`:** `string` · wymagany: nie · domyślna: pierwsza strona · poziom: standard · Kursor
  następnej strony z poprzedniej odpowiedzi.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
<!-- /generowane -->

#### `danaco_task_update`

Zmienia status, pola i zależności jednego lub wielu zadań albo usuwa zadanie (`status=deleted`).
Pole pominięte w wywołaniu nie zmienia wartości zadania. Wartości po etykiecie „domyślna” pól
`priority` i `description` są treścią opisu pola w `tools/list`, a nie wartością przypisywaną przy
pominięciu.

<!-- generowane: parametry danaco_task_update -->
- **`taskId`:** `string` · wymagany: tak · domyślna: brak · poziom: basic · Numer zmienianego
  zadania.
- **`ids`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Dodatkowe numery
  zadań zmienianych tak samo.
- **`status`:** `enum pending/in_progress/completed/blocked/cancelled/deleted` · wymagany: nie ·
  domyślna: bez zmiany · poziom: basic · Nowy status; deleted usuwa zadanie.
- **`subject`:** `string ≤300 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: basic · Nowy
  temat.
- **`description`:** `string ≤20000 zn.` · wymagany: nie · domyślna: brak · poziom: basic · Opis
  zadania: zakres i kryterium wykonania.
- **`activeForm`:** `string ≤400 zn.` · wymagany: nie · domyślna: brak · poziom: basic · Forma
  czynna do paska postępu, przykład: Piszę testy.
- **`priority`:** `enum low/normal/high/urgent` · wymagany: nie · domyślna: bez zmiany · poziom:
  standard · Priorytet: low, normal, high albo urgent.
- **`owner`:** `string ≤80 zn.` · wymagany: nie · domyślna: brak · poziom: basic · <!-- nazwy-ok -->
  Osoba odpowiedzialna za zadanie: numer agenta albo nazwa; pusty napis zdejmuje
  przypisanie.
- **`metadata`:** `object` · wymagany: nie · domyślna: brak · poziom: basic · Dane dodatkowe do 8192
  znaków; w zmianie null usuwa klucz.
- **`tags`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Tagi zadania,
  najwyżej 20 (litery, cyfry, . : / # + @ -).
- **`add_tags`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Tagi do
  dopisania.
- **`remove_tags`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Tagi do
  usunięcia.
- **`addBlockedBy`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Numery
  zadań, na które zadanie ma czekać.
- **`removeBlockedBy`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard ·
  Numery blokad do zdjęcia.
- **`addBlocks`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: basic · Numery zadań,
  które mają czekać na to zadanie.
- **`removeBlocks`:** `array[string]` · wymagany: nie · domyślna: brak · poziom: standard · Numery
  zadań, które przestają czekać na to zadanie.
- **`comment`:** `string ≤400 zn.` · wymagany: nie · domyślna: brak · poziom: standard ·
  Uzasadnienie zmiany do historii zadania.
- **`done_summary`:** `string ≤300 zn.` · wymagany: nie · domyślna: brak · poziom: standard ·
  Podsumowanie ukończenia do 300 znaków.
- **`expect_rev`:** `integer 0…` · wymagany: nie · domyślna: brak · poziom: standard · Oczekiwana
  rewizja zadania; inna odrzuca zmianę.
- **`done_when`:** `string ≤400 zn.` · wymagany: nie · domyślna: brak · poziom: full · Kryterium
  ukończenia widoczne w karcie zadania.
- **`due`:** `string` · wymagany: nie · domyślna: brak · poziom: full · Termin w postaci RRRR-MM-DD
  albo RRRR-MM-DDTGG:MM.
- **`estimate_min`:** `integer 0…` · wymagany: nie · domyślna: brak · poziom: full · Szacunek pracy
  w minutach.
- **`parent_id`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Numer zadania
  nadrzędnego (widok tree).
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`note`:** `string ≤160 zn.` · wymagany: nie · domyślna: brak · poziom: full · Jedno zdanie po
  polsku: po co to wywołanie.
<!-- /generowane -->

#### `danaco_report`

Składa raport sesji (wykonane, problemy, decyzje, następne) z dziennika aktywności i zadań bez
udziału modelu. Wpisy ręczne i nagłówek raportu leżą w podkatalogu `reports/` katalogu wyników
sesji.

<!-- generowane: parametry danaco_report -->
- **`action`:** `enum add/show/render/stats/config` · wymagany: tak · domyślna: brak · poziom: basic
  · Operacja raportu.
- **`title`:** `string ≤120 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: standard · Tytuł
  raportu zapisywany przy add.
- **`summary`:** `string ≤600 zn.` · wymagany: nie · domyślna: bez zmiany · poziom: standard ·
  Streszczenie raportu do 600 znaków zapisywane przy add.
- **`items`:** `array[object] ≤50` · wymagany: nie · domyślna: brak · poziom: basic · Wpisy dla add:
  kind (done, problem, decision, next), text i opcjonalnie ref.
- **`scope`:** `enum session/today/all` · wymagany: nie · domyślna: session · poziom: standard ·
  Zakres danych: session, today albo all.
- **`since`:** `string` · wymagany: nie · domyślna: bez granicy · poziom: standard · Dolna granica
  czasu UTC (RRRR-MM-DD lub RRRR-MM-DDTGG:MM:SSZ).
- **`verbosity`:** `enum quiet/normal/verbose` · wymagany: nie · domyślna: normal · poziom: basic ·
  Szczegółowość wyniku: quiet, normal albo verbose.
- **`fields`:** `array[string]` · wymagany: nie · domyślna: wszystkie · poziom: standard · Nazwy pól
  wyniku do zwrócenia; reszta pomijana.
- **`format`:** `enum text/json/markdown/compact` · wymagany: nie · domyślna: text · poziom:
  standard · Postać tekstu wyniku: text, json, markdown albo compact.
- **`meta`:** `enum none/min/full` · wymagany: nie · domyślna: min · poziom: full · Zakres bloku
  meta w danych strukturalnych.
- **`budget_tokens`:** `integer 0…` · wymagany: nie · domyślna: 0 · poziom: full · Przybliżony pułap
  tokenów odpowiedzi; 0 wyłącza.
- **`unchanged_since`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Etag
  poprzedniego wyniku; zgodny daje odpowiedź bez treści.
- **`save_to`:** `string` · wymagany: nie · domyślna: brak · poziom: standard · Plik zapisu wyniku;
  w odpowiedzi tylko ścieżka i podgląd.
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
- zapis zdarzenia do dziennika aktywności i koperty do `structured.jsonl`.

### Formaty wyniku

Tekst wyniku narzędzi własnych składa rdzeń (`render_text`); zawiera wyłącznie treść istotną, bez
powtórzeń wejścia, ozdobników i metadanych technicznych.

- **`OK <wynik>`:** potwierdzenie sukcesu; przykłady: `OK 3` (numer zadania), `OK purge 2`,
  `OK <czas> <liczba>L` (powłoka); przy `verbosity=quiet` jedyna treść
- **`ERR <kod>: <komunikat>`:** błąd narzędzia; `<kod>` pochodzi z zamkniętej listy kodów błędów
  (rozdział 10); komunikat ma najwyżej 400 znaków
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

Odpowiedź z błędem lub z wynikiem niosącym kod wyjścia różny od zera (`danaco_shell`) ma
`isError: true`.

### Próg wyniku i zapis nadwyżki

Code CLI odrzuca wynik dłuższy niż limit `MAX_MCP_OUTPUT_TOKENS`; rdzeń sam zapisuje nadwyżkę do
pliku. Próg w znakach = `MAX_MCP_OUTPUT_TOKENS` (bez zmiennej 25000) ×
`DCC_TOOLS_CORE_CHARS_PER_TOKEN` (2,0) × (100 − `DCC_TOOLS_CORE_RESULT_MARGIN_PCT`)/100 (20), nie
więcej niż `DCC_TOOLS_CORE_RESULT_MAX_CHARS` (10000) i nie mniej niż 500; dla
`MAX_MCP_OUTPUT_TOKENS=4000` próg wynosi 6400 znaków. Wynik `danaco_programs_run` zwraca stdout i
stderr po najwyżej 4000 znaków. Plik z nadwyżką ma prawa 0600 i jest usuwany po 2 dobach; komunikat
o ucięciu podaje nazwę narzędzia odczytu z `DCC_TOOLS_CORE_READ_TOOL` (domyślnie
`mcp__danaco-files-mcp__danaco_read`).

### Katalog wyników

Zmienna `DCC_TOOLS_CORE_RESULTS_DIR` (domyślnie `$TMPDIR/danaco-tools/activity`) wskazuje katalog
wyników czytany przez Danaco Official. Dla każdej sesji powstaje w nim katalog `<sesja>/` (znaki
spoza `A-Za-z0-9._-` zastępuje `_`; sesja bez identyfikatora: `bez-sesji`) o układzie:

```
<sesja>/
├── activity.jsonl
├── activity.md
├── structured.jsonl
├── tasks.md
├── reports/
│   ├── items.jsonl
│   └── meta.json
└── files/
```

- **`activity.jsonl`:** jedno zdarzenie JSON na wywołanie narzędzia (do 1000 bajtów na wiersz)
- **`activity.md`:** te same zdarzenia jako wiersze czytelne
  `<HH:MM:SS>Z <STATUS:10> <narzędzie:13> <cel> — <digest> [<czas>]` (do 200 znaków) i najwyżej
  `DCC_TOOLS_CORE_ACTIVITY_VIEW_DETAIL_LINES` wierszy `  > przyczyna` dla stanów `error`, `denied`,
  `limit`, `exited`
- **`structured.jsonl`:** pełna koperta wyniku na wywołanie: `request_id` JSON-RPC, `tool`,
  `session`, `status`, `seq` wiersza dziennika, `data`; poświadczenia zamaskowane, napisy przycięte
  do 4000 znaków; plik nie powstaje przy `DCC_TOOLS_CORE_ACTIVITY_LEVEL=off` ani
  `DANACO_CODE_CLI_TOOLS_CORE_ENABLED=0`
- **`tasks.md`:** tablica zadań sesji (zapisywana przy `DCC_TOOLS_TASKS_BOARD_SYNC=1`)
- **`reports/`:** wpisy ręczne (`items.jsonl`) i nagłówek (`meta.json`) raportu sesji
- **`files/`:** pliki zapisane przez pole `save_to` ze ścieżką względną

Pole `save_to`: ścieżka względna wskazuje plik w `files/` (po rozwiązaniu nie może z niego wyjść,
także przez dowiązanie); ścieżka bezwzględna jest dozwolona wyłącznie w korzeniach z
`DCC_TOOLS_CORE_SAVE_TO_ROOTS` i w katalogu wyników; każda ścieżka przechodzi
`mcp_guard.check_path`. Plik ma prawa 0660 (katalogi 0770) i jest tworzony atomowo; kolizja nazwy
daje sufiks `-2`, `-3` (z `DCC_TOOLS_CORE_SAVE_TO_OVERWRITE=1` plik jest nadpisywany). Odpowiedź
podaje `saved_to`, rozmiar, skrót i pierwsze `DCC_TOOLS_CORE_SAVE_PREVIEW_LINES` wierszy podglądu.

### Pola zdarzenia dziennika aktywności

Pole `status` zdarzenia w `activity.jsonl` opisuje rozdział 7. Pozostałe pola zdarzenia: `v`, `seq`,
`ts`, `session`, `agent`, `tool`, `kind` (`read`, `write`, `exec`, `net`, `task`, `report`),
`phase`, `target`, `digest`, `elapsed_ms`, `ref`, `corr`, `parent`, `note`, `detail`, `exit_code`;
pola puste są pomijane.

### Rejestr agentów i dane podglądu

Rejestr agentów leży w `/<serwer>/danaco-cache/system/background-agents/` (katalog 1777 zakłada wpis
tmpfiles): jeden plik `<konto>.<sesja>.<numer>.json` na agenta (stan, cel, zużycie,
`parent_session`, rola `background`; bez treści zadania i bez tokenów), plik `.lock` (rezerwacja
miejsca w pułapie łącznym) i `preview.json`.

Dane podglądu dla aplikacji desktop zapisuje plik `preview.json` (0640, grupa `danaco-official`),
wyłącznie usługa `danaco-agents-preview`
(`python3 /danaco-nexus/danaco-config/danaco-mcp-programs-config/agent_registry.py publish`,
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
  (katalog guardów z `DCC_TOOLS_CORE_GUARDS_DIR`, repozytorium obok albo
  `/danaco-nexus/danaco-config/danaco-server-config/guards`), uzupełnionego o
  `DCC_TOOLS_FILES_PATHS_PROTECTED` (dwukropki) i katalogi `.gnupg`. Bez `secrets_guard` działa
  lista awaryjna (`.sekrety`, `.ssh`, `.gnupg`), a `mcp_guard.status()` i pierwszy wpis dziennika
  (`guard_source`) to zgłaszają. Ścieżka jest rozwiązywana (`~`, względna wobec katalogu roboczego,
  `..`, `realpath`) i sprawdzana w postaci leksykalnej oraz rozwiązanej.
- **Maskowanie poświadczeń:** `mask()` zastępuje bloki kluczy prywatnych, nagłówki
  `Authorization`/`Bearer`, znane formaty kluczy (JWT, `ghp_`, `sk-`, `AKIA`, `xox`) i pary
  `NAZWA=wartość` dla nazw z fragmentami poświadczeń znacznikiem `[ZAMASKOWANO]`; to heurystyka,
  która nie zastępuje blokady ścieżek.
- **Dziennik bezpieczeństwa:** plik `DCC_TOOLS_CORE_AUDIT_FILE` (JSONL, 0600) zawiera skrót ścieżki
  i decyzję, nigdy treść.
- **Maskowanie wyników:** treść wyników `danaco_read`, `danaco_grep`, `danaco_shell`,
  `danaco_shell_job` i `danaco_web_fetch` przechodzi przez `mcp_guard.mask_result`: bloki kluczy
  prywatnych, nagłówki `Authorization`, tokeny `Bearer` i dostawców, dane w adresach URL, hasła w
  poleceniach, nagłówki z kluczem oraz wartości zmiennych o nazwach z poświadczeniem (dłuższe niż 16
  znaków) zastępuje zapis `[ZAMASKOWANO: <rodzaj>]`. Rodzaje (bez wartości) trafiają do dziennika
  bezpieczeństwa (zdarzenie `masked`) i do szczegółów zdarzenia w dzienniku aktywności. Filtr
  działa, dopóki głowa `DANACO_CODE_CLI_TOOLS_CORE_ENABLED` nie jest równa `0`.
- **Kontrola adresów sieci:** `danaco_web_fetch` odrzuca adresy lokalne i prywatne oraz hosty z
  `DCC_TOOLS_WEB_HOSTS_DENIED` kodem `ssrf_blocked`; `DCC_TOOLS_WEB_LOCAL_ALLOWED=1` zdejmuje
  kontrolę adresów lokalnych i prywatnych.
- **Środowisko procesów:** serwer i polecenia `danaco_programs_run` dostają zmienne z listy
  dozwolonej; zmienne z poświadczeniami nie przechodzą (rozdział 2).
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

### Zadanie powłoki w tle

Zadanie uruchomione przez `danaco_shell` z `background=true` ma identyfikator `job-N`, katalog
`DCC_TOOLS_SHELL_JOBS_DIR` (wyjście, stan, postęp) i etykietę stanu `STALL` po
`DCC_TOOLS_SHELL_JOBS_STALL_S` sekundach bez wyjścia. `danaco_shell_job` z `action=purge` usuwa
zakończone zadania starsze niż `DCC_TOOLS_SHELL_JOBS_KEEP_DAYS` dni.

### Stany dziennika aktywności

Pole `status` zdarzenia w `activity.jsonl`; kolumna statusu w `activity.md` ma 10 znaków. Stany
`exited` i `stopped` nie są błędami narzędzia; wynik narzędzia po kodzie wyjścia różnym od zera ma
nadal `isError: true`.

- **`ok`:** etykieta: `OK` · wywołanie zakończone powodzeniem
- **`unchanged`:** etykieta: `BEZ ZMIAN` · odpowiedź na `unchanged_since` zgodny z etagiem
- **`error`:** etykieta: `BŁĄD` · błąd narzędzia (kody poza `denied` i `limit`)
- **`denied`:** etykieta: `ODMOWA` · kody `protected_path`, `disabled`, `ssrf_blocked`, `permission`
- **`limit`:** etykieta: `LIMIT` · kody `limit`, `too_large`, `timeout`
- **`running`:** etykieta: `W TOKU` · początek długiej operacji (`exec`, `net`) po
  `DCC_TOOLS_CORE_ACTIVITY_VIEW_START_AFTER_MS`
- **`exited`:** etykieta: `KOD n` · zadanie zakończone kodem wyjścia różnym od zera; kod w polu
  `exit_code`
- **`stopped`:** etykieta: `ZATRZYMANO` · zadanie zatrzymane na żądanie

Dziennik starszy niż `DCC_TOOLS_CORE_ACTIVITY_KEEP_DAYS` dni jest usuwany przy zapisie.

---

## 8. Eksploatacja i utrzymanie

### Uruchomienie

Serwer uruchamia się jako proces stdio; klient wysyła `initialize`, `notifications/initialized` i
`tools/list`. Przykład dla serwera programów (po jednym obiekcie JSON na wiersz, odpowiedź na
`tools/list` ma `id` równy 2):

```bash
cd /danaco-nexus/danaco-config/danaco-mcp-programs-config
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

Plik `/danaco-nexus/danaco-config/danaco-mcp-programs-config/servers.tsv` wymienia serwery; kolumny
rozdziela tabulator (nazwa serwera, plik w katalogu):

```
Nazwa                 Plik
--------------------  -------------------------
danaco-programs-mcp   danaco-programs-mcp.py
danaco-agents-mcp     danaco-agents-mcp.py
danaco-files-mcp      danaco-files-mcp.py
danaco-shell-mcp      danaco-shell-mcp.py
danaco-web-mcp        danaco-web-mcp.py
danaco-tasks-mcp      danaco-tasks-mcp.py
```

Nazwa serwera daje prefiks narzędzi `mcp__<serwer>__…`. Kolejny serwer dopisuje się wierszem
`nazwa<TAB>plik` w `servers.tsv`.

### Wdrożenie

Serwery z `servers.tsv` trafiają do sesji wyłącznie z pliku uruchomienia profilu (`launch.json`,
sekcja `mcp_servers`, render profilu w `/danaco-nexus/danaco-config/danaco-code-cli-config`);
launcher podaje je przez `--mcp-config`. Skrypt
`/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy` porównuje pliki
uruchomienia profili głównych kont `danaco-official` i `danaco-agent` z `servers.tsv`:

- **`/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy --check`:**
  porównanie bez zmian; zgłasza różnice i rejestracje zakresu user w `.claude.json` katalogu
  konfiguracji konta · kod wyjścia: `0` bez różnic, `1` przy różnicach
- **`sudo /danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy`:** usuwa
  rejestracje zakresu user na bieżącym serwerze · kod wyjścia: `0` po wykonaniu, `1` bez uprawnień
  roota
- **`--server danaco-nexus` albo `--server danaco-server`:** wskazuje serwer (domyślnie nazwa hosta)
  · kod wyjścia: `64` dla innej nazwy
- **`--accounts`:** lista kont profili głównych rozdzielona spacjami (domyślnie
  `danaco-official danaco-agent`)
- **`--account-config KATALOG`:** katalog próbny z plikami `launch.json` i `.claude.json` zamiast
  kont (bez roota)

### Zmienne sterujące

Wykaz zawiera wszystkie zmienne `DCC_TOOLS_*` i `DANACO_CODE_CLI_TOOLS_*` czytane w kodzie katalogu
(134). Wartość domyślna pochodzi z kodu. `$TMPDIR` oznacza zmienną środowiska serwera (na kontach
Danaco `/danaco-nexus/danaco-cache/accounts/<konto>/tmp`; `/tmp`, gdy zmiennej brak), a
`$DANACO_SESSION` katalog sesji Danaco Code CLI. Wartości logiczne zapisuje się jako `1` i `0`,
listy rozdziela przecinkami albo dwukropkami (`…_PATHS_PROTECTED`, `…_SAVE_TO_ROOTS`).

Każda pozycja zawiera po nazwie zmiennej, rozdzielone znakiem „ · ”: wartość domyślną i opis. Region
między znacznikami `<!-- generowane: zmienne -->` i `<!-- /generowane -->` odtwarza polecenie z
rozdziału 11 z pliku
`/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/readme_variables.tsv`; nazwy zmiennych
porównuje test z kodem.

<!-- generowane: zmienne -->
- **`DANACO_CODE_CLI_TOOLS_CORE_ENABLED`:** domyślna: 1 · Włącza rdzeń: dziennik aktywności,
  zdarzenia widoku i raport; `0` wyłącza.
- **`DANACO_CODE_CLI_TOOLS_FILES_ENABLED`:** domyślna: 1 · Włącza narzędzia plikowe serwera
  `danaco-files-mcp`; `0` wyłącza (kod `disabled`).
- **`DANACO_CODE_CLI_TOOLS_SHELL_ENABLED`:** domyślna: 1 · Włącza narzędzia powłoki; `0` wyłącza.
- **`DANACO_CODE_CLI_TOOLS_TASKS_ENABLED`:** domyślna: 1 · Włącza narzędzia zadań; `0` wyłącza.
- **`DANACO_CODE_CLI_TOOLS_WEB_ENABLED`:** domyślna: 1 · Włącza narzędzie pobierania stron; `0`
  wyłącza.
- **`DCC_TOOLS_CORE_ACTIVITY_KEEP_DAYS`:** domyślna: 14 · Liczba dni przechowywania dzienników
  aktywności; starsze są usuwane (najmniej 1).
- **`DCC_TOOLS_CORE_ACTIVITY_LEVEL`:** domyślna: all · Zakres dziennika aktywności: `off`,
  `mutations` (zapisy, wykonania, sieć, zadania) albo `all`.
- **`DCC_TOOLS_CORE_ACTIVITY_VIEW`:** domyślna: 1 · `0` wyłącza zdarzenia widoku (`activity.md`).
- **`DCC_TOOLS_CORE_ACTIVITY_VIEW_BLOCK`:** domyślna: 0 · `1` dodaje wiersz zdarzenia jako dodatkowy
  blok odpowiedzi adresowany do użytkownika.
- **`DCC_TOOLS_CORE_ACTIVITY_VIEW_DETAIL_LINES`:** domyślna: 3 · Największa liczba wierszy przyczyny
  pod zdarzeniem błędu w `activity.md`.
- **`DCC_TOOLS_CORE_ACTIVITY_VIEW_START_AFTER_MS`:** domyślna: 2000 · Po ilu milisekundach długa
  operacja (`exec`, `net`) zapisuje zdarzenie `running`; `0` wyłącza.
- **`DCC_TOOLS_CORE_ACTIVITY_VIEW_TARGET_MAX`:** domyślna: 120 · Największa liczba znaków pola celu
  w wierszu `activity.md`.
- **`DCC_TOOLS_CORE_AUDIT_FILE`:** domyślna: `$TMPDIR/danaco-tools/audit.jsonl` · Plik dziennika
  bezpieczeństwa (JSONL, 0600) z decyzjami o ścieżkach.
- **`DCC_TOOLS_CORE_BUDGET_TOKENS`:** domyślna: 0 · Domyślny pułap tokenów odpowiedzi dla pola
  `budget_tokens`; `0` wyłącza.
- **`DCC_TOOLS_CORE_CACHE_DIR`:** domyślna: `$TMPDIR/danaco-tools/cache` · Katalog pamięci
  podręcznej na dysku.
- **`DCC_TOOLS_CORE_CACHE_MAX_MB`:** domyślna: 64 · Największy rozmiar pamięci podręcznej na dysku w
  MB.
- **`DCC_TOOLS_CORE_CHARS_PER_TOKEN`:** domyślna: 2.0 · Przelicznik znaków na token przy obliczaniu
  progu wyniku.
- **`DCC_TOOLS_CORE_CLEAN_STRICT`:** domyślna: 1 · Kontrola ramy wyniku (`lint_text`) i usuwanie
  echa wejścia z danych wyniku; `0` łagodzi kontrolę.
- **`DCC_TOOLS_CORE_CURSOR_MAX`:** domyślna: 32 · Największa liczba migawek kursora.
- **`DCC_TOOLS_CORE_CURSOR_TTL_S`:** domyślna: 300 · Czas życia kursora w sekundach; po nim kod
  `cursor_expired`.
- **`DCC_TOOLS_CORE_DEDUPE`:** domyślna: explicit · Odpowiedź „bez zmian”: `off`, `explicit` (tylko
  z `unchanged_since`) albo `auto` (także powtórzony wynik w oknie czasu).
- **`DCC_TOOLS_CORE_DEDUPE_WINDOW_S`:** domyślna: 600 · Okno czasu w sekundach dla
  `DCC_TOOLS_CORE_DEDUPE=auto`.
- **`DCC_TOOLS_CORE_DIGEST_MAX_CHARS`:** domyślna: 280 · Największa długość digestu zdarzenia w
  znakach.
- **`DCC_TOOLS_CORE_ECHO_INPUT`:** domyślna: 0 · `1` zostawia w danych wyniku echo pól wejścia
  (`content`, `command`, `url` i podobne), gdy `DCC_TOOLS_CORE_CLEAN_STRICT=0`.
- **`DCC_TOOLS_CORE_ERRORS`:** domyślna: compact · Postać błędu w kopercie: `compact` albo `verbose`
  (z nazwą klasy wyjątku w polu `detail`).
- **`DCC_TOOLS_CORE_ETAG_LEN`:** domyślna: 12 · Długość etagu w znakach (od 4 do 64).
- **`DCC_TOOLS_CORE_FORMAT`:** domyślna: text · Domyślna postać tekstu wyniku: `text`, `json`,
  `markdown` albo `compact`.
- **`DCC_TOOLS_CORE_GUARDS_DIR`:** domyślna: brak · Katalog guardów z modułem `secrets_guard`; bez
  wartości serwer szuka `<repozytorium>/danaco-server-config/guards`.
- **`DCC_TOOLS_CORE_META`:** domyślna: min · Domyślny zakres bloku `meta`: `none`, `min` albo
  `full`.
- **`DCC_TOOLS_CORE_READ_TOOL`:** domyślna: mcp__danaco-files-mcp__danaco_read · Nazwa narzędzia
  odczytu podawana w komunikatach o zapisie nadwyżki wyniku.
- **`DCC_TOOLS_CORE_REPORT_AUTOSAVE`:** domyślna: 1 · `1` zapisuje raport sesji w katalogu
  `reports/` przy każdym `danaco_report` z `scope=session`.
- **`DCC_TOOLS_CORE_REPORT_ENABLED`:** domyślna: 1 · `0` wyłącza narzędzie `danaco_report` (kod
  `disabled`).
- **`DCC_TOOLS_CORE_REPORT_MAX_LINES`:** domyślna: 40 · Największa liczba wierszy raportu.
- **`DCC_TOOLS_CORE_RESULTS_DIR`:** domyślna: `$TMPDIR/danaco-tools/activity` · Katalog wyników
  sesji (rozdział „Katalog wyników”).
- **`DCC_TOOLS_CORE_RESULT_MARGIN_PCT`:** domyślna: 20 · Margines procentowy odejmowany od progu
  wyniku (od 0 do 90).
- **`DCC_TOOLS_CORE_RESULT_MAX_CHARS`:** domyślna: 10000 · Sufit progu wyniku w znakach.
- **`DCC_TOOLS_CORE_SAVE_PREVIEW_LINES`:** domyślna: 10 · Liczba wierszy podglądu w odpowiedzi po
  `save_to`.
- **`DCC_TOOLS_CORE_SAVE_TO_OVERWRITE`:** domyślna: 0 · `1` pozwala `save_to` nadpisywać istniejący
  plik.
- **`DCC_TOOLS_CORE_SAVE_TO_ROOTS`:** domyślna: brak · Dodatkowe korzenie dla bezwzględnych ścieżek
  `save_to` (dwukropki).
- **`DCC_TOOLS_CORE_SAVINGS_STATS`:** domyślna: 1 · Dodaje `saved_tokens_est` do bloku `meta` przy
  `meta=full`.
- **`DCC_TOOLS_CORE_SCHEMA_COMPACT`:** domyślna: 1 · `0` wydłuża opisy pól wspólnych o dodatkowe
  zdanie.
- **`DCC_TOOLS_CORE_SCHEMA_LEVEL`:** domyślna: standard · Poziom schematu: `basic`, `standard` albo
  `full`.
- **`DCC_TOOLS_CORE_STRUCTURED_OUTPUT`:** domyślna: 0 · `1` dodaje `structuredContent` do odpowiedzi
  i `outputSchema` do `tools/list`.
- **`DCC_TOOLS_CORE_TEXT_MODE`:** domyślna: render · Postać tekstu: `render` albo `summary` (skrót
  zamiast treści).
- **`DCC_TOOLS_CORE_VERBOSITY`:** domyślna: normal · Domyślna szczegółowość wyniku: `quiet`,
  `normal` albo `verbose`.
- **`DCC_TOOLS_FILES_BACKUP`:** domyślna: 0 · `1` włącza kopię pliku przed zapisem i edycją.
- **`DCC_TOOLS_FILES_BACKUP_DIR`:** domyślna: `<DCC_TOOLS_FILES_STATE_DIR>/backups` · Katalog kopii
  plików.
- **`DCC_TOOLS_FILES_EDIT_BATCH`:** domyślna: 1 · `0` usuwa z `danaco_edit` pole `edits` (edycje
  wsadowe).
- **`DCC_TOOLS_FILES_EDIT_CONTEXT_LINES`:** domyślna: 0 · Liczba wierszy kontekstu wokół zmiany w
  wyniku edycji.
- **`DCC_TOOLS_FILES_EDIT_DIFF`:** domyślna: stat · Domyślny diff w wyniku edycji: `none`, `stat`
  albo `unified`.
- **`DCC_TOOLS_FILES_EDIT_UNDO_KEEP`:** domyślna: 20 · Liczba migawek cofania (`undo`) zachowywanych
  na sesję.
- **`DCC_TOOLS_FILES_EDIT_VALIDATE`:** domyślna: warn · Kontrola składni po edycji: `off`, `warn`
  albo `reject`.
- **`DCC_TOOLS_FILES_EDIT_WHITESPACE`:** domyślna: exact · Tolerancja białych znaków w `old_string`:
  `exact`, `trailing`, `indent` albo `normalize`.
- **`DCC_TOOLS_FILES_GLOB_EXCLUDE_DEFAULT`:** domyślna: vcs · Zestawy wykluczeń `danaco_glob`
  (`vcs`, `deps`, `build`, `cache`; lista rozdzielona przecinkami).
- **`DCC_TOOLS_FILES_GLOB_MAX_RESULTS`:** domyślna: 1000 · Domyślna liczba wpisów `danaco_glob`.
- **`DCC_TOOLS_FILES_GLOB_TIMEOUT_S`:** domyślna: 30 · Limit czasu przeszukiwania `danaco_glob` w
  sekundach.
- **`DCC_TOOLS_FILES_GREP_BACKEND`:** domyślna: rg · Program wyszukiwania `danaco_grep` (ripgrep).
- **`DCC_TOOLS_FILES_GREP_COUNT_FIRST_MAX`:** domyślna: 50 · Liczba trafień, powyżej której tryb
  `adaptive` zwraca liczniki.
- **`DCC_TOOLS_FILES_GREP_MAX_FILESIZE`:** domyślna: 10M · Największy plik przeszukiwany przez
  `danaco_grep`.
- **`DCC_TOOLS_FILES_GREP_MAX_LINE_CHARS`:** domyślna: 500 · Największa długość wiersza wyniku
  `danaco_grep` (przy braku `max_columns`).
- **`DCC_TOOLS_FILES_GREP_MAX_MATCHES`:** domyślna: 1000 · Domyślne `head_limit` w `danaco_grep`.
- **`DCC_TOOLS_FILES_GREP_THREADS`:** domyślna: 0 · Liczba wątków `rg`; `0` oznacza automatycznie.
- **`DCC_TOOLS_FILES_GREP_TIMEOUT_S`:** domyślna: 60 · Limit czasu `danaco_grep` w sekundach.
- **`DCC_TOOLS_FILES_MAX_BYTES`:** domyślna: 10485760 · Największy rozmiar pliku i wyniku operacji
  zapisu w bajtach (kod `too_large`).
- **`DCC_TOOLS_FILES_NOTEBOOK_OUTPUTS`:** domyślna: summary · Domyślne wyjścia w odczycie notebooka:
  `none`, `summary`, `text` albo `full`.
- **`DCC_TOOLS_FILES_NOTEBOOK_SOURCE_MAX_CHARS`:** domyślna: 2000 · Limit znaków źródła komórki w
  odczycie notebooka; `0` bez limitu.
- **`DCC_TOOLS_FILES_NOTEBOOK_SYNTAX_CHECK`:** domyślna: 0 · `1` włącza kontrolę składni zmienionych
  komórek `code`.
- **`DCC_TOOLS_FILES_PATHS_PROTECTED`:** domyślna: brak · Dodatkowe chronione ścieżki (dwukropki);
  uzupełniają listę z `secrets_guard`.
- **`DCC_TOOLS_FILES_READ_ENCODING_FALLBACK`:** domyślna: utf-8,cp1250,iso-8859-2 · Kolejność
  kodowań próbowanych przy odczycie, gdy plik nie jest w UTF-8.
- **`DCC_TOOLS_FILES_READ_FULL_MAX_BYTES`:** domyślna: 67108864 · Największy plik czytany w całości
  w bajtach.
- **`DCC_TOOLS_FILES_READ_IMAGE_MAX_BYTES`:** domyślna: 3500000 · Największy rozmiar obrazu
  przekazywanego w bloku `image` w bajtach.
- **`DCC_TOOLS_FILES_READ_IMAGE_MAX_DIM`:** domyślna: 2000 · Największy wymiar obrazu w pikselach
  przed zmniejszeniem.
- **`DCC_TOOLS_FILES_READ_IMAGE_MODE`:** domyślna: block · Obraz w odczycie: `block` (blok `image`)
  albo `describe` (opis tekstowy).
- **`DCC_TOOLS_FILES_READ_MAX_CHARS`:** domyślna: 10000 · Największa liczba znaków odpowiedzi
  `danaco_read` (do 10000).
- **`DCC_TOOLS_FILES_READ_MAX_COLUMNS`:** domyślna: 4000 · Największa długość wiersza w
  `danaco_read`.
- **`DCC_TOOLS_FILES_READ_MAX_LINES`:** domyślna: 2000 · Domyślna liczba wierszy `danaco_read`.
- **`DCC_TOOLS_FILES_READ_NUMBERS`:** domyślna: 1 · Numerowanie wierszy w `danaco_read`; `0`
  wyłącza.
- **`DCC_TOOLS_FILES_READ_OUTLINE_THRESHOLD`:** domyślna: 0 · Liczba wierszy, powyżej której odczyt
  bez zakresu zwraca zarys; `0` wyłącza.
- **`DCC_TOOLS_FILES_READ_PDF_IMAGE_PAGES`:** domyślna: 3 · Największa liczba stron PDF zwracanych
  jako obrazy.
- **`DCC_TOOLS_FILES_READ_PDF_MAX_PAGES`:** domyślna: 20 · Największa liczba stron PDF w jednym
  odczycie.
- **`DCC_TOOLS_FILES_READ_SNAPSHOT_MAX_KB`:** domyślna: 256 · Największy rozmiar migawki odczytu
  (dla `diff_since`) w KB.
- **`DCC_TOOLS_FILES_ROOTS_ALLOWED`:** domyślna: brak · Korzenie, w których wolno zapisywać
  (dwukropki lub przecinki); brak wartości oznacza brak ograniczenia.
- **`DCC_TOOLS_FILES_STALE_CHECK`:** domyślna: 1 · Odrzucanie zapisu pliku zmienionego od odczytu
  (kod `stale`); `0` wyłącza.
- **`DCC_TOOLS_FILES_STATE_DIR`:** domyślna: `$TMPDIR/danaco-tools/files-state` · Katalog stanu:
  migawki odczytów, cofanie i kopie.
- **`DCC_TOOLS_FILES_WRITE_DIFF`:** domyślna: stat · Domyślny diff w wyniku `danaco_write`: `none`,
  `stat` albo `unified`.
- **`DCC_TOOLS_FILES_WRITE_SKIP_IDENTICAL`:** domyślna: 1 · Pomijanie zapisu, gdy treść jest
  identyczna z plikiem.
- **`DCC_TOOLS_FILES_WRITE_VALIDATE`:** domyślna: warn · Kontrola składni przy zapisie: `off`,
  `warn` albo `reject`.
- **`DCC_TOOLS_SHELL_COLLAPSE_CR`:** domyślna: 1 · Zwijanie nadpisań wiersza znakiem powrotu karetki
  w wyjściu.
- **`DCC_TOOLS_SHELL_COLLAPSE_REPEATS`:** domyślna: 1 · Zwijanie kolejnych identycznych wierszy
  wyjścia do postaci `wiersz (×N)`.
- **`DCC_TOOLS_SHELL_ENV_ALLOWED`:** domyślna: DANACO_SESSION,TMPDIR · Zmienne środowiska, które
  pole `env` może ustawić poleceniu.
- **`DCC_TOOLS_SHELL_FOREGROUND`:** domyślna: 1 · `0` odrzuca polecenia na pierwszym planie
  (dozwolone tylko `background=true`).
- **`DCC_TOOLS_SHELL_JOBS_DIGEST`:** domyślna: 1 · Zapis zdarzeń zadań w tle w dzienniku aktywności.
- **`DCC_TOOLS_SHELL_JOBS_DIR`:** domyślna: `$TMPDIR/danaco-tools/shell-jobs` · Katalog zadań w tle
  (wyjście, stan, postęp).
- **`DCC_TOOLS_SHELL_JOBS_KEEP_DAYS`:** domyślna: 2 · Liczba dni przechowywania zakończonych zadań w
  tle.
- **`DCC_TOOLS_SHELL_JOBS_MAX`:** domyślna: 8 · Największa liczba jednocześnie działających zadań w
  tle (najmniej 1).
- **`DCC_TOOLS_SHELL_JOBS_STALL_S`:** domyślna: 300 · Liczba sekund bez wyjścia, po której zadanie w
  tle ma etykietę stanu `STALL`; `0` wyłącza.
- **`DCC_TOOLS_SHELL_JOBS_WAIT_MAX_S`:** domyślna: 120 · Sufit pola `wait_s` w `danaco_shell_job` w
  sekundach.
- **`DCC_TOOLS_SHELL_JOB_PROGRESS`:** domyślna: brak · Zmienna ustawiana przez serwer w środowisku
  zadania w tle; wskazuje plik, do którego zadanie zapisuje postęp (wiersz z liczbą i znakiem %).
  Serwer jej nie czyta.
- **`DCC_TOOLS_SHELL_LIMIT_CPU_S`:** domyślna: 0 · Sufit pola `max_cpu_s` w sekundach; `0` bez
  sufitu.
- **`DCC_TOOLS_SHELL_LIMIT_MEM_MB`:** domyślna: 0 · Sufit pola `max_mem_mb` w MB; `0` bez sufitu.
- **`DCC_TOOLS_SHELL_OUTPUT_HEAD_RATIO`:** domyślna: 0.375 · Udział głowy w wyjściu ucinanym w
  trybie `head_tail` (od 0.05 do 0.95).
- **`DCC_TOOLS_SHELL_OUTPUT_MAX_CHARS`:** domyślna: 4000 · Domyślne `max_output_chars` (do 10000).
- **`DCC_TOOLS_SHELL_OUTPUT_MODE`:** domyślna: auto · Domyślny tryb wyjścia: `auto`, `head_tail`,
  `head`, `tail`, `stderr`, `errors`, `summary` albo `none`.
- **`DCC_TOOLS_SHELL_QUIET_ON_SUCCESS`:** domyślna: 0 · `1` zwraca przy kodzie 0 tylko wiersz `OK`.
- **`DCC_TOOLS_SHELL_STRIP_ANSI`:** domyślna: 1 · Usuwanie sekwencji ANSI z wyjścia.
- **`DCC_TOOLS_SHELL_TIMEOUT_DEFAULT_S`:** domyślna: 120 · Domyślny limit czasu polecenia na
  pierwszym planie w sekundach.
- **`DCC_TOOLS_SHELL_TIMEOUT_MAX_S`:** domyślna: 86400 · Sufit pola `timeout_s` w sekundach.
- **`DCC_TOOLS_SHELL_USAGE`:** domyślna: 1 · Dołączanie zużycia procesora i pamięci zadania w tle do
  wyniku.
- **`DCC_TOOLS_TASKS_AUTO_UNBLOCK`:** domyślna: 1 · Automatyczne zdejmowanie blokady z zadań,
  których blokady zostały zakończone.
- **`DCC_TOOLS_TASKS_BOARD_SYNC`:** domyślna: 1 · Zapis tablicy `tasks.md` w katalogu wyników przy
  każdej zmianie.
- **`DCC_TOOLS_TASKS_DEDUPE`:** domyślna: 0 · Domyślna wartość pola `dedupe` przy tworzeniu zadań.
- **`DCC_TOOLS_TASKS_DIR`:** domyślna: `$DANACO_SESSION/tasks`, a bez sesji
  `$TMPDIR/danaco-tools/tasks` · Katalog magazynu zadań (plik JSON na sesję).
- **`DCC_TOOLS_TASKS_HISTORY_KEEP`:** domyślna: 50 · Liczba wpisów historii zachowywanych na
  zadanie.
- **`DCC_TOOLS_TASKS_LIST_DONE_DAYS`:** domyślna: 7 · Liczba dni, przez które zakończone zadania są
  widoczne na liście.
- **`DCC_TOOLS_TASKS_LIST_FORMAT`:** domyślna: compact · Domyślny format listy zadań.
- **`DCC_TOOLS_TASKS_MAX`:** domyślna: 500 · Największa liczba zadań w sesji (kod `limit`).
- **`DCC_TOOLS_TASKS_NATIVE_DIR`:** domyślna: `$CLAUDE_CONFIG_DIR/tasks` · Katalog mirror zadań w
  układzie Code CLI.
- **`DCC_TOOLS_TASKS_NATIVE_SYNC`:** domyślna: 1 · Zapis mirror zadań w układzie Code CLI (wymaga
  `CLAUDE_CODE_SESSION_ID`).
- **`DCC_TOOLS_WEB_FETCH_BATCH`:** domyślna: 0 · `1` włącza pobieranie wsadowe.
- **`DCC_TOOLS_WEB_FETCH_BATCH_MAX`:** domyślna: 8 · Największa liczba adresów we wsadzie.
- **`DCC_TOOLS_WEB_FETCH_CACHE_TTL_S`:** domyślna: 900 · Czas życia pamięci podręcznej pobrań w
  sekundach; `0` wyłącza.
- **`DCC_TOOLS_WEB_FETCH_COMPRESSION`:** domyślna: 1 · Żądanie skompresowanych odpowiedzi (gzip).
- **`DCC_TOOLS_WEB_FETCH_IMAGES`:** domyślna: alt · Domyślna obsługa obrazów: `drop` albo `alt`.
- **`DCC_TOOLS_WEB_FETCH_LINKS`:** domyślna: inline · Domyślna obsługa odnośników: `inline`, `list`
  albo `none`.
- **`DCC_TOOLS_WEB_FETCH_MAIN_ONLY`:** domyślna: 1 · Domyślnie tylko treść główna strony.
- **`DCC_TOOLS_WEB_FETCH_MAX_BYTES`:** domyślna: 2097152 · Największy pobierany rozmiar z jednego
  adresu po dekompresji w bajtach.
- **`DCC_TOOLS_WEB_FETCH_OUTLINE_THRESHOLD`:** domyślna: 0 · Liczba bajtów, powyżej której strona
  bez zakresu zwraca zarys; `0` wyłącza.
- **`DCC_TOOLS_WEB_FETCH_PAGE_BYTES`:** domyślna: 9500 · Domyślny rozmiar fragmentu wyniku
  (`max_bytes`) w bajtach.
- **`DCC_TOOLS_WEB_FETCH_RETRIES`:** domyślna: 1 · Liczba powtórzeń po błędzie sieci, 429 i 5xx.
- **`DCC_TOOLS_WEB_FETCH_REVALIDATE`:** domyślna: 1 · Warunkowe żądania GET przy odświeżaniu pamięci
  podręcznej.
- **`DCC_TOOLS_WEB_FETCH_TIMEOUT_S`:** domyślna: 30 · Limit czasu pobrania w sekundach.
- **`DCC_TOOLS_WEB_FETCH_USER_AGENT`:** domyślna: DanacoAgent/1.0 · Nagłówek `User-Agent` żądań.
- **`DCC_TOOLS_WEB_HOSTS_DENIED`:** domyślna: brak · Odrzucane nazwy hostów, domeny, adresy i sieci
  CIDR (kod `ssrf_blocked`).
- **`DCC_TOOLS_WEB_LOCAL_ALLOWED`:** domyślna: 0 · `1` zdejmuje kontrolę adresów lokalnych i
  prywatnych; `HOSTS_DENIED` działa nadal.
<!-- /generowane -->

### Sprzątanie

- **Zadania `danaco_programs_run`:** katalogi w
  `/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>/{input,output}` (poza
  skrzynką `danaco-cloud`) czyszczą tmpfiles po 7 dniach
- **Rejestr agentów:** wpisy agentów zakończonych starsze niż 24 godziny usuwa rezerwacja kolejnego
  agenta; katalogi `<sesja>/` agentów starsze niż 14 dni usuwa się przez `rm` (kosz)
- **Kopia katalogu programów na danaco-server:** leży w `.cache/danaco-programs` w katalogu domowym
  konta; serwer odświeża ją sam
- **Dzienniki aktywności:** starsze niż `DCC_TOOLS_CORE_ACTIVITY_KEEP_DAYS` dni usuwa zapis nowego
  zdarzenia
- **Zadania powłoki w tle:** zakończone i starsze niż `DCC_TOOLS_SHELL_JOBS_KEEP_DAYS` dni usuwa
  `danaco_shell_job` z `action=purge` oraz kolejne uruchomienie zadania
- **Pamięć podręczna Pythona:** katalog `__pycache__/` jest wyłączony z repozytorium

---

## 9. Elementy zależne

- **Sesje Danaco Code CLI:** konta `danaco-official` i `danaco-agent` na obu serwerach
- **Profile Danaco Code CLI:** `/danaco-nexus/danaco-config/danaco-code-cli-config`, sekcje
  `mcp_servers` i `programs`
- **Hook `danaco-programs-hook`:** zalicza `danaco_programs_describe` i `danaco_vm_catalog` z polem
  `pool`
- **Hook trybów pracy:** `/danaco-nexus/danaco-config/danaco-server-config/hooks/work-mode`
  importuje `background_agents.py`
- **Aplikacja desktop:** odczyt `preview.json` i katalogu wyników
- **Skrypt wdrożenia:**
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/deploy/danaco-mcp-deploy`
- **Kontrola `danaco-config-drift-check`:** monitor configuration drift (rozbieżność plików na
  serwerze względem wzorca w repozytorium)

---

## 10. Diagnostyka i usuwanie awarii

### Kody błędów

Lista zamknięta w `ERROR_CODES`
(`/danaco-nexus/danaco-config/danaco-mcp-programs-config/mcp_core.py`). Kod spoza listy jest
zastępowany kodem `internal`.

- **`not_found`:** plik, ścieżka, zadanie albo zasób nie istnieje
- **`protected_path`:** ścieżka chroniona przez `mcp_guard` (sekrety, `.ssh`, `.gnupg`,
  `DCC_TOOLS_FILES_PATHS_PROTECTED`)
- **`stale`:** plik zmienił się od odczytu albo skrót, rewizja lub zakres wierszy jest nieaktualny
- **`no_match`:** brak dopasowania wzorca albo fragmentu
- **`ambiguous`:** więcej dopasowań, niż dopuszcza wywołanie
- **`too_large`:** plik albo wynik przekracza limit rozmiaru
- **`binary`:** plik binarny, którego operacja nie obsługuje
- **`timeout`:** przekroczony limit czasu operacji
- **`cursor_expired`:** kursor wygasł (czas życia `DCC_TOOLS_CORE_CURSOR_TTL_S`) albo nie istnieje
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
  `DCC_TOOLS_CORE_SCHEMA_LEVEL` na ten poziom albo usunięcie pola
- **Katalog programów pusty z ostrzeżeniem w instrukcji serwera** — przyczyna: zmienna
  `DANACO_ASSIGNMENT` wskazuje plik nieczytelny albo niepoprawny; diagnoza: odczyt pliku przydziału;
  naprawa: poprawny plik z `categories`, `programs`, `all`
- **`Polecenie używa programów spoza przydziału tego profilu: …`** — przyczyna: nazwa programu spoza
  przydziału w poleceniu `danaco_programs_run`; diagnoza: sekcja `programs` pliku `tools.json`
  profilu
- **Kod `protected_path`** — przyczyna: ścieżka na liście chronionej; diagnoza: dziennik
  bezpieczeństwa `DCC_TOOLS_CORE_AUDIT_FILE` i `mcp_guard.status()`; lista awaryjna (`.sekrety`,
  `.ssh`, `.gnupg`) oznacza brak `secrets_guard` (pole `guard_source` pierwszego wpisu)
- **Kod `stale`** — przyczyna: plik zmienił się od odczytu; naprawa: ponowny odczyt przed zapisem;
  `DCC_TOOLS_FILES_STALE_CHECK=0` wyłącza kontrolę
- **Kod `cursor_expired`** — przyczyna: kursor starszy niż `DCC_TOOLS_CORE_CURSOR_TTL_S` albo
  nieistniejący; naprawa: ponowne wywołanie bez kursora
- **Kod `disabled`** — przyczyna: obszar wyłączony zmienną
  `DANACO_CODE_CLI_TOOLS_<OBSZAR>_ENABLED=0` albo narzędzie spoza listy filtra konta
- **Kod `ssrf_blocked`** — przyczyna: adres lokalny, prywatny albo z `DCC_TOOLS_WEB_HOSTS_DENIED`
- **Odrzucenie 1001. agenta** — przyczyna: pułap 1000 agentów pracujących na serwerze; diagnoza:
  `danaco_agent_list` i pliki rejestru agentów
- **Wynik ucięty z wierszem `…[+<N>L, plik=<ścieżka>]`** — przyczyna: wynik powyżej progu; naprawa:
  odczyt pliku z nadwyżką narzędziem z `DCC_TOOLS_CORE_READ_TOOL`
- **Wiersze `lint` w dzienniku bezpieczeństwa** — przyczyna: ramka wyniku z echem wejścia albo
  wierszem sterującym; skutek: odpowiedź nie jest blokowana
- **Zdarzenia `STALL` zadania w tle** — przyczyna: brak wyjścia dłuższy niż
  `DCC_TOOLS_SHELL_JOBS_STALL_S`; diagnoza: `danaco_shell_job` ze stanem zadania

---

## 11. Weryfikacja i kryteria odbioru

Katalog roboczy poleceń: `/danaco-nexus/danaco-config/danaco-mcp-programs-config` (pytest 9, Python
3.13).

Wszystkie testy:

```bash
cd /danaco-nexus/danaco-config/danaco-mcp-programs-config
export PYTHONDONTWRITEBYTECODE=1
pytest -q -p no:cacheprovider tests
```

Kod wyjścia `0` oznacza komplet zaliczony. Test zgodności tego dokumentu z kodem:

```bash
R=/danaco-nexus/danaco-config/danaco-mcp-programs-config
cd "$R"
export PYTHONDONTWRITEBYTECODE=1
pytest -q -p no:cacheprovider \
  "$R/tests/test_readme_contract.py"
```

Test porównuje z `tools/list` (poziomy `basic`, `standard`, `full` każdego serwera z `servers.tsv`)
nazwy 25 narzędzi i wiersz po wierszu wykazy parametrów, z kodem katalogu listę 134 zmiennych, z
`mcp_core.ERROR_CODES` listę kodów błędów, a z `activity.STATUS_LABELS` stany dziennika.

Odtworzenie regionów parametrów po zmianie schematu narzędzia (zapis w README):

```bash
R=/danaco-nexus/danaco-config/danaco-mcp-programs-config
python3 "$R/tests/test_readme_contract.py" --write
```

Wypisanie regionów parametrów i listy zmiennych na standardowe wyjście bez zapisu:

```bash
R=/danaco-nexus/danaco-config/danaco-mcp-programs-config
cd "$R"
export PYTHONDONTWRITEBYTECODE=1 DCC_README_DUMP=1
pytest -q -s -p no:cacheprovider -k dump \
  "$R/tests/test_readme_contract.py"
```

Kryteria odbioru:

- **Zgodność README z kodem:** polecenie z drugiego bloku tego rozdziału · wynik oczekiwany:
  `6 passed, 1 skipped`
- **Wszystkie testy:** polecenie z pierwszego bloku tego rozdziału · wynik oczekiwany:
  `1129 passed, 17 skipped, 2 failed`
- **Wykaz plików:**
  `/usr/local/sbin/danaco-directory-check --no-report --scope /danaco-nexus/danaco-config/danaco-mcp-programs-config`
  · wynik oczekiwany: `spoza wykazu 0`, `wpisy bez pliku 0`, `opisy niepełne 0`
- **Standard README:**
  `/usr/local/sbin/danaco-directory-check --scope /danaco-nexus/danaco-config/danaco-mcp-programs-config --report PLIK`
  · wynik oczekiwany: sekcja „Opisy niezgodne ze standardem README” pliku `PLIK` nie zawiera ścieżki
  `/danaco-nexus/danaco-config/danaco-mcp-programs-config/README.md`

---

## 12. Rejestr zmian

Nie dotyczy: katalog nie jest odrębnym elementem z rejestrem zmian, a historię zmian prowadzi
repozytorium git.

---

*Koniec dokumentu. Danaco MCP Programs Config — serwery MCP narzędzi Danaco, 2026-11-03.*

---
*Autoryzował: Danaco Official, 2026-11-03.*
*© 2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone — Dariusz Naharnowicz.*
*Warunki korzystania: `/danaco-nexus/danaco-services/LICENSE.md`. Kontakt: support@danaco-group.pl*
