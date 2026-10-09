# Przykład 01: moduł faktur (TypeScript) – testy, luka w pokryciu, bramka

**Zadanie.** Przetestować `src/faktura.ts` (zaokrąglanie do grosza, VAT wg stawek, rabat, termin
płatności z przesunięciem weekendowym, przeterminowanie, przeliczenie walut przez API NBP)
i wpiąć w bramkę z progiem pokrycia.

**Polecenia (sprawdzone 01.10.2026, vitest 5.0.0).**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/vitest
W=$TMPDIR/vt01 && mkdir -p $W && cp -a $S/examples/01-modul-faktur/. $W/
$S/scripts/przygotuj-projekt.sh $W --bez-szablonu       # vitest + coverage-v8 lokalnie, 0,26 s
# krok 1: tylko testy podstawowe
$S/scripts/bramka-vitest.sh $W --coverage.thresholds.branches=95 --exclude='**/*.brzegi.test.ts'
# krok 2: z testami brzegowymi
$S/scripts/bramka-vitest.sh $W
```

**Wynik kroku 1 (kod wyjścia 2 – próg niespełniony):**
```
BRAMKA: testy=14 zaliczone=14 nieudane=0 pominiete=0 zestawy_nieudane=0
  pokrycie: lines=100%, branches=82.6%, functions=100%, statements=88.88%
  ERROR: Coverage for branches (82.6%) does not meet global threshold (95%)
```
`vitest run --coverage --coverage.reporter=text` → `Uncovered Line #s: 12,19,36,49`: ujemna cena,
rabat poza 0–100, termin w niedzielę, błąd HTTP z NBP. **Linie 100 %, a cztery reguły bez testu** –
dlatego progi ustawia się też na gałęzie.

**Wynik kroku 2** (`src/faktura.brzegi.test.ts`, 6 testów dopisanych z listy linii):
```
BRAMKA: testy=20 zaliczone=20 nieudane=0 …
  pokrycie: lines=100%, branches=100%, functions=100%, statements=100%
```
Czas: 100–114 ms przebiegu, 0,31 s z uruchomieniem procesu.

**Na co zwrócić uwagę w testach.** `it.each` z pułapką binarną `1.005 → 1,01` (naiwne
`Math.round(x*100)/100` daje 1,00); oczekiwane kwoty policzone ręcznie; sztuczny czas
`vi.useFakeTimers({ now })` dla przeterminowania; klient HTTP wstrzyknięty parametrem zamiast
`vi.mock` – test sprawdza też dokładny URL NBP; `toThrow(new RangeError('…'))` z treścią komunikatu.

**Dalej:** czy te testy naprawdę łapią błędy – mutacje Strykera na tym samym module: skill
`testy-mutacyjne-i-pokrycie`, przykład `01-stryker-faktura`.
