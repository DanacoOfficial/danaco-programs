---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/przyklady-wygenerowany-kod-w-potoku.md
temat: "Rozpracowany przykład: wygenerowany kod w potoku z kontrolą, ast-grep i hakiem gita"
---

# Przykład: wygenerowany kod w potoku kontroli

Kiedy czytać ten plik: gdy wygenerowany model trafia do repozytorium z `danaco-quality-check`; gdy trzeba zamienić
dotychczasowe `JSON.parse(...) as Typ` na wygenerowane konwertery w wielu plikach; gdy ktoś pyta, jak
zapobiec ręcznym łatkom wygenerowanych plików.

## Zlecenie

Usługa rozliczeń w Pythonie czyta faktury przez model wygenerowany przez `quicktype`
(`faktura_gen.py`, 246 wierszy) i liczy sumę netto oraz rabat (13 wierszy). Aplikacja w TypeScript ma
60 plików z rzutowaniem `JSON.parse(...) as Faktura`. Zadanie: wpiąć wygenerowany kod w kontrolę jakości,
nie obniżając progów, i zastąpić rzutowania konwerterami.

## Część 1: kontrola na projekcie z kodem wygenerowanym

Projekt próbny: `bash $SKILL_DIR/scripts/projekt-z-wygenerowanym.sh projekt slaby`. Zatwierdzony jest
tylko moduł bazowy; model, rozliczenia i testy to zmiana do zmierzenia.

### Rozumowanie

Kontrola mierzy zmienione linie. Wygenerowany plik jest cały „zmieniony”, więc miernik policzy go jako
własny kod. Test, który go nie wykonuje, obniży pokrycie, a mutacje wejdą w wiersze, które nikt nie
pisał. Dwie złe drogi: pisać testy wygenerowanego kodu albo obniżać progi. Dobra: wyłączyć plik z
miernika i testować to, co napisał człowiek.

### Pomiar 1: bez konfiguracji

```bash
cd projekt && danaco-quality-check --jakosc
```

```
  OK    pytest: 4 testów, 0 nieudanych
  BLAD  ruff: zmienione pliki
  BLAD  pokrycie zmian: 66.3% (130/196 linii, próg 100.0%)
  BLAD  mutacje zmian: 40.0% zabitych (18/45, próg 80.0%)
    PRZEŻYŁ faktury/faktura_gen.py:10  test nie wykrył: zwrot None zamiast `x`
    PRZEŻYŁ faktury/faktura_gen.py:70  zamiana is not na is - ŻADEN test nie wykonuje tej linii
    (23 kolejne przeżyte mutanty w faktura_gen.py)
    PRZEŻYŁ faktury/rozliczenie.py:6  test nie wykrył: zamiana stałej 2 na 3
    PRZEŻYŁ faktury/rozliczenie.py:6  test nie wykrył: zamiana stałej 2 na 0
WYNIK: BLAD (python:ruff, python:pokrycie, python:mutacje)
```

27 przeżytych mutantów: 25 w pliku wygenerowanym (zero wartości informacyjnej) i 2 w kodzie człowieka
(realna luka). Sygnał prawdziwy ginie w szumie.

### Pomiar 2: wyłączenie pliku wygenerowanego

`.quality-check.toml` (`assets/quality-check.toml`), osobny commit z powodem „kod wygenerowany przez quicktype, regeneracja
sprawdzana poleceniem `zbuduj-typy.sh --sprawdz`”:

```toml
[kontrola]
ignoruj = ["*.gen.ts", "*_gen.py", "*_gen.go", "*_gen.rs"]
```

```
  OK    ruff: zmienione pliki
  OK    pokrycie zmian: 100.0% (9/9 linii, próg 100.0%)
  OK    mutacje zmian: 85.7% zabitych (12/14, próg 80.0%)
    PRZEŻYŁ faktury/rozliczenie.py:6  test nie wykrył: zamiana stałej 2 na 3
    PRZEŻYŁ faktury/rozliczenie.py:6  test nie wykrył: zamiana stałej 2 na 0
WYNIK: OK
```

Wynik formalnie OK, ale zostały dwa mutanty. Kontrola wskazuje, że test `suma_netto` używa liczb,
dla których zaokrąglenie do groszy nic nie zmienia.

### Pomiar 3: test, który zabija mutanty

Pytanie z `danaco-quality-check`: dla jakiego wejścia kod i kod z tą zmianą dają różny wynik? Dla sumy,
która ma więcej niż dwa miejsca po przecinku: `ilosc=3`, `cena_netto=1,2345` daje `3,7035`, po
zaokrągleniu do dwóch miejsc `3,7`, do trzech `3,704` (inaczej niż `3,7`), do zera `4`. Oczekiwana wartość `3,7`
wynika z wymagania (grosze), nie z odczytu kodu.

