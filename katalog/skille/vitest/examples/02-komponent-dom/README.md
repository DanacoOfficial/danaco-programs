# Przykład 02: komponent DOM – debounce, atrapa fetch, wyścig odpowiedzi

**Zadanie.** Wyszukiwarka bez frameworka (`src/wyszukiwarka.js`): zapytanie po 300 ms od ostatniego
znaku, minimum 2 znaki, komunikat `role=status`, ignorowanie spóźnionej odpowiedzi na stare zapytanie.
Przetestować bez przeglądarki i bez czekania prawdziwego czasu.

**Technika.** `// @vitest-environment happy-dom` w pliku testu, `@testing-library/dom` (`getByLabelText`,
`getByRole`), `@testing-library/user-event` sprzężony ze sztucznym czasem
(`userEvent.setup({ advanceTimers: vi.advanceTimersByTime })`), `vi.stubGlobal('fetch', vi.fn())`,
`vi.advanceTimersByTimeAsync(300)`, obietnica zwalniana ręcznie do odtworzenia wyścigu.

**Polecenia (sprawdzone 01.10.2026).**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/vitest
W=$TMPDIR/vt02 && mkdir -p $W && cp -a $S/examples/02-komponent-dom/. $W/
$S/scripts/przygotuj-projekt.sh $W --dom             # + happy-dom, testing-library: 0,6 s
$S/scripts/bramka-vitest.sh $W
```
**Wynik:** `testy=4 zaliczone=4`, pokrycie linii 100 %, gałęzi 84,6 %; 395 ms przebiegu (49 % to
start środowiska DOM), najwolniejszy test 20–30 ms.

**Czy testy mają zęby.** Usunięcie ochrony `if (nr !== ostatnie) return;`:
```
BRAMKA: testy=4 zaliczone=3 nieudane=1 …
  [nieudany] src/wyszukiwarka.test.js › wyszukiwarka wolna odpowiedź na stare zapytanie nie nadpisuje nowej (wyścig)
      AssertionError: expected [ 'STARE' ] to deeply equal [ 'NOWE' ]
```
Kod wyjścia 1. Tego błędu nie złapie test E2E bez sterowania opóźnieniami sieci – to zadanie dla
testu jednostkowego z kontrolą czasu i obietnic.
