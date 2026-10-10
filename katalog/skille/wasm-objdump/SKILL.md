---
name: wasm-objdump
description: "wabt 1.0.42: wasm-objdump pokazuje budowę modułu WebAssembly (sekcje, importy, eksporty, nazwy, deasemblacja), a wasm2wat, wat2wasm, wasm-validate, wasm-strip, wasm-stats i wasm-interp zamieniają format binarny na tekstowy WAT, walidują i czyszczą moduł. Używaj zawsze, gdy trzeba sprawdzić, co eksportuje lub importuje cudzy plik .wasm, dlaczego moduł nie startuje w hoście (unknown import), albo przeczytać lub napisać moduł jako tekst WAT."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0910
  program: wasm-objdump
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.0.42"
---

# wasm-objdump

Zestaw wabt 1.0.42 czyta moduły WebAssembly bez uruchamiania ich. Ten plik wskazuje, które polecenie
odpowiada na które pytanie, i co z wyniku wynika dla hosta, który ma moduł uruchomić.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `wasm-objdump`, `wasm2wat`, `wat2wasm`, `wasm-validate`, `wasm-strip`, `wasm-stats`, `wasm-interp`, `wasm2c`, `wat-desugar`, `wast2json`, `spectest-interp` |
| wersja | 1.0.42 (`--version`) |
| wejście | wyłącznie binarny `.wasm`; tekst `.wat` najpierw przez `wat2wasm` |

## Które polecenie na które pytanie

| Pytanie | Polecenie |
|---|---|
| co moduł eksportuje i importuje | `wasm-objdump -x x.wasm` |
| jakie ma sekcje i ile zajmują | `wasm-objdump -h x.wasm` |
| kod funkcji instrukcja po instrukcji | `wasm-objdump -d x.wasm` |
| tylko jedna sekcja | `wasm-objdump -x -j Export x.wasm` |
| moduł jako tekst do czytania i edycji | `wasm2wat x.wasm -o x.wat` |
| tekst z powrotem do binarnego | `wat2wasm x.wat -o x.wasm` |
| czy plik jest poprawnym modułem | `wasm-validate x.wasm` (kod 0 = poprawny) |
| usunięcie sekcji nazw i debug | `wasm-strip x.wasm` (nadpisuje plik) |
| liczba instrukcji każdego rodzaju | `wasm-stats x.wasm` |

## Przepisy

### Eksporty modułu bibliotecznego

```bash przepis
cat > m.wat <<'EOF'
(module
  (func (export "dodaj") (param i32 i32) (result i32) local.get 0 local.get 1 i32.add)
  (func (export "podwoj") (param i32) (result i32) local.get 0 i32.const 2 i32.mul))
EOF
wat2wasm m.wat -o m.wasm
wasm-objdump -x -j Export m.wasm
# oczekiwane: func[0] <dodaj> -> "dodaj"
# oczekiwane: func[1] <podwoj> -> "podwoj"
```

### Walidacja i kod wyjścia

```bash przepis
cat > v.wat <<'EOF'
(module (func (export "f") (result i32) i32.const 7))
EOF
wat2wasm v.wat -o v.wasm
wasm-validate v.wasm && echo moduł poprawny
printf 'to nie jest wasm' > zly.wasm
wasm-validate zly.wasm 2>/dev/null || echo moduł odrzucony
# oczekiwane: moduł poprawny
# oczekiwane: moduł odrzucony
```

### Deasemblacja i powrót do tekstu

```bash przepis
cat > d.wat <<'EOF'
(module (func (export "suma") (param i32 i32) (result i32) local.get 0 local.get 1 i32.add))
EOF
wat2wasm d.wat -o d.wasm
wasm-objdump -d d.wasm | grep -c 'i32.add'
wasm2wat d.wasm | grep '(export "suma"'
# oczekiwane: 1
# oczekiwane: (export "suma" (func 0))
```

### Importy: czy moduł wystartuje bez hosta

```bash przepis
cat > i.wat <<'EOF'
(module
  (import "env" "zapisz" (func $zapisz (param i32)))
  (func (export "start") i32.const 1 call $zapisz))
EOF
wat2wasm i.wat -o i.wasm
wasm-objdump -x -j Import i.wasm
# oczekiwane: env.zapisz
```

Import z przestrzeni `env` oznacza host JavaScript (moduł z `emcc -o x.js`); bez niego `wasmtime`
odpowie `unknown import`. Importy `wasi_snapshot_preview1.*` obsługuje `wasmtime` sam.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie nic nie wypisuje | brak flagi (`-h`, `-x`, `-d`) | podaj flagę |
| `unexpected token` w `wat2wasm` | rozszerzenie spoza podstawowego zestawu | `--enable-gc`, `--enable-threads` itd. |
| `wasm-strip` zmienił plik | działa w miejscu | kopiuj plik albo strip na wyniku końcowym |
| w `-d` brak nazw funkcji | moduł bez sekcji nazw | zbuduj z `-g` albo odczytuj indeksy |
| `wat2wasm` odrzuca poprawny tekst | pole `(export ...)` przed definicją typu | zachowaj kolejność sekcji |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/odczyt-modulu.md` | badanie cudzego modułu: sekcje, typy, importy hosta, nazwy, pamięć, rozmiar |
| `references/pisanie-wat.md` | moduł pisany ręcznie jako tekst: funkcje, pamięć, dane, tabele, testy w `wasmtime` |
| `scripts/podsumowanie-modulu.sh` | szybki raport: rozmiar, eksporty, importy, hosty, wskazanie, czym uruchomić |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wasm-objdump` · danaco-id-0910 · plik `SKILL.md`
