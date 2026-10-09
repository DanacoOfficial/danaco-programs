# Przykład 2: zestaw reguł Danaco – testy, skan repozytorium wielojęzycznego, naprawy

```bash
cd projekt && cp -r /danaco-nexus/danaco-programs/katalog/skille/ast-grep/scripts/reguly-danaco .ast-grep
ast-grep test -c .ast-grep/sgconfig.yml                  # test result: ok. 10 passed; 0 failed
ast-grep scan -c .ast-grep/sgconfig.yml --report-style short .
```
Skan projektu z przykładu 1 + `py/rabaty.py` + `go/pliki.go`:
`{'ts-luzna-rownosc': 6, 'ts-console-log': 6, 'py-porownanie-z-none': 1, 'py-goly-except': 1,
'py-mutowalny-domyslny': 1, 'go-defer-w-petli': 1, 'go-sklejanie-sprintf': 1}`, kod wyjścia 1
(są błędy `error`).

Naprawy regułami z `fix`:
```bash
bash scripts/refaktor-bezpieczny.sh --regula .ast-grep/rules/ts-luzna-rownosc.yml -s "tsc -p ." .
bash scripts/refaktor-bezpieczny.sh --regula .ast-grep/rules/py-porownanie-z-none.yml -s "python3 -m py_compile py/rabaty.py" .
```
6 plików (`id == 0` → `id === 0`), 1 plik (`koszyk == None` → `koszyk is None`). Pozostałe (goły
except, `kody=[]`, `defer` w pętli, `s += fmt.Sprintf` w pętli) – bez automatycznej poprawki, bo
wymagają decyzji; komunikaty mówią jak. Porównanie z ruff: E711 zniknął, E722 i B006 zostały – te
same 2 miejsca.
Kontrola jakości reguł: celowo zły przypadek w `valid` → `FAIL ts-console-log N.....`.
