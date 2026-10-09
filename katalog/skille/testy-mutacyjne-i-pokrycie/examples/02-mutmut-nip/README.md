# Przykład 02: mutmut na walidatorze NIP – słabe testy, mutant równoważny, refaktor

**Zadanie.** `src/walidacja/nip.py` (normalizacja, suma kontrolna wagami 6,5,7,2,3,4,5,6,7, format
123-456-78-90) ma 4 testy, które przechodzą i dają 86 % pokrycia gałęzi. Ocenić ich jakość
i doprowadzić do wyniku ≥ 95 %.

**Polecenia (sprawdzone 01.10.2026; mutmut 3.8.0, pytest 9.1.1, Python 3.13).**
```bash
M=/danaco-nexus/danaco-programs/katalog/skille/testy-mutacyjne-i-pokrycie
W=$TMPDIR/mm && mkdir -p $W && cp -a $M/examples/02-mutmut-nip/. $W/ && cd $W
/danaco-nexus/danaco-programs/kod/python-jakosc/srodowisko/bin/pytest -q --cov=src/walidacja --cov-branch --cov-report=term-missing
$M/scripts/mutacje-py.sh .                     # słabe testy
cp po/test_nip.py tests/test_nip.py && $M/scripts/mutacje-py.sh .
cp po/nip.py src/walidacja/nip.py && $M/scripts/mutacje-py.sh .
```

**Wyniki.**
| Etap | Testy | Pokrycie (coverage.py, gałęzie) | Mutanty | Wynik | Czas |
|---|---|---|---|---|---|
| słabe testy (`assert czy_poprawny(...)`, `assert formatuj(...)`) | 4 | 86 % | 35 zabitych / 15 przetrwałych z 50 | **70 %** (kod 1 przy progu 80) | 1,9 s mutmut + 12 s diffy |
| testy po analizie (`po/test_nip.py`) | 14 | 100 % | 49 / 1 | **98 %** | 2,8 s |
| + refaktor (`po/nip.py`) | 14 | 100 % | 46 / 0 | **100 %** | 2,8 s |

**Czego uczą przetrwałe mutanty (wybór z 15):**
- `tekst.strip().upper()` → `.lower()`, `"PL"` → `"pl"`, `t[2:]` → `t[3:]` – brak testu
  prefiksu `pl`/`PL` z dokładnym wynikiem normalizacji;
- 6 mutantów wycinków w `formatuj` (`nip[:3]` → `nip[:4]` …) – test `assert formatuj(...)` sprawdzał
  tylko „coś zwraca”; potrzebna asercja `== "526-025-02-74"`;
- `raise ValueError(f"Niepoprawny NIP…")` → `ValueError(None)` – brak `pytest.raises(match=…)`;
- `return False` → `return True` dla `kontrolna == 10` – brak NIP-u z sumą % 11 = 10 (`1234567890`);
- `if kontrolna == 10` → `== 11` – **mutant równoważny**: przy reszcie 10 kolejna linia
  `kontrolna == int(nip[9])` i tak zwraca False. Żaden test go nie zabije; sygnał, że warunek jest
  zbędny. Refaktor (`po/nip.py`) usuwa go i liczba mutantów spada z 50 do 46.

**Ocena.** Pokrycie 86 % sugerowało „prawie dobrze”, wynik mutacyjny 70 % pokazał, że połowa reguł
formatowania i normalizacji nie jest sprawdzana. Po poprawkach każda reguła ma test z dokładnym
oczekiwanym wynikiem.
