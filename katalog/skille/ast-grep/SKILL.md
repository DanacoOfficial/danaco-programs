---
name: ast-grep
description: "Wyszukuje i przepisuje kod po drzewie składni (tree-sitter), nie po tekście (ast-grep 0.45.3): wzorce z metazmiennymi $X i $$$ARGS w 28 językach, przepisywanie -r z zapisem -U, reguły YAML z komunikatem, wagą, fix i testami, raporty JSON, SARIF i adnotacje GitHub, mapa symboli outline; w paczce skrypt bezpiecznego codemodu z cofnięciem, mapa wariantów wzorca i przetestowany zestaw reguł Danaco dla TS, Pythona i Go. Używaj zawsze przy „zmień wywołanie albo sygnaturę w całym repozytorium”, „migracja przestarzałego API”, „znajdź wszystkie użycia konstrukcji”, „zakaż wzorca regułą w CI”, „ten sam błąd w innych miejscach”, gdy grep łapie komentarze i napisy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/ast-grep), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0631
  program: ast-grep
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.45.3"
---

# ast-grep — wyszukiwanie i refaktoryzacja po drzewie składni

ast-grep parsuje pliki gramatyką tree-sitter i dopasowuje **wzorzec, który wygląda jak kod**:
`$X` to jeden węzeł, `$$$X` dowolnie wiele węzłów, `$_` węzeł bez przechwytywania. Dzięki temu nie
trafia w komentarze ani napisy i rozumie zagnieżdżenia. Bez sieci, bez pamięci podręcznej; pliki
zapisuje tylko przy `-U`.

## Kiedy sięgać, a kiedy po inny program

- Konstrukcja języka w wielu miejscach: migracja API, zmiana sygnatury, zakaz wzorca, „ten sam błąd
  gdzie indziej” — `ast-grep`.
- Języki bez gramatyki (szablony, konfiguracje), szybka zamiana „tekstu z nawiasami” — `comby`.
- Zwykły tekst — `rg` do szukania, `sd` do zamiany.
- Zmiana zależna od typów i zakresu (rename symbolu z odwołaniami) — `serena` albo `gopls rename`.
- Gotowe zestawy reguł bezpieczeństwa — `semgrep`; reguły, które już ma linter języka (`ruff`,
  `eslint`, `golangci-lint`), zostaw linterowi — zna typy.
- Codemody JS/TS wymagające logiki w JavaScript — `jscodeshift`.

## Zasady

1. **Najpierw mapa, potem zmiana**: ile trafień, gdzie, jakie warianty (`scripts/raport-wzorca.sh`).
2. **Przepisanie najpierw bez `-U`** — sam diff; `-U` dopiero po przejrzeniu.
3. **ast-grep nie zna typów ani importów** — po każdym codemodzie kompilator, testy i formater.
4. **Wzorzec nie trafia? Nie zgaduj** — `--debug-query=ast --lang …` pokazuje drzewo i nazwy węzłów.
5. **Relacje `inside`/`has` domyślnie patrzą o jeden poziom** — prawie zawsze dopisz `stopBy: end`.
6. **W skryptach pisz `ast-grep`, nie `sg`** — `sg` jest wycofywanym aliasem, a bez PATH Danaco
   `/usr/bin/sg` to `newgrp`.

Kody wyjścia: `run` 0 — są trafienia, 1 — brak; `scan` 1 — jest diagnostyka `error`; `test` 4 —
nieudany test; 3 — błąd użycia (np. `--stdin` bez `--lang`).

## Sposób użycia

```bash przepis
mkdir src && cat > src/serwis.ts <<'KOD'
// console.log("w komentarzu")
const s = "console.log(ukryte)";
var licznik = 0;
console.log("start", licznik);
KOD
echo "trafienia: $(ast-grep run -p 'console.log($$$A)' src/ --json=stream | wc -l)"
ast-grep run -p 'var $N = $V' -r 'let $N = $V' src/serwis.ts --color never | grep '│+'
ast-grep run -p 'var $N = $V;' -r 'let $N = $V;' -U src/ && grep -n licznik src/serwis.ts | head -1
# oczekiwane: trafienia: 1
# oczekiwane: +let licznik = 0
# oczekiwane: 3:let licznik = 0;
```

