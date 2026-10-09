# Przykład 03: komponent React – zasady hooków i dostępność w JSX

**Zadanie.** Komponent `src/Koszyk.jsx` działa „u mnie”, ale łamie zasady hooków i dostępności.
Wpiąć ESLint z `eslint-plugin-react-hooks` i `eslint-plugin-jsx-a11y` i naprawić.

**Polecenia (sprawdzone 02.10.2026).**
```bash
E=/danaco-nexus/danaco-programs/katalog/skille/eslint/examples/03-react-hooki-dostepnosc
W=$TMPDIR/es4 && mkdir -p $W && cp -a $E/src $W/
/danaco-nexus/danaco-programs/katalog/skille/eslint/scripts/przygotuj-eslint.sh $W   # wykrywa .jsx → wtyczki React (z --legacy-peer-deps)
cd $W && npx eslint .
```
**Dwie pułapki po drodze (obie wykryte w tym przykładzie):**
1. `npm install eslint-plugin-jsx-a11y` → `ERESOLVE … peer eslint@"^3 || … || ^9"` – wtyczka (6.10.2)
   nie deklaruje ESLint 10, ale działa; skrypt instaluje wtyczki React z `--legacy-peer-deps`.
2. Pierwsza konfiguracja bez `files` dla `.jsx`: `eslint .` → **kod 0, zero problemów**, a jawne
   `eslint src/Koszyk.jsx` → `File ignored because no matching configuration was supplied`. ESLint 9+
   lintuje rozszerzenia inne niż `.js/.mjs/.cjs` tylko, gdy pasują do `files` któregoś obiektu konfiguracji.

**Wynik (kod 1):** 6 problemów – `react-hooks/rules-of-hooks` (useState w `if`),
`react-hooks/exhaustive-deps` (brak `klientId`, warn), `jsx-a11y/alt-text`,
`jsx-a11y/click-events-have-key-events` + `no-static-element-interactions` (`div onClick`),
`jsx-a11y/anchor-is-valid` (`href="#"`). Brak `key` w liście NIE został zgłoszony – to reguła
`react/jsx-key` z `eslint-plugin-react` (niezainstalowanej); dołóż ją w projektach React.

**Poprawki (`po/Koszyk.jsx`):** hooki na górze komponentu, pełne zależności `useEffect` i obsługa
błędu, `alt` + wymiary obrazu, lista `<ul><li key>` z prawdziwym `<button>`, link z adresem.
Wynik: **0 problemów**. Dostępność wyrenderowanej strony sprawdź dodatkowo `pa11y`.
