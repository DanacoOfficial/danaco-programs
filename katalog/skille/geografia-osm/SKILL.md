---
name: geografia-osm
description: "Dwa serwery geograficzne oparte na danych OpenStreetMap, w Javie: `graphhopper` (trasowanie — wyznaczanie tras, czasów przejazdu i instrukcji krok po kroku PO POLSKU dla samochodu, pieszego i roweru z pliku `.osm.pbf`) oraz `photon` (geokoder — zamiana adresu na współrzędne i odwrotnie, z tolerancją literówek, na podstawie zaimportowanej bazy Nominatim/zrzutu JSON). Sięgaj po ten skill przy: „policz trasę/czas dojazdu między punktami”, „wygeneruj instrukcje nawigacji po polsku”, „zamień adres na współrzędne”, „znajdź adres mimo literówki”, „geokoduj listę adresów klienta”. Oba wymagają przygotowanych danych (graf tras / indeks adresów) zanim odpowiedzą na pierwsze zapytanie — to najważniejsza różnica względem programów, które działają od razu na podanym pliku."
license: "graphhopper i photon — Apache-2.0; dane OpenStreetMap — ODbL 1.0 (uznanie „© OpenStreetMap contributors”, share-alike przy redystrybucji bazy)."
---

# geografia-osm — graphhopper (trasy) i photon (geokodowanie)

## 1. Do czego służą i kiedy sięgać

- **`graphhopper` 11.0** — serwer trasowania. Z pliku `.osm.pbf` buduje graf drogowy i odpowiada:
  dystans, czas, geometria trasy, instrukcje po polsku (`locale=pl`), trasy alternatywne,
  izochrony (zasięg w czasie), dopasowanie śladu GPS do dróg (`/match`), modele własne per
  zapytanie (np. bez autostrad, limit prędkości ciężarówki).
- **`photon` 1.3.0** — geokoder z wbudowanym OpenSearch: adres → współrzędne (`/api`, `/structured`),
  współrzędne → adres (`/reverse`), tolerancja literówek, filtry obszaru i typu obiektu.
  NIE czyta `.osm.pbf` — importuje zrzut JSON Nominatim (`.jsonl.zst` z download1.graphhopper.com).

**Kiedy NIE używać:**
- Kilka adresów jednorazowo, bez wymogu prywatności → publiczny Nominatim/Photon (limity, dane
  klienta wychodzą na zewnątrz). Lokalny Photon ma sens od dziesiątek adresów albo przy danych poufnych.
- Odległość w linii prostej (promień dostaw „do 30 km”) → haversine w Pythonie/DuckDB; trasowanie
  daje dystans drogowy, zwykle 1,2–1,4 × dłuższy.
- Rysowanie mapy, kafelki, analiza warstw → skill `geoprzestrzenne-dane-i-kafelki` (`osmium`,
  `tippecanoe`, `planetiler`, `pmtiles`), `qgis_process`, `ogr2ogr`, `duckdb` (rozszerzenie spatial).
- Macierz odległości (`/matrix`) — w otwartym GraphHopper zwraca **404**; seria `/route` (przepis G7).
- Czas przejazdu „w godzinach szczytu” — GraphHopper nie zna ruchu drogowego (sekcja 2).

## 2. Wiedza dziedzinowa: co odróżnia dobry wynik od przeciętnego

**Trasowanie:**
1. **Czasy to przejazd swobodny** (prędkości z `car.json` i znaków `maxspeed`, bez korków, świateł,
   parkowania). Sprawdzone 02.10.2026: Opole → Nysa 58,3 km / 51,6 min. Rzeczywisty czas w dzień
   powszedni bywa o 10–30% dłuższy w miastach. Klientowi podawaj czas jako „około, bez ruchu” albo
   z narzutem, który uzasadnisz.
