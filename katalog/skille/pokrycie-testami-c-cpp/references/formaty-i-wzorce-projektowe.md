# pokrycie-testami-c-cpp — pełne formaty wyjścia, filtrowanie, wzorce dla realnych projektów

## Pełna struktura JSON gcovr (schemat pola po polu)

Potwierdzone bezpośrednio z testu (SKILL.md przepis 4.5):

```json
{
  "files": [
    {
      "file": "prog.c",
      "functions": [
        {"blocks_percent": 100.0, "execution_count": 1, "lineno": 2, "name": "dodaj", "returned_count": 1},
        {"blocks_percent": 100.0, "execution_count": 2, "lineno": 4, "name": "main", "returned_count": 2},
        {"blocks_percent": 100.0, "execution_count": 1, "lineno": 3, "name": "odejmij", "returned_count": 1}
      ],
      "lines": [
        {"branches": [], "count": 1, "gcovr/md5": "...", "line_number": 2, ...}
      ]
    }
  ]
}
```
Pole `functions[].execution_count` mówi, ile razy KAŻDA funkcja została wywołana (nie tylko
binarnie "pokryta/niepokryta") — przydatne do identyfikacji funkcji wywoływanych rzadko/tylko raz w
całym zestawie testów, kandydatów do dodatkowych przypadków testowych mimo formalnie 100% pokrycia.
Pole `lines[].branches` (puste w tym prostym przykładzie bez rozgałęzień w analizowanej linii)
zawiera szczegóły pokrycia KAŻDEJ gałęzi warunku osobno, gdy linia jej dotyczy.

## Filtrowanie plików — wykluczanie kodu testowego/wygenerowanego z raportu

```bash
gcovr --root . --exclude '.*_test\.cpp$' --exclude 'third_party/.*' --exclude 'build/.*' .
```
Bez wykluczeń raport pokrycia realnego projektu miesza kod PRODUKCYJNY (który chcemy mierzyć) z
kodem TESTOWYM (który z definicji jest w 100% "wykonany" przez sam fakt uruchomienia testów — jego
pokrycie nie niesie żadnej informacji) i kodem BIBLIOTEK ZEWNĘTRZNYCH (poza kontrolą projektu,
zwykle nieistotny dla oceny jakości WŁASNEGO kodu). Zawsze buduj listę wykluczeń przy pierwszym
uruchomieniu na realnym, nieznanym projekcie klienta — inaczej ogólny procent pokrycia będzie sztucznie
zawyżony przez kod, którego pokrycie nie ma znaczenia.

## Łączenie pokrycia z wielu przebiegów testów (lcov)

```bash
# przebieg 1: testy jednostkowe
./testy_jednostkowe
lcov --capture --directory . --output-file jednostkowe.info

# przebieg 2: testy integracyjne (osobny binarny, ta sama instrumentacja)
./testy_integracyjne
lcov --capture --directory . --output-file integracyjne.info

# polaczenie obu w jeden raport zbiorczy
lcov --add-tracefile jednostkowe.info --add-tracefile integracyjne.info -o razem.info
genhtml razem.info --output-directory raport-zbiorczy
```
Realne projekty rzadko mają JEDEN binarny plik testowy — łączenie wielu przebiegów (`.info` z
`lcov`, analogicznie `--add-tracefile` łączy też pliki `.json` w niektórych trybach `gcovr`) daje
pełny, prawdziwy obraz pokrycia całego projektu zamiast fragmentarycznego wyniku pojedynczego
zestawu testów.

## Usuwanie nagłówków systemowych z raportu lcov

```bash
lcov --remove razem.info '/usr/include/*' '/usr/lib/*' -o oczyszczony.info
genhtml oczyszczony.info --output-directory raport-czysty
```
Gdy kod klienta intensywnie korzysta z nagłówków standardowych (STL, biblioteki systemowe), `gcov`
czasem instrumentuje też te nagłówki (funkcje inline w plikach `.h`), zaśmiecając raport kodem, na
który projekt nie ma wpływu. `lcov --remove` (analogicznie `--exclude` w `gcovr`) usuwa je z
gotowego raportu bez potrzeby ponownej kompilacji.

## Próg pokrycia jako twarda bramka w pipeline agenta

```bash
gcovr --root . --fail-under-line 80 --fail-under-branch 60 . || echo "POKRYCIE PONIZEJ PROGU"
```
Dwa niezależne progi (`--fail-under-line`, `--fail-under-branch`) pozwalają wymagać różnych poziomów
dla linii i gałęzi — typowa, rozsądna polityka to wyższy próg dla linii (łatwiej osiągalny) i niższy,
ale wciąż jawny próg dla gałęzi (trudniejszy do osiągnięcia w 100%, ale niezerowy próg wymusza
przynajmniej podstawowe pokrycie obu kierunków warunków krytycznych).

## Instrumentacja projektu wielokatalogowego — pułapka ścieżek względnych

