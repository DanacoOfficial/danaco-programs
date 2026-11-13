---
name: depcruise
description: "Sprawdza reguły architektury importów w projektach JavaScript i TypeScript (dependency-cruiser 18.5.0): zakazane zależności między warstwami i funkcjami, cykle, moduły osierocone, zależności od devDependencies i zakazanych pakietów; kod wyjścia równy liczbie błędów, więc działa jako kontrola w CI; linia bazowa znanych naruszeń (--baseline, --ignore-known); grafy dot, archi, mermaid i d2 oraz raport HTML. Używaj zawsze, gdy pada „UI nie może importować bazy danych”, „pilnuj granic warstw”, „zablokuj cykle w CI”, „wprowadź reguły zależności w starym projekcie”, „narysuj graf zależności modułów”, także gdy użytkownik nie wymienia dependency-cruiser."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0684
  program: depcruise
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "18.5.0"
---

# depcruise

Strażnik architektury importów. Buduje graf zależności modułów JS i TS i sprawdza go regułami z pliku
`.dependency-cruiser.js` (`forbidden`, `allowed`, `required`). Odpowiada na pytanie „czy ten import jest
dozwolony”, a nie „czy coś jest nieużywane” ani „co jest skopiowane”.

## 1. Kiedy depcruise, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| reguły warstw i granic funkcji, cykle i sieroty jako błąd CI | `depcruise` |
| obecne naruszenia jako znane, blokada tylko nowych | `depcruise --baseline` + `--ignore-known` |
| kilka raportów i grafów z jednego zapisanego wyniku JSON | `depcruise-fmt` |
| szybka lista cykli, obraz grafu, „kto zależy od pliku” bez konfiguracji | `madge` |
| nieużywane pliki, eksporty i zależności `package.json` | `knip` |
| skopiowany kod | `jscpd` |
| graf modułów Rust, warstwy w Pythonie | `cargo-modules`, `import-linter` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/depcruise` → `kod/node/lib/node_modules/dependency-cruiser/bin/dependency-cruiser.mjs` |
| wersja | `depcruise --version` → `18.5.0` |
| TypeScript | `typescript` 6.0.3 w `dependency-cruiser/node_modules` (doinstalowany 10.10.2026); globalny `typescript` 7.0.2 jest poza zakresem `>=2 <7` i bez tej kopii pliki `.ts` były po cichu pomijane |
| Vue, Svelte, Babel, SWC, CoffeeScript | brak transpilerów — pliki pomijane (`depcruise -i` pokazuje `x`) |
| obrazy | Graphviz `dot` 14.1.2 (`/danaco-nexus/danaco-programs/bin/dot` → `/usr/bin/dot`) |
| aliasy | `dependency-cruiser`, `dependency-cruise` (to samo polecenie), `depcruise-wrap-stream-in-html` (opakowuje SVG w interaktywną stronę HTML) |

Każde uruchomienie wypisuje na stderr ostrzeżenie `You're running a globally installed
dependency-cruiser` — nie wpływa na wynik; w potokach przekieruj stderr.

## 3. Zasady pracy

1. Reguły działają tylko z plikiem konfiguracji (`.dependency-cruiser.js`, `.cjs`, `.mjs`, `.json` albo
   `--config PLIK`). Bez niego (`--no-config`) program tylko wypisuje zależności. Pierwszy plik zakłada
   `depcruise --init oneshot` (11 reguł: `no-circular`, `no-orphans`, `not-to-dev-dep`, `not-to-spec`,
   `not-to-unresolvable` i inne); dopisz reguły warstw na początku `forbidden`.
2. Uruchamiaj z korzenia projektu: `path` w regułach to wyrażenia regularne na ścieżce względnej
   (`^src/ui`).
3. Kod wyjścia równa się liczbie naruszeń `error` **tylko przy formacie `err`** (domyślnym). `-T json`,
   `dot`, `text`, `err-html` kończą się kodem 0 mimo naruszeń — kontrola w CI zawsze na `-T err`.
4. Nowe reguły zaczynaj od `severity: "warn"`, a na `error` podnoś, gdy zespół je respektuje. Każda
   reguła ma `comment` — to komunikat dla autora zmiany.
5. Stary projekt: zapisz linię bazową (`--baseline`), w CI `--ignore-known`, po naprawach
   `--baseline --baseline-mode shrink-only` (usuwa naprawione, nie dopisuje nowych).
6. TypeScript: `--init oneshot` wpisuje `tsConfig` i `tsPreCompilationDeps: true` (importy typów jako
   zależności). Moduły `unresolvable` zwykle oznaczają brak `tsConfig` albo aliasów ścieżek.
7. Duże grafy ograniczaj: `--include-only`, `--focus`, `--reaches`, `--collapse 2`, format `archi`.
   `--affected main` zawęża do plików zmienionych od gałęzi i modułów, które do nich sięgają.
8. Wyniki i grafy zapisuj w projekcie albo w `$TMPDIR`, nie w `~` (zamknięty do zapisu).
   `--cache` zakłada `node_modules/.cache/dependency-cruiser` w projekcie.

## 4. Przepisy

Projekt próbny `assets/projekt-probny`: warstwy `ui`, `domena`, `dane`, reguła `ui-nie-do-danych`,
import `ui` → `dane` na skróty, cykl `domena` ↔ `dane`, sierota `src/sierota.js`.

### Przepis 1: sprawdzenie reguł i kod wyjścia

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise src --config .dependency-cruiser.cjs 2> /dev/null || echo "kod=$?"
# oczekiwane: error ui-nie-do-danych: src/ui/widok.js → src/dane/repo.js
# oczekiwane: warn no-orphans: src/sierota.js
# oczekiwane: x 3 dependency violations (2 errors, 1 warnings)
# oczekiwane: kod=2
```

