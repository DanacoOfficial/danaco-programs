# Przykład 01: TypeScript – co łapie tsc, ESLint bez typów i ESLint z typami

**Zadanie.** Moduł `src/zamowienia.ts` kompiluje się prawie bez błędów, a ma realne usterki
asynchroniczności i bezpieczeństwa typów. Ustalić, które narzędzie co wykrywa, i poprawić kod.

**Polecenia (sprawdzone 02.10.2026; ESLint 10.10.0, typescript-eslint 8.71, TypeScript lokalnie).**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/eslint/scripts; E=/danaco-nexus/danaco-programs/katalog/skille/eslint/examples/01-typescript-z-typami
W=$TMPDIR/es1 && mkdir -p $W && cp -a $E/src $E/tsconfig.json $W/
$S/przygotuj-eslint.sh $W                 # eslint, @eslint/js, globals, typescript-eslint, typescript (1,4 s z pamięci npm)
cd $W && npx tsc --noEmit -p . ; npx eslint .
mv eslint.config.mjs eslint.bez-typow.mjs && $S/przygotuj-eslint.sh . --typy --bez-instalacji && npx eslint .
```
**Wyniki.**
| Narzędzie | Znalezione | Czas |
|---|---|---|
| `tsc --noEmit` | 1: `TS2801 This condition will always return true since this 'Promise<boolean>' is always defined` | – |
| ESLint `recommended` (bez typów) | 4: `no-explicit-any`, `no-var`, `eqeqeq`, `no-console` (warn) | 0,59 s |
| ESLint `recommendedTypeChecked` + `projectService` | **11**: + `no-floating-promises` (`zapisz(z)` bez await), `no-misused-promises` ×2 (obietnica w `if`, `async` w `forEach`), `no-unsafe-member-access` (`dane.platnosci` na `any`), `require-await` ×3 | 0,76 s |

Bez reguł typów ESLint nie widzi ani jednego z trzech błędów asynchroniczności – a to one gubią
zapisy zamówień w produkcji. Koszt reguł typów na małym projekcie: +0,17 s.

**Poprawki (`po/zamowienia.ts`):** `await Promise.all(lista.map(zapisz))` + kontrola `r.ok`; funkcja
pomocnicza bez `async`; suma przez `reduce`; `unknown` + strażnik typu zamiast `any`; `===` i bez `var`.
Wynik: `tsc` – czysto, ESLint z typami – **0 problemów** (kod 0).

Pliki konfiguracji z przebiegu: `eslint.bez-typow.mjs`, `eslint.config.mjs` (z typami).
