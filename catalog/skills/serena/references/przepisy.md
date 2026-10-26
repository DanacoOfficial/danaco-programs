---
skill: serena
danaco-id: danaco-id-0876
program: serena
plik: references/przepisy.md
temat: "Dziesięć przepisów Sereny: projekt, klient MCP, zmiana nazwy, diagnostyka, TypeScript, pamięć, konteksty, HTTP, klient, usuwanie"
---

# Serena – przepisy (sprawdzone 01.10.2026)

Kiedy czytać ten plik: gdy potrzebujesz konkretnego wywołania narzędzia Sereny z kodu Pythona (klient MCP) z zapisanym wynikiem, projektu TypeScript, pamięci projektu, trybu tylko do odczytu albo serwera HTTP.

Projekt próbny: repozytorium git z pakietem Pythona `pakiet/kwoty.py` (funkcja `brutto`, klasa
`Faktura` z metodą `suma_brutto`) i `pakiet/raport.py` (import i użycie obu).

### Przepis 1. Utworzenie projektu i indeks

```bash
cd projekt                                   # repozytorium git z czystym drzewem
serena project create --index --log-level WARNING .
# Generated project with language servers {python} at …/.serena/project.yml.
# Indexed files per language: python=3                                        (0,9 s)
serena project create --language typescript --index --log-level WARNING . < /dev/null   # projekt TS
```

Bez `--language` Serena zgaduje języki i przy niejasności **pyta** (`Enable vue (100.00% of source
files)? [y/N]`) – bez terminala kończy się `Aborted!`. W skryptach zawsze `--language …` i `< /dev/null`.
`.serena/.gitignore` wyklucza `cache/` i `project.local.yml`; `project.yml` i `memories/` można
wersjonować (wspólna konfiguracja i wiedza o projekcie dla zespołu i agentów).

### Przepis 2. Wywoływanie narzędzi Sereny ze skryptu (klient MCP)

```python
import sys; sys.path.insert(0, "/danaco-nexus/danaco-programs/catalog/skills/serena/scripts")
from klient_mcp import Mcp
SERENA = ["serena", "start-mcp-server", "--project", "projekt", "--enable-web-dashboard", "false",
          "--enable-gui-log-window", "false", "--log-level", "WARNING"]
with Mcp(SERENA) as m:
    print(len(m.narzedzia()))                                                    # 28 (10.10.2026)
    print(m.call("get_symbols_overview", {"relative_path": "pakiet/kwoty.py"}))
    # {"Function": ["brutto"], "Class": ["Faktura"]}
    print(m.call("find_symbol", {"name_path_pattern": "Faktura/suma_brutto", "include_body": True}))
    # [{"name_path": "Faktura/suma_brutto", "kind": "Method", "body_location": {"start_line": 12, …}, "body": "def suma_brutto…"}]
    print(m.call("find_referencing_symbols", {"name_path": "brutto", "relative_path": "pakiet/kwoty.py"}))
    # {"pakiet/kwoty.py": {"Method": [Faktura/suma_brutto …]}, "pakiet/raport.py": {"File": [import], "Function": [drukuj …]}}
```

Start serwera 0,8 s, trzy zapytania 2,2 s (pierwsze uruchamia Pyright). Odpowiedzi to JSON z nazwami,
zakresami wierszy (od 0) i fragmentami kodu wokół odwołań – agent dostaje dokładnie to, czego potrzebuje,
zamiast całych plików. `name_path` to ścieżka w drzewie symboli (`Klasa/metoda`); wzorzec w
`find_symbol` przyjmuje też samą nazwę.

### Przepis 3. Zmiana nazwy w całym projekcie i wstawienie funkcji

```python
with Mcp(SERENA) as m:
    m.call("rename_symbol", {"name_path": "brutto", "relative_path": "pakiet/kwoty.py", "new_name": "kwota_brutto"})
    # Successfully renamed 'brutto' to 'kwota_brutto' (2 changes applied)            (0,2 s)
    m.call("insert_after_symbol", {"name_path": "kwota_brutto", "relative_path": "pakiet/kwoty.py",
           "body": "\n\ndef kwota_vat(netto: float, stawka: float = 0.23) -> float:\n    \"\"\"Sam podatek VAT.\"\"\"\n    return round(netto * stawka, 2)\n"})
```

