---
name: luacheck
description: "Wykrywa w kodzie Lua nieużywane zmienne i argumenty, zmienne globalne ustawiane przypadkiem, odwołania do niezdefiniowanych nazw, cienie zmiennych, nieosiągalny kod, zbyt długie wiersze i błędy składni (luacheck 1.2, Lua 5.1–5.4, LuaJIT). Konfiguracja .luacheckrc, biblioteki standardowe dla Neovim, Roblox i gier (std), formaty plain, JUnit, TAP. Używaj zawsze przy przeglądzie i w CI kodu Lua, przy „zlintuj lua”, „luacheck”, „globalna zmienna w lua”. Formatowanie robi stylua."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1298
  program: luacheck
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.2.0"
---

# luacheck: analiza statyczna Lua

luacheck czyta pliki Lua i raportuje ostrzeżenia z kodami (W111 ustawienie globalnej, W113 dostęp do niezdefiniowanej, W211 nieużywana zmienna lokalna i inne) oraz błędy składni (E011). Kod wyjścia: 0 brak ostrzeżeń, 1 są ostrzeżenia, 2 są błędy składni, 3 błąd uruchomienia. Środowisko (`std`, `globals`) ustawia `.luacheckrc`, aby nie zgłaszać zmiennych hosta (np. `vim`).

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| błędy i nieużywane zmienne w Lua | **luacheck** |
| formatowanie Lua | `stylua` |
| lint Go | `golangci-lint` |
| lint JavaScript i TypeScript | `eslint`, `biome` |
| kontrola przed scaleniem | `danaco-quality-check` |

## Przepisy

### Ostrzeżenia z kodami

`--no-color` usuwa sekwencje kolorów, `--codes` dopisuje kody ostrzeżeń.

```bash przepis
cat > zle.lua <<'E'
local function suma(a, b)
  local nieuzywana = 5
  wynik = a + b
  return wynik
end
print(suma(1, 2), brak_zmiennej)
E
luacheck --no-color --codes zle.lua > wynik.txt || echo "kod=$?"
grep -E 'W211|W111|W113' wynik.txt | head -n 5
grep 'Total' wynik.txt
# oczekiwane: kod=1
# oczekiwane: unused variable
# oczekiwane: Total: 4 warnings / 0 errors in 1 file
```

### Konfiguracja .luacheckrc dla środowiska hosta

`globals` wyłącza ostrzeżenia o nazwach dostarczanych przez host; `std` ustawia bibliotekę standardową.

```bash przepis
cat > zle.lua <<'E'
local function suma(a, b)
  local nieuzywana = 5
  wynik = a + b
  return wynik
end
print(suma(1, 2), brak_zmiennej)
E
printf 'std = "lua54"\nglobals = {"brak_zmiennej", "wynik"}\nunused_args = false\n' > .luacheckrc
luacheck --no-color zle.lua > wynik.txt || true
grep 'Total' wynik.txt
# oczekiwane: Total: 1 warning / 0 errors in 1 file
```

### Format dla CI: plain i JUnit

`--formatter plain` daje jeden wiersz na ostrzeżenie, `JUnit` raport dla systemów CI.

```bash przepis
cat > zle.lua <<'E'
local function suma(a, b)
  local nieuzywana = 5
  wynik = a + b
  return wynik
end
print(suma(1, 2), brak_zmiennej)
E
luacheck --formatter plain zle.lua | head -n 1 || true
luacheck --formatter JUnit zle.lua | grep -c '<testcase' || true
# oczekiwane: zle.lua:2:9: unused variable
# oczekiwane: 4
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sekwencje `[0m` w pliku wyniku | kolory włączone także przy przekierowaniu | `--no-color` w skryptach i CI |
| setki ostrzeżeń o niezdefiniowanych nazwach | kod hosta (Neovim `vim`, Roblox) nieznany | `std` i `globals` w `.luacheckrc` |
| `unused argument` w callbackach | ustalone sygnatury nieużywają wszystkich argumentów | `unused_args = false` albo nazwa zaczynająca się od `_` |
| kod wyjścia 1 mimo drobnych uwag | każde ostrzeżenie daje kod 1 | `--no-max-line-length`, `ignore = {"211"}` w konfiguracji; w CI akceptuj tylko kod 0 |
| pliki zewnętrzne w wyniku | luacheck przechodzi katalogi rekurencyjnie | `exclude_files = {"vendor/**"}` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `luacheck` · danaco-id-1298 · plik `SKILL.md`
