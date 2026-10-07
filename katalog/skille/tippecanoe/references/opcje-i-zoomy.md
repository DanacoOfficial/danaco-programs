---
skill: tippecanoe
danaco-id: danaco-id-0225
program: tippecanoe
plik: references/opcje-i-zoomy.md
temat: "Opcje tippecanoe: zakres przybliżeń, upuszczanie i uproszczenie obiektów, formaty wyjścia, metadane, pliki tymczasowe"
---

# Opcje tippecanoe i dobór przybliżeń

## Kiedy czytać ten plik

Czytaj go, gdy dobierasz opcje budowy kafelków, kafelki są za duże lub za mało szczegółowe, wynik pomija
obiekty, trzeba wybrać między PMTiles a MBTiles albo ustawić metadane archiwum. Budowę potoku z danych OSM i
weryfikację archiwum opisuje `references/potok-osm-i-weryfikacja.md`, a podstawowe przepisy `SKILL.md`.

## Opcje używane w praktyce

| Opcja | Działanie |
|---|---|
| `-o plik.pmtiles` lub `plik.mbtiles` | plik wyjściowy; format wynika z rozszerzenia |
| `-l NAZWA` | nazwa warstwy w kafelku; bez niej nazwa pliku wejściowego |
| `-n`, `--name` | nazwa archiwum w metadanych |
| `-A`, `--attribution` | atrybucja w metadanych; dla danych OSM wymagana licencją ODbL |
| `-zg` | automatyczny dobór maksymalnego przybliżenia według gęstości danych |
| `-z N` | jawne maksymalne przybliżenie |
| `-Z N` | jawne minimalne przybliżenie |
| `--drop-densest-as-needed` | upuszcza obiekty w najgęstszych kafelkach, żeby zmieścić limit rozmiaru |
| `--simplification=N` | siła uproszczenia linii i wieloboków; większe N upraszcza mocniej |
| `--force` | nadpisuje istniejący plik wyjściowy |
| `--read-parallel` | równoległe wczytywanie wielu plików wejściowych |
| `-t KATALOG` | katalog na pliki tymczasowe zamiast `/tmp` |

Opcji spoza tej tabeli nie dopisuj z pamięci. Sprawdź je w pomocy programu (`tippecanoe --help`).

## Zakres przybliżeń

Dwa sposoby ustalenia zakresu:

1. **Automat `-zg`.** Program sam dobiera maksymalne przybliżenie z gęstości danych. Pomiar: dla 3340 budynków
   wybrał `-z13` („features typically 75 feet (23 meters) apart”), a dla 5066 odcinków dróg przy
   `--simplification=10` wybrał `-z16` („typically 36 feet (11 meters) apart”).
2. **Jawny zakres `-z` i `-Z`.** Pomiar z zakresem z10 do z14 dla tych samych 3340 budynków dał mniej bajtów
   geometrii i atrybutów (173 324 B wobec 275 072 B w automacie), ale większy plik MBTiles niż PMTiles.

Wybieraj automat na początek, a jawny zakres, gdy mapa ma ściśle ustalone poziomy przybliżenia.

## PMTiles czy MBTiles

| Cecha | PMTiles | MBTiles |
|---|---|---|
| kontener | pojedynczy plik do hostowania statycznego | baza SQLite |
| rozmiar małych i średnich zbiorów | zwykle mniejszy | większy narzut kontenera |
| serwowanie | z dowolnego hostingu plików | wymaga serwera kafelków |
| zgodność | nowsze narzędzia | starsze serwery kafelków |

Pomiar: te same 3340 budynków dały 320 460 B w PMTiles i 401 408 B w MBTiles. MBTiles ma sens, gdy docelowe
narzędzie nie obsługuje jeszcze PMTiles. Konwersję MBTiles na PMTiles wykonuje `pmtiles convert` (wymaga
`--force` przy istniejącym pliku wyjściowym); metadane tippecanoe, w tym dosłowne polecenie budowy
(`generator_options`) i statystyki (`tilestats`, `strategies`), zostają zachowane.

## Upuszczanie i uproszczenie obiektów

Duże warstwy nie mieszczą się w limicie rozmiaru kafelka bez utraty szczegółów. Strategie:

- `--drop-densest-as-needed` usuwa obiekty tam, gdzie kafelek jest najgęstszy. Działa bez ręcznego dobierania
  progów, ale zmienia wygląd mapy w gęstych obszarach.
- `--simplification=N` upraszcza geometrię linii i wieloboków. Większa wartość zmniejsza plik, ale wygładza
  kształty.
- Wybór wyższego `-Z` ukrywa warstwę na małych przybliżeniach, gdzie byłaby nieczytelna.

Statystyki upuszczonych i scalonych obiektów per poziom zapisują się w metadanych (`strategies`), więc
po budowie można sprawdzić, co zostało uproszczone (`tippecanoe-decode` wypisuje metadane).

## Układ współrzędnych wejścia

Plik GeoJSON musi być w EPSG:4326 (długość, szerokość). Dane w innym układzie, na przykład w PL-1992, przelicz
wcześniej poleceniem `ogr2ogr -t_srs EPSG:4326`. Dane w złym układzie dają kafelki w złym miejscu albo puste.

## Pliki tymczasowe i dziennik

Program zapisuje pliki tymczasowe w `/tmp`. Przy dużych warstwach wskaż katalog projektu opcją `-t`. Postęp
(paski procentów i „Reordering geometry”) idzie na stderr i potrafi zalać kilkanaście tysięcy znaków, a w
piaskownicy agenta ze standardowego wyjścia wraca tylko ostatnie 6000 znaków. Zawsze przekieruj dziennik do
pliku i czytaj z niego wiersze `features,` oraz `Choosing a maxzoom`. Robi to skrypt `scripts/buduj-kafelki.sh`.

## Nadpisywanie wyjścia

Program nie nadpisuje istniejącego pliku wyjściowego. Bez `--force` ponowne uruchomienie kończy się błędem.
W skryptach wsadowych dodawaj `--force` świadomie, bo kasuje poprzedni wynik.

## Pozostałe polecenia pakietu

Pakiet instaluje także polecenia `tile-join`, `tippecanoe-decode`, `tippecanoe-enumerate`,
`tippecanoe-json-tool` i `tippecanoe-overzoom`. Skill opisuje użycie `tippecanoe-decode`, które czyta
zarówno MBTiles, jak i PMTiles i wypisuje zawartość jako `FeatureCollection` wraz z metadanymi. Opcje
pozostałych poleceń sprawdź w ich pomocy przed użyciem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tippecanoe` · danaco-id-0225 · plik `references/opcje-i-zoomy.md`
