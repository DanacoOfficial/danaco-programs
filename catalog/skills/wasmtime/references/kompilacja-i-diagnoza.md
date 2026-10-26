---
skill: wasmtime
danaco-id: danaco-id-0912
program: wasmtime
plik: references/kompilacja-i-diagnoza.md
temat: "Kompilacja wstępna, podgląd kodu natywnego i diagnoza błędów importu w wasmtime"
---
# Kompilacja i diagnoza

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy start modułu jest wolny, gdy moduł trzeba uruchamiać wielokrotnie, albo gdy
`wasmtime` kończy się błędem tworzenia instancji.

## Kompilacja wstępna

```bash
wasmtime compile x.wasm -o x.cwasm
wasmtime run --allow-precompiled x.cwasm
```

Plik `.cwasm` jest zależny od wersji wasmtime i procesora; uruchamiaj go tą samą wersją, która go zbudowała.
Zwykłe `run` zapisuje skompilowany kod w pamięci `~/.cache/wasmtime`, więc drugi start tego samego
modułu jest szybszy.

## Podgląd i profil

- `wasmtime explore x.wasm` — HTML z asemblerem obok instrukcji WASM (otwórz w przeglądarce).
- `wasmtime objdump x.cwasm` — kod natywny z pliku `.cwasm`.
- `wasmtime hot-blocks x.wasm` — najczęściej wykonywane bloki.
- `wasmtime wast plik.wast` — testy w formacie specyfikacji.

## Błędy tworzenia instancji

| Komunikat | Znaczenie | Działanie |
|---|---|---|
| `unknown import: env::nazwa has not been defined` | moduł oczekuje hosta JavaScript | `wasm-objdump -x -j Import`; zbuduj jako moduł WASI albo użyj Node |
| `unknown import: wasi_unstable::…` | stary interfejs preview0 | `-S preview0` |
| `no func export named …` | błędna nazwa przy `--invoke` | `wasm-objdump -x -j Export x.wasm` |
| `failed to parse WebAssembly module` | rozszerzenie spoza włączonych albo plik tekstowy | `wat2wasm`, `-W` z odpowiednią cechą |
| `wasm trap: unreachable` | `abort`, `assert` albo `__builtin_trap` w kodzie | błąd programu; skompiluj z `-g` i czytaj ślad |
| `wasm trap: out of bounds memory access` | wskaźnik poza pamięcią | błąd programu lub zbyt mała pamięć |

## Kolejność diagnozy

1. `wasm-validate x.wasm`.
2. `wasm-objdump -x -j Import x.wasm` i dopasuj hosta.
3. `wasmtime run x.wasm </dev/null` — bez opcji, żeby zobaczyć domyślne zachowanie.
4. Dodawaj `--env`, `--dir` i limity po jednym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wasmtime` · danaco-id-0912 · plik `references/kompilacja-i-diagnoza.md`
