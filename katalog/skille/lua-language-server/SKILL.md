---
name: lua-language-server
description: "Serwer języka Lua (LuaLS 3.19, LSP po stdio) z trybem wsadowym --check: diagnostyka całego katalogu bez edytora (niezdefiniowane globale, niezgodne typy z adnotacji ---@param, nieużywane zmienne), wynik czytelny albo JSON w kształcie LSP Diagnostic, konfiguracja w .luarc.json, a w trybie LSP symbole, definicje, opis typów i diagnostyka dla agenta albo edytora. Używaj zawsze, gdy pada „lua-language-server”, „LuaLS”, „sprawdź skrypty Lua”, „lint Lua w CI”, „filtry Pandoc w Lua”, „konfiguracja Neovim w Lua”, „skrypty gier Lua”, „nawigacja po kodzie Lua”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/lua-language-server); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0777
  program: lua-language-server
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.19.1"
---

# lua-language-server — LuaLS

LuaLS analizuje kod Lua (5.1–5.4, LuaJIT) z wnioskowaniem typów i adnotacjami `---@param`,
`---@return`, `---@class`. Ma dwa tryby: serwer LSP po stdio (bez argumentów) i wsadową diagnostykę
katalogu `--check`, która nie potrzebuje edytora.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lua-language-server` → nakładka `bin/lua-language-server` → `kod/lua-language-server/program/bin/lua-language-server` |
| wersja | 3.19.1 (`serverInfo`: `sumneko.lua 3.19.1`) |
| dzienniki i metadane | nakładka dopisuje `--logpath` i `--metapath` w `$XDG_CACHE_HOME/lua-language-server` (pamięć konta) |
| czas | `--check` małego katalogu ok. 0,4 s |

Kod wyjścia `--check`: **0** — brak problemów na progu `--checklevel`, **1** — są problemy
(sprawdzone 10.10.2026). Szczegóły do raportu bierz z JSON.

## Przepisy

### Diagnostyka katalogu w JSON

```bash przepis
mkdir p
printf 'local function dodaj(a, b)\n  return a + b\nend\nwynik = dodaj(1, 2)\nprint(niezdefiniowana)\n---@param n integer\nlocal function f(n) return n end\nf("x")\n' > p/a.lua
lua-language-server --check=p --check_format=json --check_out_path=wynik.json > /dev/null 2>&1 || echo "kod=$?"
python3 -c "import json; [print(x['code'], x['range']['start']['line'] + 1) for l in json.load(open('wynik.json')).values() for x in l]"
# oczekiwane: kod=1
# oczekiwane: undefined-global 5
# oczekiwane: param-type-mismatch 8
```

JSON jest słownikiem `uri pliku → lista Diagnostic` (pola `code`, `message`, `range`, `severity`
1–4, `source`). Plik wynikowy nie powstaje, gdy problemów nie ma — sprawdzaj jego istnienie.

### Próg ważności i wynik dla człowieka

```bash przepis
mkdir p
printf 'wynik = 1\nprint(wynik)\n' > p/a.lua
lua-language-server --check=p --check_format=pretty 2>&1 | tail -1
lua-language-server --check=p --checklevel=Information --check_format=pretty > info.txt 2>&1 || echo "kod=$?"
grep -o -m1 'lowercase-global' info.txt
# oczekiwane: no problems found
# oczekiwane: kod=1
# oczekiwane: lowercase-global
```

`--checklevel` = `Error`, `Warning` (domyślnie), `Information`, `Hint`. Wynik `pretty` ma kody kolorów
ANSI i pasek postępu — do skryptów używaj JSON.

### Globale środowiska w .luarc.json

```bash przepis
mkdir p
printf 'vim.opt.number = true\nprint(love)\n' > p/init.lua
lua-language-server --check=p --check_format=pretty > przed.txt 2>&1 || echo "kod=$?"
grep -o 'undefined-global' przed.txt | wc -l
printf '{"diagnostics.globals": ["vim", "love"]}' > p/.luarc.json
lua-language-server --check=p --check_format=pretty 2>&1 | tail -1
# oczekiwane: kod=1
# oczekiwane: 2
# oczekiwane: no problems found
```

Neovim (`vim`), LÖVE (`love`), filtry Pandoc (`pandoc`, `PANDOC_VERSION`) i silniki gier dostarczają
globale, których LuaLS nie zna — dopisz je do `.luarc.json` w katalogu projektu zamiast wyłączać
regułę. Tam też `runtime.version` (np. `"LuaJIT"`) i `workspace.library`.

### Serwer LSP: symbole, definicja, typ, diagnostyka

```bash przepis
printf 'local function dodaj(a, b)\n  return a + b\nend\nwynik = dodaj(1, 2)\nprint(niezdefiniowana)\n---@param n integer\nlocal function f(n) return n end\nf("x")\n' > a.lua
python3 "$SKILL_DIR/scripts/lsp-sesja.py" a.lua --symbole --definicja 4:10 --hover 7:16 --diagnostyka \
  --czekaj 3 --limit 60 -- lua-language-server
# oczekiwane: serwer: sumneko.lua 3.19.1
# oczekiwane: definicja: a.lua:1:16
# oczekiwane: hover: ```lua function f(n: integer) -> integer ```
# oczekiwane: undefined-global Undefined global `niezdefiniowana`.
```

Pozycje `wiersz:kolumna` liczone od 1. Serwer przysyła diagnostykę sam po otwarciu pliku
(`publishDiagnostics`), w tym podpowiedzi stylu (`lowercase-global`).

## Pułapki

- **Kod 1 przy problemach** — w skryptach z `set -e` dopisz `|| true` i oceniaj wynik z JSON.
- **Globale z gier i Neovima** zgłaszane jako niezdefiniowane — `.luarc.json`, `diagnostics.globals`.
- **Wersja Lua** domyślnie 5.4 — dla LuaJIT i 5.1 ustaw `runtime.version`, inaczej np. `goto`
  albo operatory bitowe dają fałszywe błędy.
- **Pamięć metadanych** rośnie w katalogu konta; po aktualizacji programu usuń stary
  `$XDG_CACHE_HOME/lua-language-server/meta`.

## Kiedy nie lua-language-server

- uruchomienie skryptu — interpreter Lua w projekcie (filtry Pandoc uruchamia `pandoc --lua-filter`);
- inne języki — ich serwery (`gopls`, `jdtls`, `kotlin-lsp`, `phpactor`); Markdown — `marksman`.

## Pliki paczki

- `scripts/lsp-sesja.py` — klient LSP po stdio: `PLIK [--symbole] [--definicja W:K] [--odwolania W:K]
  [--hover W:K] [--diagnostyka] [--jezyk ID] [--czekaj S] [--limit S] -- POLECENIE`; uruchamiaj w
  katalogu projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lua-language-server` · danaco-id-0777 · plik `SKILL.md`