### Przepis 2: linia bazowa — blokuj tylko nowe naruszenia

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise src --config .dependency-cruiser.cjs --baseline 2>&1 | grep 'baseline  :'
depcruise src --config .dependency-cruiser.cjs --ignore-known 2> /dev/null && echo "znane: kod=0"
printf 'import { zapiszFakture } from "../dane/repo.js";\nexport const nowy = zapiszFakture;\n' > src/ui/nowy.js
depcruise src --config .dependency-cruiser.cjs --ignore-known 2> /dev/null || echo "nowe: kod=$?"
# oczekiwane: baseline  : 3 violations
# oczekiwane: znane: kod=0
# oczekiwane: error ui-nie-do-danych: src/ui/nowy.js → src/dane/repo.js
# oczekiwane: nowe: kod=1
```

Plik `.dependency-cruiser-known-violations.json` powstaje w bieżącym katalogu — dołącz go do repozytorium.

### Przepis 3: graf SVG przez Graphviz i strona HTML

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise src --config .dependency-cruiser.cjs -T dot 2> /dev/null | dot -Tsvg -o graf.svg
depcruise src --config .dependency-cruiser.cjs -T archi 2> /dev/null | dot -Tsvg | depcruise-wrap-stream-in-html > warstwy.html
grep -c '<svg' graf.svg warstwy.html
# oczekiwane: graf.svg:1
# oczekiwane: warstwy.html:1
```

`dot` koloruje naruszenia, `archi` zwija moduły do katalogów (warstwy do dokumentacji),
`depcruise-wrap-stream-in-html` dodaje podświetlanie ścieżek po najechaniu myszą.

