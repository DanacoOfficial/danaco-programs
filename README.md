# danaco-mcp-programs-config — serwery MCP programów i agentów w tle

## Cel
Serwery MCP (stdio) `danaco-programs-mcp` i `danaco-agents-mcp`. Programy serwera są udostępniane modelom wyłącznie jako narzędzia serwera MCP `danaco-programs-mcp` (nie przez konfigurację zarządzaną). Nazwy narzędzi mają prefiks `danaco_`, parametry są w snake_case; dawne nazwy (polskie, `search`, `list`, `run`, `vm`, `programs_<kategoria>` i podobne) nie istnieją, a hook trybów pracy odrzuca je ze wskazaniem nazwy bieżącej.

Zasady narzędzi (wzór Code CLI, projekt `mcp-tools-redesign.md` koordynatora z 2026-10-29):
- pełna nazwa `mcp__<serwer>__<narzędzie>` w zbiorze `[a-zA-Z0-9_-]`, najwyżej 64 znaki;
- opis: pierwsze zdanie do 160 znaków, całość do 2000 znaków, sekcja `# Instrukcje`, zakazy `NIE`/`NIGDY`, przykłady; nazwy innych narzędzi wstawia serwer z tabeli `TOOL_NAMES`;
- schemat wejścia płaski, `additionalProperties: false`, opis każdego pola pełnym zdaniem z wartością domyślną; serwer odrzuca pola spoza schematu i wartości spoza zakresu komunikatem „Błąd argumentów: …” (`isError: true`), liczby i wartości logiczne podane napisem przyjmuje;
- każde narzędzie ma `title` i `annotations` (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`).

### Serwer `danaco-programs-mcp`
| Narzędzie | Parametry | Wynik |
|---|---|---|
| `danaco_programs_search` | `query`, `category`, `kind` (`all`, `programs`, `skills`), `limit` | tekst |
| `danaco_programs_catalog` | `category` (brak = wykaz kategorii) | tekst |
| `danaco_programs_describe` | `name`, `include_skill` | tekst |
| `danaco_programs_run` | `command`, `files`, `results_dir`, `timeout_s`, `keep_job` | tekst i `structuredContent` (`outputSchema`): `type` (`success`, `timeout`, `blocked`, `error`), `message`, `exitCode`, `durationMs`, `bytes`, `truncated`, `stdoutPath`, `stderrPath`, `resultsDir`, `files`, `job` |
| `danaco_vm_catalog` | `pool` (brak = wykaz maszyn), `include_skill` | tekst |

Procedurę kolejnych kroków (wybór, karta, uruchomienie, maszyny) opisuje skill wtyczki `danaco-code-cli-config/plugin/skills/danaco-programs/SKILL.md`.

Na danaco-nexus serwer czyta katalog `/danaco-nexus/danaco-programs/catalog` i liczy lokalnie. Na pozostałych serwerach kopiuje katalog z nexusa, a `danaco_programs_run` wykonuje zadanie na nexusie przez `ssh danaco-nexus` w katalogu `/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>` (podkatalogi `input` i `output`; w poleceniu `$INPUT_DIR` i `$OUTPUT_DIR`).

Ujawnianie katalogu w trzech etapach:
| Etap | Źródło | Limit |
|---|---|---|
| 1 | instrukcja serwera: kategorie z liczbą programów | 500 znaków opisu na kategorię |
| 2 | `danaco_programs_catalog` z `category`: programy kategorii | 250 znaków na program |
| 3 | `danaco_programs_describe`: karta programu i skill | 1500 znaków opisu; skill w całości do granicy wyniku |

Limity: opis serwera (instrukcja i opisy narzędzi) mieści się w 40000 znaków (`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH`); wynik narzędzia nie przekracza 10000 znaków (`MAX_MCP_OUTPUT_TOKENS=4000`), a nadwyżka leży w pliku, którego ścieżkę podaje odpowiedź (`$TMPDIR/danaco-programs-results/`, 0600, usuwane po 2 dobach). `danaco_programs_run` zwraca stdout i stderr po najwyżej 4000 znaków; całość leży w `output-stdout.txt` i `output-stderr.txt` w `results_dir`.

Układ katalogu programów: `registry/<kategoria>.json` (klucz `tools`; pola wpisu: `command`, `category`, `purpose`, `when_to_use`, `skill`, `skill_optional`, `aliases`, `short_description`, `detailed_description`, `path`, `version`, `verified`), `skills/<nazwa>/SKILL.md`, `categories.json`, `aliases.json`, `vms.json`. Wykaz maszyn `vms.json`: klucze `command`, `common_skill`, `queue`, `groups`, `vms`; pola pul `system`, `description`, `slots`, `profiles`, `skill`, `wrapper`, `kind`, `resources`, `limits`, `role_limits`, `permissions`, `template`.

Środowisko: serwer uruchamia się ponownie z samymi zmiennymi z listy dozwolonej (`mcp_environment.py`; `CLAUDE_CODE_MCP_ALLOWLIST_ENV=0` zostaje, filtr działa w serwerze), a polecenia `danaco_programs_run` dziedziczą wyłącznie zestaw systemowy. Zmienne niosące poświadczenia (`TOKEN`, `SECRET`, `PASSWORD`, `API_KEY`, `AUTH` w nazwie) nie przechodzą nigdy, w tym `CLAUDE_CODE_MESSAGING_TOKEN`.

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
| `danaco_agent_stop` | `number`, `zbedny`, `powod`; odmowa, gdy agent pracuje krócej niż 600 s (zmienna konta `DCC_BACKGROUND_AGENT_STOP_MIN_SECONDS`, 0 wyłącza warunek) i nie dostał od agenta głównego wiadomości poza zadaniem startowym; `zbedny=true` z polem `powod` (wymagane) omija warunek, a powód trafia do `agent.json` i do `dziennik.jsonl`; zatrzymanie przez Danaco Official (hook) i aplikację (`stop_task`) nie podlega warunkowi |
| `danaco_agent_list` | `state` (`all`, `working`, `finished`, `failed`, `stopped`) |

Lista modeli w polu `model` pochodzi z konfiguracji agentów (`agents.json` i zmienna konta `DCC_BACKGROUND_AGENTS_ALLOWED_MODELS`); serwer przyjmuje nazwę krótką albo pełny identyfikator. Procedurę kolejnych kroków opisuje skill wtyczki `danaco-code-cli-config/plugin/skills/danaco-agents/SKILL.md`.

Agent w tle to osobny proces Danaco Code CLI uruchamiany przez bramę API; konto modelu wybiera brama. Limity:
- na sesję: `DCC_BACKGROUND_AGENTS_RUNNING_LIMIT` (`limit_jednoczesnych` z `agents.json`);
- łącznie na serwerze: 1000 agentów pracujących we wszystkich sesjach i kontach (`agent_registry.py`, `TOTAL_LIMIT`); 1001. agent jest odrzucany także przy wznowieniu zakończonego agenta;
- głębokość 1: agent w tle nie uruchamia kolejnych agentów w tle (zmienna `DANACO_SUBAGENT=1` albo sesja zapisana w rejestrze jako agent);
- raport agenta: `danaco_agent_result` skraca wynik do 40 wierszy i 4000 znaków, `full=true` zwraca najwyżej 10000 znaków; całość zawsze leży w `wynik.txt` w katalogu agenta.

Rejestr agentów `/<serwer>/danaco-cache/system/background-agents/` (katalog 1777 zakłada wpis tmpfiles): jeden plik `<konto>.<sesja>.<numer>.json` na agenta (stan, cel, zużycie, `parent_session`, rola `background`; bez treści zadania i bez tokenów), `.lock` (rezerwacja miejsca w pułapie łącznym), `preview.json` (zapisuje usługa podglądu, nie serwer MCP).

Dane podglądu dla aplikacji desktop: `preview.json` (0640, grupa `danaco-official`) zapisuje wyłącznie usługa `danaco-agents-preview` (`python3 agent_registry.py publish`, odświeżanie co 2 s; jednorazowo `publish --once`, bez zapisu: `agent_registry.py preview`). Usługa działa pod kontem usługowym z grupą `danaco-agents-users-access`, scala wpisy rejestru z widokiem sesji bramy API (`/run/danaco-api-gateway/sessions.json`) i dopisuje konto z puli oraz liczniki żądań i tokenów; serwery MCP działają pod kontem sesji, nie mają tej grupy i nie czytają danych bramy. Struktura: `schema_version`, `generated_at`, `total_limit`, `totals{running,agents,cost_usd}`, `sessions[]{session,account,role,profile,gateway,agents[]{number,agent_id,type,team_role,model,goal,state,started_at,ended_at,last_step,model_account,usage{cost_usd,turns,input_tokens,output_tokens,cache_read_tokens,cache_write_tokens},gateway{pool_account,model,requests,errors,input_tokens,output_tokens,cache_read_tokens,cache_write_tokens,first_seen,last_seen,last_status}}}`; sekcja `gateway` ma wartość `null` bez odczytu widoku bramy. Stany: `starting`, `working`, `ready`, `finished`, `error`, `stopped`.

Podłączenie serwerów: serwery z `servers.tsv` trafiają do sesji wyłącznie z pliku uruchomienia profilu (`launch.json`, sekcja `mcp_servers`, render profilu w `danaco-code-cli-config`; launcher podaje je przez `--mcp-config`). `deploy/danaco-mcp-deploy --check` porównuje pliki uruchomienia profili głównych kont `danaco-official` i `danaco-agent` z `servers.tsv` i zgłasza dawne rejestracje zakresu user w `.claude.json` katalogu konfiguracji konta; bez `--check` usuwa te rejestracje. Nazwa serwera daje prefiks narzędzi `mcp__danaco-programs-mcp__…` i `mcp__danaco-agents-mcp__…`. Kolejne serwery dopisuje się wierszem `nazwa<TAB>plik` w `servers.tsv`.

## Kto korzysta
Sesje Danaco Code CLI kont `danaco-official` i `danaco-agent` na obu serwerach; profile Danaco Code CLI (`danaco-code-cli-config`, sekcje `mcp_servers` i `programs`); hook `danaco-programs-hook` (zalicza `danaco_programs_describe` i `danaco_vm_catalog` z polem `pool`); hook trybów pracy (`danaco-server-config/hooks/work-mode`, importuje `background_agents.py`); aplikacja desktop (odczyt `preview.json`); `deploy/danaco-mcp-deploy`; kontrola dryfu `danaco-config-drift-check`.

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
| `servers.tsv` | serwery MCP rejestrowane na kontach: nazwa i program | danaco-official | tak |
| `deploy/` | rejestracja serwerów MCP na kontach i jej kontrola | danaco-official | tak |
| `tests/` | testy serwerów, rejestru i rejestracji | danaco-official | tak |

## Sprzątanie
Zadania `danaco_programs_run` zostawiają katalogi w `/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>/{input,output}` (poza skrzynką `danaco-cloud`; czyszczone po 7 dniach przez tmpfiles). Wpisy rejestru agentów zakończonych starsze niż 24 godziny usuwa rezerwacja kolejnego agenta; katalogi `<sesja>/` agentów starsze niż 14 dni usuwa się przez `rm` (kosz). Na danaco-server kopia katalogu programów leży w `~/.cache/danaco-programs` kont i serwer odświeża ją sam. Pamięć podręczna Pythona (`__pycache__/`) jest wyłączona z repozytorium.
