---
name: isympy
description: "Konsola obliczeń symbolicznych SymPy 1.14.0 (polecenie isympy, środowisko wiedza) z gotowymi symbolami x, y, z, t, k, m, n i funkcjami f, g, h: równania i układy równań, pochodne, całki oznaczone i nieoznaczone, granice, upraszczanie, macierze, wynik w LaTeX, rozwiązania numeryczne. Polecenia przyjmuje ze stdin w trybie -q -p no i zawsze kończy się kodem 1. Używaj zawsze, gdy trzeba dokładnie rozwiązać równanie, policzyć pochodną, całkę lub granicę, uprościć wzór albo sprawdzić obliczenie z dokumentu, także gdy użytkownik nie wymienia SymPy. Powtarzalne obliczenia zapisuj w skrypcie Pythona środowiska wiedza."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0144
  program: isympy
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "SymPy 1.14.0"
---

# isympy

Zwykła konsola Pythona, która przed pierwszym poleceniem wykonuje `from sympy import *`, definiuje symbole
`x, y, z, t`, całkowite `k, m, n` i funkcje `f, g, h`. W środowisku nie ma IPythona, więc działa konsola
standardowa: polecenia czyta ze stdin.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `isympy` → nakładka na `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/isympy` |
| SymPy | 1.14.0 (`…/wiedza/bin/python -c 'import sympy; print(sympy.__version__)'`) |
| tryb do potoków | `isympy -q -p no` — bez ładnego druku; baner idzie na stderr |
| kod wyjścia | **zawsze 1** (konsola kończy się `sys.exit('Exiting ...')`) — oceniaj treść wyjścia |
| historia | nakładka przenosi `~/.sympy-history` do katalogu konta, bo dom jest zamknięty do zapisu |

SymPy pochodzi z zależności środowiska `wiedza`; przy jego przebudowie sprawdź, czy polecenie nadal jest.

Kiedy co innego: obliczenia powtarzalne albo w raporcie — skrypt `…/wiedza/bin/python` z importem sympy;
obliczenia numeryczne na danych — `python-dane`, notatnik `marimo` lub `jupyter`; statystyka — `Rscript`.

## Przepisy

### Równanie, całka, pochodna, granica

```bash przepis
printf '%s\n' 'print(solve(x**2 - 5*x + 6, x))' 'print(integrate(x*sin(x), x))' \
  'print(diff(x**3*exp(x), x))' 'print(limit(sin(x)/x, x, 0), simplify((x**2 - 1)/(x - 1)))' > obl.txt
isympy -q -p no < obl.txt 2>/dev/null || true
# oczekiwane: [2, 3]
# oczekiwane: -x*cos(x) + sin(x)
# oczekiwane: x**3*exp(x) + 3*x**2*exp(x)
# oczekiwane: 1 x + 1
```

Wiersze wyniku poprzedza znak zachęty konsoli — do dalszej obróbki licz w skrypcie, nie parsuj konsoli.

### Kod wyjścia zawsze 1

```bash przepis
echo 'print(solve(x**2 - 4, x))' > r.txt
isympy -q -p no < r.txt > wynik.txt 2>/dev/null || echo "kod=$?"
grep -o -- '\[-2, 2\]' wynik.txt
# oczekiwane: kod=1
# oczekiwane: [-2, 2]
```

### Ułamki dokładne, macierze, LaTeX, rozwiązanie numeryczne

```bash przepis
printf '%s\n' 'print(1/3, Rational(1, 3) + Rational(1, 6))' \
  'M = Matrix([[1, 2], [3, 4]]); print(M.det(), M.inv())' \
  'print(latex(Integral(x**2, (x, 0, 1))), integrate(x**2, (x, 0, 1)))' \
  'print(nsolve(cos(x) - x, x, 1))' > m.txt
isympy -q -p no < m.txt 2>/dev/null || true
# oczekiwane: 0.3333333333333333 1/2
# oczekiwane: -2 Matrix([[-2, 1], [3/2, -1/2]])
# oczekiwane: \int\limits_{0}^{1} x^{2}\, dx 1/3
# oczekiwane: 0.739085133215161
```

Konsola włącza dzielenie zmiennoprzecinkowe: `1/3` to `0.333…`. Dokładne ułamki dają `Rational(1, 3)`
albo `S(1)/3`.

### Ten sam rachunek jako skrypt z kodem 0

```bash przepis
/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python -c 'from sympy import symbols, solve; x = symbols("x"); print(solve(x**2 - 5*x + 6, x))'
# oczekiwane: [2, 3]
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt powłoki przerywa się po isympy | kod wyjścia zawsze 1 | `\|\| true` i ocena treści albo skrypt Pythona |
| wynik poprzedzony znakiem zachęty | konsola drukuje zachętę | wynik w skrypcie, nie z konsoli |
| `1/3` jako `0.333…` | dzielenie zmiennoprzecinkowe | `Rational(1, 3)` |
| wzór w ramkach ze znaków | ładny druk domyślnie włączony | `-p no` |
| `NameError` dla symbolu `a` | gotowe są tylko `x y z t k m n f g h` | `a, b = symbols('a b')` |
| `solve` zwraca pustą listę albo `ConditionSet` | brak rozwiązania jawnego | `nsolve` z punktem startowym, `solveset` z dziedziną `S.Reals` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `isympy` · danaco-id-0144 · plik `SKILL.md`