2. **Współczynnik objazdu** (dystans drogowy / linia prosta) to szybki test sensowności: Opole → Nysa
   58,3 / 46,9 km = **1,24**. Typowo 1,15–1,45 na drogach regionalnych; > 2 sygnalizuje zły punkt
   (przyciągnięty do złej drogi, druga strona rzeki) albo brak połączenia w wycinku danych.
3. **Przyciąganie punktów (snapping)**: każdy punkt jest przenoszony na najbliższą krawędź grafu
   danego profilu — po cichu. Punkt na Jeziorze Turawskim został przyciągnięty **1360 m** dalej, trasa
   policzyła się bez ostrzeżenia. Zawsze sprawdzaj `snapped_waypoints` (odległość > 100–200 m =
   podejrzany punkt) albo wcześniej `/nearest`.
4. **Profil = zbiór reguł dostępu i prędkości.** `foot` i `bike` jadą innymi drogami niż `car`; profil
   bez przygotowania CH/LM wymaga jawnego wyłączenia przyspieszeń (sekcja 4).
5. **Jakość danych OSM wyznacza jakość tras.** Odcinki `track` (drogi gruntowe) w trasie samochodu
   — sprawdzone: trasa Brzeg → Kędzierzyn-Koźle zawierała `track` — warto pokazać klientowi lub
   wykluczyć modelem własnym.

**Geokodowanie:**
1. **Pierwszy wynik nie jest „poprawny” z definicji** — to najlepiej dopasowany tekstowo. Sprawdzone:
   `Opol Krakowska 15` (literówka w mieście) zwróciło jako pierwszy Krakowską 15 w **Namysłowie**, nie
   w Opolu. W geokodowaniu wsadowym każdy wynik waliduj (miasto, kod pocztowy, typ, odległość od
   oczekiwanego obszaru).
2. **Typ trafienia**: `type=house` (z numerem) vs `street` vs `city`. Nieistniejący numer
   (`Krakowska 999`) zwrócił samą **ulicę** (środek odcinka), nie błąd. Do dostaw liczy się tylko
   `house`; reszta to trafienie przybliżone — oznacz je w wyniku.
3. **Zapytanie strukturalne > tekstowe**, gdy dane klienta mają kolumny: `/structured?city=…&street=…
   &housenumber=…` z literówką `Opol` znalazło poprawną Krakowską 15 w Opolu.
4. **Ograniczenie obszaru** (`bbox=`, `lat/lon` jako preferencja, `osm_tag=`) odcina homonimy —
   w Polsce dziesiątki „Krakowskich 15”.
5. **Pokrycie danych**: dom bez numeru w OSM nie znajdzie się nigdy. Odsetek `house` w wyniku
   wsadowym to główna metryka jakości (sekcja 6).

## 3. Dane: skąd i ile to kosztuje

Na serwerze **nie ma** gotowych grafów ani indeksów — każde zadanie buduje je w swoim katalogu
projektu (README instalatorów: „instancja per projekt”). Sieć do Geofabrik i download1.graphhopper.com
działa (sprawdzone 02.10.2026).

| Dane | Źródło | Rozmiar | Czas przygotowania (02.10.2026, nice, 8 wątków) |
|---|---|---|---|
| województwo opolskie `.osm.pbf` | `download.geofabrik.de/europe/poland/opolskie-latest.osm.pbf` | 54,5 MB | pobranie < 5 s; graf car+foot+bike z CH i LM dla car: **14 s**, 55 MB |
| cała Polska `.osm.pbf` | `…/europe/poland-latest.osm.pbf` | ok. 1,9 GB | graf ok. 3 GB, potrzeba `GH_JAVA_OPTS=-Xmx8g` (README) |
| własny prostokąt | `osmium extract -b 17.78,50.58,18.04,50.77 opolskie.osm.pbf -o opole.osm.pbf -s smart` | 6,8 MB (miasto Opole) | 1,1 s |
| zrzut Photon Polska | `download1.graphhopper.com/public/europe/poland/photon-dump-poland-1.0-latest.jsonl.zst` | ok. 850 MB | pełny import ok. 35–40 min, indeks ok. 5 GB (README) |
| Photon — jedno województwo | strumień zrzutu + filtr `awk` (przepis P1) | 283 179 rekordów | strumień **80 s**, import **14 s** (~30 tys. rek./s), indeks **94 MB** |

