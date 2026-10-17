---
name: tsc
description: "Sprawdza typy i kompiluje TypeScript poleceniem tsc (TypeScript 7.0.2, kompilator natywny): tsc --noEmit w kontroli jakości, emisja .js i deklaracji .d.ts, tsc --init, -p i -b dla projektów złożonych, --showConfig, --explainFiles, --extendedDiagnostics, ścisłe opcje noUncheckedIndexedAccess, exactOptionalPropertyTypes, erasableSyntaxOnly. Używaj zawsze po zmianie kodu TypeScript i przed commitem, gdy pada błąd TSxxxx („Type 'number' is not assignable…”, „implicitly has an 'any' type”, TS5112), gdy trzeba założyć albo zaostrzyć tsconfig.json, wygenerować typy biblioteki albo ustalić, dlaczego kod przechodzi lokalnie, a nie w CI, także gdy użytkownik nie wymienia tsc. Jako jedyny program w katalogu naprawdę sprawdza typy — eslint, node, bun i vite ich nie sprawdzają."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0900
  program: tsc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "7.0.2"
---

# tsc

Kompilator TypeScriptu: sprawdza zgodność typów i opcjonalnie emituje JavaScript z deklaracjami
`.d.ts`. Node, Bun, Vite i eslint usuwają albo czytają typy, ale ich nie sprawdzają — dlatego
`tsc --noEmit` stoi w kontroli jakości obok `eslint` i `prettier` (`w_kontroli_jakosci: true`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/tsc` → `kod/node/bin/tsc` (pakiet `typescript` w globalnych `node_modules`) |
| wersja | Version 7.0.2 — silnik natywny `@typescript/typescript-linux-x64` |
| brak w TS 7 | `tsserver.js` i API kompilatora — serwer języka i narzędzia z API (`typescript-language-server`, `jscodeshift` z parserem ts) potrzebują TS 6 lub starszego w projekcie |
| czas | projekt z 64 plikami bibliotek: sprawdzenie 0,47 s, całość 0,59 s |

Projekt z własnym `typescript` w `node_modules` sprawdzaj jego wersją (`npx tsc`): globalny TS 7
może zgłosić inne błędy niż TS 5 w CI klienta.

## Kiedy tsc, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kontrola typów, deklaracje `.d.ts`, budowa przyrostowa monorepo | `tsc` |
| bundel aplikacji (chunki, minifikacja, CSS) | `vite build` + osobno `tsc --noEmit` |
| styl i wzorce (nieużywane zmienne, `==`, hooki Reacta) | `eslint`, `biome`, `oxlint` |
| formatowanie | `prettier`, `biome` |
| uruchomienie TS bez kompilacji | `node` (bez `enum`), `bun`, `deno` |
| nawigacja po symbolach, odwołania | `typescript-language-server` |

## Zasady pracy

1. Tryb projektu: `tsc -p .` albo `tsc -p tsconfig.json`. Pliki podane wprost przy obecnym
   `tsconfig.json` dają w TS 7 błąd `TS5112` — świadomie pomijasz konfigurację tylko z `--ignoreConfig`.
2. Sukces jest cichy (kod 0, brak wyjścia) — sprawdzaj kod wyjścia, nie tekst.
3. Do logów i parsowania `--pretty false`: wiersze `plik(linia,kolumna): error TSxxxx: opis`.
4. `strict` to minimum. Nowy projekt: dodaj `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`,
   `noImplicitOverride`, `noFallthroughCasesInSwitch`, `verbatimModuleSyntax`, a dla kodu
   uruchamianego przez Node bez budowania także `erasableSyntaxOnly`. `tsc --init` w TS 7 ustawia
   większość z nich sam.
5. `skipLibCheck: true` przyspiesza kilkukrotnie i nie ukrywa błędów we własnym kodzie.
6. Plik bez `import` i `export` jest skryptem globalnym — dwa takie pliki z tą samą funkcją dają
   `TS2393`. Dodaj `export {}`.

## Przepisy

### Błąd typu i kod wyjścia

```bash przepis
printf 'function dodaj(a: number, b: number): number { return a + b; }\nexport const wynik: string = dodaj(1, 2);\n' > zly.ts
tsc --noEmit --pretty false zly.ts || echo "kod=$?"
# oczekiwane: zly.ts(2,14): error TS2322: Type 'number' is not assignable to type 'string'.
# oczekiwane: kod=1
```

### Niejawny any i TS5112 przy obecnym tsconfig.json

```bash przepis
printf 'export function f(a) { return a + 1; }\n' > any.ts
tsc --init > /dev/null
tsc --noEmit --pretty false any.ts 2>&1 | grep -o 'error TS5112' || true
tsc --noEmit --ignoreConfig --pretty false any.ts || true
# oczekiwane: error TS5112
# oczekiwane: error TS7006: Parameter 'a' implicitly has an 'any' type.
```

`TS7006` pojawia się w TS 7 także bez `tsconfig.json` i bez `--strict`. Konfigurację wygenerowaną
przez `tsc --init` przejrzyj — ma `module: nodenext`, `strict`, `noUncheckedIndexedAccess`,
`exactOptionalPropertyTypes`, `verbatimModuleSyntax`, `skipLibCheck` i komentarze przy opcjach.

### Ścisłe opcje łapią to, co przepuszcza strict

```bash przepis
# opcja-spoza-pomocy: --noUncheckedIndexedAccess — tsc --help --all
# opcja-spoza-pomocy: --exactOptionalPropertyTypes — tsc --help --all
# opcja-spoza-pomocy: --erasableSyntaxOnly — tsc --help --all
printf 'export enum Stan { Nowa, Oplacona }\nexport class Konto { constructor(private saldo: number) {} }\nconst ceny: Record<string, number> = { a: 1 };\nexport const x: number = ceny["b"] + 1;\ninterface Opcje { limit?: number }\nexport const o: Opcje = { limit: undefined };\n' > p.ts
printf '{"compilerOptions":{"strict":true,"noEmit":true,"target":"es2022","module":"nodenext"},"include":["p.ts"]}\n' > tsconfig.json
tsc -p . && echo "strict: bez błędów"
tsc -p . --pretty false --noUncheckedIndexedAccess --exactOptionalPropertyTypes --erasableSyntaxOnly | grep -oE 'error TS[0-9]+' | sort | uniq -c || true
# oczekiwane: strict: bez błędów
# oczekiwane: 2 error TS1294
# oczekiwane: 1 error TS2375
# oczekiwane: 1 error TS2532
```

`TS2532` to odczyt z `Record` bez sprawdzenia (`NaN` w produkcji), `TS2375` różnica między brakiem
pola a polem `undefined`, `TS1294` składnia, której Node nie uruchomi bez kompilacji (`enum`,
właściwości parametrów). W istniejącym projekcie włączaj opcje po kolei, zaczynając od tej z najmniejszą
liczbą błędów, każdą osobnym commitem.

### Biblioteka z deklaracjami typów

```bash przepis
printf 'export const brutto = (n: number): number => Math.round(n * 123) / 100;\n' > kwota.ts
printf '{"compilerOptions":{"declaration":true,"outDir":"dist","strict":true,"target":"es2022","module":"esnext"},"include":["kwota.ts"]}\n' > tsconfig.json
tsc -p .
ls dist
cat dist/kwota.d.ts
# oczekiwane: kwota.d.ts
# oczekiwane: kwota.js
# oczekiwane: export declare const brutto: (n: number) => number;
```

### Diagnoza konfiguracji i czasu

```bash przepis
# opcja-spoza-pomocy: --extendedDiagnostics — tsc --help --all
printf 'export const a = 1;\n' > a.ts
printf '{"extends":"./baza.json","include":["a.ts"]}\n' > tsconfig.json
printf '{"compilerOptions":{"strict":true,"noEmit":true}}\n' > baza.json
tsc -p . --showConfig | grep -c '"strict": true'
tsc -p . --extendedDiagnostics | grep -E '^Files:'
# oczekiwane: 1
# oczekiwane: Files:
```

`--showConfig` pokazuje konfigurację po scaleniu `extends`, `--explainFiles` — dlaczego plik trafił do
kompilacji i czy jest CommonJS czy ESM, `--extendedDiagnostics` — czasy faz i liczbę instancjacji
typów (tysiące na jednym typie wskazują zbyt złożony typ generyczny).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `TS5112` | pliki w wierszu poleceń przy obecnym `tsconfig.json` | `-p .` albo `--ignoreConfig` |
| `TS2307: Cannot find module` | brak pakietu albo `@types/…` | `npm install -D @types/nazwa` |
| `TS2393: Duplicate function implementation` | pliki bez `export` w zasięgu globalnym | `export {}` |
| `Cannot find name 'document'` | brak `lib: ["dom"]` | dopisz `dom`, `dom.iterable` do `lib` |
| `TS1295`, `TS1287` przy `verbatimModuleSyntax` | ESM w pliku traktowanym jako CommonJS | `"type": "module"` albo `.mts`; sprawdź `--explainFiles` |
| przechodzi lokalnie, nie w CI | inna wersja `typescript` | `npx tsc` z wersją projektu |
| `node plik.ts`: `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` mimo czystego `tsc` | `enum`, `namespace` | `erasableSyntaxOnly`, obiekt `as const` |
| narzędzie żąda `tsserver.js` | TS 7 go nie ma | `typescript@6` w projekcie |

## Pliki paczki

- `references/opcje-kompilatora.md` — czytaj, gdy zaostrzasz `strict` w istniejącym projekcie,
  dobierasz wzorzec `tsconfig.json` (biblioteka, aplikacja Node, aplikacja Vite), budujesz monorepo
  przez `tsc -b` albo szukasz znaczenia kodu błędu `TSxxxx`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tsc` · danaco-id-0900 · plik `SKILL.md`
