---
name: jscpd
description: "Wykrywa powielony kod (copy-paste) w ponad 200 językach i liczy odsetek duplikacji (jscpd 5.4.0, silnik w Rust): klony dokładne, przemianowane (--ignore-identifiers), zbliżone funkcje JS i TS (--similarity), klony między JS a TS (--cross-formats js-ts); raporty konsola, JSON, HTML, SARIF, Markdown; kontrole w CI --threshold, --exit-code i linia bazowa nowych klonów. Używaj zawsze, gdy pada „znajdź skopiowany kod”, „ile jest duplikacji”, „czy ktoś skopiował ten moduł i pozmieniał nazwy”, „kontrola duplikacji w CI”, „nie wpuszczaj nowych klonów względem main”, przed refaktoryzacją i wydzielaniem wspólnej funkcji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0756
  program: jscpd
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "5.4.0"
---

# jscpd

Wykrywacz powielonego kodu. Tnie pliki na tokeny i szuka powtarzających się ciągów, więc znajduje
kopie niezależnie od formatowania i komentarzy. Odpowiada na pytanie „co jest skopiowane i ile tego
jest”, a nie „co jest nieużywane” ani „kto kogo importuje”.

## 1. Kiedy jscpd, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| skopiowane bloki kodu, odsetek duplikacji, kontrola „nie więcej niż X%” | `jscpd` |
| nieużywane pliki, eksporty i zależności `package.json` w JS i TS | `knip` |
| reguły architektury: kto może importować co, cykle jako błąd CI | `depcruise` |
| szybki graf importów i lista cykli bez konfiguracji | `madge` |
| złożoność cyklomatyczna funkcji | `lizard`, `radon` |
| różnica między dwiema wersjami jednego pliku | `difft` |
| wyszukanie konkretnego tekstu lub wzorca | `rg`, `ast-grep` |