Komentarz i napis nie zostały dopasowane. Pułapka średnika: wzorzec bez `;` dopasował węzeł ze
średnikiem, a zamiennik go nie miał — diff pokazał `let licznik = 0` bez średnika. Ze średnikiem we
wzorcu i zamienniku zapis jest poprawny.

### Mapa wzorca przed migracją

```bash przepis
mkdir src && printf 'api.get("/a");\napi.get("/b", o);\napi.post("/c", d);\n' > src/k.ts
bash "$SKILL_DIR/scripts/raport-wzorca.sh" -l ts -p 'api.$M($$$A)' -m M src
# oczekiwane: trafienia: 3, pliki: 1
# oczekiwane: 2  get
```

Skrypt liczy trafienia na katalog i plik oraz rozkład wartości metazmiennej (`-m M` — które metody).
Brak trafień: kod 1. Warianty wzorca migruj od najbardziej szczegółowych (`api.get($U, $O)` przed
`api.get($U)`), inaczej ogólny wzorzec z `$$$` zgubi rozróżnienie.

### Bezpieczny codemod z kontrolą i cofnięciem

```bash przepis
git init -q && printf 'def f():\n    g()\n' > a.py && git add a.py
git -c user.email=a@example.com -c user.name=a commit -qm start
SPR='python3 -c "import ast; ast.parse(open(\"a.py\").read())"'
bash "$SKILL_DIR/scripts/refaktor-bezpieczny.sh" -l py -p 'g()' -r 'g(' -s "$SPR" . || echo "kod $?"
git status --short | wc -l
bash "$SKILL_DIR/scripts/refaktor-bezpieczny.sh" -l py -p 'g()' -r 'h()' -s "$SPR" . | tail -2
# oczekiwane: SPRAWDZENIE NIEUDANE
# oczekiwane: kod 4
# oczekiwane: 0
# oczekiwane: SPRAWDZENIE OK
```

`refaktor-bezpieczny.sh` wymaga repozytorium git bez niezatwierdzonych zmian (inaczej kod 2), liczy
trafienia (powyżej `MAKS`, domyślnie 200 — kod 3), pokazuje podgląd, zapisuje, uruchamia polecenie
`-s` (kompilator, testy, formater) i przy porażce cofa tylko zmienione pliki (kod 4). Przykłady `-s`:
`"npx tsc --noEmit && npx vitest run"`, `"ruff check . && pytest -q"`,
`"gofmt -l . && go build ./... && go test ./..."`. Reguła z polem `fix`: `--regula plik.yml`.
Po sukcesie: `git diff`, jeden commit na transformację z poleceniem w opisie.

### Reguły Danaco w projekcie i w CI

```bash przepis
cp -r "$SKILL_DIR/assets/reguly-danaco" .ast-grep
ast-grep test -c .ast-grep/sgconfig.yml --skip-snapshot-tests | tail -1
printf 'def f(x, l=[]):\n    if x == None:\n        return 1\n' > a.py
ast-grep scan -c .ast-grep/sgconfig.yml --report-style short . || echo "bledy, kod $?"
ast-grep scan -c .ast-grep/sgconfig.yml --filter py-porownanie-z-none -U . && grep -c 'x is None' a.py
# oczekiwane: test result: ok. 10 passed; 0 failed;
# oczekiwane: error[py-mutowalny-domyslny]
# oczekiwane: bledy, kod 1
# oczekiwane: 1
```

