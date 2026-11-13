---
skill: deno
danaco-id: danaco-id-0683
program: deno
plik: references/permissions-and-commands.md
temat: "Flagi uprawnień Deno i polecenia wbudowane: run, eval, check, fmt, lint, test, bench, doc, task, add, info, outdated, audit"
---

# Uprawnienia i polecenia

## Kiedy czytać ten plik

Czytaj, gdy dobierasz flagi uprawnień do skryptu albo potrzebujesz polecenia Deno spoza przepisów
w `SKILL.md`. Wartości sprawdzono na Deno 2.9.7 (10.10.2026).

## Flagi uprawnień

| Uprawnienie | Przykład | Uwagi |
|---|---|---|
| odczyt | `--allow-read=dane.csv,./wejscie` | ścieżki rozdziela przecinek |
| zapis | `--allow-write=./wyniki` | |
| sieć | `--allow-net=127.0.0.1:8787,api.example.com` | host i opcjonalnie port |
| zmienne | `--allow-env=PORT,TZ` | tylko potrzebne nazwy; sekretów nie wypisuj |
| podprocesy | `--allow-run=ffprobe,magick` | programy szukane w PATH |
| biblioteki FFI | `--allow-ffi` | daje pełny dostęp do procesu — unikaj dla cudzego kodu |
| zakaz | `--deny-net=example.com`, `--deny-read=/etc` | ma pierwszeństwo przed `--allow-*` |
| wszystko | `-A` | tylko własny, przejrzany kod |

`deno eval` i `deno repl` mają pełne uprawnienia. Wzorzec dla kodu wygenerowanego:
`deno run --allow-read=./wejscie --allow-write=./wyniki --deny-net --deny-env --deny-run skrypt.ts`.

Skrypt wykonywalny z uprawnieniami w pierwszej linii:
`#!/usr/bin/env -S deno run --allow-read=.` — `env -S` dzieli resztę linii na argumenty.

## Polecenia

| Polecenie | Zastosowanie |
|---|---|
| `deno run [uprawnienia] PLIK.ts [argumenty]` | uruchomienie skryptu |
| `deno eval 'kod'` | jednorazowe wyrażenie (pełne uprawnienia) |
| `deno check PLIK.ts` albo `deno check .` | typy bez uruchamiania |
| `deno fmt`, `deno fmt --check` | formatowanie; `--check` kończy się kodem 1 przy różnicach |
| `deno lint` | reguły `recommended`, np. `error[no-var]` dla `var` |
| `deno test --coverage=cov`, `deno coverage cov [--lcov]` | testy i pokrycie (tabela, `lcov.info`, HTML) |
| `deno bench` | pomiary `Deno.bench` |
| `deno doc PLIK.ts`, `deno doc --html --output=docs`, `deno doc --lint` | dokumentacja API z JSDoc |
| `deno task NAZWA` | zadanie z `deno.json` |
| `deno add jsr:@std/csv npm:zod`, `deno install` | zależności projektu do `deno.json` i `deno.lock` |
| `deno cache PLIK.ts` | pobranie importów z wyprzedzeniem (potem `--cached-only`) |
| `deno info` | położenia `DENO_DIR` i drzewo importów |
| `deno outdated`, `deno audit` | nowsze wersje i znane podatności zależności |
| `deno serve PLIK.ts` | serwer z domyślnego eksportu `{ fetch }` |
| `deno compile` | samodzielny plik wykonywalny |
| `deno lsp` | serwer języka dla edytora |

## Wydajność

- Start skryptu z pamięci podręcznej: kilkadziesiąt ms.
- Obiekty `Intl.*`, `RegExp`, `TextDecoder` twórz raz poza pętlą: `Intl.NumberFormat` tworzony przy
  każdym wywołaniu kosztuje około 12 µs, współdzielony około 0,25 µs.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `deno` · danaco-id-0683 · plik `references/permissions-and-commands.md`
