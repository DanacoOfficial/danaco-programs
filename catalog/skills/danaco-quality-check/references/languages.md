---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/languages.md
temat: "Co kontrola robi w Pythonie, JS/TS, Go i Ruście, czego wymaga od projektu i jakie ma ograniczenia (pomiar z 10.10.2026)"
---

# Języki: możliwości i ograniczenia

Kiedy czytać ten plik: przy pierwszym uruchomieniu kontroli w projekcie danego języka, gdy brakuje któregoś z mierników
(np. pokrycia w Ruście) i gdy kontrola zachowuje się inaczej, niż opisuje `SKILL.md`. Tabele pochodzą z przebiegów na
projektach próbnych z `scripts/sample-project.sh` (każdy język, warianty `weak` i `good`).

## Zestawienie

| | Python | JS/TS | Go | Rust |
|---|---|---|---|---|
| wykrycie projektu | `pyproject.toml`, `setup.py`, `setup.cfg`, `pytest.ini` albo pliki `*.py` | `package.json` | `go.mod` | `Cargo.toml` |
| wybór testów | mapa importów (także względnych i `importlib`) | `vitest related` | `go list`, pakiety zmienione i ich odbiorcy | `cargo metadata`, pakiety zmienione i odbiorcy |
| uruchomienie testów | pytest (xdist przy długich) | vitest | `go test` | `cargo nextest` |
| lint | `ruff` (z porządkiem importów `I001`) | `oxlint`, `tsc` | `go vet` | brak osobnego kroku |
| pamięć wyników niezmienionych testów | tak | nie | pamięć Go (`1 pakietów z cache Go`) | nie |
| pokrycie zmienionych linii | tak (`sys.monitoring`) | tak, v8 (patrz ograniczenie) | tak (`-coverprofile`) | nie |
| mutacje | AST (`quality-check-ast`) | tekstowe plus podmiana przez vite | tekstowe plus `go test -overlay` | `cargo-mutants --in-diff` |
| wydmuszki | tak | tak (reguły ast-grep) | tak | nie |
| próbka `weak`: mutanty zabite | 3/9 | 0/19 (patrz ograniczenie) | 1/15 | 4/17 |
| próbka `good`: mutanty zabite | 9/9 | 0/19 (patrz ograniczenie) | 14/15 (jeden równoważny) | 17/17 |

## Python

- Interpreter: `[python] interpreter` w `.quality-check.toml`, zmienna `QUALITY_CHECK_PYTHON`, `.venv/bin/python` projektu, na końcu
  środowisko kontroli (pytest, xdist, hypothesis, coverage). Zależności projektu musi mieć wybrany interpreter.
- `pyproject.toml` bez `[tool.pytest.ini_options]` może pobrać konfigurację z katalogu nadrzędnego, a wtedy próba
  zerowa mutacji pada (`file or directory not found`). Dodaj sekcję `testpaths`.
- `ruff` ocenia także kolejność importów: nowy plik testów z `from hypothesis import given, strategies as st`
  przed `from sklep import rabaty` dostał `I001`; napraw `ruff check --fix <plik>` i uruchom kontrolę ponownie.
- Wydmuszki Pythona są najbogatsze: test bez asercji, tautologia, `assert (warunek, "komunikat")`, mock testowanej
  funkcji, dodane `skip`/`xfail`, połknięty wyjątek, hurtowe snapshoty; ostrzeżenie dla samych słabych asercji
  (`is not None`, `isinstance`).
- Operatory mutacji to najszerszy zestaw (granice, negacje, arytmetyka, logika, stałe, `if`, `return`, instrukcje,
  pętle): `mutation-and-vacuous-tests.md`.

## JavaScript i TypeScript