```bash
git diff --stat        # pakiet/kwoty.py | 9 +++++++--   pakiet/raport.py | 4 ++--
python3 -c "from pakiet.raport import drukuj; from pakiet.kwoty import Faktura; print(drukuj(Faktura([100, 50])))"
# Suma: 184.50, przykład: 123.00          ← kod działa po zmianie
```

`rename_symbol` zmienił definicję, wywołanie w metodzie, import i wywołanie w drugim pliku („2 changes”
= dwa pliki). Zawsze sprawdź `git diff` i uruchom testy po edycjach – Serena działa tak dobrze, jak
serwer języka (dynamiczne konstrukcje, `getattr`, napisy z nazwami nie zostaną zmienione).

### Przepis 4. Diagnostyka – błędy typów i niezdefiniowane nazwy

```python
with Mcp(SERENA) as m:
    print(m.call("get_diagnostics_for_file", {"relative_path": "pakiet/raport.py"}))
# {"pakiet/raport.py": {"Error": {"zly": [{"message": "\"nieznana_zmienna\" is not defined",
#   "range": {"start": {"line": 8, "character": 11}, …}, "code": "reportUndefinedVariable", "source": "Pyright"}]}}}
```

Pusty wynik `{}` = brak problemów (tak było przed dopisaniem błędnej funkcji). Błędy są pogrupowane
według symbolu (`zly`), więc agent od razu wie, którą funkcję poprawić. Po każdej serii edycji
symbolicznych sprawdź diagnostykę zmienionych plików – to szybsze niż pełne `basedpyright`/`tsc` na
całym projekcie.

### Przepis 5. Projekt TypeScript

```bash
serena project create --language typescript --index --log-level WARNING . < /dev/null   # 2,0 s, pobranie LS 26 MB
```

```python
with Mcp(["serena", "start-mcp-server", "--project", "ts", …]) as m:
    m.call("find_referencing_symbols", {"name_path": "vat", "relative_path": "a.ts"})
# {"b.ts": {"File": [import { vat } from "./a"], "Constant": [{"name_path": "x", … "export const x = vat(100);"}]}}
```

Pierwsze uruchomienie projektu TS z zapytaniami: 6,1 s (start typescript-language-server). Serwer
języka trafia do `SERENA_HOME/language_servers/static/TypeScriptLanguageServer` danego konta – inne konto
pobierze go ponownie (sieć wymagana przy pierwszym użyciu).

### Przepis 6. Pamięć projektu

```python
with Mcp(SERENA) as m:
    m.call("write_memory", {"memory_name": "konwencje", "content": "Kwoty zaokrąglamy do 2 miejsc funkcją round()."})
    print(m.call("list_memories", {}))          # {"memories": ["konwencje"]}
```

Pamięci to pliki Markdown w `projekt/.serena/memories/` (`konwencje.md`) – zwykłe pliki, które można
czytać, poprawiać i wersjonować w gicie. Dobre treści: konwencje kodu, polecenia budowy i testów,
architektura, pułapki projektu. Nie zapisuj w nich sekretów (repozytorium!).

### Przepis 7. Konteksty, tryby i ograniczenie narzędzi

| Uruchomienie | Liczba narzędzi | Brakuje (z listy kontrolnej) |
|---|---|---|
| domyślnie (`agent`) | 29 | – |
| `--context claude-code` | 21 | `read_file`, `create_text_file`, `execute_shell_command` (klient ma własne) |
| `--context ide` | 22 | te same |
| `--context agent --mode planning` | 28 | – |

Kontekst dopasowuje zestaw narzędzi do klienta (agent z własnym odczytem plików i powłoką nie dostaje
duplikatów). Projekt tylko do odczytu – w `.serena/project.yml`:

```yaml
read_only: true
excluded_tools: [execute_shell_command]
```

Sprawdzone: lista narzędzi nadal ma 29 pozycji, ale wywołanie `rename_symbol` kończy się
`Error executing tool rename_symbol: Tool 'rename_symbol' is not active. Active tools: ['activate_project',
'find_declaration', …, 'search_for_pattern']` (16 aktywnych, same odczyty). Ustawienie w
`project.local.yml` (dopisane na końcu) nie dało tego efektu w próbie – używaj `project.yml`.