Decyzja o obszarze: bierz najmniejszy obszar, który zawiera wszystkie punkty zadania plus margines
(trasy wychodzą poza granice gmin). Zapytanie spoza grafu kończy się jasnym błędem:
`Point 0 is out of bounds: 52.2297,21.0122, the bounds are: 16.89,18.74,49.95,51.20` — wtedy powiększ
wycinek, nie przesuwaj punktu. Granica regionu przecina drogi: trasy blisko krawędzi wycinka mogą być
dłuższe niż w rzeczywistości (brak skrótu przez sąsiednie województwo).

## 4. graphhopper — konfiguracja i uruchamianie

Nakładka: `/danaco-nexus/danaco-programs/bin/graphhopper` → `java ${GH_JAVA_OPTS:--Xmx8g} -jar graphhopper-web-11.0.jar`.
`--version` nie wypisuje numeru (wersja = nazwa pliku JAR). Dla województwa wystarcza `-Xmx3g`.

`config.yml` sprawdzony 02.10.2026 (porty z zakresu zadania, tylko 127.0.0.1):
```yaml
graphhopper:
  datareader.file: opolskie.osm.pbf
  graph.location: graf
  import.osm.ignored_highways: proposed,construction
  graph.encoded_values: road_class, road_class_link, road_environment, max_speed, foot_access, foot_priority, foot_average_speed, car_access, car_average_speed, hike_rating, country, foot_road_access, mtb_rating, bike_access, bike_priority, bike_average_speed, bike_road_access, roundabout, toll, surface, ferry_speed, max_weight, max_height, max_width
  profiles:
    - name: car
      custom_model_files: [car.json]
    - name: foot
      custom_model_files: [foot.json]
    - name: bike
      custom_model_files: [bike.json]
  profiles_ch:
    - profile: car
  profiles_lm:
    - profile: car
server:
  application_connectors:
    - {type: http, port: 15130, bind_host: 127.0.0.1}
  admin_connectors:
    - {type: http, port: 15131, bind_host: 127.0.0.1}
```
- `car.json`, `foot.json`, `bike.json`, `racingbike.json`, `cargo_bike.json` są wbudowane w JAR.
- Brak `import.osm.ignored_highways` → `IllegalArgumentException: Missing 'import.osm.ignored_highways'`.
- Niepełne `encoded_values` → `Encoded values missing: hike_rating, country, …` — komunikat podaje
  gotową listę do wklejenia. `toll`, `surface`, `max_weight/height/width`, `roundabout` dodaj od razu,
  jeśli zapytania mają ich używać w modelach własnych (bez nich model własny się nie skompiluje).
- `graphhopper check config.yml` sprawdza tylko składnię YAML, nie dane ani `encoded_values`.

**Tryby obliczeń — decyzja:**

| Tryb | Konfiguracja | Czas jednej trasy Opole→Nysa (02.10.2026) | Kiedy |
|---|---|---|---|
| CH (speed mode) | `profiles_ch` | **5 ms** | dużo zapytań, stały profil |
| LM (hybrid) | `profiles_lm`, zapytanie `ch.disable=true` | **7 ms** | modele własne per zapytanie, alternatywy |
| Dijkstra/A* (flexible) | `ch.disable=true&lm.disable=true` | **19 ms** | profil bez CH/LM, jednorazowo |

Pułapka: profil bez CH, gdy inne profile CH/LM mają, wymaga **obu** flag. Sama `ch.disable=true` dla
`foot` dała `Cannot find LM preparation for the requested profile: 'foot' … lm.disable=true`.
Model własny przy włączonym CH: `The 'custom_model' parameter is currently not supported for speed
mode, you need to disable speed mode with ch.disable=true`.

