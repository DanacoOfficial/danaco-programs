# Opcje `strict*` i wzorce tsconfig.json — pogłębienie

## Co dokładnie włącza `"strict": true`

`strict` to parasol nad kilkoma niezależnymi flagami. Warto znać je osobno, bo czasem trzeba włączyć
tylko część (np. przy stopniowym zaostrzaniu istniejącego projektu):

- `noImplicitAny` — parametr/zmienna bez adnotacji typu i bez możliwości wywnioskowania typu z
  kontekstu staje się błędem zamiast cichego `any`. Największe źródło błędów przy pierwszym włączeniu
  `strict` na starym kodzie.
- `strictNullChecks` — `null`/`undefined` nie są już automatycznie akceptowane wszędzie; trzeba
  jawnie obsłużyć przypadek braku wartości (`if (x !== null)`, `x?.pole`, `x!` gdy jesteś pewien).
  Drugie największe źródło błędów przy włączaniu na starym kodzie, ale też najbardziej wartościowe —
  łapie realne błędy runtime typu „Cannot read property of undefined".
- `strictFunctionTypes` — kontrawariantne sprawdzanie typów parametrów funkcji (bezpieczniejsze przy
  przekazywaniu callbacków).
- `strictBindCallApply` — sprawdza typy argumentów przy `.bind()`/`.call()`/`.apply()`.
- `strictPropertyInitialization` — pola klasy muszą być zainicjalizowane w konstruktorze albo mieć
  jawny typ dopuszczający `undefined` — częsty konflikt z polami wypełnianymi przez framework
  (np. dekoratory) poza konstruktorem; rozwiązanie to `!` po nazwie pola (`pole!: string;`) jako
  świadoma deklaracja „framework to wypełni".
- `noImplicitThis` — `this` bez możliwości wywnioskowania typu jest błędem.
- `alwaysStrict` — emituje `"use strict"` i sprawdza kod pod kątem trybu ścisłego JS.
- `useUnknownInCatchVariables` — zmienna w `catch (e)` ma typ `unknown` zamiast `any` (trzeba zawęzić
  typ przed użyciem — bezpieczniejsze, bo wymusza sprawdzenie, czym faktycznie jest złapany wyjątek).

## Stopniowe włączanie strict na dużym istniejącym projekcie

Zamiast `"strict": true` naraz (lawina błędów nie do ogarnięcia w jednym PR), rozważ kolejność:
1. `strictNullChecks` — najwięcej realnej wartości, zacznij od tego.
2. `noImplicitAny` — wymusza jawne typy w miejscach, gdzie wcześniej był cichy `any`.
3. Reszta flag `strict*` — zwykle mniej błędów niż pierwsze dwie.

`tsconfig.json` z częściowym zestawem:
```json
{
  "compilerOptions": {
    "strictNullChecks": true,
    "noImplicitAny": true,
    "skipLibCheck": true
  }
}
```

## Wzorce `tsconfig.json` dla typowych celów projektów Danaco

**Biblioteka publikowana do innych projektów wewnętrznych** (potrzebne `.d.ts`, deterministyczne
wyjście):
```json
{
  "compilerOptions": {
    "target": "es2022",
    "module": "esnext",
    "moduleResolution": "bundler",
    "declaration": true,
    "declarationMap": true,
    "outDir": "dist",
    "strict": true,
    "skipLibCheck": true
  },
  "include": ["src/**/*.ts"]
}
```

**Aplikacja Node (serwer, skrypt) — bez bundlowania, `nodenext` dopasowuje się do `package.json`:**
```json
{
  "compilerOptions": {
    "target": "es2022",
    "module": "nodenext",
    "moduleResolution": "nodenext",
    "outDir": "dist",
    "strict": true,
    "skipLibCheck": true,
    "types": ["node"]
  },
  "include": ["src/**/*.ts"]
}
```
Wymaga `npm install -D @types/node`, żeby `types: ["node"]` znalazło deklaracje globalnych API
Node (`process`, `Buffer`, moduły `node:*`).

**Aplikacja przeglądarkowa budowana przez Vite** — `tsc` służy tu **tylko** do sprawdzania typów
(`noEmit: true`), bundlowanie robi Vite:
```json
{
  "compilerOptions": {
    "target": "es2022",
    "module": "esnext",
    "moduleResolution": "bundler",
    "lib": ["es2022", "dom", "dom.iterable"],
    "noEmit": true,
    "strict": true,
    "skipLibCheck": true,
    "jsx": "react-jsx"
  },
  "include": ["src/**/*.ts", "src/**/*.tsx"]
}
```
`"lib": ["dom", ...]` jest konieczne, gdy kod odwołuje się do API przeglądarki (`document`, `window`)
— bez tego `tsc` zgłosi `Cannot find name 'document'`, mimo że kod faktycznie działa w przeglądarce
(Node sam z siebie nie zna DOM, więc bez jawnej `lib` TS zakłada środowisko bez DOM).

## Najczęstsze kody błędów `TSxxxx` w praktyce (skrócony przewodnik)

| Kod | Znaczenie | Typowa naprawa |
|---|---|---|
| `TS2322` | Typ nie pasuje do przypisania/zwrotu | Popraw typ zmiennej/funkcji albo wartość przypisywaną |
| `TS2339` | Właściwość nie istnieje na danym typie | Literówka w nazwie pola, albo brak rozszerzenia typu/interfejsu o to pole |
| `TS2345` | Argument nie pasuje do parametru funkcji | Sprawdź sygnaturę wywoływanej funkcji, dopasuj typ przekazywanej wartości |
| `TS2307` | Nie znaleziono modułu ani jego typów | Brak `npm install`, brak `@types/nazwa`, albo zła ścieżka importu |
| `TS2531` / `TS2532` / `TS18048` | Możliwy `null`/`undefined` w miejscu wymagającym wartości | Dodaj sprawdzenie (`if`), operator `?.`, albo asercję `!`, jeśli masz pewność |
| `TS7006` | Niejawny `any` na parametrze | Dodaj jawną adnotację typu parametru |
| `TS2393` | Zduplikowana implementacja funkcji | Dwa pliki bez `export`/`import` dzielą zasięg globalny — dodaj `export {}` |
| `TS5112` | `tsconfig.json` obecny, ale pliki podano w wierszu poleceń | Użyj `-p .` albo `--ignoreConfig` |
| `TS6133` | Zmienna zadeklarowana, ale nieużywana (przy `noUnusedLocals`) | Usuń zmienną albo poprzedź `_` w konwencji „celowo nieużywane" |
