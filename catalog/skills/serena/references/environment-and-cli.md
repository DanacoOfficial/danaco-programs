---
skill: serena
danaco-id: danaco-id-0876
program: serena
plik: references/environment-and-cli.md
temat: "Instalacja Sereny na serwerze, polecenia CLI, konteksty i narzędzia MCP"
---

# Serena – instalacja na serwerze, polecenia CLI, narzędzia MCP

Kiedy czytać ten plik: przy pierwszym uruchomieniu Sereny na koncie, przy wyborze polecenia CLI, kontekstu lub trybu i gdy trzeba sprawdzić, jakie narzędzia MCP są dostępne.

## Co jest na serwerze

| Element | Ścieżka / wartość |
|---|---|
| Polecenia | `serena`, `serena-agent` (to samo CLI), `serena-hooks` – nakładki w `/danaco-nexus/danaco-programs/bin/` |
| Środowisko | `/danaco-nexus/danaco-programs/code/serena/srodowisko` (Python) |
| Wersja | `serena --version` → `Serena 1.7.0` |
| Dane i konfiguracja | `SERENA_HOME=/danaco-nexus/danaco-cache/accounts/<konto>/serena` (ustawia nakładka; bez niej `~/.serena` – dom zamknięty do zapisu): `serena_config.yml`, `language_servers/`, `logs/`, `memories/`, `prompt_templates/` |
| Serwery języka | `language_servers/static/PyrightServer` (Python, gotowy), `TypeScriptLanguageServer` (26 MB, pobrany przez npm przy pierwszym projekcie TS w 2 s); inne języki pobierane podobnie – **osobno dla każdego konta** |
| Konfiguracja projektu | `<projekt>/.serena/project.yml` (wersjonowana), `project.local.yml` (lokalna, w `.gitignore`), `cache/` (indeks symboli), `memories/` (pamięć projektu, Markdown) |
| Klient MCP skilla | `/danaco-nexus/danaco-programs/catalog/skills/serena/scripts/klient_mcp.py` (JSON-RPC przez stdio, bez bibliotek) |

## Jak dobrać wywołanie

Do pojedynczego pytania z powłoki wystarcza skrypt `scripts/serena-cli.py`: sam uruchamia serwer
w trybie stdio, wyłącza panel przeglądarkowy i okno dziennika, a po ostatnim wywołaniu kończy
proces. Własny skrypt w Pythonie importuje klasę `Mcp` z `scripts/klient_mcp.py`. Serwer HTTP
uruchamiaj tylko wtedy, gdy kilka procesów ma korzystać z jednego rozgrzanego serwera języka,
i zawsze na adresie lokalnym. Polecenia `init` i `setup` zapisują konfigurację klienta — wykonuje
je właściciel albo agent na jego wyraźne polecenie.

## Polecenia CLI

| Polecenie | Zastosowanie |
|---|---|
| `serena project create [--language L] [--index] ŚCIEŻKA` | konfiguracja projektu (`.serena/project.yml`); `--index` od razu buduje indeks |
| `serena project index`, `index-file`, `health-check`, `is_ignored_path` | indeks symboli, kontrola stanu |
| `serena start-mcp-server --project ŚCIEŻKA` | serwer MCP; `--transport stdio|sse|streamable-http` (domyślnie stdio), `--host 127.0.0.1 --port 8000`, `--context`, `--mode`/`--add-mode`, `--language-backend LSP`, `--enable-web-dashboard false`, `--enable-gui-log-window false`, `--log-level WARNING`, `--tool-timeout`, `--project-from-cwd` |
| `serena tools list` | lista narzędzi z opisami |
| `serena context list`, `serena mode list` | konteksty (np. `agent`, `claude-code`, `ide`, `codex`, `desktop-app`) i tryby (`editing`, `interactive`, `planning`, `one-shot`, `no-memories`, `no-onboarding`, `query-projects`…) |
| `serena config`, `prompts`, `memories`, `print-system-prompt` | konfiguracja, szablony, pamięci, instrukcja systemowa |
| `serena init`, `setup` | konfiguracja globalna i pod klienta – zapisują pliki, uruchamiaj świadomie |

`serena-hooks activate|remind|auto-approve|cleanup [--client claude-code|codebuddy|vscode|codex|grok]`
– polecenia do hooków sesji agenta: `activate` (początek sesji – przypomnienie o aktywacji projektu),
`remind` (PreToolUse – przypomnienie o narzędziach symbolicznych zamiast `read_file`/`grep`),
`auto-approve` (zatwierdzanie narzędzi Sereny), `cleanup` (koniec sesji). Same nie zmieniają kodu. Pełny opis: skill `serena-hooks`.

Narzędzia MCP (28 w kontekście domyślnym `agent`, stan 10.10.2026): `get_symbols_overview`, `find_symbol`,
`find_referencing_symbols`, `find_declaration`, `find_implementations`, `get_diagnostics_for_file`,
`rename_symbol`, `replace_symbol_body`, `insert_before_symbol`, `insert_after_symbol`,
`safe_delete_symbol`, `replace_content`, `replace_in_files`, `search_for_pattern`, `read_file`,
`create_text_file`, `list_dir`, `find_file`, `execute_shell_command`, pamięci (`write_memory`,
`read_memory`, `list_memories`, `edit_memory`, `rename_memory`, `delete_memory`) i zarządzanie
(`activate_project`, `get_current_config`, `onboarding`).

## Co zostaje po pracy

Serena zapisuje w dwóch miejscach. W katalogu konta (`SERENA_HOME`) trzyma pobrane serwery
języka, dzienniki i pamięci globalne — to pamięć podręczna, którą można usunąć, gdy zabraknie
miejsca. W katalogu projektu zakłada `.serena/`: plik `project.yml` i katalog `memories/` dzielą
się wiedzą o projekcie z zespołem, więc trafiają do repozytorium; `cache/` z indeksem symboli
i lokalne ustawienia zostają poza nim. Po zakończeniu pracy sprawdź, czy żaden proces serwera
nie został w tle (`pgrep -f start-mcp-server`), zwłaszcza po serwerze uruchomionym przez HTTP.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `serena` · danaco-id-0876 · plik `references/environment-and-cli.md`
