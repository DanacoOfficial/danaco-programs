# Przykład 1: Python – raport wolnieje kwadratowo

**Zadanie.** `pliki/raport_przed.py` (deduplikacja klientów po e-mailu, suma kwot, walidacja) –
dla 12 tys. rekordów 0,23 s, klient zgłasza minuty dla danych produkcyjnych.

**1. Skalowanie** (`scripts/skalowanie.sh "python3 raport_przed.py" "4000 8000 16000 32000"`):
36 → 105 → 463 → 1717 ms; **wykładnik 1,89 ≈ KWADRATOWY**; prognoza dla 320 tys.: ~134 s.

**2. Profil** (`scripts/profil-python.sh wyn --scalene --memray -- python3 raport_przed.py`):
py-spy SELF `95.0% unikalne (raport.py:8)` (`if r["email"] not in widziane` – lista);
scalene: linia 9 35% Python + 37% native; memray: `suma_kwot:raport.py:14 -> 171 MB` alokacji
(składanie tekstu w pętli – przyszły problem).

**3. Zmiana** – `widziane = set()`, `.add()` (`pliki/raport_po.py`).

**4. Pomiar** (`scripts/porownaj-czasy.sh "python3 raport_przed.py" "python3 raport_po.py" 15 2`):
```
wyjście identyczne (sha256 0e19549b4cc122c6)
przed:  229.5 ms ± 4.6   po: 21.3 ms ± 0.7
przyspieszenie: 10.79× (95%: 10.57–11.00×), Welch t = 173.8 → różnica pewna
```
Skalowanie po: 15 → 18 → 24 → 38 ms (wykładnik 0,63; dominuje start interpretera ~15 ms).
**Ocena:** problem algorytmiczny usunięty jedną linią; dla 320 tys. rekordów zamiast ~134 s – ułamek
sekundy. Następny kandydat (Amdahl): `suma_kwot` – `"".join(...)` zamiast `+=`.