jscpd 5.4 ma też analizy poboczne (`--dead-code`, `--complexity`, `--health`). Do martwego kodu JS
i TS pierwszym wyborem zostaje `knip`, bo rozumie wtyczki frameworków i `package.json`; `--dead-code`
jscpd bez punktów wejścia (`--entry`) zgłasza każdy plik jako nieużywany.

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/jscpd` → `kod/node/bin/jscpd` → `kod/node/lib/node_modules/jscpd/run-jscpd.js` |
| silnik | gotowy plik wykonywalny Rust dobierany przez `run-jscpd.js` do platformy; Node tylko go uruchamia |
| wersja | `jscpd --version` → `jscpd 5.4.0` |
| pamięć podręczna | brak przy zwykłym skanie; modele `--semantic` trafiłyby do `XDG_CACHE_HOME` (`/danaco-nexus/danaco-cache/konta/<konto>/xdg`) |
| raporty | tylko do katalogu z `-o`; bez `-o` reportery plikowe nie mają gdzie pisać |

## 3. Zasady pracy

1. Do odczytu przez agenta używaj `-r json -o <katalog>` albo `--no-colors`: konsola ma kody ANSI
   i ramki tabel. Raport JSON: `statistics.total` (`clones`, `duplicatedLines`, `percentage`) i lista
   `duplicates` z polami `kind`, `firstFile`, `secondFile`, `lines`, `tokens`.
2. Domyślnie jscpd widzi tylko kopie dosłowne. Kopie z pozmienianymi nazwami wymagają
   `--ignore-identifiers`, różniące się stałymi `--ignore-literals`, zbliżone funkcje JS i TS
   `--similarity 0.8`, a kopia JS przeniesiona do pliku TS `--cross-formats js-ts`. Raport „czysto”
   bez tych opcji nie znaczy, że nikt niczego nie skopiował.
3. `--min-tokens` (domyślnie 50) to główny regulator: wyżej — tylko znaczące klony, niżej — więcej
   szumu. Za wysoki próg daje „0 klonów” na małych blokach.
4. Zakres skanu ogranicz `-i "**/node_modules/**,**/dist/**"` i `-f`; `.gitignore` jest respektowany
   domyślnie (`--no-gitignore` wyłącza). Wygenerowany kod zawyża wynik.
5. W starym projekcie nie zaczynaj od progu 0: zapisz linię bazową (`--baseline --update-baseline`),
   a w CI blokuj tylko nowe klony (`--fail-on-new-clones`). Plik linii bazowej trzymaj w repozytorium.
6. Kody wyjścia: 0 — brak przekroczeń; 1 — `--threshold` przekroczony, `--exit-code` przy dowolnym
   klonie albo nowe klony ponad `--fail-on-new-clones`. Bez tych opcji kod jest 0 mimo klonów.
7. Pliki próbne i raporty trzymaj w `$TMPDIR` (w nim `rm` kasuje od razu), nie w `~` (zamknięty do zapisu).

## 4. Przepisy

### Przepis 1: skan katalogu i raport JSON

```bash przepis
mkdir -p src
printf 'export function przetworz(lista) {\n  const wynik = [];\n  for (const z of lista) {\n    if (z.kwota > 100 && z.status === "nowe") {\n      wynik.push({ id: z.id, brutto: z.kwota * 1.23, klient: z.klient });\n    }\n  }\n  return wynik.sort((a, b) => a.brutto - b.brutto);\n}\n' > src/a.js
cp src/a.js src/b.js
jscpd src --min-tokens 20 -r json -o rap --no-colors > /dev/null
python3 -c "import json; t=json.load(open('rap/jscpd-report.json'))['statistics']['total']; print('klony', t['clones'], 'procent', round(t['percentage']))"
# oczekiwane: klony 1 procent 50
```

### Przepis 2: kopia z pozmienianymi nazwami (Type-2)

```bash przepis
printf 'function suma(ceny) {\n  let wynik = 0;\n  for (const c of ceny) {\n    if (c > 0) {\n      wynik += c * 1.23;\n    }\n  }\n  return Math.round(wynik * 100) / 100;\n}\n' > a.js
sed 's/suma/razem/; s/ceny/kwoty/g; s/wynik/acc/g; s/\bc\b/k/g' a.js > b.js
jscpd a.js b.js --min-tokens 15 --no-colors | grep -E '^Found'
jscpd a.js b.js --min-tokens 15 --ignore-identifiers --no-colors | grep -E 'Clone found'
# oczekiwane: Found 0 clones.
# oczekiwane: Clone found (javascript, renamed)
```

Bez `--ignore-identifiers` ta sama funkcja z innymi nazwami jest niewidoczna. To najczęstszy realny
copy-paste, więc w audycie włączaj tę opcję świadomie.

### Przepis 3: zbliżone funkcje TS (Type-3) i kopia między JS a TS

```bash przepis
printf 'export function sumaKoszyka(p: {c:number; n:number}[]): number {\n  let s = 0;\n  for (const x of p) { s += x.c * x.n; }\n  if (s > 1000) { s = s * 0.95; }\n  return Math.round(s * 100) / 100;\n}\n' > e.ts
printf 'export function wartosc(l: {c:number; n:number}[]): number {\n  let r = 0;\n  for (const y of l) { r += y.c * y.n; }\n  if (r > 2000) { r = r * 0.9; }\n  console.log(r);\n  return Math.round(r * 100) / 100;\n}\n' > f.ts
jscpd e.ts f.ts --min-tokens 10 --similarity 0.8 --no-colors | grep 'Clone found'
mkdir -p mix && cp e.ts mix/a.ts && sed 's/: {c:number; n:number}\[\]//; s/): number/)/' e.ts > mix/b.js
jscpd mix --min-tokens 10 --cross-formats js-ts --no-colors | grep -E '^Found'
# oczekiwane: similar (ast)
# oczekiwane: Found 1 clones.
```

`--similarity` porównuje drzewa składni funkcji JS i TS (kosztowniejsze niż zwykły skan). Bez
`--cross-formats js-ts` plik `.js` i `.ts` nigdy nie są ze sobą porównywane.

### Przepis 4: kontrola procentowa

```bash przepis
mkdir -p src
printf 'export function f(a, b) {\n  const w = [];\n  for (const x of a) {\n    if (x.k > b && x.s === "n") {\n      w.push({ i: x.i, v: x.k * 2 });\n    }\n  }\n  return w.sort((p, q) => p.v - q.v);\n}\n' > src/a.js
cp src/a.js src/b.js && printf 'export const stala = 1;\n' > src/c.js
jscpd src --min-tokens 20 --threshold 10 -r silent > /dev/null 2>&1 || echo "prog 10%: kod=$?"
jscpd src --min-tokens 20 --threshold 90 -r silent > /dev/null 2>&1 && echo "prog 90%: kod=$?"
# oczekiwane: prog 10%: kod=1
# oczekiwane: prog 90%: kod=0
```

### Przepis 5: linia bazowa — blokuj tylko nowe klony

```bash przepis
mkdir -p src
printf 'export function f(a, b) {\n  const w = [];\n  for (const x of a) {\n    if (x.k > b && x.s === "n") {\n      w.push({ i: x.i, v: x.k * 2 });\n    }\n  }\n  return w.sort((p, q) => p.v - q.v);\n}\n' > src/a.js
cp src/a.js src/b.js
jscpd src --min-tokens 20 --baseline .jscpd-baseline.json --update-baseline --no-colors > /dev/null
jscpd src --min-tokens 20 --baseline .jscpd-baseline.json --fail-on-new-clones -r silent > /dev/null 2>&1 && echo "stary dług: kod=$?"
cp src/a.js src/c.js
jscpd src --min-tokens 20 --baseline .jscpd-baseline.json --fail-on-new-clones --no-colors > wynik.txt 2>&1 || echo "nowy klon: kod=$?"
grep 'not in the baseline' wynik.txt
# oczekiwane: stary dług: kod=0
# oczekiwane: nowy klon: kod=1
# oczekiwane: 1 new clones not in the baseline
```

W pull requeście zamiast pliku działa `--baseline-from-ref origin/main --fail-on-new-clones`: jscpd
skanuje drzewo gałęzi bazowej tą samą konfiguracją (wymaga repozytorium git z tą gałęzią).

### Przepis 6: raporty dla ludzi i CI

```bash przepis
mkdir -p src
printf 'export function f(a, b) {\n  const w = [];\n  for (const x of a) {\n    if (x.k > b && x.s === "n") {\n      w.push({ i: x.i, v: x.k * 2 });\n    }\n  }\n  return w.sort((p, q) => p.v - q.v);\n}\n' > src/a.js
cp src/a.js src/b.js
jscpd src --min-tokens 20 -r html,sarif,markdown,badge -o rap --no-colors > /dev/null
ls rap
# oczekiwane: jscpd-report.html
# oczekiwane: jscpd-report.sarif
```

SARIF wczytuje GitHub Code Scanning (`--sarif-error-tokens 100` podnosi duże klony do „error”),
`codeclimate` (alias `gitlab`) — raport jakości GitLaba, `markdown` — komentarz do PR.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Found 0 clones”, choć kod się powtarza | za wysoki `--min-tokens` albo kopia przemianowana | obniż do 20–30; `--ignore-identifiers` |
| kopia `.js` → `.ts` niewykryta | formaty porównywane osobno | `--cross-formats js-ts` |
| w wyjściu sekwencje `^[[90m` | kolory ANSI w konsoli | `--no-colors` albo `-r json -o katalog` |
| za mało plików w raporcie | respektowany `.gitignore`, limit 1 MB | `--no-gitignore`, `--max-size 2mb` |
| duplikacja zawyżona | skanowane `node_modules`, `dist`, kod generowany | `-i "**/node_modules/**,**/dist/**"`, `-f` |
| kontrola w CI przechodzi mimo klonów | brak `--threshold`, `--exit-code` | dodaj jedną z tych opcji |
| `--fail-on-new-clones` bez skutku | brak `--baseline` albo `--baseline-from-ref` | najpierw `--update-baseline` |
| `-r silent` nadal wypisuje wiersz podsumowania | tak działa reporter `silent` | przekieruj wyjście do `/dev/null` |
| `--semantic` pobiera 548 MB | model osadzeń ściągany z sieci | nie używaj w CI; do klonów wystarczą Type-1–3 |
| `--dead-code` zgłasza wszystkie pliki | brak punktów wejścia | `--entry "src/main.*"` albo `knip` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-i-wdrozenie.md` | pełna tabela opcji, plik `.jscpd.json`, wdrożenie w starym projekcie i w CI, analizy poboczne (`--summary`, `--complexity`, `--history`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jscpd` · danaco-id-0756 · plik `SKILL.md`
