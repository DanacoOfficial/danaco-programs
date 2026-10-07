# Reguły wbudowane, wtyczki i wspólna konfiguracja — pogłębienie

## Kategorie reguł wbudowanych, na które warto zwrócić uwagę

**Błędy logiczne (włączaj zawsze jako `"error"`):**
- `no-unused-vars` — zmienna/funkcja zadeklarowana, nigdy nie użyta. Najczęściej łapie pozostałości
  po refaktoryzacji.
- `no-undef` — odwołanie do identyfikatora, który nie jest zadeklarowany ani zdefiniowany jako
  globalny (`globalThis`, `console`, `process` w Node trzeba zadeklarować przez
  `languageOptions.globals`, inaczej ESLint zgłosi je jako niezdefiniowane, mimo że w Node działają).
- `no-fallthrough` — brak `break` w `switch` między gałęziami `case` (typowy błąd kopiuj-wklej).
- `no-dupe-keys` / `no-dupe-args` — powtórzony klucz obiektu albo argument funkcji — zawsze błąd
  logiczny, nigdy stylistyczny.
- `no-constant-condition` — `if (true)` albo pętla z warunkiem, który nigdy się nie zmienia —
  zwykle pozostałość po debugowaniu.

**Bezpieczeństwo (rozważ w projektach obsługujących dane użytkownika):**
- `no-eval` — blokuje `eval()`, klasyczny wektor wstrzyknięcia kodu.
- `no-implied-eval` — blokuje `setTimeout("kod jako string", …)`, który działa jak `eval`.
- `no-script-url` — blokuje `javascript:` w atrybutach linków (wektor XSS w generowanym HTML).

**Współczesny JS (do rozważenia w nowych projektach, nie zawsze w starszym kodzie klienta):**
- `prefer-const` — sugeruje `const` zamiast `let`, gdy zmienna nigdy nie jest przypisywana ponownie.
- `no-var` — blokuje `var`, wymusza `let`/`const` (bezpieczniejszy zasięg blokowy).
- `eqeqeq` — wymusza `===`/`!==` zamiast `==`/`!=` (unika niejawnej konwersji typów).

**Reguły, których NIE warto włączać razem z prettierem:** wszystko z prefiksem stylistycznym w
starszych wersjach ESLint (`indent`, `quotes`, `semi`, `comma-dangle`, `max-len`) — w ESLint 9+ te
reguły stylistyczne w ogóle wyniesiono z rdzenia do osobnego pakietu
`@stylistic/eslint-plugin`, co samo w sobie jest sygnałem, że rdzeń ESLint celowo odchodzi od
odpowiedzialności za formatowanie na rzecz narzędzi takich jak `prettier`.

## Popularne wtyczki (instalowane per projekt, nie globalnie)

| Wtyczka | Do czego | Instalacja |
|---|---|---|
| `typescript-eslint` | Parsowanie i reguły dla `.ts`/`.tsx`, w tym warianty świadome typów (`recommendedTypeChecked`) | `npm install -D typescript-eslint` |
| `eslint-plugin-react` | Reguły specyficzne dla JSX/React (klucze list, hooki poza komponentem) | `npm install -D eslint-plugin-react` |
| `eslint-plugin-react-hooks` | Wymusza zasady Hooków Reacta (kolejność wywołań, zależności `useEffect`) | `npm install -D eslint-plugin-react-hooks` |
| `eslint-plugin-jsx-a11y` | Dostępność w JSX (brakujący `alt`, złe role ARIA) — uzupełnia `pa11y`, który sprawdza już zrenderowaną stronę, nie kod źródłowy | `npm install -D eslint-plugin-jsx-a11y` |
| `eslint-plugin-import` | Poprawność ścieżek importu, kolejność importów, wykrywanie cykli (nakłada się częściowo z `depcruise`, ale działa na poziomie pojedynczego pliku, nie całego grafu) | `npm install -D eslint-plugin-import` |
| `eslint-config-prettier` | Wyłącza w ESLint wszystkie reguły kolidujące z formatowaniem prettiera — zawsze dodawaj jako **ostatni** wpis w tablicy configu, żeby nadpisał wcześniejsze reguły stylistyczne | `npm install -D eslint-config-prettier` |

## Wzorzec współdzielonej konfiguracji dla wielu projektów Danaco

Przy skali ~30 projektów i systemach 200+ podstron warto mieć jeden bazowy plik reguł zamiast
kopiować `eslint.config.mjs` do każdego repo osobno:

```js
// wspolne/eslint-bazowy.mjs — pakiet wewnętrzny albo plik importowany po ścieżce względnej
export const bazowyConfig = [
  { ignores: ["dist/**", "build/**", "node_modules/**"] },
  {
    languageOptions: { ecmaVersion: 2023, sourceType: "module" },
    rules: {
      "no-unused-vars": "error",
      "no-undef": "error",
      eqeqeq: "error",
      "no-eval": "error",
      "prefer-const": "warn",
    },
  },
];
```

```js
// eslint.config.mjs konkretnego projektu
import { bazowyConfig } from "../wspolne/eslint-bazowy.mjs";
import tseslint from "typescript-eslint";

export default tseslint.config(
  ...bazowyConfig,
  ...tseslint.configs.recommended,
  { rules: { "@typescript-eslint/no-explicit-any": "warn" } } // nadpisanie lokalne, jeśli potrzebne
);
```

Zaletą jest jedno miejsce do aktualizacji reguł bazowych dla wszystkich projektów naraz; wadą —
konieczność świadomego zarządzania wersją pliku bazowego (rozważ publikację jako mały pakiet npm w
wewnętrznym rejestrze, jeśli liczba projektów rośnie powyżej kilku, żeby uniknąć rozjazdu kopii
wklejonych ręcznie do każdego repo).

## Debugowanie „reguła się nie stosuje mimo że jest w configu"

Kolejność diagnostyki, sprawdzona jako skuteczna:
1. `eslint --print-config <dokładny_plik>` — czy reguła w ogóle jest w efektywnej konfiguracji dla
   TEGO pliku (nie innego w projekcie)? Różne pliki mogą mieć różne efektywne configi przez
   dopasowanie wzorców `files`/`ignores` w kolejnych obiektach tablicy.
2. Czy plik pasuje do wzorca `files` w bloku, który ustawia regułę? Domyślnie blok bez `files`
   stosuje się do wszystkich rozszerzeń, które ESLint w ogóle parsuje — ale blok z jawnym
   `files: ["**/*.ts"]` nie zadziała na `.js`.
3. Czy późniejszy blok w tablicy configu nie nadpisuje reguły z wcześniejszego (kolejność w tablicy
   ma znaczenie — ostatni wygrywa dla pasujących plików)?
4. Czy nie ma komentarza `/* eslint-disable */` (bez podania konkretnej reguły) gdzieś wyżej w pliku,
   który wyłącza WSZYSTKIE reguły dla reszty pliku — łatwo przeoczyć w dużym pliku.
