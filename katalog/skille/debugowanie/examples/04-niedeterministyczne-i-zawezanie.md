# Przykład 4: błąd „czasem”, minimalizacja wejścia, bisekcja

## A. Test pada co jakiś czas (Python, wątki)
```bash
SEED_ENV=ZIARNO bash scripts/powtarzaj.sh 200 -j 6 -- python3 -m pytest -q -p no:cacheprovider pliki/test_kolejka_wyscig.py
```
`porażki: 10/200 (5.0%), 95% przedział: 2.7–9.0%` → `po poprawce uruchom ≥ 108 przebiegów`.
Pierwsza porażka: `ZIARNO=23` – `ZIARNO=23 pytest …` pada 3/3 (deterministycznie, bo
nieterminizm pochodził z `random`). Przyczyna: `licznik["n"] = v + 1` bez blokady (odczyt-zapis
przerwany przez inny wątek). Po `with blokada:` → `0/120 … górna granica 3.1%`.

## B. Go, wyścig
`powtarzaj.sh 100 -j 4 -- ./t.bin -test.count=1` → 96/100; `go test -race` → `WARNING: DATA RACE`
`licznik.go:13–14`; po `atomic.Int64` → 0/300, `-race` czyste.

## C. 800-wierszowe zamówienie wywołuje `ZeroDivisionError`
```bash
python3 scripts/minimalizuj.py zamowienie.txt min.txt --tekst ZeroDivisionError -- python3 pliki/parsuj.py {}
```
`wiersze: 800 → 2, uruchomień testu: 46` (0,96 s): `rabat;100` + `ilosc;0`. `--tekst` pilnuje, by
minimalizacja nie „uciekła” do innego błędu. Minimalne wejście = gotowy test regresji.

## D. „Wczoraj działało” – 40 commitów
```bash
bash scripts/bisect-auto.sh v1.0 -- "python3 -m py_compile kalk.py" "python3 -m pytest -q -p no:cacheprovider -x"
```
5 kroków (oczekiwane ~6): `PIERWSZY ZŁY COMMIT: 12ce757 … zmiana 27` – zmiana `/` na `//`
w `brutto()`.

Commity 14–15 nie budują się (błąd składni). Gdy szukany błąd wszedł właśnie tam (test zastępczy
`! grep -q 'zmiana 14$' kalk.py`), skrypt kończy uczciwie: `NIEROZSTRZYGNIĘTE: There are only
'skip'ped commits left to test … The first bad commit could be any of:` (3 kandydatów) – zamiast
wskazać zły commit, bo „nie zbudował się”. Wtedy: przejrzyj diff kandydatów albo napraw budowanie
łatką (`git bisect` + `git cherry-pick -n poprawka`) w kroku budowania.
