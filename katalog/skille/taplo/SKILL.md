---
name: taplo
description: "Formatuje, waliduje i odpytuje pliki TOML (taplo 0.10.0): fmt z kontrolą --check, lint składni i zdublowanych kluczy, walidacja względem lokalnego schematu JSON, odczyt wartości ścieżką (taplo get, także jako JSON), konfiguracja .taplo.toml, serwer języka LSP. Używaj przy każdym pliku TOML — Cargo.toml, pyproject.toml, rustfmt.toml, konfiguracjach narzędzi — gdy pada „sformatuj TOML”, „błąd w Cargo.toml”, „odczytaj wersję z Cargo.toml w skrypcie”, „sprawdź konfigurację schematem”. YAML sprawdza yamllint, JSON jq; kod Rust formatuje rustfmt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (bin/taplo); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0896
  program: taplo
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.10.0"
---

# taplo — formatowanie, walidacja i odczyt TOML

taplo 0.10.0 działa na pojedynczych plikach i wzorcach; nie wymaga projektu. Podpolecenia: `format` (`fmt`), `lint` (`check`, `validate`), `get`, `lsp`, `config`, `completions`.

## Kiedy taplo, a kiedy inny program

| Plik | Program |
|---|---|
| TOML (Cargo.toml, pyproject.toml, .taplo.toml, dowolna konfiguracja) | **taplo** |
| YAML | `yamllint` |
| JSON | `jq`, `prettier` |
| kod Rusta | `rustfmt`, `cargo fmt` |
| struktura modułów Rusta | `cargo-modules` |

## Zasady

- `taplo fmt PLIK` nadpisuje plik w miejscu; w CI i przeglądzie `taplo fmt --check` (kod 1 przy różnicach).
- Bez argumentów formatuje wszystkie `*.toml` pod bieżącym katalogiem, łącznie z `target/` i `node_modules` — podawaj pliki jawnie.
- Logi `INFO` lecą na stderr; w skryptach `RUST_LOG=warn`.
- `taplo lint` wykrywa błędy składni (`invalid TOML`, `unexpected EOF`) i semantyki (`conflicting keys`), z numerem wiersza; kod 1 przy błędzie.
- Schemat: `--schema file://$PWD/schemat.json`. Katalog schematów z internetu (`--default-schema-catalogs`) w 0.10 nie działa (`did not match any variant of untagged enum SchemaCatalog`) — trzymaj schematy w repozytorium.
- `.taplo.toml` w katalogu (lub wyżej) ustawia formatowanie: `[formatting] align_entries = true`, `reorder_keys = true`, `column_width = 100`.
- `taplo config default` w 0.10 nic nie wypisuje — wzór konfiguracji pisz ręcznie.

## Przepisy

### 1. Kontrola formatu i formatowanie

```bash przepis
printf '[package]\nname="demo"\nversion   ="0.3.1"\n[dependencies]\nserde={version="1.0",features=["derive"]}\n' > Cargo.toml
RUST_LOG=warn taplo fmt --check Cargo.toml 2>/dev/null || echo "kod $?"
RUST_LOG=warn taplo fmt Cargo.toml && cat Cargo.toml
# oczekiwane: kod 1
# oczekiwane: serde = { version = "1.0", features = ["derive"] }
```

### 2. Odczyt wartości w skrypcie

```bash przepis
printf '[package]\nname = "demo"\nversion = "0.3.1"\n[dependencies]\nserde = { version = "1.0", features = ["derive"] }\n' > Cargo.toml
taplo get -f Cargo.toml package.version
taplo get -f Cargo.toml 'dependencies.serde.features[0]'
taplo get -f Cargo.toml -o json dependencies | grep '"version"'
# oczekiwane: 0.3.1
# oczekiwane: derive
# oczekiwane: "version": "1.0"
```

### 3. Zdublowany klucz i walidacja schematem

```bash przepis
printf '[a]\nx = 1\nx = 2\n' > zly.toml
RUST_LOG=warn taplo lint zly.toml > l1.txt 2>&1 || echo "kod $?"
grep -o 'conflicting keys' l1.txt
printf '{"type":"object","properties":{"edition":{"enum":["2015","2018","2021","2024"]}}}' > schemat.json
printf 'edition = 2024\n' > e.toml
RUST_LOG=warn taplo lint --schema "file://$PWD/schemat.json" e.toml > l2.txt 2>&1 || true
grep -m1 -o '2024 is not one of' l2.txt
# oczekiwane: kod 1
# oczekiwane: conflicting keys
# oczekiwane: 2024 is not one of
```

### 4. Konfiguracja .taplo.toml

```bash
printf '[formatting]\nalign_entries = true\nreorder_keys = true\n' > .taplo.toml
taplo fmt plik.toml          # klucze posortowane, znaki = wyrównane
```

## Hak pre-commit

```bash
git diff --cached --name-only -- '*.toml' | while read -r f; do RUST_LOG=warn taplo fmt --check "$f" && RUST_LOG=warn taplo lint "$f" || exit 1; done
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zmieniły się pliki w `target/` | `taplo fmt` bez argumentów | podawaj pliki |
| szum `INFO taplo:…` w wyniku | logi na stderr | `RUST_LOG=warn` |
| `failed to load schema catalog` | katalog schematów w 0.10 nie działa | lokalny `--schema file://…` |
| `taplo config default` pusty | ograniczenie wersji | konfiguracja ręcznie |
| `2024 is not one of [...]` | liczba zamiast napisu | `edition = "2024"` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `taplo` · danaco-id-0896 · plik `SKILL.md`
