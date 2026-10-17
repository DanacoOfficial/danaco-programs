---
name: knip
description: "Znajduje martwy kod w projektach JavaScript i TypeScript na podstawie całego grafu importów (knip 6.39.0): nieużywane pliki, eksporty, typy i elementy enumów, nieużywane i brakujące zależności package.json, nierozwiązane importy, cykle (--cycles); wtyczki frameworków (Vite, Next.js, Vitest, Playwright i inne), monorepo (--workspace), raporty JSON, SARIF, Markdown, GitHub Actions, naprawa --fix. Używaj zawsze, gdy pada „martwy kod”, „nieużywane eksporty”, „nieużywane zależności”, „czego brakuje w package.json”, „posprzątaj repozytorium JS/TS przed wydaniem”, także gdy użytkownik nie wymienia knip."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0765
  program: knip
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.39.0"
---

# knip

Analizator martwego kodu JS i TS. Startuje od punktów wejścia (`main`, `bin`, skrypty z `package.json`,
konfiguracje frameworków i testów), przechodzi cały graf importów i zgłasza to, do czego nic nie
prowadzi, oraz rozjazdy między importami a `package.json`. Odpowiada na pytanie „co jest nieużywane
albo niezadeklarowane”, a nie „czy import jest dozwolony” ani „co jest skopiowane”.

## 1. Kiedy knip, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| nieużywane pliki, eksporty, typy, zależności; brakujące zależności | `knip` |
| reguły architektury (UI nie importuje bazy), cykle jako błąd kontroli | `depcruise` |
| szybki graf importów, lista cykli, obraz grafu bez konfiguracji | `madge` |
| skopiowane bloki kodu, odsetek duplikacji | `jscpd` |
| nieużywane zmienne wewnątrz pliku | `eslint` (`no-unused-vars`), `tsc --noUnusedLocals` |
| martwy kod w Pythonie, Go | `vulture`, `deadcode` |

`knip --cycles` znajduje cykle, ale nie zmienia kodu wyjścia i nie egzekwuje reguł — do kontroli
cykli i warstw służy `depcruise`.

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/knip` → `kod/node/bin/knip` → `kod/node/lib/node_modules/knip/bin/knip.js` (Node v26) |
| wersja | `knip --version` → `6.39.0` |
| alias `knip-bun` | ten sam program uruchamiany przez Bun (`knip-bun.js`); ten sam raport, na małym projekcie 0,3–0,6 s wobec 0,8–1,3 s |
| pamięć podręczna | tylko z `--cache`: domyślnie `node_modules/.cache/knip` w projekcie (zakłada `node_modules`) |
| zapis | bez `--cache` i `--fix` knip niczego nie zapisuje — działa też na katalogu tylko do odczytu |

`knip-bun` wybieraj w projektach na Bun albo z `knip.ts` wymagającym Bun; w pozostałych wynik jest
identyczny, więc wystarczy `knip`.

## 3. Zasady pracy

1. Wiarygodny raport wymaga zainstalowanych zależności (`npm ci`): bez `node_modules` knip nie zna pól
   `bin` pakietów i zgłasza binarki ze skryptów (`tsc`, `vitest`) jako „Unlisted binaries”, a wtyczki
   frameworków mogą nie wczytać konfiguracji. Pliki, eksporty i nieużywane zależności działają bez instalacji.
2. Kod wyjścia: 0 — brak zgłoszeń (także przy samych cyklach z `--cycles`); 1 — zgłoszenia ponad
   `--max-issues` (domyślnie 0) albo nieznana opcja; 2 — błąd wczytania konfiguracji wtyczki lub
   reportera. W skryptach z `set -e` dodawaj `--no-exit-code` albo `|| true` i czytaj raport.
3. knip **wykonuje pliki konfiguracyjne projektu** (`vitest.config.ts`, `playwright.config.ts`), żeby
   odczytać ustawienia. Obcego repozytorium nie analizuj bez piaskownicy (`bwrap`, kopia w `$TMPDIR`).
4. Eksporty pliku wejściowego (`main` biblioteki) są traktowane jako publiczne API i nie są zgłaszane;
   w aplikacji włącz `--include-entry-exports`. Eksport z JSDoc `@public` jest pomijany zawsze.
5. Fałszywe „unused” (import dynamiczny, konwencja frameworka bez wtyczki) wyciszaj w `knip.json`
   (`entry`, `ignore`, `ignoreDependencies`) z uzasadnieniem w repozytorium, nie przez usuwanie kodu.
6. `--fix` zmienia pliki i `package.json`, a z `--allow-remove-files` kasuje pliki — tylko na czystym
   stanie gita, potem przegląd diffu, formater, `tsc --noEmit`, testy i `npm install`.
7. `--cache` zostawia `node_modules/.cache/knip` w projekcie; poza projektem:
   `--cache-location /danaco-nexus/danaco-cache/konta/$USER/knip/<projekt>`. Raporty zapisuj w `$TMPDIR`.

## 4. Przepisy

Przepisy zakładają projekt próbny skryptem `scripts/projekt-probny.sh` (rodzaj `sklep`): zależności `zod`, `is-odd`, devDependency
`left-pad`, import niezadeklarowanego `dayjs` i nieistniejącego `./brak.js`, nieużywane eksporty
w `src/lib/cena.js`, cykl `a.js` ↔ `b.js` i sierota `src/martwy.js`. `node_modules` nie istnieje.

### Przepis 1: pełna analiza

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
knip --no-progress > raport.txt || echo "kod=$?"
cat raport.txt
# oczekiwane: kod=1
# oczekiwane: Unused files (1)
# oczekiwane: Unlisted dependencies (1)
# oczekiwane: Unused devDependencies (1)
```