### Przepis 8. Serwer MCP przez HTTP (streamable-http)

```bash
serena start-mcp-server --project proj --transport streamable-http --host 127.0.0.1 --port 8791 \
  --enable-web-dashboard false --enable-gui-log-window false --log-level WARNING &
curl -s -X POST http://127.0.0.1:8791/mcp -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1"}}}'
# HTTP/1.1 200 OK, server: uvicorn, mcp-session-id: …
# data: {"jsonrpc":"2.0","id":1,"result":{… "serverInfo":{"name":"Serena","version":"1.28.1"} …
#        "instructions":"CRITICAL: Before starting to work on a coding task, call the `initial_instructions` tool …"}}
```

Kolejne żądania wymagają nagłówka `mcp-session-id` z odpowiedzi. HTTP przydaje się, gdy kilka procesów
ma korzystać z jednego, już rozgrzanego serwera języka. Nasłuchuj **tylko na 127.0.0.1**; inny adres –
za zgodą właściciela. Po pracy zakończ proces (`pkill -f 'port 8791'`). Uwaga: `serverInfo.version`
(1.28.1) to wersja biblioteki MCP, a nie Sereny (1.7.0).

### Przepis 9. Podłączenie do klienta MCP i hooki sesji – WZORZEC

Konfiguracja serwera MCP w kliencie (format `mcpServers` używany m.in. przez Danaco Code CLI w pliku
projektu `.mcp.json`):

```json
{
  "mcpServers": {
    "serena": {
      "command": "/danaco-nexus/danaco-programs/bin/serena",
      "args": ["start-mcp-server", "--project-from-cwd", "--context", "claude-code",
               "--enable-web-dashboard", "false", "--enable-gui-log-window", "false"]
    }
  }
}
```

Hooki (sekcja `hooks` w ustawieniach klienta): `SessionStart` → `serena-hooks activate`, `PreToolUse` →
`serena-hooks remind` (i opcjonalnie `serena-hooks auto-approve`), `SessionEnd` → `serena-hooks cleanup`.
Nie wykonano: zgodnie z zasadami serwera **nie zmienia się ustawień Claude kont** – konfigurację w
`.mcp.json` projektu albo w ustawieniach konta wprowadza właściciel. Ścieżka nakładki (nie binarki ze
środowiska) jest ważna – tylko ona ustawia `SERENA_HOME`.

### Przepis 10. Podmiana ciała, bezpieczne usuwanie, wyszukiwanie wzorca

```python
with Mcp(SERENA) as m:
    m.call("replace_symbol_body", {"name_path": "kwota_vat", "relative_path": "pakiet/kwoty.py",
           "body": "def kwota_vat(netto: float, stawka: float = 0.23) -> float:\n    \"\"\"Sam podatek VAT.\"\"\"\n    return round(netto * stawka, 2)"})   # OK
    m.call("safe_delete_symbol", {"name_path_pattern": "kwota_brutto", "relative_path": "pakiet/kwoty.py"})
    # Cannot delete, the symbol kwota_brutto is referenced in: {"pakiet/kwoty.py": [18], "pakiet/raport.py": [0, 4]}
    m.call("safe_delete_symbol", {"name_path_pattern": "zly", "relative_path": "pakiet/raport.py"})       # OK – usunięta
    m.call("search_for_pattern", {"substring_pattern": "round\\(", "relative_path": "pakiet"})
    # {"pakiet/kwoty.py": ["  >   5:    return round(netto * (1 + stawka), 2)", "  >  10:    return round(netto * stawka, 2)"]}
```

`safe_delete_symbol` odmawia usunięcia używanego symbolu i podaje wiersze odwołań – bezpieczniejsze niż
kasowanie tekstu. `body` w `replace_symbol_body` to pełna definicja (z nagłówkiem `def`), bez wcięcia
pierwszego poziomu dla funkcji modułu. **Nazwy argumentów różnią się między narzędziami**:
`safe_delete_symbol` wymaga `name_path_pattern` (z `name_path` – błąd walidacji `Field required`),
a `rename_symbol`/`replace_symbol_body` – `name_path`. Schemat każdego narzędzia zwraca `tools/list`
(pole `inputSchema`) – sprawdzaj go zamiast zgadywać.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `serena` · danaco-id-0876 · plik `references/przepisy.md`
