---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobry kontrakt wygenerowany z danych: progi liczbowe i lista kontrolna przed oddaniem"
---

# Kryteria jakości: progi i lista kontrolna

Kiedy czytać ten plik: przed ogłoszeniem, że typy, modele albo klient są gotowe; przy ocenie cudzego
wygenerowanego kodu; przy pisaniu raportu z liczbami.

## Progi (wszystkie muszą być spełnione)

| Miara | Próg | Jak zmierzyć |
|---|---|---|
| próbki wejściowe | co najmniej 12, różnorodne; bez danych osobowych | `ls kontrakt/probki \| wc -l`, przegląd |
| zestaw sprawdzający | co najmniej 200 odpowiedzi spoza próbek | `scripts/generuj-probki.py` jako wzór, własne zapisy w pracy |
| odrzucone przez konwerter | 0 z zestawu sprawdzającego | `scripts/pomiar-odrzucen.mjs` |
| niezgodne ze schematem | 0 z zestawu sprawdzającego | `jsonschema` (w `kontrola-kontraktu.sh`) |
| ostrzeżenia generatora | 0 (`Issue in line`) | `zbuduj-typy.sh` kończy kodem 1 |
| typy dowolne (`any`, `unknown`, `interface{}`) | 0 w polach | `scripts/kontrola-kontraktu.sh` z listą plików |
| kompilator | 0 błędów dla każdego języka | `tsc --noEmit`, `go vet`, import w Pythonie, `cargo check` |
| rozjazd z generatorem | kod wyjścia 0 | `zbuduj-typy.sh --sprawdz` |
| ręczne zmiany w plikach `.gen.*` | 0 | to samo polecenie |
| idempotencja | dwa kolejne przebiegi dają identyczne pliki | `--sprawdz` zaraz po generowaniu |
| nazwy typów | opis dziedziny, bez `Wca`, liczby mnogiej dla elementu, przyrostków wersji | przegląd `schemat.json` |
| reguły ast-grep | 0 trafień (`ts-json-parse-rzutowanie` i pokrewne) | `ast-grep scan -c .ast-grep/sgconfig.yml src` |
| pokrycie zmian kodu konsumenta | 100% | `danaco-quality-check --jakosc` z `ignoruj` dla plików wygenerowanych |
| mutanty kodu konsumenta | co najmniej 80% zabitych | to samo |
| zmiany schematu względem poprzedniego | każda wyjaśniona w raporcie | `scripts/roznica-schematow.py` |

## Po czym poznać wynik słaby, a po czym dobry

| Cecha | Słaby | Dobry |
|---|---|---|
| źródło typów | ręczny interfejs z jednej odpowiedzi | schemat z 12+ próbek i poprawek, w repozytorium |
| wyliczenia | zgadnięte z próbek (`"nowa" \| "oplacona"`) | z dokumentacji, w poprawkach |
| daty | `Date` w `--just-types` | napis ze wzorcem albo konwerter z `date-time` |
| walidacja | `JSON.parse(x) as Typ` | `Convert.toTyp(x)` (rzuca z nazwą pola) |
| wzorce (NIP, kod) | brak | `pattern` w schemacie, `jsonschema` w testach |
| nazwy | `Wca`, `Pozycje`, `Nazwa` | `Podmiot`, `Pozycja`, pole `string` |
| zmiana formatu dostawcy | odkryta w produkcji | wykryta różnicą schematów w CI |
| zmiana generatora | ręczna łatka pliku | zmiana poprawek lub próbek, regeneracja |
| miernik jakości | wygenerowane 246 wierszy obniża pokrycie do 66,3% | `ignoruj`, mierzony własny kod |
| raport | „typy wygenerowane, działają” | liczby z ostatniego przebiegu i lista niesprawdzonego |

## Lista kontrolna przed oddaniem

1. Źródło prawdy wybrane świadomie (tabela w `references/wybor-generatora.md`), uzasadnienie w raporcie.
2. Próbki w repozytorium, bez danych osobowych; zestaw sprawdzający osobno.
3. `zbuduj-typy.sh` bez ostrzeżeń; poprawki w pliku, nie w kodzie.
4. `kontrola-kontraktu.sh` z kodem 0 i wyniki w raporcie.
5. Kompilator czysty dla wszystkich wygenerowanych języków.
6. `zbuduj-typy.sh --sprawdz` z kodem 0 (w haku i CI).
7. `ignoruj` w `.quality-check.toml` ma wzorce nazw wygenerowanych plików i uzasadnienie w commicie.
8. Kod konsumenta używa konwerterów; reguły ast-grep przechodzą; kompilator czysty.
9. `danaco-quality-check --jakosc` dla kodu konsumenta: pokrycie 100%, mutanty co najmniej 80%.
10. Zmiany schematu względem poprzedniej wersji wylistowane i wyjaśnione.
11. Lista niesprawdzonego: brakujący zestaw sprawdzający, języki bez kompilatora, rzadkie wartości
    wyliczeń spoza dokumentacji, zależności wykonania (np. `zod`, `serde`, `jackson`).

## Jak raportować

```
Kontrakt Faktura: 12 próbek, zestaw sprawdzający 400.
Wygenerowano: TypeScript 277, Go 85, Python 244 wierszy z 14 wierszy poprawek (2 s).
Odrzucone przez konwerter: 0/400 (bez poprawek i --no-enums: 54/400).
Niezgodne ze schematem: 0/400. Kompilatory: tsc, go vet, import Pythona czyste.
--sprawdz: kod 0. ast-grep: 240 trafień przed, 0 po. Kontrola (kod konsumenta): 100%, 14/14.
Niesprawdzone: zestaw sprawdzający syntetyczny; wartości statusów z dokumentacji dostawcy.
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/kryteria-jakosci.md`