- Projekt musi mieć `vitest` w `dependencies` albo `devDependencies`, inaczej kontrola nie uruchomi testów. Na tym serwerze
  vitest jest globalny; projekt dostaje go przez `node_modules/vitest` jako dowiązanie do instalacji globalnej
  (`/danaco-nexus/danaco-programs/code/node/lib/node_modules/vitest`), co zapewnia też typy dla `tsc`. Szkielet:
  `scripts/sample-project.sh KATALOG good ts`.
- `tsc --noEmit --incremental` działa, gdy jest `tsconfig.json`; błąd `TS2307: Cannot find module 'vitest'` oznacza
  brak dowiązania.
- Tryb szybki działa w pełni: `vitest related`, oxlint, tsc (0,5–1,9 s na próbce).
- Wydmuszki działają niezależnie od vitest: test bez asercji, `expect(true).toBe(true)`, `test.skip` zostały wykryte.
- `--quality` w JS/TS mierzy pokrycie i mutacje zmienionych linii. Vitest 5 ładuje moduł pokrycia po nazwie pakietu
  z własnej instalacji, dlatego `@vitest/coverage-v8` leży obok globalnego vitest (`code/node/lib/node_modules`) w tej
  samej wersji co vitest (5.0.3). Objaw rozjazdu wersji albo braku modułu: `vitest: 0 testów, 0 nieudanych (related)`,
  `pokrycie zmian: 0.0%`, `mutacje zmian: 0.0% zabitych (0/N)`, w logu `Cannot find package '@vitest/coverage-v8'`
  albo `Running mixed versions is not supported`; te 0% nie mówią nic o testach — zgłoś to właścicielowi serwera.
  Sprawdzone 10.10.2026: próbka `sample-project.sh KAT weak ts` daje pokrycie 100% (3/3) i mutacje 2/19.

## Go

- Wymagany `go.mod`. Testy wybierane na poziomie pakietu: zmiana pliku wybiera jego pakiet i pakiety zależne.
  Zmiana `go.mod` wybiera wszystko.
- `go vet` zamiast osobnego lintera. Pamięć wyników dają samo Go (`1 pakietów z cache Go`).
- Pokrycie i mutacje (`go test -overlay`) działają; każdy mutant uruchamia testy pakietu.
- Wydmuszki: test bez asercji (brak `t.Error`, `t.Fatal`, `assert`, `require`) i `t.Skip` zostały wykryte.
- Tabela przypadków z `t.Run` to naturalny wzór (`assets/test-patterns/table_test.go`).

## Rust

- Wymagany `Cargo.toml`; testy przez `cargo nextest`, mutacje przez `cargo-mutants --in-diff` (3 s na próbce, kompilacja
  w pamięci kontroli, nie w projekcie).
- **Brak pokrycia zmienionych linii i brak wykrywania wydmuszek.** Test bez asercji i test z `#[ignore]` przeszły
  próbę z `WYNIK: OK`. Pomiar mutacji jest jedyną miarą mocy testów, więc czytaj go uważniej niż w innych językach, a
  obejścia (`#[ignore]`, `#[allow(`) wyłapuje `scripts/bypass-check.py`.
- `cargo-mutants` nie tworzy mutantów granicy `>=` na `>` (zmienia `>` na `<`, `==`, `>=`); testy brzegowe dopisz sam
  z `effective-tests.md`, nie czekaj na przeżyłego mutanta.
- Mutanty obejmują funkcje całe: `replace odsetki -> f64 with 1.0` oznacza, że żaden test nie sprawdza wartości zwracanej.

## Projekty wielojęzyczne

Kontrola wykrywa wszystkie języki w katalogu i uruchamia je jedno po drugim, a w wyniku każdy ma własną sekcję. Ogranicz
do jednego: `--language go`. Wymuś zestaw w `.quality-check.toml`: `[check] languages = ["python", "js"]`. W monorepo uruchamiaj
kontrolę w katalogu pakietu (`danaco-quality-check usluga-faktur/`), nie w korzeniu: mapa importów i `go list` działają na jednym
projekcie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/languages.md`
