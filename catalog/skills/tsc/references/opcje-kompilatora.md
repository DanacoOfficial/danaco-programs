---
skill: tsc
danaco-id: danaco-id-0900
program: tsc
plik: references/opcje-kompilatora.md
temat: "Flagi strict, stopniowe zaostrzanie, wzorce tsconfig.json, budowa przyrostowa -b, najczęstsze kody błędów TS"
---

# Opcje kompilatora i wzorce tsconfig.json

## Kiedy czytać ten plik

Czytaj, gdy zaostrzasz kontrolę typów w istniejącym projekcie, zakładasz `tsconfig.json` dla
biblioteki, aplikacji Node albo aplikacji budowanej przez Vite, łączysz projekty przez `references`
albo szukasz znaczenia kodu `TSxxxx`.

## Co włącza "strict": true

- `noImplicitAny` — parametr bez typu i bez możliwości wywnioskowania jest błędem (`TS7006`).
- `strictNullChecks` — `null` i `undefined` trzeba obsłużyć jawnie; najwięcej realnych błędów.
- `strictFunctionTypes`, `strictBindCallApply` — typy parametrów callbacków i `bind`/`call`/`apply`.
- `strictPropertyInitialization` — pola klasy inicjalizowane w konstruktorze albo `pole!: typ`.
- `noImplicitThis`, `alwaysStrict`, `useUnknownInCatchVariables` (`catch (e)` ma typ `unknown`).

Poza `strict` (trzeba włączyć osobno): `noUncheckedIndexedAccess` (`TS2532` przy odczycie po
indeksie), `exactOptionalPropertyTypes` (`TS2375`), `erasableSyntaxOnly` (`TS1294`),
`noImplicitOverride`, `noFallthroughCasesInSwitch`, `noUnusedLocals` (`TS6133`).

## Stopniowe zaostrzanie

1. Policz błędy każdej opcji z wiersza poleceń, nie zmieniając pliku:
   `tsc -p . --noEmit --pretty false --noUncheckedIndexedAccess | grep -oE 'error TS[0-9]+' | sort | uniq -c`.
2. Włączaj najpierw opcję z najmniejszą liczbą błędów; każdą osobnym commitem z liczbą błędów w opisie.
3. W starym kodzie bez `strict`: najpierw `strictNullChecks`, potem `noImplicitAny`, potem reszta.
4. Setki błędów: osobny `tsconfig.strict.json` (`extends` głównego, dodatkowe opcje, `include` tylko
   nowych katalogów) uruchamiany w kontroli obok głównego.
5. Nie zasypuj `TS2532` operatorem `!` — sprawdź wartość albo użyj `Map.get` z obsługą braku.

## Wzorce tsconfig.json

Biblioteka z deklaracjami:

```json
{
  "compilerOptions": {
    "target": "es2022", "module": "esnext", "moduleResolution": "bundler",
    "declaration": true, "declarationMap": true, "outDir": "dist",
    "strict": true, "skipLibCheck": true
  },
  "include": ["src/**/*.ts"]
}
```

Aplikacja Node bez bundlera (`nodenext` dopasowuje się do pola `type` w `package.json`; wymaga
`npm install -D @types/node`):

```json
{
  "compilerOptions": {
    "target": "es2022", "module": "nodenext", "moduleResolution": "nodenext",
    "outDir": "dist", "strict": true, "skipLibCheck": true, "types": ["node"]
  },
  "include": ["src/**/*.ts"]
}
```

Aplikacja przeglądarkowa budowana przez Vite (`tsc` tylko sprawdza typy):

```json
{
  "compilerOptions": {
    "target": "es2022", "module": "esnext", "moduleResolution": "bundler",
    "lib": ["es2022", "dom", "dom.iterable"], "noEmit": true,
    "strict": true, "skipLibCheck": true, "jsx": "react-jsx"
  },
  "include": ["src/**/*.ts", "src/**/*.tsx"]
}
```

## Budowa przyrostowa (monorepo)

```json
{ "references": [{ "path": "./pakiet-a" }, { "path": "./pakiet-b" }], "files": [] }
```

`tsc -b` buduje podprojekty w kolejności zależności i tylko to, co się zmieniło (stan w
`.tsbuildinfo`); każdy podprojekt potrzebuje `"composite": true`. Pojedynczy projekt przyspiesza
`--incremental` (drugi przebieg bez zmian trwa ułamek pierwszego).

## Najczęstsze kody błędów

| Kod | Znaczenie | Typowa naprawa |
|---|---|---|
| `TS2322` | typ nie pasuje do przypisania albo zwrotu | popraw typ albo wartość |
| `TS2339` | właściwość nie istnieje na typie | literówka albo rozszerzenie interfejsu |
| `TS2345` | argument nie pasuje do parametru | dopasuj typ przekazywanej wartości |
| `TS2307` | nie znaleziono modułu ani typów | `npm install`, `@types/nazwa`, ścieżka importu |
| `TS2531`, `TS2532`, `TS18048` | możliwy `null` lub `undefined` | `if`, `?.`, jawna obsługa braku |
| `TS7006` | niejawny `any` parametru | adnotacja typu |
| `TS2393` | zduplikowana implementacja | `export {}` w plikach-skryptach |
| `TS1294` | składnia niewymazywalna przy `erasableSyntaxOnly` | obiekt `as const` zamiast `enum` |
| `TS2375` | jawne `undefined` przy `exactOptionalPropertyTypes` | pomiń pole albo dopisz `| undefined` |
| `TS5112` | pliki w wierszu poleceń przy `tsconfig.json` | `-p .` albo `--ignoreConfig` |
| `TS6133` | nieużywana zmienna (`noUnusedLocals`) | usuń albo nazwij z `_` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tsc` · danaco-id-0900 · plik `references/opcje-kompilatora.md`