Start i zatrzymanie (gotowość po ok. 1–3 s, jeśli graf już zbudowany):
```bash
cd /sciezka/projektu
GH_JAVA_OPTS=-Xmx3g nice -n 19 ionice -c3 timeout 1200 graphhopper import config.yml > import.log 2>&1
GH_JAVA_OPTS=-Xmx2g nohup graphhopper server config.yml > serwer.log 2>&1 &
until curl -sf http://127.0.0.1:15131/healthcheck >/dev/null; do sleep 1; done
# … zapytania …
kill "$(ss -ltnp | grep -o ':15130 .*pid=[0-9]*' | grep -o '[0-9]*$')"   # po PID z ss, nigdy pkill
```
`server` na nieistniejącym grafie sam robi import — przy dużym obszarze rozdziel to na dwa kroki,
żeby `timeout` i log dotyczyły importu.

## 5. graphhopper — przepisy

### G1 — trasa z instrukcjami po polsku i kontrola sensowności
```bash
B=http://127.0.0.1:15130
curl -s "$B/route?point=50.6668,17.9236&point=50.4741,17.3328&profile=car&locale=pl&points_encoded=false" \
  | jq '.paths[0] | {km:(.distance/1000), min:(.time/60000), snap:.snapped_waypoints.coordinates,
        kroki:[.instructions[] | "\(.text) – \(.distance|round) m"]}'
```
Sprawdzone: 58,3 km, 51,6 min, 24 instrukcje („Skręć w prawo na …”, „Zjedź z ronda 3 zjazdem na …”,
„Jesteś u celu!”). Kontrola: współczynnik objazdu 1,24; odległość każdego `snap` od punktu wejścia
< 200 m. `points_encoded=false` daje współrzędne wprost (`[lon, lat]`!), domyślnie są zakodowane
polilinią. Uwaga na kolejność: w GET `point=lat,lon`, w POST/GeoJSON `[lon, lat]`.

### G2 — profile pieszy i rowerowy
```bash
curl -s "$B/route?point=50.6668,17.9236&point=50.6788,17.9299&profile=foot&ch.disable=true&lm.disable=true&locale=pl"
```
Sprawdzone: 2,02 km, 24 min (≈ 5 km/h). Rower Opole→Nysa liczy się analogicznie. Czasy pieszo
i rowerem nie uwzględniają przewyższeń — `/info` pokazuje `"elevation": false` (brak danych SRTM).

### G3 — model własny per zapytanie (bez autostrad, ciężarówka, bez płatnych)
```bash
curl -s -X POST -H 'Content-Type: application/json' "$B/route" -d '{
  "points": [[17.4705,50.8615],[18.0230,50.4920]], "profile": "car", "ch.disable": true,
  "details": ["road_class","toll"],
  "custom_model": {"priority": [{"if": "road_class == MOTORWAY", "multiply_by": "0"}]}}'
```
Sprawdzone Brzeg → Gogolin: zwykła 70,5 km / 56,3 min przez A4; bez autostrad 67,1 km / **70,9 min**
(krótsza, ale wolniejsza). Dla Brzeg → Kędzierzyn-Koźle: 84,1 → 100,7 min. Inne reguły:
- ciężarówka: `"speed": [{"if": "true", "limit_to": "80"}]` (Opole→Nysa 51,6 → 54,5 min) oraz
  `"priority": [{"if": "max_weight < 18 || max_height < 4", "multiply_by": "0"}]` (obie reguły
  razem: 60,1 km / 55 min — omija odcinki z ograniczeniem tonażu);
- bez płatnych: `{"if": "toll != NO", "multiply_by": "0"}`;
- bez dróg gruntowych: `{"if": "road_class == TRACK", "multiply_by": "0"}`.
Weryfikacja, że reguła zadziałała: `details.road_class` w odpowiedzi — po wykluczeniu nie może
zawierać `motorway` (w odpowiedzi „bez autostrad” brak tej klasy; w zwykłej było 228 punktów geometrii
na `motorway`). Wartości `details` to przedziały indeksów punktów geometrii, nie metry.

