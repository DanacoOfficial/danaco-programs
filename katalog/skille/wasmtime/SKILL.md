---
name: wasmtime
description: "wasmtime 49.0.1 uruchamia moduły WebAssembly i WASI poza przeglądarką: run z argumentami, zmiennymi (--env) i katalogami (--dir), wywołanie dowolnej eksportowanej funkcji (--invoke), limity paliwa, czasu i pamięci (-W fuel, timeout, max-memory-size), kompilacja wstępna i uruchamianie niezaufanego kodu w piaskownicy. Używaj zawsze, gdy trzeba uruchomić lub przetestować plik .wasm na serwerze, sprawdzić wynik modułu z emcc -sSTANDALONE_WASM albo ograniczyć czas i zasoby obcego modułu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0912
  program: wasmtime
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "49.0.1"
---

# wasmtime

Środowisko uruchomieniowe WebAssembly z kompilacją Cranelift. Moduł działa w piaskownicy: bez jawnych
uprawnień nie widzi plików, zmiennych środowiskowych ani sieci. To główna cecha, którą trzeba znać
przed uruchomieniem czegokolwiek obcego.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `wasmtime` → `/danaco-nexus/danaco-programs/kod/wasmtime/program/wasmtime`, wersja 49.0.1 |
| podpolecenia | `run`, `compile`, `serve`, `wast`, `explore`, `objdump`, `hot-blocks`, `wizer`, `settings`, `config` |
| pamięć kompilacji | `~/.cache/wasmtime` (dowiązanie do pamięci konta); po zmianie wersji można wyczyścić |
| stdin | dziedziczony: bez `</dev/null` moduł czytający stdin czeka na terminal |

## Uprawnienia modułu

| Potrzeba | Opcja |
|---|---|
| argumenty `argv` | `wasmtime run x.wasm a b` |
| zmienna środowiskowa | `--env KLUCZ=WARTOŚĆ` (lub `-S inherit-env` dla wszystkich) |
| katalog hosta | `--dir ŚCIEŻKA` albo `--dir HOST::GOŚĆ` |
| konkretna funkcja zamiast `_start` | `--invoke nazwa x.wasm arg1 arg2` |
| limit instrukcji | `-W fuel=N` |
| limit czasu | `-W timeout=2s` |
| limit pamięci | `-W max-memory-size=BAJTY` |
| sieć | `-S inherit-network` (domyślnie wyłączona) |

## Przepisy

### Program z `main`, argumentami i zmienną

```bash przepis
cat > e.c <<'EOF'
#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){const char*a=getenv("A");printf("A=%s argc=%d\n",a?a:"brak",c);return 0;}
EOF
emcc e.c -O2 -sSTANDALONE_WASM -o e.wasm 2>/dev/null
wasmtime run e.wasm
wasmtime run --env A=1 e.wasm x y
# oczekiwane: A=brak argc=1
# oczekiwane: A=1 argc=3
```

### Wywołanie funkcji biblioteki

```bash przepis
cat > m.wat <<'EOF'
(module (func (export "dodaj") (param i32 i32) (result i32) local.get 0 local.get 1 i32.add))
EOF
wat2wasm m.wat -o m.wasm
wasmtime run --invoke dodaj m.wasm 2 3 2>/dev/null
# oczekiwane: 5
```

### Paliwo zatrzymuje pętlę nieskończoną

```bash przepis
cat > p.wat <<'EOF'
(module (func (export "_start") (loop $l br $l)))
EOF
wat2wasm p.wat -o p.wasm
wasmtime run -W fuel=100000 p.wasm 2>&1 | grep -o 'all fuel consumed' || true
wasmtime run -W timeout=1s p.wasm 2>&1 | grep -o 'trap: interrupt' || true
# oczekiwane: all fuel consumed
# oczekiwane: trap: interrupt
```

### Katalog widoczny dla modułu tylko z `--dir`

```bash przepis
cat > pre.wat <<'EOF'
(module
  (import "wasi_snapshot_preview1" "fd_prestat_get" (func $prestat (param i32 i32) (result i32)))
  (import "wasi_snapshot_preview1" "proc_exit" (func $exit (param i32)))
  (memory (export "memory") 1)
  (func (export "_start") (call $exit (call $prestat (i32.const 3) (i32.const 0)))))
EOF
wat2wasm pre.wat -o pre.wasm
wasmtime run pre.wasm || echo "bez --dir kod=$?"
wasmtime run --dir . pre.wasm && echo "z --dir kod=0"
# oczekiwane: bez --dir kod=8
# oczekiwane: z --dir kod=0
```

Kod 8 to `EBADF`: katalog nie jest udostępniony. Moduł ze zwykłym `fopen` z `emcc -sSTANDALONE_WASM`
mimo `--dir` dostaje `Operation not permitted` (warstwa plików Emscriptena nie używa preopen WASI);
dla takich modułów dane idą przez stdin i argumenty.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unknown import: env::…` | moduł z `emcc -o x.js` (host JavaScript) | zbuduj z `-sSTANDALONE_WASM` albo uruchom w Node |
| `no func export named main` | `--invoke` dla `main` | `main` wywołuje samo `run`; `--invoke` dla funkcji |
| ostrzeżenie `--invoke … is experimental` | funkcja z argumentami lub wynikiem | niegroźne, wynik jest poprawny |
| proces wisi | moduł czyta stdin z terminala | `</dev/null` albo potok |
| `unexpected argument '--fuel'` | limity są pod `-W` | `-W fuel=N`, `-W timeout=…` |
| zmienna hosta niewidoczna | moduł nie dziedziczy środowiska | `--env` |
| moduł nie widzi plików | brak preopen | `--dir` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/piaskownica-i-limity.md` | uruchamianie niezaufanego modułu: limity, sieć, katalogi, wybór opcji |
| `references/kompilacja-i-diagnoza.md` | `compile`, `.cwasm`, `explore`, `hot-blocks`, rozwiązywanie błędów importu |
| `scripts/uruchom-z-limitami.sh` | gotowe uruchomienie obcego modułu z paliwem, czasem i pamięcią |
| `assets/prestat.wat` | moduł testowy sprawdzający, czy katalog został udostępniony |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wasmtime` · danaco-id-0912 · plik `SKILL.md`
