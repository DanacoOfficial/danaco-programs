---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do oddanego kontraktu: kolejność kroków, decyzje na każdym etapie, pętla wariant–pomiar–poprawka"
---

# Przepływ pracy: od zlecenia do kontraktu z dowodem

Kiedy czytać ten plik: na początku każdego zadania typu „wygeneruj typy”, „zrób model danych z odpowiedzi
API”, „dodaj klienta”, „zsynchronizuj kod z formatem dostawcy”; przy planowaniu, co generować, a co pisać.

## Spis treści

1. Pętla pracy w jednym akapicie
2. Krok 0: czy to zadanie dla generatora
3. Krok 1: źródło prawdy
4. Krok 2: próbki
5. Krok 3: schemat surowy i ostrzeżenia
6. Krok 4: poprawki
7. Krok 5: warianty i pomiar
8. Krok 6: wpięcie w repozytorium
9. Krok 7: konsumenci wygenerowanego kodu
10. Krok 8: dowód i raport
11. Decyzje, które agent podejmuje najczęściej

## 1. Pętla pracy w jednym akapicie

**Wygeneruj kilka wariantów, zmierz, popraw, wybierz.** Wariant to kombinacja liczby próbek i opcji
(domyślne, `--no-enums`, schemat dopracowany). Miara to liczba świeżych odpowiedzi odrzuconych przez
konwerter (cel: 0 z 400), liczba odpowiedzi niezgodnych ze schematem (0 z 200), brak błędów kompilatora i
brak typów dowolnych. Poprawka wchodzi do pliku poprawek, nie do wygenerowanego kodu. Wybierasz wariant
z zerem na wszystkich miarach i najmniejszą liczbą poprawek. Nie oddajesz niczego bez liczb.

## 2. Krok 0: czy to zadanie dla generatora

Generator zastępuje pisanie, gdy spełnione są trzy warunki naraz: kod wynika z danych lub schematu
(typy, modele, klienci, konwertery, zapytania), jest go więcej niż kilkadziesiąt wierszy lub ma wiele
języków, i będzie się zmieniał razem ze źródłem. Jeśli którykolwiek warunek nie zachodzi (jedno pole,
jeden raz, logika biznesowa), pisz ręcznie. Reguły biznesowe nigdy nie wynikają z próbek.

## 3. Krok 1: źródło prawdy

Odpowiedz sobie na pytanie, jaki artefakt jest autorytatywny, i wybierz generator z tabeli w
`references/wybor-generatora.md`. Najczęstszy błąd na tym etapie to użycie próbek JSON, gdy istnieje OpenAPI,
SQL albo `.proto`. Gdy autorytatywna jest sama odpowiedź API, a dokumentu brak, pracujesz tym plikiem dalej.

## 4. Krok 2: próbki

1. Zdobądź prawdziwe odpowiedzi: zapisane z logów, ze środowiska testowego, z eksportu. Co najmniej 12,
   lepiej 30–100, o różnych wariantach pól (`references/probki-i-schemat.md`).
2. Zapisz je w `kontrakt/probki/*.json`; dane osobowe zamień na wymyślone o tym samym kształcie.
3. Dołóż odpowiedzi skrajne: puste listy, wartości graniczne, wszystkie statusy z dokumentacji.
4. Zbierz **osobny zestaw sprawdzający** (minimum 200 odpowiedzi, inne niż próbki). Bez niego nie
   zmierzysz fałszywych odrzuceń. Gdy API daje mniej danych, podziel zebrane odpowiedzi na dwie części;
   bez zestawu sprawdzającego mów w raporcie wprost, że odrzuceń nie zmierzono.

## 5. Krok 3: schemat surowy i ostrzeżenia

```bash
bash $SKILL_DIR/scripts/zbuduj-typy.sh -p kontrakt/probki -t Faktura -o src/wygenerowane -l ts
```

Zakończenie kodem 1 z komunikatem `quicktype zgłosił ostrzeżenia` oznacza pole bez wartości w próbkach (zawsze
`null`) albo zbyt ubogi zestaw; uzupełnij próbki, nie obchodź ostrzeżenia. Przeczytaj `schemat.surowy.json`:
nazwy typów, które pola opcjonalne, jakie typy liczbowe. To lista rzeczy do poprawienia w kroku 4.

## 6. Krok 4: poprawki

Plik `kontrakt/poprawki.json` (format w `references/probki-i-schemat.md`, wzór w `assets/poprawki-faktura.json`):
nazwy, wyliczenia z dokumentacji, mapy, daty jako napisy ze wzorcem, wzorce identyfikatorów.

```bash
bash $SKILL_DIR/scripts/zbuduj-typy.sh -p kontrakt/probki -t Faktura -o src/wygenerowane \
  -d kontrakt/poprawki.json -l ts,go
```