Dla projektu z plikami źródłowymi w wielu podkatalogach, `gcov`/`gcovr`/`lcov` muszą poprawnie
odwzorować ścieżkę pliku `.gcda` z powrotem na oryginalny plik źródłowy. Jeśli kompilacja i
uruchomienie testów odbywają się w RÓŻNYCH katalogach roboczych (typowe przy budowaniu "out-of-tree"
z osobnym katalogiem `build/`), zawsze uruchamiaj `gcovr`/`lcov --capture` Z TEGO SAMEGO katalogu
(albo z jawnie poprawnym `--root`), w którym faktycznie odbyła się kompilacja — inaczej narzędzia
albo nie znajdą plików źródłowych, albo (gorzej) dopasują dane do niewłaściwych plików o podobnej
nazwie w innym katalogu.

## Wzorzec: bramka pokrycia w CI z dwoma formatami naraz

```bash
#!/bin/bash
set -e
gcc --coverage -O0 -g $(find src -name '*.c') -o testy
./testy
gcovr --root . --xml -o coverage.xml src/          # dla systemu CI (Cobertura)
gcovr --root . --fail-under-line 75 src/           # bramka - przerywa pipeline ponizej progu
echo "Pokrycie OK, raport zapisany do coverage.xml"
```
Rozdzielenie generowania raportu (zawsze, do archiwizacji/trendu) od bramki progu (może przerwać
pipeline) w dwóch osobnych wywołaniach `gcovr` na tych samych danych pozwala zachować historyczny
raport Cobertura NAWET gdy bramka progu nie przejdzie — przydatne do analizy trendu pokrycia w
czasie, nie tylko binarnej odpowiedzi "przeszło/nie przeszło" na commit.

## Format SonarQube — trzeci wariant XML obok Cobertura

```bash
gcovr --root . --sonarqube -o sonar-coverage.xml .
```
Dla projektów klienta zintegrowanych z SonarQube (platforma jakości kodu popularna w większych
organizacjach), natywny format `--sonarqube` unika konieczności konwersji z Cobertura — SonarQube
potrafi czytać oba, ale natywny format bywa dokładniejszy w mapowaniu niektórych metryk specyficznych
dla tej platformy (np. rozróżnienie pokrycia "nowego kodu" w danym PR od pokrycia całościowego).

## Różnica `gcovr --html` kontra `--html-details`

```bash
gcovr --root . --html -o prosty.html .              # jedna strona, tylko podsumowanie per plik
gcovr --root . --html --html-details -o pelny.html .  # + osobna podstrona per plik z adnotacja linii
```
Sam `--html` (bez `--html-details`) daje jedną stronę z tabelą podsumowania (jak przepis 4.4 w
formie tekstowej, tylko jako HTML) — SZYBSZY do wygenerowania, ale bez możliwości zobaczenia, KTÓRE
konkretnie linie nie są pokryte. `--html-details` (użyte w przepisie 4.5 głównego pliku) dodaje
osobną podstronę per plik źródłowy z pełną adnotacją linia-po-linii, analogiczną do tego, co daje
`genhtml` z `lcov` — wybieraj `--html-details`, gdy raport ma faktycznie posłużyć do ZNALEZIENIA
brakujących testów, nie tylko do pokazania ogólnej liczby.

## Automatyzacja: skrypt sprawdzający regres pokrycia między dwoma commitami

```bash
#!/bin/bash
# uzycie: ./sprawdz-regres.sh <przed> <po>
for rev in "$1" "$2"; do
  git checkout "$rev" -- .
  gcc --coverage -O0 -g $(find src -name '*.c') -o testy-$rev
  ./testy-$rev
  gcovr --root . --json -o pokrycie-$rev.json .
  rm -f *.gcda *.gcno
done
python3 -c "
import json
a = json.load(open('pokrycie-${1}.json'))
b = json.load(open('pokrycie-${2}.json'))
suma_a = sum(f['line_covered'] for f in a.get('files', []))
suma_b = sum(f['line_covered'] for f in b.get('files', []))
print(f'Pokryte linie przed: {suma_a}, po: {suma_b}, roznica: {suma_b - suma_a}')
"
```
Wzorzec (nie testowany jako gotowy skrypt w tej sesji, ale oparty na potwierdzonych elementach:
kompilacja z `--coverage`, `gcovr --json`, struktura pól JSON z sekcji wyżej) do automatycznego
wykrycia, czy zmiana w kodzie klienta OBNIŻYŁA pokrycie — przydatne jako krok w code review przed
scaleniem, gdy sam procent ogólny nie mówi, CO konkretnie przestało być testowane.

## Dlaczego `.gcda` trzeba usuwać między niezależnymi przebiegami

Plik `.gcda` (dane wykonania) AKUMULUJE liczniki między kolejnymi uruchomieniami tego samego
binarnego pliku w tym samym katalogu — uruchomienie programu dwa razy z rzędu bez usunięcia `.gcda`
DODAJE liczniki (stąd `main` wykazał `execution_count: 2` w przepisie 4.1 głównego pliku, mimo
dwóch OSOBNYCH wywołań `./prog`). Dla pomiaru pokrycia POJEDYNCZEGO, izolowanego przebiegu testów
(np. przy porównywaniu dwóch wersji kodu jak w skrypcie wyżej), zawsze `rm -f *.gcda` (NIE `.gcno` —
to tylko statyczna mapa struktury, ta sama dla tej samej kompilacji) między niezależnymi przebiegami,
inaczej wyniki będą łączyć dane z poprzednich, niezwiązanych uruchomień.