`cli.js` jest punktem wejścia ze skryptu `node src/cli.js`, więc `is-odd` nie jest zgłoszone;
`API_CEN` z tagiem `@public` też nie.

### Przepis 2: raport JSON do skryptu lub CI

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
knip --reporter json --no-exit-code > raport.json
python3 -c "import json; d=json.load(open('raport.json')); [print(i['file'], [e['name'] for e in i['exports']]) for i in d['issues'] if i.get('exports')]"
# oczekiwane: src/lib/cena.js ['STAWKA', 'netto', 'cenaBrutto']
```

Inne reportery: `compact` (grupuje według pliku), `markdown`, `sarif`, `codeclimate`, `github-actions`
(adnotacje `::error file=…`), `codeowners`, `cycles`.

### Przepis 3: cykle importów nie zmieniają kodu wyjścia

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
knip --cycles --no-progress && echo "kod=0"
# oczekiwane: src/lib/a.js → src/lib/b.js
# oczekiwane: kod=0
```

Gdy cykl ma zatrzymać CI, policz go z JSON (`--cycles --reporter json`) albo użyj `depcruise`.

### Przepis 4: konfiguracja `knip.json` i zawężenie typów zgłoszeń

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
printf '{\n  "ignore": ["src/martwy.js"],\n  "ignoreDependencies": ["left-pad", "dayjs"]\n}\n' > knip.json
knip --no-progress --reporter compact || true
knip --include files,dependencies --no-progress && echo "pliki i zależności czyste"
# oczekiwane: src/index.js: ./brak.js
# oczekiwane: pliki i zależności czyste
```

`--include` i `--exclude` przyjmują typy: `files`, `dependencies`, `unlisted`, `unresolved`, `exports`,
`types`, `enumMembers`, `duplicates`, `binaries`, `cycles`. Skróty: `--files`, `--exports`, `--dependencies`.

### Przepis 5: naprawa automatyczna i jej skutki

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
knip --fix --fix-type exports,dependencies --no-progress > /dev/null || true
cat src/lib/cena.js
grep -c left-pad package.json || echo "left-pad usunięty"
# oczekiwane: function netto(x)
# oczekiwane: left-pad usunięty
```

`export` zniknął z `STAWKA` i `netto`, a `export { brutto as cenaBrutto }` zamienił się w samotny `;`
— po naprawie uruchom formater. `node_modules` i plik blokady zostają bez zmian: potem `npm install`.

### Przepis 6: monorepo z workspaces

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" m monorepo && cd m
knip --no-progress || true
knip --workspace pakiety/b --no-progress || echo "kod=$?"
# oczekiwane: chalk  pakiety/b/package.json
# oczekiwane: lodash/chunk.js  pakiety/a/src/index.js
# oczekiwane: kod=1
```

Import `@demo/b` rozwiązał się przez workspace bez `node_modules`; nieużywany eksport `roznica` nie jest
zgłoszony, bo to eksport pliku `main` pakietu. Konfiguracja wielu workspace'ów:
`references/konfiguracja-i-monorepo.md`.

### Przepis 7: skąd się bierze zgłoszenie i wariant Bun

```bash przepis
"$SKILL_DIR/scripts/projekt-probny.sh" p && cd p
knip --trace-export netto --no-progress
knip-bun --no-progress --reporter compact --include exports || true
# oczekiwane: (no imports found)
# oczekiwane: src/lib/cena.js: STAWKA, netto, cenaBrutto
```

`--trace-dependency NAZWA` pokazuje pliki używające zależności — sprawdź przed usunięciem lub wyciszeniem.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unlisted binaries: tsc, vitest`, choć są w devDependencies | brak `node_modules`, knip nie zna pól `bin` | `npm ci` przed analizą |
| `ERROR: Error loading playwright.config.ts (Cannot find module …)`, kod 2, testy jako „Unused files” | wtyczka nie wczytała konfiguracji | zainstaluj zależności albo dopisz wzorce do `entry` |
| cykl w raporcie, kod 0 | `--cycles` nie wpływa na kod wyjścia | licz cykle z JSON albo `depcruise` |
| po `--fix` zniknęły elementy enumu | knip usuwa nieużywane elementy enumów | przegląd diffu; enumy używane dynamicznie oznacz `@public` |
| samotny `;` po `--fix` | usunięty `export { x as y }` | `--format` albo formater projektu |
| `package.json` bez zależności, `node_modules` bez zmian | `--fix` nie odinstalowuje | `npm install` albo `npm prune` |
| w repozytorium pojawił się `node_modules/.cache/knip` | `--cache` | `--cache-location` poza projektem |
| plik ładowany dynamicznie zgłoszony jako nieużywany | analiza statyczna | `entry` w `knip.json` |
| `Unknown option '--…'`, kod 1 | literówka | `knip --help` |
| skrypt z `set -e` przerywa się po knip | kod 1 przy zgłoszeniach | `--no-exit-code` i odczyt raportu |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/konfiguracja-i-monorepo.md` | `knip.json` od podstaw, wtyczki frameworków, workspaces, fałszywe alarmy, piaskownica dla obcego repozytorium, przegląd wielu projektów |
| `scripts/projekt-probny.sh` | zakłada projekt próbny do nauki i testów: `sklep` (sierota, nieużywane eksporty, cykl, brakująca i zbędna zależność) albo `monorepo` (dwa pakiety, `--workspace`); wywołanie `"$SKILL_DIR/scripts/projekt-probny.sh" katalog [sklep\|monorepo]` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `knip` · danaco-id-0765 · plik `SKILL.md`
