# Analiza mutantów – od raportu do lepszych testów

## 1. Statusy i jak je liczyć

| Stryker | mutmut | infection | pitest | cargo-mutants | Znaczenie | Wynik |
|---|---|---|---|---|---|---|
| Killed | killed 🎉 | killed (.) | KILLED | caught | test zaczerwienił się | dobrze |
| Timeout | timeout ⏰ | timed out (T) | TIMED_OUT | timeout | mutant zapętlił kod – zwykle liczy się jako wykryty | dobrze* |
| Survived | survived 🙁 | escaped (M) | SURVIVED | missed | testy przeszły mimo zmiany | **luka w asercjach** |
| NoCoverage | no tests 🫥 | not covered (U) | NO_COVERAGE | – | żaden test nie wykonuje tej linii | **luka w pokryciu** |
| CompileError/RuntimeError | suspicious 🤔 | error/syntax | RUN_ERROR | unviable | mutant niepoprawny | pomijany |

`wynik = (zabite + timeout) / (wszystkie − niepoprawne)` – Stryker „Mutation score”, infection
„MSI” (z `--with-uncovered`), pitest „Killed %”. **go-mutesting odwrotnie:** „score 0.2” = 20 %
przetrwało (niżej = lepiej). W raporcie zawsze podawaj kierunek skali i dwie liczby: wynik całkowity
i wynik na kodzie pokrytym (Stryker: `pokryte`, infection: `Covered Code MSI`).

## 2. Jak czytać przetrwałego mutanta – pytanie „jakiego wymagania brakuje?”

| Mutator (przykład) | Co zwykle oznacza przetrwanie | Test, który go zabija |
|---|---|---|
| `<` → `<=`, `>` → `>=` (EqualityOperator, ConditionalsBoundary) | nie sprawdzono wartości DOKŁADNIE na granicy | test dla wartości granicznej: cena = 0, rabat = 100, `i == reszta` |
| warunek → `true`/`false` (ConditionalExpression, NegateConditionals) | gałąź nie ma testu z obu stron | test przypadku, w którym warunek jest fałszywy i prawdziwy |
| `&&` ↔ `||` (LogicalOperator) | testy sprawdzają tylko jeden człon | przypadek, gdzie człony mają różne wartości |
| `*` ↔ `/`, `+` ↔ `-` (ArithmeticOperator, MathMutator) | wynik obliczenia nie jest porównywany dokładnie | `toEqual(73.76)` zamiast `toBeGreaterThan(0)` |
| literał tekstu → `""` (StringLiteral) | treść komunikatu/klucza nie jest sprawdzana | `toThrow('Rabat poza zakresem 0–100')`, `pytest.raises(match=…)` |
| `x[:3]` → `x[:4]`, `t[2:]` → `t[3:]` | wynik formatowania sprawdzany „czy coś jest” | asercja na całym napisie wynikowym |
| usunięcie instrukcji/wywołania (statement/remove, VoidMethodCall, BlockStatement) | efekt uboczny niesprawdzany (zapis, log, zdarzenie) | sprawdź efekt: stan, wywołanie atrapy z argumentami |
| `return x` → `return null/0/true` (PrimitiveReturns, BooleanTrueReturnVals) | wynik funkcji ignorowany w teście | asercja na wartości zwracanej |
| `.upper()` → `.lower()`, metoda → inna (MethodExpression) | nie testowano wejścia, dla którego ma to znaczenie | wejście małymi/wielkimi, z białymi znakami |
| tablica/obiekt → pusty (ArrayDeclaration, ObjectLiteral) | wynik-kolekcja nieporównywana | `toEqual([...])` |

Pisząc test pod mutanta, **nie testuj mutanta** – sformułuj regułę biznesową („rabat 100 % jest
dozwolony”) i dopiero sprawdź, że test zabija mutanta. Test ma mieć sens po usunięciu Strykera.

## 3. Mutanty równoważne

Mutant równoważny zmienia kod, ale nie zachowanie – żaden test go nie zabije. Przykład (02-mutmut-nip):
```python
kontrolna = suma % 11
if kontrolna == 10:      # mutant: == 11 → przeżywa
    return False
return kontrolna == int(nip[9])   # przy reszcie 10 i tak False
```
Postępowanie: (1) sprawdź, czy naprawdę równoważny (rozpisz przypadki); (2) najczęściej to znak
zbędnego kodu – **uprość** (tu: `return suma % 11 == int(nip[9])`, mutanty 50 → 46); (3) gdy kod musi
zostać (czytelność, wydajność) – wyłącz punktowo: Stryker `// Stryker disable next-line EqualityOperator: równoważny – reszta 10 i tak ≠ cyfra`,
mutmut `# pragma: no mutate`, infection `@infection-ignore-all`/`ignoreSourceCodeByRegex`, pitest
`--avoidCallsTo`/`excludedMethods`. Zawsze z uzasadnieniem w komentarzu.

Typowe równoważne: warunki optymalizacyjne (`if (lista.length === 0) return []` przed pętlą),
`<` vs `!=` w pętli po indeksie, logi/telemetria, domyślne wartości nadpisywane zawsze.

## 4. Priorytety naprawy

1. **NoCoverage w regułach biznesowych** – kod bez żadnego testu (najtańsza poprawa).
2. **Survived w obliczeniach pieniężnych, uprawnieniach, walidacji** – realne ryzyko dla klienta.
3. Survived w komunikatach błędów i formatowaniu – średnie.
4. Survived w logowaniu, kodzie diagnostycznym – niski; często wyłączyć z mutacji (`mutate`
   z wykluczeniem, `ignoreStatic`, `excludedMethods`).

Raport dla klienta: wynik + lista przetrwałych z linią i proponowanym testem, nie sama liczba.

## 5. Progi – co jest „dobre”

| Kod | Rozsądny próg (`break`) | Cel |
|---|---|---|
| Obliczenia finansowe, podatki, uprawnienia | 85–90 % | 95 %+ |
| Logika domenowa ogólna | 70–80 % | 85 % |
| Warstwa UI, adaptery, kod klejący | nie mutuj albo 50–60 % | – |
| Stary kod bez testów | obecny wynik (zapadka w górę) | +5 pkt na kwartał |

100 % to nie cel sam w sobie – mutanty równoważne i kod diagnostyczny robią z niego koszt bez zysku.
