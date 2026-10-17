---
name: stylua
description: "Formatuje kod Lua 5.1–5.4, LuaJIT i Luau jednym deterministycznym stylem: odstępy, wcięcia, łamanie długich wierszy, cudzysłowy, nawiasy wywołań (StyLua 2.6). Tryb --check zwraca kod 1 i różnicę, gdy plik wymaga formatowania. Używaj zawsze przy pracy z Lua (Neovim, Roblox, gry, skrypty osadzone, wtyczki), gdy trzeba ujednolicić styl, wymusić go w CI albo przed commitem, przy „sformatuj lua”, „stylua”. Błędy i nieużywane zmienne wykrywa luacheck."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1297
  program: stylua
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.6.0"
---

# stylua: formatowanie Lua i Luau

StyLua przepisuje plik według własnego stylu (`stylua.toml` lub `.stylua.toml`: `indent_type`, `indent_width`, `column_width`, `quote_style`, `call_parentheses`). Domyślnie wcięcie tabulatorem, 120 kolumn, podwójne cudzysłowy. Nie zmienia znaczenia kodu, więc można go uruchamiać bez obaw o logikę; nie wykrywa też błędów — od tego jest luacheck.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| formatowanie Lua i Luau | **stylua** |
| błędy, nieużywane i globalne zmienne w Lua | `luacheck` |
| formatowanie Go | `gofmt`, `golangci-lint fmt` |
| formatowanie wielu języków naraz | `prettier`, `dprint` |
| kontrola jakości przed scaleniem | `danaco-quality-check` |

## Przepisy

### Kontrola formatu z kodem wyjścia

`--check` nie zmienia pliku, wypisuje różnicę i kończy się kodem 1.

```bash przepis
cat > zle.lua <<'E'
local function suma(a,b)
  local wynik = a+b
  return  wynik
end
local t = {1,2,
 3}
print(suma(1,2), t[1])
E
stylua --check zle.lua > roznica.txt 2>&1 || echo "kod=$?"
grep -c 'Diff in zle.lua' roznica.txt
# oczekiwane: kod=1
# oczekiwane: 1
```

### Formatowanie na miejscu

Bez `--check` plik jest przepisywany; wynik jest stabilny (drugi przebieg nic nie zmienia).

```bash przepis
cat > zle.lua <<'E'
local function suma(a,b)
  local wynik = a+b
  return  wynik
end
local t = {1,2,
 3}
print(suma(1,2), t[1])
E
stylua zle.lua
grep -E 'local function suma\(a, b\)' zle.lua
stylua --check zle.lua && echo stabilny
# oczekiwane: local function suma(a, b)
# oczekiwane: stabilny
```

### Konfiguracja: spacje zamiast tabulatorów

Plik `stylua.toml` obok kodu zmienia wcięcia; opcje: `indent_type`, `indent_width`, `column_width`.

```bash przepis
cat > zle.lua <<'E'
local function suma(a,b)
  local wynik = a+b
  return  wynik
end
local t = {1,2,
 3}
print(suma(1,2), t[1])
E
printf 'indent_type = "Spaces"\nindent_width = 2\n' > stylua.toml
stylua zle.lua
grep -E '^  local wynik = a \+ b' zle.lua
# oczekiwane:   local wynik = a + b
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w wyniku tabulatory zamiast spacji | domyślny styl to tabulatory | `stylua.toml`: `indent_type = "Spaces"`, `indent_width = 2` |
| `--check` zwraca 1 mimo „dobrego” kodu | styl różni się od domyślnego | dopasuj `stylua.toml` do konwencji projektu zamiast formatować na siłę |
| Luau (Roblox) zgłasza błąd składni | domyślny dialekt to Lua 5.1 z rozszerzeniami | `syntax = "Luau"` w `stylua.toml` albo `--syntax Luau` |
| ukryte katalogi pomijane | domyślnie nie wchodzi do katalogów ukrytych | `--allow-hidden` |
| pliki z `vendor/` przeformatowane | stylua obejmuje wszystko, co wskaże | `.styluaignore` w składni gitignore |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stylua` · danaco-id-1297 · plik `SKILL.md`
