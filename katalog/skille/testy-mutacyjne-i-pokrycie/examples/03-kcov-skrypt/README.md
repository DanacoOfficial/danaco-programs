# Przykład 03: pokrycie skryptu powłoki z wielu wywołań (kcov)

**Zadanie.** Skrypt `skrypt.sh` ma trzy tryby (`dodaj`, `odejmij`, nieznany) i funkcję z gałęzią dla
liczb ujemnych. Zmierzyć, które linie wykonują testy wywołań, i znaleźć niesprawdzone ścieżki.

**Polecenia (sprawdzone 01.10.2026; kcov 43).**
```bash
M=/danaco-nexus/danaco-programs/katalog/skille/testy-mutacyjne-i-pokrycie
W=$TMPDIR/kc && mkdir -p $W && cp $M/examples/03-kcov-skrypt/skrypt.sh $W/ && cd $W && chmod +x skrypt.sh
$M/scripts/pokrycie-bash.sh ./skrypt.sh -- dodaj
$M/scripts/pokrycie-bash.sh ./skrypt.sh -- dodaj -- odejmij 5 2 -- xyz
```
**Wyniki.**
```
przebieg 1: dodaj → kod 0
POKRYCIE …/skrypt.sh: 54.55% (6/11 linii) próg=80%            (kod wyjścia 1)
  niepokryta 5: a=$((-a))
  niepokryta 12: elif [ "$tryb" = "odejmij" ]; then
  …
przebieg 1: dodaj → kod 0 / przebieg 2: odejmij 5 2 → kod 0 / przebieg 3: xyz → kod 2
POKRYCIE …/skrypt.sh: 90.91% (10/11 linii) próg=80%           (kod wyjścia 0)
  niepokryta 5: a=$((-a))
```
Ostatnia niepokryta linia to gałąź liczb ujemnych w `suma()` – nieosiągalna z CLI (tryb `dodaj`
zawsze woła `suma 2 3`). Wniosek dla autora skryptu: martwy kod albo brakujący parametr.

**Pułapka kcov 43.** Scalony `coverage.json` liczy do „razem” także pliki raportów z katalogów
przebiegów (np. `percent_covered: 2.08` przy 10/481 liniach). Czytaj wpis swojego pliku
(`files[].file == ścieżka skryptu`) – skrypt robi to sam i używa `--include-path` z pełną ścieżką.