### G4 — trasy alternatywne
```bash
curl -s "$B/route?point=50.6668,17.9236&point=50.4741,17.3328&profile=car&ch.disable=true\
&algorithm=alternative_route&alternative_route.max_paths=3"
```
Sprawdzone: 58,3 km / 51,6 min; 56,5 km / 58,8 min; 55,7 km / 60,5 min. Alternatywy przydają się,
gdy klient pyta „a jak bez centrum” — pokaż czas i dystans każdej.

### G5 — izochrony (zasięg w czasie) i drzewo czasów dojazdu
```bash
curl -s "$B/isochrone?point=50.6668,17.9236&profile=car&time_limit=900&buckets=3"   # GeoJSON, 5/10/15 min
curl -s "$B/spt?point=50.6668,17.9236&profile=car&time_limit=120&columns=longitude,latitude,time,distance"  # CSV
```
Sprawdzone: 3 wielokąty (915/1665/2039 wierzchołków), 376 ms. Do „strefy dostaw 15 min” wynik
izochrony nadaje się wprost do mapy (`tippecanoe`, QGIS). `distance_limit=5000` zamiast czasu daje
zasięg w metrach (sprawdzone). `point_hint=Krakowska` przy punkcie wybiera krawędź o tej nazwie ulicy.

### G6 — dopasowanie śladu GPS do dróg (`/match`)
```bash
curl -s -X POST -H 'Content-Type: application/gpx+xml' \
  "$B/match?profile=car&gps_accuracy=20&points_encoded=false" --data-binary @slad.gpx \
  | jq '{km:(.paths[0].distance/1000), surowy_km:(.map_matching.original_distance/1000)}'
```
Sprawdzone: ślad 155 punktów z szumem ~10 m → 58,6 km po drogach wobec 57,9 km surowej łamanej.
`gps_accuracy` ustaw na realny błąd odbiornika (telefon 10–30 m); za mały → objazdy po bocznych
drogach, za duży → skróty przez równoległą drogę. Ślad bez znaczników `<time>` też przeszedł (58,6 km).

### G7 — macierz odległości bez `/matrix`
```bash
while IFS=, read a b; do
  curl -s "$B/route?point=$a&point=$b&profile=car&instructions=false&calc_points=false" \
    | jq -r --arg a "$a" --arg b "$b" '[$a,$b,.paths[0].distance,.paths[0].time] | @csv'
done < pary.csv > macierz.csv
```
`instructions=false&calc_points=false` skraca odpowiedź; przy CH ok. 5 ms/trasa → 100×100 par
≈ 1 min. Puste `paths` = brak połączenia — zapisz to jawnie, nie jako 0.

## 6. photon — przepisy

Nakładka `/danaco-nexus/danaco-programs/bin/photon` → `java ${PHOTON_JAVA_OPTS:--Xmx4g} -jar photon-1.3.0.jar`.
`photon --version` to błąd składni („Expected a command”); podkomendy: `import`, `update`,
`update-init`, `dump-nominatim-db`, `serve`.

**Pułapka katalogu:** domyślne `-data-dir` to **bieżący katalog** (pomoc pokazuje
`default: /danaco-nexus/danaco-user/admin/.`). Uruchomione z `~` zapisze tam bazę — zawsze podawaj
`-data-dir` w katalogu projektu. Baza leży w podkatalogu `photon_data`; `serve` na katalogu bez
niego kończy się `IOException: OpenSearch database not found`.

