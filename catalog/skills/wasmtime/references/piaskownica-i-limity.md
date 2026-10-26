---
skill: wasmtime
danaco-id: danaco-id-0912
program: wasmtime
plik: references/piaskownica-i-limity.md
temat: "Uruchamianie niezaufanego modułu WASM: limity zasobów, katalogi, sieć, zmienne"
---
# Piaskownica i limity

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy uruchamiasz moduł pochodzący od klienta lub z sieci, albo gdy musisz dobrać
limity do zadania.

## Domyślne uprawnienia

Moduł WASI domyślnie ma: stdin, stdout, stderr, zegar i losowość. Nie ma plików, zmiennych środowiska
ani sieci. Każde rozszerzenie podajesz jawnie, więc polecenie uruchomienia dokumentuje uprawnienia.

## Limity

| Opcja | Znaczenie | Zachowanie po przekroczeniu |
|---|---|---|
| `-W fuel=N` | liczba jednostek paliwa (w przybliżeniu instrukcji) | pułapka `all fuel consumed by WebAssembly` |
| `-W timeout=2s` | czas ścienny wykonania | pułapka `interrupt` |
| `-W max-memory-size=BAJTY` | górna granica pamięci liniowej | `memory.grow` zwraca -1, malloc kończy się niepowodzeniem |
| `-W max-wasm-stack=BAJTY` | wielkość stosu | pułapka przepełnienia stosu |

Paliwo daje powtarzalne ograniczenie niezależne od obciążenia serwera, timeout chroni przed
blokującym wywołaniem systemowym. W skrypcie używaj obu. Kod wyjścia po pułapce jest niezerowy.

## Pliki i zmienne

- `--dir /ścieżka/hosta` udostępnia katalog pod tą samą nazwą; `--dir /host::/gosc` zmienia nazwę widzianą przez moduł.
- `--dir` daje odczyt i zapis w całym katalogu. Dla danych wejściowych skopiuj pliki do katalogu roboczego zamiast podawać katalog z innymi danymi.
- `--env KLUCZ=WARTOŚĆ` przekazuje pojedynczą zmienną; `-S inherit-env` przekazuje całe środowisko — nie używaj dla obcych modułów.
- Sprawdzenie, czy katalog jest widoczny: `assets/prestat.wat` (kod 0 — widoczny, 8 — brak).

## Sieć

Domyślnie brak. `-S inherit-network` daje pełny dostęp do sieci hosta; dla obcego modułu pozostaw wyłączone.

## Ograniczenie modułów z Emscriptena

Moduł `emcc -sSTANDALONE_WASM` używa własnej warstwy plików: `fopen` kończy się błędem `Operation not
permitted` także z `--dir`. Dane dla takiego modułu przekaż przez stdin (`wasmtime run x.wasm < wejscie.txt`)
lub argumenty.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wasmtime` · danaco-id-0912 · plik `references/piaskownica-i-limity.md`