Zestaw ma 10 reguł: TS (luźna równość i nierówność z `fix`, `console.log` poza `catch`, `await`
w pętli), Python (`== None` i `!= None` z `fix`, goły `except`, mutowalna wartość domyślna), Go
(`defer` w pętli, `+= fmt.Sprintf` w pętli). `fix` jest tylko tam, gdzie zamiana jest zawsze
poprawna. W CI: `ast-grep scan -c .ast-grep/sgconfig.yml --format github .`; raport:
`--format sarif`. Po dopisaniu własnej reguły zapisz snapshoty `ast-grep test -U` i przejrzyj je —
`-U` akceptuje wszystko.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `run -p WZORZEC -l JĘZYK` | jednorazowe wyszukanie; `-r ZAMIENNIK` diff, `-U` zapis |
| `scan -r PLIK.yml` / `--inline-rules TEKST` / `-c sgconfig.yml` | reguły z pliku, tekstu albo projektu |
| `--json=stream` | jeden obiekt na wiersz: `file`, `range` (od 0), `text`, `metaVariables` |
| `--selector KIND`, `-k KIND` | wybór węzła z wzorca w kontekście / szukanie po typie węzła |
| `--debug-query=ast` | drzewo wzorca (wymaga `--lang`) |
| `--globs '!**/gen/**'`, `--no-ignore vcs` | zakres plików; `.gitignore` działa tylko w repozytorium git |
| `--stdin --lang py` | kod z potoku |
| `-j N` | wątki; na współdzielonym serwerze `-j 2`–`-j 4` |
| `outline PLIK` | symbole pliku (klasy, funkcje, importy, sygnatury) |

## Pułapki

- W Go `fmt.Println($$$A)` parsuje się jako konwersja typu i nie trafia; użyj kontekstu
  `-p 'func f() { fmt.Println($$$A) }' --selector call_expression`. Po przepisaniu importów pilnuje
  `goimports -w`.
- `-i` (tryb interaktywny) w automatyzacji zawiesza skrypt — tylko podgląd i `-U`.
- `constraints` filtrują po dopasowaniu, a `$$$` nie próbuje kolejnych argumentów — celuj w węzeł
  (`kind: keyword_argument` z `has`).
- `ast-grep new project -y` wpisuje do `sgconfig.yml` ścieżki bezwzględne — zamień na względne.
- Próby i kopie kodu trzymaj w `$TMPDIR`; `~` jest zamknięty do zapisu.

## Pliki paczki

- `scripts/raport-wzorca.sh` — uruchamiaj przed każdą migracją, żeby znać liczbę trafień i warianty
  metazmiennej.
- `scripts/refaktor-bezpieczny.sh` — uruchamiaj do każdego codemodu w repozytorium git (podgląd,
  zapis, kontrola, cofnięcie).
- `assets/reguly-danaco/sgconfig.yml` — konfiguracja zestawu reguł; kopiuj cały katalog do
  `.ast-grep` projektu.
- `assets/reguly-danaco/rules/reguly-danaco.yml` — 10 reguł Danaco; czytaj, gdy dostosowujesz
  komunikat, wagę albo wyjątki.
- `assets/reguly-danaco/rule-tests/testy-regul.yml` — testy `valid`/`invalid` zestawu; dopisuj tu
  przypadki przy zmianie reguły.
- `assets/wydmuszki-testow.yml` — reguły na testy bez asercji i tautologie w TypeScript (przepis 16
  w `references/przepisy.md`).
- `references/przepisy.md` — czytaj, gdy potrzebujesz przepisów dla Pythona i Go, reguł z relacjami
  i `constraints`, testów ze snapshotami, `outline`, `--stdin`, SARIF albo kontroli zakresu skanu.
- `references/projektowanie-regul.md` — czytaj przed napisaniem nowej reguły i przed dużym
  codemodem.
- `references/opcje-i-srodowisko.md` — czytaj, gdy potrzebujesz pełnej listy opcji, kodów wyjścia,
  języków albo pól reguły YAML.
- `references/integracja-wydajnosc-bledy.md` — czytaj przy wpinaniu w hak gita i CI, przy wolnym
  skanie i gdy program zwraca niezrozumiały błąd.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `SKILL.md`