### P1 — indeks dla jednego województwa ze strumienia zrzutu krajowego
```bash
curl -s https://download1.graphhopper.com/public/europe/poland/photon-dump-poland-1.0-latest.jsonl.zst \
  | nice -n 19 zstd -dc \
  | nice -n 19 awk 'NR<=2 || index($0,"\"state:pl\":\"województwo opolskie\"")' > opolskie.jsonl
PHOTON_JAVA_OPTS=-Xmx4g nice -n 19 ionice -c3 timeout 1800 \
  photon import -import-file opolskie.jsonl -data-dir ph -languages pl,en -j 8 > import.log 2>&1
grep "Finished import" import.log
```
Sprawdzone 02.10.2026: strumień całego kraju 80 s (nic nie zostaje na dysku poza wynikiem), 283 236
wierszy (976 MB nieskompresowanego JSON — rekordy niosą nazwy w kilkudziesięciu językach), import
`Finished import of 283179 photon documents (Total processing time: 9s)`, indeks 94 MB.
Dwa pierwsze wiersze (`NominatimDumpFile`, `CountryInfo`) muszą zostać — bez nich import się nie uda.
**Nie** bierz „pierwszych N wierszy” zrzutu jako próbki: plik nie jest ułożony geograficznie ani od
największych miejsc (próbka 8000 wierszy z 28.09 nie zawierała Warszawy). Filtr po `state:pl` łapie
obiekty z przypisanym województwem; dla kilku województw użyj alternatywy w `awk`.
`-languages pl,en` — bez `pl` polskie warianty nazw (`name:pl`) nie trafią do indeksu.

### P2 — serwer i zapytanie tekstowe
```bash
PHOTON_JAVA_OPTS=-Xmx2g nohup photon serve -data-dir ph -listen-ip 127.0.0.1 -listen-port 15120 > serve.log 2>&1 &
until curl -sf "http://127.0.0.1:15120/api?q=x&limit=1" >/dev/null; do sleep 1; done   # ok. 3 s
curl -s "http://127.0.0.1:15120/api?q=ul.%20Ozimska%2010,%2045-057%20Opole&lang=pl&limit=2" \
  | jq -c '.features[] | [.properties.street, .properties.housenumber, .properties.city,
           .properties.postcode, .properties.type, .geometry.coordinates]'
```
Sprawdzone: pełny adres z prefiksem „ul.” i kodem → `Ozimska 10, Opole, type=house` (obok — Galeria
Muzeum Śląska Opolskiego pod tym samym adresem). `Opole` → `place=city` jako pierwszy, potem
granice administracyjne. `Kedzierzyn Kozle` (bez znaków diakrytycznych i łącznika) →
`Kędzierzyn-Koźle`. Wydajność: 200 zapytań sekwencyjnie 4,0 s (≈ 20 ms/zapytanie).

### P3 — zapytanie strukturalne i ograniczenie obszaru (geokodowanie wsadowe)
```bash
curl -s "http://127.0.0.1:15120/structured?city=Opole&street=Krakowska&housenumber=15&lang=pl"
curl -s "http://127.0.0.1:15120/api?q=Biedronka&osm_tag=shop&bbox=17.8,50.6,18.0,50.75&lang=pl&limit=5"
curl -s "http://127.0.0.1:15120/api?q=Krakowska%2015&lat=50.47&lon=17.33&lang=pl"   # preferencja, nie filtr
```
Sprawdzone (porównanie jakości):

| Zapytanie | Pierwszy wynik |
|---|---|
| `/api?q=Opole Krakowska 15` | Krakowska 15, Opole — poprawnie |
| `/api?q=Opol Krakowska 15` (literówka) | Krakowska 15, **Namysłów** — błędnie |
| `/structured?city=Opol&street=Krakowska&housenumber=15` | Krakowska 15, Opole — poprawnie |
| `/api?q=Krakowska 15` + `lat/lon` Nysy | Otmuchów (najbliższy), Grodków, Opole — preferencja odległości |
| `/api?q=Krakowska 99&bbox=…Opole` | brak wyników (bbox to twardy filtr) |
| `/structured?…&housenumber=999` | sama ulica Krakowska, `type=street` |