```python
def test_suma_netto_zaokragla_do_groszy():
    dane = {**PROBKA, "pozycje": [{"lp": 1, "nazwa": "C", "ilosc": 3, "cena_netto": 1.2345, "vat": "23"}]}
    assert rozliczenie.suma_netto(dane) == 3.7
```

```
  OK    pokrycie zmian: 100.0% (9/9 linii, próg 100.0%)
  OK    mutacje zmian: 100.0% zabitych (14/14, próg 80.0%)
WYNIK: OK
```

(Wariant `dobry` skryptu projektu próbnego zawiera ten test.)

### Wniosek części 1

| Ustawienie | Pokrycie zmian | Mutanty | Co mówi |
|---|---|---|---|
| bez `ignoruj` | 66,3% | 40,0% | szum z pliku wygenerowanego |
| `ignoruj`, słaby test | 100,0% | 85,7% | realna luka w zaokrągleniu |
| `ignoruj`, test zaokrąglenia | 100,0% | 100,0% | kod konsumenta sprawdzony |

## Część 2: 240 rzutowań zamienionych w 0,06 s

Drzewo: 60 plików, w każdym 4 funkcje z `JSON.parse(tekst) as Faktura` (jedna w każdym pliku przez
`as unknown as Faktura`).

### Rozumowanie

Rzutowanie niczego nie sprawdza. Jest to miejsce, w którym konwerter z `faktura.gen.ts` powinien stać.
Zmiana dotyczy 240 miejsc o jednym wzorcu: zadanie dla `ast-grep`, nie dla edycji ręcznej. Dowodem jest
liczba trafień przed i po oraz kompilator.

### Polecenia i wynik

```bash
cp -r $SKILL_DIR/assets/ast-grep .ast-grep
ast-grep test -c .ast-grep/sgconfig.yml --skip-snapshot-tests      # test reguł: 3 z 3
ast-grep scan -c .ast-grep/sgconfig.yml --json=stream src | wc -l  # 240
ast-grep scan -c .ast-grep/sgconfig.yml -U src                     # 0,06 s
ast-grep scan -c .ast-grep/sgconfig.yml --json=stream src | wc -l  # 0
tsc -p . --pretty false                                            # 0 błędów
```

Przed i po (fragment jednego pliku):

```ts
// przed
const f = JSON.parse(tekst) as Faktura;
// po
const f = Convert.toFaktura(tekst);
```

### Dwie rzeczy, które ast-grep wyjaśnia, a kompilator kończy

1. Zamiana nie dodaje `import { Convert }`. W drzewie próbnym import był; w prawdziwym projekcie
   `tsc` zgłosi `Cannot find name 'Convert'` dla każdego pliku bez niego.
2. Gdy po zamianie typ został tylko w imporcie, `noUnusedLocals` zgłasza `TS6196` i wskazuje import do usunięcia
   (zmierzone na pliku z trzema funkcjami).

### Nowe rzutowania

Reguła z `severity: error` w haku i CI blokuje nowe wystąpienia. `as unknown as` bez `JSON.parse` jest
zgłaszane bez poprawki (ma zająć uwagę człowieka): przepuszcza cokolwiek jako cokolwiek.

## Część 3: hak zatrzymuje ręczną łatkę

```bash
cp $SKILL_DIR/assets/lefthook.yml . && lefthook validate && lefthook install
echo "// poprawka reczna" >> src/wygenerowane/faktura.gen.ts
git add -A && git commit -m "poprawka"
```

```
(zapis uproszczony; lefthook oznacza zadania znakami wyboru)
OK reguly-ast-grep (0.02 seconds)
BLAD wygenerowane-zgodne-z-kontraktem (0.67 seconds)
exit status 1
```

Commit nie powstał. Zadanie hakowe wygenerowało pliki do katalogu tymczasowego i porównało je z
repozytorium: rozjazd. Komunikat wskazuje plik, a naprawa to zmiana poprawek lub próbek i regeneracja
(`references/bledy-typowe-agenta.md`, punkt 3).

## Ocena całości

| Miara | Wynik |
|---|---|
| wiersze wygenerowane, poza miernikiem | 246 |
| wiersze własne, pod miernikiem | 13 (pokrycie 100%, mutanty 14 z 14) |
| rzutowania zamienione | 240 w 60 plikach, 0,06 s, 0 po, `tsc` czysto |
| ręczne łatki wygenerowanych plików | zablokowane hakiem |
| progi jakości | bez zmian (100% i 80%) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/przyklady-wygenerowany-kod-w-potoku.md`
