---
name: rust-analyzer
description: "Serwer języka Rust (LSP) i analiza projektu z wiersza poleceń (rust-analyzer 1.98.1): diagnostyka całego crate'a bez edytora (diagnostics, kod 1 przy błędzie), indeks SCIP i LSIF dla wyszukiwarek kodu, statystyki analizy, drzewo składni i symbole pliku ze stdin, LSP na stdio dla edytora albo agenta. Używaj, gdy trzeba sprawdzić błędy typów w projekcie Rust szybciej niż pełną kompilacją, zbudować indeks kodu, podłączyć LSP albo gdy pada „rust-analyzer”, „diagnostyka Rusta bez edytora”, „indeks SCIP”. Uwaga: podpolecenia ssr, search i unresolved-references w tej wersji kończą się paniką."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (pośrednik rustup w bin/rust-analyzer); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0857
  program: rust-analyzer
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.98.1"
---

# rust-analyzer — LSP i analiza Rusta bez edytora

rust-analyzer 1.98.1 (komponent toolchainu stable). Bez argumentów działa jako serwer LSP na stdio; podpolecenia CLI analizują projekt z `Cargo.toml` albo `rust-project.json`. Analiza ładuje crate przez `cargo metadata` i uruchamia skrypty budowy (`cargo check`), więc zależności muszą być dostępne w `CARGO_HOME` konta.

## Kiedy rust-analyzer, a kiedy inny program

| Zadanie | Program |
|---|---|
| błędy typów w całym crate bez budowania binarek | **rust-analyzer diagnostics** albo `cargo check` |
| indeks kodu dla wyszukiwarki (Sourcegraph, scip) | **rust-analyzer scip** |
| LSP dla edytora lub agenta | **rust-analyzer** (stdio) |
| lint stylu i idiomów | `cargo clippy` |
| zamiana wzorców w wielu plikach | `ast-grep` (w tej wersji `rust-analyzer ssr` pada) |
| struktura modułów i graf zależności | `cargo-modules` |

## Podpolecenia sprawdzone na serwerze

| Podpolecenie | Stan 10.10.2026 |
|---|---|
| `diagnostics KATALOG [--severity error\|warning\|weak]` | działa; kod 1 i `Error: diagnostic error detected` przy błędzie, 0 przy czystym projekcie; ok. 3 s na mały crate |
| `scip KATALOG` | działa; plik `index.scip` w bieżącym katalogu |
| `lsif KATALOG` | działa; JSON LSIF na stdout |
| `analysis-stats KATALOG` | działa; statystyki i czas, ok. 5 s i 660 MB na mały crate; linia `Failed to create perf counter: Permission denied` to skutek `perf_event_paranoid=4`, nie błąd |
| `parse`, `symbols`, `highlight` (plik na stdin) | działają |
| `ssr`, `search`, `unresolved-references` | **panika** `Try to use attached db, but not db is attached` — nie używaj |

## Zasady

- Pozycje w wyniku `diagnostics` są liczone od 0 (`LineCol { line: 1, col: 17 }` = wiersz 2, kolumna 18).
- Kod wyjścia 1 i długi ślad stosu `anyhow` po `diagnostic error detected` to wynik analizy, nie awaria programu.
- `--severity` przyjmuje `error`, `warning`, `weak`; nieznana wartość kończy się `can't parse --severity`.
- Pojedynczego pliku `.rs` poza projektem nie przeanalizuje — potrzebny `Cargo.toml` albo `rust-project.json`.
- LSP: komunikaty z nagłówkiem `Content-Length`; po `initialize` serwer odpowiada listą możliwości (hover, completion, rename…).

## Przepisy

### 1. Diagnostyka projektu z błędem typu

```bash przepis
cargo new --vcs none -q --lib ra && cd ra
printf 'pub fn f() -> i32 {\n    let x: i32 = "tekst";\n    x\n}\n' > src/lib.rs
rust-analyzer diagnostics . > diag.txt 2>&1 || echo "kod $?"
grep -o 'RustcHardError("E0308")' diag.txt
# oczekiwane: kod 1
# oczekiwane: RustcHardError("E0308")
```

### 2. Indeks SCIP dla wyszukiwarki kodu

```bash przepis
cargo new --vcs none -q --lib idx && cd idx
printf 'pub fn dodaj(a: i32, b: i32) -> i32 { a + b }\npub fn uzyj() -> i32 { dodaj(1, 2) }\n' > src/lib.rs
rust-analyzer scip . 2>&1 | grep 'Generating SCIP finished'
test -s index.scip && echo "indeks gotowy"
# oczekiwane: Generating SCIP finished
# oczekiwane: indeks gotowy
```

### 3. Symbole pliku i odpowiedź LSP na initialize

```bash przepis
printf 'pub fn dodaj(a: i32, b: i32) -> i32 { a + b }\n' | rust-analyzer symbols | grep -o 'label: "dodaj"'
B='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":null,"rootUri":null,"capabilities":{}}}'
printf 'Content-Length: %d\r\n\r\n%s' ${#B} "$B" | timeout 15 rust-analyzer > lsp.txt 2>/dev/null || true
grep -o '"hoverProvider":true' lsp.txt
# oczekiwane: label: "dodaj"
# oczekiwane: "hoverProvider":true
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `panicked … Try to use attached db, but not db is attached` | błąd `ssr`/`search`/`unresolved-references` w 1.98.1 | `ast-grep`, `rg`, `cargo check` |
| analiza nie ładuje zależności, `Permission denied` | `CARGO_HOME` wskazuje katalog programów | `CARGO_HOME=/danaco-nexus/danaco-cache/konta/$USER/cargo` |
| `failed to find any projects` | brak `Cargo.toml` w katalogu | wskaż katalog projektu |
| długi czas i duże zużycie pamięci | pełna analiza z zależnościami | `--disable-build-scripts`, `--disable-proc-macros` dla szybkiej próby |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rust-analyzer` · danaco-id-0857 · plik `SKILL.md`
