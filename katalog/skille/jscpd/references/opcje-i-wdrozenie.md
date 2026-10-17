---
skill: jscpd
danaco-id: danaco-id-0756
program: jscpd
plik: references/opcje-i-wdrozenie.md
temat: "Opcje jscpd 5.4.0, plik .jscpd.json, wdrożenie w starym projekcie i w CI, analizy poboczne"
---

# Opcje, konfiguracja i wdrożenie jscpd

## Kiedy czytać ten plik

Czytaj, gdy potrzebujesz opcji spoza przepisów w `SKILL.md`, zakładasz `.jscpd.json` dla projektu,
wprowadzasz kontrolę duplikacji do CI starego repozytorium albo chcesz użyć analiz pobocznych jscpd
(podsumowanie rozmiaru, złożoność, trend w historii gita).

## Opcje wykrywania (z `jscpd --help`, wersja 5.4.0)

| Opcja | Działanie |
|---|---|
| `-k, --min-tokens N` | minimalna liczba tokenów klonu (domyślnie 50) |
| `-l, --min-lines N` / `-x, --max-lines N` | próg w wierszach (domyślnie 5) / maksymalny blok |
| `-m, --mode mild\|weak\|strict` | co jest „tym samym” kodem; `--skip-comments` = `weak` |
| `--ignore-identifiers` | Type-2: klony różniące się nazwami zmiennych, funkcji, typów |
| `--ignore-literals` | klony różniące się wartościami napisów i liczb |
| `--ignore-annotations` | pomija adnotacje i dekoratory (`@Name`) |
| `--similarity R` | Type-3: pary funkcji JS i TS o podobieństwie drzewa składni ≥ R (0–1) |
| `--max-gap-lines N` | łączy klony tej samej pary plików rozdzielone ≤ N wierszami (Type-3 „gap”) |
| `--cross-formats GRUPY` | porównanie między formatami, np. `js-ts` albo `"javascript,typescript;css,scss"` |
| `--kind LISTA` | raportuj tylko rodzaje: `exact`, `renamed`, `similar`, `gap`, `ast`, `semantic` |
| `-f, --format LISTA` | tylko wskazane formaty (`jscpd --list` wypisuje wszystkie) |
| `-p, --pattern GLOB` | pliki do skanu, np. `"**/*.{js,ts}"` |
| `-i, --ignore GLOB` | pominięte pliki, po przecinku |
| `--ignore-pattern REGEX` | pominięte tokeny, np. `"//\\s*cpd-disable"` |
| `--skip-local` | pomija klony w obrębie jednego katalogu |
| `--skip-isolated GRUPY` | pomija klony między katalogami jednej grupy izolacji (monorepo) |
| `--no-gitignore`, `--follow-symlinks`, `-z, --max-size`, `--workers` | zakres i wydajność |

## Opcje wyjścia i kontroli

| Opcja | Działanie |
|---|---|
| `-r, --reporters LISTA` | `console`, `console-full`, `json`, `xml`, `csv`, `html`, `markdown`, `badge`, `sarif`, `codeclimate` (`gitlab`), `openmetrics`, `ai`, `xcode`, `threshold`, `silent` |
| `-o, --output KATALOG` | katalog raportów plikowych (`jscpd-report.json`, `.html`, `.md`, `.sarif`, `jscpd-badge.svg`) |
| `--no-colors`, `-a, --absolute`, `-s, --silent`, `--no-tips` | czytelność wyjścia |
| `-t, --threshold P` | kod 1 przy duplikacji powyżej P% |
| `--exit-code [N]` | kod N (domyślnie 1) przy dowolnym klonie |
| `--baseline PLIK`, `--update-baseline` | linia bazowa odcisków klonów / jej przepisanie |
| `--fail-on-new-clones [N]` | kod 1 przy więcej niż N nowych klonach |
| `--baseline-from-ref REF` | linia bazowa liczona na bieżąco z drzewa gałęzi git |
| `--fail-on-empty` | kod 1, gdy filtr nie zostawił żadnego pliku (literówka w `-f` albo `-p`) |
| `-b, --blame` | dopisuje do klonów dane `git blame` |
| `--debug` | wypisuje scaloną konfigurację i kończy bez skanu |

## Plik `.jscpd.json`

jscpd wczytuje `.jscpd.json` **tylko z bieżącego katalogu** (komunikat `Using config from .jscpd.json`)
albo z `-c PLIK`; nie szuka go w katalogach nadrzędnych. Uruchamiaj więc z korzenia projektu.
Opcje wiersza poleceń nadpisują plik. Sprawdzony przykład:

```json
{ "minTokens": 30, "ignore": ["**/node_modules/**", "**/dist/**"], "reporters": ["console", "html"], "output": "raport-jscpd", "threshold": 5 }
```

`jscpd src --debug` pokazuje ustawienia po scaleniu (np. `"min_tokens": 30`, `"min_lines": 5`).

## Wdrożenie w starym projekcie

1. Jednorazowy skan `jscpd . -r console,html -o $TMPDIR/jscpd` — ocena stanu i największych klonów.
2. `.jscpd.json` z rozsądnym `minTokens` (30–50) i wykluczeniami kodu generowanego.
3. Linia bazowa: `jscpd . --baseline .jscpd-baseline.json --update-baseline`, plik do repozytorium.
4. CI: `jscpd . --baseline .jscpd-baseline.json --fail-on-new-clones` albo w pull requeście
   `--baseline-from-ref origin/main --fail-on-new-clones`.
5. Okresowo wydzielaj największe klony do wspólnego kodu i przepisuj linię bazową (`--update-baseline`
   wypisuje liczbę dodanych i usuniętych odcisków — liczba powinna maleć).

Wysoki procent nie zawsze jest błędem: testy parametryczne, wygenerowane modele i szablony frameworka
są powtarzalne z natury. Wyłączaj je `-i` albo znacznikiem `--ignore-pattern`, a nie podnoszeniem progu.

## Analizy poboczne

| Opcja | Wynik | Uwagi |
|---|---|---|
| `--summary` | największe pliki i katalogi według tokenów, wierszy, rozmiaru, złożoności | szybki obraz nieznanego repozytorium |
| `--complexity` | tabela złożoności plików (`CX`) bez szukania klonów | dokładniej mierzy `lizard` |
| `--history ZAKRES` | trend duplikacji w kolejnych commitach (`v1.0..HEAD`) | wymaga repozytorium git |
| `--dead-code` | nieużywane pliki, eksporty i importy JS, TS, Python | bez `--entry` każdy plik jest „nieużywany”; do JS i TS lepszy `knip` |
| `--semantic` | klony funkcjonalne (Type-4) przez model osadzeń | pobiera model 548 MB z sieci do `XDG_CACHE_HOME`; liczy na CPU |
| `--mcp`, `--lsp` | serwer MCP albo LSP przez stdio | do edytora lub agenta |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jscpd` · danaco-id-0756 · plik `references/opcje-i-wdrozenie.md`