### P4 — geokodowanie odwrotne
```bash
curl -s "http://127.0.0.1:15120/reverse?lon=17.9237&lat=50.6676&lang=pl&limit=2"
```
Sprawdzone: najbliższe obiekty z adresem (Krakowska 8-10, Opole, 45-018). Punkt poza zaimportowanym
obszarem → pusta `FeatureCollection`, nie błąd. `radius=` (km) ogranicza promień.

### P5 — walidacja wyniku wsadowego (obowiązkowa)
Dla każdego adresu zapisz: zapytanie, pierwszy wynik, `type`, `city`, `postcode`, współrzędne i flagę:
- `OK` — `type=house`, miasto i kod zgodne z wejściem;
- `PRZYBLIŻONY` — `type=street`/`city` (brak numeru w OSM albo nieistniejący numer);
- `PODEJRZANY` — inne miasto niż w wejściu albo > N km od centroidu gminy z wejścia;
- `BRAK` — pusta odpowiedź.
Metryki do raportu: odsetek `OK` i lista `PODEJRZANY` do ręcznego przejrzenia. Liczba z flagą
`PODEJRZANY` po zmianie z `/api` na `/structured` powinna spaść — jeśli nie, problem leży w danych
wejściowych (pomieszane kolumny, skrócone nazwy ulic).

## 7. Typowe błędy i jak je rozpoznać

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| trasa startuje kilometr od adresu | punkt przyciągnięty do odległej drogi (jezioro, pole, teren zamknięty) | `snapped_waypoints`, `/nearest`; popraw współrzędne z geokodera |
| objazd ×2 i więcej | punkt po złej stronie rzeki/autostrady albo zła droga dojazdowa | sprawdź snap, użyj `point_hint=<nazwa ulicy>` |
| `out of bounds` | punkt poza wycinkiem `.osm.pbf` | większy wycinek, nie przesuwaj punktu |
| `Cannot find CH/LM preparation` | profil bez przygotowania | `ch.disable=true&lm.disable=true` albo dodaj profil do `profiles_ch` |
| model własny „nie działa” | włączony CH | `ch.disable=true`; sprawdź `details.road_class` |
| współrzędne zamienione (trasa w Somalii) | GET `lat,lon` vs GeoJSON `[lon,lat]` | trzymaj się jednego formatu i nazw kolumn |
| geokoder zwraca inne miasto | literówka w mieście, homonimy ulic | `/structured`, `bbox`, walidacja P5 |
| „znalazł”, ale to tylko ulica | brak numeru w OSM | flaga `PRZYBLIŻONY` |
| baza Photona w `~` | domyślne `-data-dir` = bieżący katalog | zawsze `-data-dir` w projekcie |

## 8. Łączenie z innymi programami katalogu

- `osmium` (skill `geoprzestrzenne-dane-i-kafelki`) — wycinki `extract -b`/`-p wielokat.geojson`,
  filtrowanie tagów przed importem do GraphHoppera.
- `duckdb` — tabela adresów klienta → zapytania do Photona → zestawienie flag P5; haversine jako
  kontrola współczynnika objazdu.
- `tippecanoe`/`pmtiles`/`qgis_process` — izochrony i trasy jako warstwy mapy.
- `jq` — wyciąganie pól z odpowiedzi; `ogr2ogr` — konwersja GeoJSON ↔ GPKG/Shapefile dla klienta.

## 9. Licencja i atrybucja

GraphHopper, Photon i wbudowany OpenSearch — Apache-2.0. Dane OSM — **ODbL 1.0**: każda mapa, trasa
czy lista wyników pokazywana użytkownikom końcowym musi nieść „© OpenStreetMap contributors”
(GraphHopper zwraca ją w `info.copyrights`). Udostępnienie samej bazy pochodnej (np. tabeli wszystkich
zgeokodowanych adresów jako zbioru danych) podlega share-alike — zaznacz to klientowi.
