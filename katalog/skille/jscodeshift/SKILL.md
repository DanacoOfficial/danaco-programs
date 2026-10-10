---
name: jscodeshift
description: "Przekształca kod JavaScript i TypeScript codemodami na drzewie składni w wielu plikach naraz (jscodeshift 17.4.0, recast i Babel): własna transformacja w JavaScript z API find, filter, replaceWith, podgląd --dry --print, parsery babel, ts, tsx i flow, --extensions, --fail-on-error do CI, -c liczba procesów, --stdin z listą plików, zachowanie formatowania nieruszanych fragmentów. Używaj zawsze, gdy trzeba zmienić API we wszystkich plikach JS albo TS, zmigrować bibliotekę, przemianować wywołania z importami, napisać albo uruchomić codemod, zrobić audyt wzorca w całym repozytorium bez zmian w plikach, także gdy użytkownik nie wymienia jscodeshift. Prostą zamianę wzorca bez logiki zrobi ast-grep albo comby, zmianę nazwy jednego symbolu serwer języka."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0755
  program: jscodeshift
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "17.4.0"
---

# jscodeshift

Uruchamia transformację (codemod) na każdym pliku: parsuje kod do AST, transformacja zmienia
węzły, recast wypisuje plik z zachowaniem formatowania wszystkiego, czego nie dotknięto.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/jscodeshift` — nakładka `sh` na `kod/node/bin/jscodeshift` (Node 26) |
| wersja | jscodeshift 17.4.0, babel 7.29.7 |
| pamięć Babel | nakładka ustawia `BABEL_CACHE_PATH` w pamięci konta (domyślna ścieżka w `~` jest zamknięta) |
| procesy | domyślnie `-c` = liczba rdzeni − 1, czyli 31 — na serwerze współdzielonym zawsze `-c 4` |

## Kiedy jscodeshift, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zmiana API JS/TS z logiką (argumenty, importy, warunki) | `jscodeshift` z własnym codemodem |
| prosty wzorzec → zamiennik, dowolny język | `ast-grep`, `comby` |
| zmiana nazwy jednego symbolu | serwer języka (`typescript-language-server`) |
| migracje Javy, Spring, JUnit | `openrewrite` |
| poprawki stylu i lintu | `eslint --fix`, `biome check --write` |
| Python | `ruff --fix` |

## Zasady pracy

1. Czysty stan gita i osobny commit na zmianę automatyczną; testy i kompilacja przechodzą przed
   zmianą, inaczej nie odróżnisz regresji.
2. Najpierw podgląd `--dry --print` na kilku plikach, potem zapis, potem `tsc --noEmit`, testy
   i formater projektu (prettier, biome) — codemod nie formatuje.
3. Dopasowuj strukturę węzła, nie samą nazwę: `{ callee: { type: "Identifier", name } }`, inaczej
   złapiesz metody obiektów o tej samej nazwie.
4. Zwracaj `undefined`, gdy nic nie zmieniasz — plik nie jest przepisywany i trafia do „skipped”.
   Drugie uruchomienie musi dać same „skipped” (idempotencja).
5. Parser: `tsx` dla `.ts` i `.tsx` razem (generyki, JSX), `ts` gdy w `.ts` są rzutowania `<Typ>x`,
   `babel` (domyślny) dla JS.
6. W CI i skryptach `--fail-on-error`: bez niego plik z błędem składni daje `1 errors`, a kod
   wyjścia i tak jest 0.

## Przepisy

### Podgląd codemodu i błąd składni jako kod wyjścia

```bash przepis
# opcja-spoza-pomocy: --dry — jscodeshift --help (zapis --(no-)dry)
# opcja-spoza-pomocy: --print — jscodeshift --help (zapis --(no-)print)
# opcja-spoza-pomocy: --fail-on-error — jscodeshift --help (zapis --(no-)fail-on-error)
mkdir -p src
printf 'import { oldFetch } from "./api";\nexport const a = () => oldFetch("/x", { m: 1 });\nexport const b = (obj) => obj.oldFetch("/y");\n' > src/a.ts
printf 'const = ;\n' > src/zly.ts
jscodeshift -c 4 -t "$SKILL_DIR/assets/zmien-wywolanie.js" --parser=tsx --dry --print src/a.ts 2>/dev/null | grep -E 'http'
jscodeshift -c 4 -t "$SKILL_DIR/assets/zmien-wywolanie.js" --parser=tsx --dry src > wynik.txt 2>&1
grep -E '^1 errors' wynik.txt
jscodeshift -c 4 -t "$SKILL_DIR/assets/zmien-wywolanie.js" --parser=tsx --dry --fail-on-error src > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: import { http } from "./api";
# oczekiwane: export const a = () => http.get("/x", { m: 1 });
# oczekiwane: 1 errors
# oczekiwane: kod=1
```

`obj.oldFetch("/y")` zostaje nietknięte — dopasowanie wymaga gołego identyfikatora.

### Zapis w .ts i .tsx i kontrola idempotencji

```bash przepis
mkdir -p src
printf 'import { oldFetch } from "./api";\nexport const a = () => oldFetch("/x");\n' > src/a.ts
printf 'import { oldFetch } from "./api";\nexport const C = () => <div onClick={() => oldFetch("/z")}>x</div>;\n' > src/b.tsx
jscodeshift -c 4 -t "$SKILL_DIR/assets/zmien-wywolanie.js" --parser=tsx --extensions=ts,tsx src 2>&1 | grep -E '^2 ok'
grep -c 'http.get' src/a.ts src/b.tsx
jscodeshift -c 4 -t "$SKILL_DIR/assets/zmien-wywolanie.js" --parser=tsx --extensions=ts,tsx src 2>&1 | grep -E '^2 skipped'
# oczekiwane: 2 ok
# oczekiwane: src/b.tsx:1
# oczekiwane: 2 skipped
```

### Audyt wzorca bez zmian w plikach

```bash przepis
mkdir -p kod
printf 'eval("1+1");\nconst x = 2;\n' > kod/a.js
printf 'const y = 3;\n' > kod/b.js
jscodeshift -c 4 -t "$SKILL_DIR/assets/znajdz-eval.js" kod 2>&1 | grep -E 'eval\(\)|unmodified'
# oczekiwane: kod/a.js: wywołania eval(): 1
# oczekiwane: 2 unmodified
```

Codemod zwracający oryginalne źródło niczego nie zapisuje; `api.report()` wypisuje wiersz `REP`.

### Tylko pliki z listy

```bash przepis
# opcja-spoza-pomocy: --stdin — jscodeshift --help (zapis --(no-)stdin)
mkdir -p src
printf 'import { oldFetch } from "./api";\nexport const a = () => oldFetch("/x");\n' > src/a.ts
printf 'import { oldFetch } from "./api";\nexport const b = () => oldFetch("/y");\n' > src/b.ts
printf 'src/b.ts\n' | jscodeshift -c 4 -t "$SKILL_DIR/assets/zmien-wywolanie.js" --parser=ts --stdin > /dev/null 2>&1
grep -c oldFetch src/a.ts src/b.ts
# oczekiwane: src/a.ts:2
# oczekiwane: src/b.ts:0
```

W repozytorium: `git diff --name-only main -- '*.ts' '*.tsx' | jscodeshift --stdin -t codemod.js`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `N errors`, a kod wyjścia 0 | brak `--fail-on-error` | dodaj flagę |
| `SyntaxError: Unexpected token` w `.tsx` | parser `babel` | `--parser=tsx` |
| obciążenie całego serwera | domyślnie 31 procesów | `-c 4` albo `--run-in-band` |
| zmienione nietrafione miejsca | dopasowanie po samej nazwie | typ węzła i rodzic w `find` |
| drugie uruchomienie dalej zmienia | codemod nieidempotentny (np. dokleja import) | sprawdzaj, czy zmiana już istnieje |
| różnice cudzysłowów i średników | recast wypisuje nowe węzły po swojemu | `toSource({ quote: "double" })`, potem formater projektu |

## Pliki paczki

- `assets/zmien-wywolanie.js` — wzorzec codemodu zmieniającego wywołanie i import; skopiuj i dopasuj,
  gdy migrujesz API.
- `assets/znajdz-eval.js` — wzorzec codemodu inspekcji (raport bez zmian); dopasuj, gdy szukasz
  wzorca w całym repozytorium.
- `references/wzorce-codemodow.md` — czytaj, gdy piszesz codemod: dodawanie importu, zamiana na
  funkcje strzałkowe, zmiana argumentów, podgląd struktury AST, testy codemodu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jscodeshift` · danaco-id-0755 · plik `SKILL.md`