Poprawka, która wskazuje nieistniejące pole, kończy skrypt kodem 2. To zabezpieczenie przed cichym
niedziałaniem po zmianie formatu.

## 7. Krok 5: warianty i pomiar

```bash
bash $SKILL_DIR/scripts/kontrola-kontraktu.sh -s src/wygenerowane/schemat.json -p kontrakt/swieze \
  -g src/wygenerowane/faktura.gen.ts -t Faktura src/wygenerowane/faktura.gen.ts
python3 $SKILL_DIR/scripts/roznica-schematow.py kontrakt/schemat-poprzedni.json src/wygenerowane/schemat.json
```

Tabela decyzyjna po pomiarze:

| Wynik | Znaczenie | Co robisz |
|---|---|---|
| odrzucone > 0, powód „Expected one of [...]” | wyliczenie zgadnięte z próbek | `--no-enums` (jest domyślne w skrypcie), wyliczenie w poprawkach |
| odrzucone > 0, „Expected X but got undefined” | pole opcjonalne wyglądało na wymagane | więcej próbek bez tego pola albo `wymagane.usun` |
| odrzucone > 0, „Expected boolean but got ...” | unia typów zgadnięta z za małego zestawu | więcej próbek, sprawdź, czy API nie myli typów |
| schemat odrzuca, konwerter przyjmuje | wzorzec, długość albo format poza zasięgiem kodu | to właściwe: reguła żyje w schemacie |
| typ dowolny w wyniku | pole zawsze `null` w próbkach | próbka z wartością albo `ustaw` z typem |
| różnica schematów pokazuje zmianę typu | zmiana po stronie dostawcy | decyzja, nie regeneracja (`references/przyklady-dryf-kontraktu.md`) |

Powtarzaj kroki 3–5 do zera. Typowy przebieg to dwie–trzy iteracje.

## 8. Krok 6: wpięcie w repozytorium

1. Struktura: `kontrakt/probki/`, `kontrakt/poprawki.json`, `src/wygenerowane/` (wynik), kopie
   `zbuduj-typy.sh` i `dopracuj-schemat.py` w `narzedzia/`.
2. Nazwy wygenerowanych plików mają znacznik (`.gen.ts`, `_gen.py`, `_gen.go`, `_gen.rs`).
3. `.quality-check.toml`: `ignoruj` z tymi wzorcami (`assets/quality-check.toml`); osobny commit z powodem.
4. Hak i CI: `assets/lefthook.yml` i `assets/ci-github.yml` uruchamiają `zbuduj-typy.sh --sprawdz`.
5. Commity: osobno próbki i poprawki (decyzja człowieka), osobno wygenerowane pliki (wynik).

## 9. Krok 7: konsumenci wygenerowanego kodu

1. Kod, który dotąd rzutował `JSON.parse(...) as Typ`, przechodzi na `Convert.toTyp` regułami ast-grep
   (`assets/ast-grep/`), w trybie `scan -U`; potem `tsc --noEmit`.
2. Nowy kod używa wygenerowanych typów i konwerterów; kompilator wskazuje reszty.
3. Testy kodu konsumenta (nie generatora): kontrola mierzy je normalnie
   (`references/potok-kontrola-ast-grep.md`).

## 10. Krok 8: dowód i raport

Raport zawiera tylko liczby z ostatniego przebiegu po ostatniej zmianie:

- ile próbek, ile odpowiedzi w zestawie sprawdzającym;
- wiersze wygenerowane (języki) i wiersze poprawek;
- odrzucone z N i niezgodne ze schematem z N;
- kompilator: wynik dla każdego języka;
- `--sprawdz`: kod 0;
- zmiany ast-grep: trafienia przed i po;
- kontrola: pokrycie zmian i mutanty dla kodu konsumenta;
- niesprawdzone: np. brak zestawu sprawdzającego, brak kompilatora dla Javy, rzadkie wartości wyliczeń
  spoza dokumentacji.

## 11. Decyzje, które agent podejmuje najczęściej

| Pytanie | Decyzja |
|---|---|
| ile próbek | najmniej 12 różnorodnych; 30–100, gdy API ma rzadkie warianty |
| wyliczenia z próbek | nigdy; z dokumentacji, w poprawkach |
| konwerter ścisły czy tolerancyjny | produkcja tolerancyjny (`--runtime-typecheck-ignore-unknown-properties`), testy kontraktu ścisły |
| `--just-types` czy z konwerterem | z konwerterem na granicy systemu; same typy tylko dla wnętrza, po walidacji |
| daty | napis ze wzorcem dla `RRRR-MM-DD`, `date-time` dla momentu z godziną |
| nazwa typu | z dziedziny (`Podmiot`), nie z pola (`Wca`) |
| regenerować po zmianie próbek | dopiero po przeczytaniu `roznica-schematow.py` |
| pisać test wygenerowanego kodu | nie; test konsumenta i pomiar odrzuceń |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/przeplyw-pracy.md`