### Przepis 4: kod wyjścia zależy od formatu

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
for t in err json text; do depcruise src --config .dependency-cruiser.cjs -T "$t" > /dev/null 2>&1 && echo "$t=0" || echo "$t=$?"; done
depcruise src --config .dependency-cruiser.cjs -T json -f wynik.json 2> /dev/null
python3 -c "import json; s=json.load(open('wynik.json'))['summary']; print('error', s['error'], 'warn', s['warn'])"
# oczekiwane: err=2
# oczekiwane: json=0
# oczekiwane: error 2 warn 1
```

Wynik JSON jest też wejściem dla `depcruise-fmt` (raporty bez ponownej analizy).

### Przepis 5: projekt TypeScript od zera

```bash przepis
mkdir -p src && printf '{"compilerOptions":{"module":"esnext","moduleResolution":"bundler"}}\n' > tsconfig.json
printf 'import { b } from "./b";\nimport type { T } from "./typy";\nexport const a: T = b;\n' > src/a.ts
printf 'export const b: number = 1;\n' > src/b.ts && printf 'export type T = number;\n' > src/typy.ts
printf 'export const c = 1;\n' > src/c.ts
depcruise --init oneshot 2>&1 | grep Successfully
depcruise src -T text 2> /dev/null
depcruise src 2> /dev/null | grep 'no-orphans' || true
# oczekiwane: Successfully created '.dependency-cruiser.js'
# oczekiwane: src/a.ts → src/typy.ts
# oczekiwane: warn no-orphans: src/c.ts
```

Import samego typu (`import type`) jest zależnością dzięki `tsPreCompilationDeps: true` z `--init oneshot`.

### Przepis 6: granice funkcji z odwołaniem do grupy

```bash przepis
mkdir -p src/funkcje/koszyk src/funkcje/platnosci
printf 'import { oplac } from "../platnosci/api.js";\nimport { p } from "./pomoc.js";\nexport const k = () => oplac(p);\n' > src/funkcje/koszyk/index.js
printf 'export const p = 1;\n' > src/funkcje/koszyk/pomoc.js && printf 'export const oplac = (x) => x;\n' > src/funkcje/platnosci/api.js
printf 'module.exports = { forbidden: [{ name: "funkcje-osobno", severity: "error",\n  comment: "Funkcje rozmawiają przez warstwę wspólną.",\n  from: { path: "^src/funkcje/([^/]+)/" },\n  to: { path: "^src/funkcje/([^/]+)/", pathNot: "^src/funkcje/$1/" } }] };\n' > reguly.cjs
depcruise src --config reguly.cjs 2> /dev/null || echo "kod=$?"
# oczekiwane: error funkcje-osobno: src/funkcje/koszyk/index.js → src/funkcje/platnosci/api.js
# oczekiwane: kod=1
```

`$1` w `to.pathNot` to grupa z `from.path`: import wewnątrz własnej funkcji (`koszyk/pomoc.js`) przechodzi.
Więcej wzorców: `references/architecture-rule-patterns.md`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pliki `.ts` nie pojawiają się w wyniku | TypeScript poza zakresem `>=2 <7` (globalny 7.0.2) | sprawdź `depcruise -i`; kopia 6.0.3 w `dependency-cruiser/node_modules` |
| program tylko wypisuje zależności | brak pliku konfiguracji | `depcruise --init oneshot` albo `--config` |
| CI przechodzi mimo naruszeń | `-T json` lub inny format niż `err`, albo `severity: "warn"` | kontrola na `-T err`; `error` dla obowiązujących reguł |
| reguła nie łapie importu | `path` względem katalogu uruchomienia | `^src/…`, uruchamiaj z korzenia |
| `unresolvable` przy aliasach `@/…` | brak `tsConfig` | `options.tsConfig.fileName` w konfiguracji |
| znane naruszenia nadal zgłaszane | brak `--ignore-known` | dodaj `--ignore-known` |
| `--init oneshot` daje cykle tylko jako `warn` | domyślna surowość reguły `no-circular` | podnieś do `error` |
| pliki Vue i Svelte pominięte | brak transpilerów | analiza innym narzędziem |
| brak obrazu | depcruise nie rysuje | potok do `dot -Tsvg -o graf.svg` |
| graf nieczytelny | za dużo modułów | `--collapse 2`, `--focus`, `--include-only`, `archi` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/architecture-rule-patterns.md` | piszesz reguły: warstwy, granice funkcji, monorepo, zakazane pakiety, `devDependencies`, sieroty, opcje `options` |
| `references/graphs-baseline-and-ci.md` | formaty wyjścia i filtry grafu, linia bazowa i jej tryby, kontrola w CI i hak przed commitem, porównanie z madge i knip |
| `assets/projekt-probny/.dependency-cruiser.cjs` | reguły projektu próbnego (warstwy, cykle, sieroty) — wzór pierwszej konfiguracji |
| `assets/projekt-probny/src/ui/widok.js` | moduł UI importujący warstwę danych na skróty |
| `assets/projekt-probny/src/domena/faktura.js` | moduł domeny, część cyklu z warstwą danych |
| `assets/projekt-probny/src/dane/repo.js` | moduł danych, część cyklu z domeną |
| `assets/projekt-probny/src/sierota.js` | moduł osierocony bez importów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise` · danaco-id-0684 · plik `SKILL.md`
