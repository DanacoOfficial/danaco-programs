---
name: graphhopper
description: "GraphHopper 11, serwer trasowania na danych OpenStreetMap (plik osm.pbf) uruchamiany poleceniem graphhopper: trasy, czasy przejazdu i instrukcje po polsku dla samochodu, pieszego i roweru, trasy alternatywne, izochrony, dopasowanie śladu GPS do dróg, modele własne (bez autostrad, ciężarówka). Graf budowany jest poleceniem import, instancja działa per projekt i nie na stałe. Sięgaj po ten skill, gdy zlecenie brzmi: policz trasę lub czas dojazdu między punktami, wygeneruj instrukcje nawigacji po polsku, zaplanuj trasy dostaw, wyznacz strefę dojazdu w minutach, dopasuj ślad GPS do dróg. Adresy na współrzędne to photon, rysowanie map to osmium i QGIS."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program graphhopper: Apache-2.0; dane OpenStreetMap: ODbL 1.0"
compatibility: "danaco-nexus: uruchamianie po nazwie graphhopper; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom; wymaga Javy i pliku osm.pbf"
metadata:
  danaco-id: danaco-id-0138
  program: graphhopper
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "11.0"
---

# graphhopper — trasowanie na danych OpenStreetMap

## 1. Do czego służy i kiedy go użyć

`graphhopper` 11.0 to serwer trasowania napisany w Javie. Z pliku `.osm.pbf` buduje graf drogowy (polecenie
`graphhopper import`), a potem odpowiada na zapytania HTTP (polecenie `graphhopper server`):

- dystans, czas i geometria trasy;
- instrukcje krok po kroku po polsku (`locale=pl`);
- trasy alternatywne i izochrony (zasięg w czasie lub w metrach);
- dopasowanie śladu GPS do dróg (`/match`);
- modele własne per zapytanie: bez autostrad, bez płatnych, limit prędkości ciężarówki, ograniczenia tonażu.

Użyj `graphhopper`, gdy:

- trzeba policzyć czas dojazdu między adresami albo punktami;
- planujesz trasy dostaw na mapie OSM;
- klient chce instrukcji nawigacji po polsku;
- trzeba wyznaczyć strefę dojazdu „w 15 minut”;
- masz ślad GPS i chcesz poznać rzeczywiście przejechaną drogę.

Dane wejściowe są potrzebne przed pierwszym zapytaniem: graf tras trzeba zbudować. To najważniejsza różnica
względem programów, które działają od razu na podanym pliku. Na serwerze nie ma żadnych gotowych grafów, a
instancję uruchamia się per projekt i zatrzymuje po pracy.

## 2. Kiedy innego programu

| Sytuacja | Program |
|---|---|
| adres na współrzędne, współrzędne na adres, literówki | `photon` |
| odległość w linii prostej (promień dostaw „do 30 km”) | haversine w Pythonie albo `duckdb` |
| wycinanie obszarów z `.osm.pbf`, filtrowanie tagów | `osmium` |
| rysowanie mapy, kafelki, analiza warstw | `qgis_process`, `ogr2ogr`, `tippecanoe`, `pmtiles` |
| macierz odległości `/matrix` | w otwartym GraphHopperze zwraca 404; seria `/route` (sekcja 8) |
| czas przejazdu w godzinach szczytu | brak: GraphHopper nie zna ruchu drogowego |

Dystans drogowy jest zwykle 1,2–1,4 razy dłuższy niż linia prosta. Jeśli klient pyta o promień, a nie o trasę,
trasowanie jest zbędne.

## 3. Wiedza dziedzinowa: co odróżnia dobry wynik od przeciętnego

1. **Czasy to przejazd swobodny.** Prędkości pochodzą z `car.json` i znaków `maxspeed`, bez korków, świateł i
   parkowania. Sprawdzone 2 października 2026: Opole do Nysy 58,3 km i 51,6 min. Rzeczywisty czas w dzień
   powszedni bywa o 10–30% dłuższy w miastach. Klientowi podawaj czas jako „około, bez ruchu” albo z narzutem,
   który uzasadnisz.
2. **Współczynnik objazdu** (dystans drogowy do linii prostej) to szybki test sensowności. Opole do Nysy:
   58,3 / 46,9 km = 1,24. Typowo 1,15–1,45 na drogach regionalnych. Wartość powyżej 2 sygnalizuje zły punkt
   (przyciągnięty do złej drogi, druga strona rzeki) albo brak połączenia w wycinku danych. Policzy to
   `scripts/kontrola-trasy.py objazd`.
3. **Przyciąganie punktów (snapping).** Każdy punkt jest po cichu przenoszony na najbliższą krawędź grafu danego
   profilu. Punkt na Jeziorze Turawskim został przyciągnięty o 1360 m, a trasa policzyła się bez ostrzeżenia.
   Zawsze sprawdzaj `snapped_waypoints`: odległość powyżej 100–200 m oznacza podejrzany punkt. Pomoże
   `scripts/kontrola-trasy.py snap` albo wcześniejsze zapytanie `/nearest`.
4. **Profil to zbiór reguł dostępu i prędkości.** `foot` i `bike` jadą innymi drogami niż `car`. Profil bez
   przygotowania CH lub LM wymaga jawnego wyłączenia przyspieszeń (`references/dane-i-konfiguracja.md`).
5. **Jakość danych OSM wyznacza jakość tras.** Trasa samochodowa Brzeg do Kędzierzyna-Koźla zawierała odcinek
   `track` (droga gruntowa). Warto go pokazać klientowi albo wykluczyć modelem własnym (`--bez-gruntowych`).
6. **Granica wycinka zniekształca trasy.** Trasy blisko krawędzi obszaru mogą być dłuższe niż w rzeczywistości,
   bo brakuje skrótu przez sąsiedni region. Bierz obszar z marginesem.

## 4. Instalacja, ścieżki i zmienne

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/graphhopper` |
| uruchamia | `java ${GH_JAVA_OPTS:--Xmx8g} -jar graphhopper-web-11.0.jar` |
| wersja | 11.0 (z nazwy pliku JAR; `--version` nie wypisuje numeru) |
| zmienna pamięci | `GH_JAVA_OPTS`, na przykład `-Xmx3g` dla województwa |
| szablon konfiguracji | `$SKILL_DIR/assets/config.yml` |
| test działania | `graphhopper --help >/dev/null 2>&1` |

Domyślnie program rezerwuje 8 GB sterty. Na serwerze współdzielonym ustaw `GH_JAVA_OPTS` odpowiednio do
obszaru: `-Xmx1g` dla małych wycinków, `-Xmx3g` dla województwa, `-Xmx8g` dla całej Polski. Ciężkie operacje
uruchamiaj z `nice -n 19 ionice -c3 timeout …`. Zapis kieruj do katalogu projektu; `/danaco-nexus/danaco-programs` jest tylko
do odczytu.

Polecenia programu:

| Polecenie | Działanie |
|---|---|
| `graphhopper import config.yml` | buduje graf z pliku danych |
| `graphhopper server config.yml` | uruchamia serwer HTTP; na nieistniejącym grafie sam robi import |
| `graphhopper check config.yml` | sprawdza tylko składnię YAML, nie dane ani `encoded_values` |

## 5. Procedura pracy od zlecenia do wyniku

1. Ustal obszar i profile: samochód, pieszy, rower; potrzeba modeli własnych; liczba zapytań.
2. Pobierz `.osm.pbf` (Geofabrik) i w razie potrzeby wytnij prostokąt poleceniem `osmium extract`.
3. Przygotuj `config.yml` skryptem `scripts/przygotuj-konfiguracje.sh` (porty powyżej 20000, tylko 127.0.0.1).
4. Zbuduj graf: `graphhopper import config.yml`, z `nice`, `ionice` i `timeout`, log do pliku.
5. Uruchom serwer w tle i poczekaj na `healthcheck` portu administracyjnego.
6. Wykonaj zapytania (sekcja 6) i zapisuj odpowiedzi do plików.
7. Zweryfikuj wyniki: współczynnik objazdu i odległość `snap` (sekcja 10).
8. Zatrzymaj serwer po PID z `ss` i zapisz w raporcie parametry: obszar, profil, tryb, dane OSM, data pobrania.

Przy zmianie profili lub `graph.encoded_values` w `config.yml` usuń (`rm`) katalog `graph.location`, inaczej
serwer odmówi startu z niezgodnym grafem.

## 6. Parametry zapytań

| Parametr | Znaczenie |
|---|---|
| `point=lat,lon` | punkt trasy (powtarzany); w treści POST kolejność to `[lon, lat]` |
| `profile` | `car`, `foot`, `bike` (profile z `config.yml`) |
| `locale=pl` | instrukcje po polsku |
| `points_encoded=false` | geometria jako współrzędne zamiast zakodowanej polilinii |
| `instructions=false`, `calc_points=false` | krótsza odpowiedź, przydatna w seriach zapytań |
| `ch.disable=true`, `lm.disable=true` | wyłączenie przyspieszeń (profil bez przygotowania, modele własne) |
| `algorithm=alternative_route` | trasy alternatywne; liczbę podaje `alternative_route.max_paths` |
| `details` | szczegóły wzdłuż trasy, na przykład `road_class`, `toll` |
| `custom_model` | reguły priorytetu i prędkości w treści POST |
| `time_limit`, `distance_limit`, `buckets` | izochrony: limit czasu (s) lub dystansu (m) i liczba pasm |
| `point_hint` | wybór krawędzi o danej nazwie ulicy przy punkcie |
| `gps_accuracy` | błąd odbiornika w metrach dla `/match` |

Punkty końcowe: `/route`, `/isochrone`, `/spt`, `/match`, `/info`, `/nearest`, `/healthcheck` (port
administracyjny). Punkt `/matrix` w otwartym GraphHopperze zwraca 404.

Poniższe przykłady to ilustracje z wynikami sprawdzonymi 2 października 2026 na grafie województwa opolskiego; nie
są przepisami uruchamianymi przez test, bo wymagają działającego serwera. Zmienna `B` oznacza adres serwera, na
przykład `http://127.0.0.1:15130`.

### 6.1. Trasa z instrukcjami po polsku

```bash
B=http://127.0.0.1:15130
curl -s "$B/route?point=50.6668,17.9236&point=50.4741,17.3328&profile=car&locale=pl&points_encoded=false" \
  | jq '.paths[0] | {km:(.distance/1000), min:(.time/60000), snap:.snapped_waypoints.coordinates,
        kroki:[.instructions[] | "\(.text) – \(.distance|round) m"]}'
```

Wynik: 58,3 km, 51,6 min, 24 instrukcje („Skręć w prawo na …”, „Zjedź z ronda 3 zjazdem na …”, „Jesteś u celu!”).
Kontrola: współczynnik objazdu 1,24 (`kontrola-trasy.py objazd`), odległość każdego punktu `snap` od punktu wejściowego
poniżej 200 m (`kontrola-trasy.py snap`). Parametr `points_encoded=false` daje współrzędne wprost; domyślnie są
zakodowane polilinią.

### 6.2. Profile pieszy i rowerowy

```bash
curl -s "$B/route?point=50.6668,17.9236&point=50.6788,17.9299&profile=foot&ch.disable=true&lm.disable=true&locale=pl"
```

Wynik: 2,02 km, 24 min (około 5 km/h). Rower liczy się analogicznie. Czasy pieszo i rowerem nie uwzględniają
przewyższeń: `/info` pokazuje `"elevation": false`, bo nie ma danych SRTM.

### 6.3. Model własny per zapytanie

```bash
curl -s -X POST -H 'Content-Type: application/json' "$B/route" -d '{
  "points": [[17.4705,50.8615],[18.0230,50.4920]], "profile": "car", "ch.disable": true,
  "details": ["road_class","toll"],
  "custom_model": {"priority": [{"if": "road_class == MOTORWAY", "multiply_by": "0"}]}}'
```

Treść zapytania buduje też `scripts/model-wlasny.py`. Wyniki Brzeg do Gogolina: zwykła trasa 70,5 km / 56,3 min
przez A4; bez autostrad 67,1 km / 70,9 min, czyli krótsza, ale wolniejsza. Brzeg do Kędzierzyna-Koźla: 84,1 min
zwykła, 100,7 min bez autostrad. Inne reguły:

| Cel | Reguła |
|---|---|
| ciężarówka, limit prędkości | `"speed": [{"if": "true", "limit_to": "80"}]` (Opole do Nysy: 51,6 do 54,5 min) |
| ciężarówka, ograniczenia tonażu i wysokości | `"priority": [{"if": "max_weight < 18 \|\| max_height < 4", "multiply_by": "0"}]` |
| bez płatnych | `{"if": "toll != NO", "multiply_by": "0"}` |
| bez dróg gruntowych | `{"if": "road_class == TRACK", "multiply_by": "0"}` |

Obie reguły ciężarówki razem dały 60,1 km / 55 min: trasa omija odcinki z ograniczeniem tonażu. Weryfikacja, że
reguła zadziałała: `details.road_class` w odpowiedzi nie może zawierać `motorway` po wykluczeniu autostrad (w
odpowiedzi zwykłej było 228 punktów geometrii na `motorway`). Wartości `details` to przedziały indeksów punktów
geometrii, nie metry.

### 6.4. Trasy alternatywne

```bash
curl -s "$B/route?point=50.6668,17.9236&point=50.4741,17.3328&profile=car&ch.disable=true\
&algorithm=alternative_route&alternative_route.max_paths=3"
```

Wynik: 58,3 km / 51,6 min; 56,5 km / 58,8 min; 55,7 km / 60,5 min. Alternatywy przydają się, gdy klient pyta
„a jak bez centrum”: pokaż czas i dystans każdej.

### 6.5. Izochrony i drzewo czasów dojazdu

```bash
curl -s "$B/isochrone?point=50.6668,17.9236&profile=car&time_limit=900&buckets=3"
curl -s "$B/spt?point=50.6668,17.9236&profile=car&time_limit=120&columns=longitude,latitude,time,distance"
```

Pierwsze polecenie zwraca GeoJSON z trzema wielokątami (zasięg 5, 10 i 15 minut; 915, 1665 i 2039 wierzchołków,
376 ms), drugie CSV z drzewem czasów. Wynik izochrony nadaje się wprost do mapy (`tippecanoe`, QGIS) jako „strefa
dostaw 15 min”. `distance_limit=5000` zamiast czasu daje zasięg w metrach.

### 6.6. Dopasowanie śladu GPS

```bash
curl -s -X POST -H 'Content-Type: application/gpx+xml' \
  "$B/match?profile=car&gps_accuracy=20&points_encoded=false" --data-binary @slad.gpx \
  | jq '{km:(.paths[0].distance/1000), surowy_km:(.map_matching.original_distance/1000)}'
```

Wynik: ślad 155 punktów z szumem około 10 m dał 58,6 km po drogach wobec 57,9 km surowej łamanej. Parametr
`gps_accuracy` ustaw na realny błąd odbiornika (telefon 10–30 m). Za mały daje objazdy po bocznych drogach, za
duży skróty przez równoległą drogę. Ślad bez znaczników `<time>` też przeszedł (58,6 km).

### 6.7. Macierz odległości bez /matrix

Macierz powstaje z serii zapytań `/route`. Pary punktów buduje `scripts/pary-punktow.py`.

```bash
python3 "$SKILL_DIR/scripts/pary-punktow.py" punkty.csv > pary.csv
while IFS=, read ida idb lata lona latb lonb; do
  curl -s "$B/route?point=$lata,$lona&point=$latb,$lonb&profile=car&instructions=false&calc_points=false" \
    | jq -r --arg a "$ida" --arg b "$idb" '[$a,$b,.paths[0].distance,.paths[0].time] | @csv'
done < pary.csv > macierz.csv
```

Przy CH to około 5 ms na trasę, więc 100 na 100 par zajmuje około minuty. Puste `paths` oznacza brak połączenia:
zapisz to jawnie, nie jako 0.

### 6.8. Jak czytać odpowiedź /route

| Pole | Znaczenie |
|---|---|
| `paths[0].distance` | dystans trasy w metrach |
| `paths[0].time` | czas przejazdu w milisekundach (dzielone przez 60000 daje minuty) |
| `paths[0].snapped_waypoints` | punkty po przyciągnięciu do grafu; porównaj z wejściowymi |
| `paths[0].instructions[].text` | instrukcja po polsku przy `locale=pl` |
| `paths[0].instructions[].distance` | długość odcinka instrukcji w metrach |
| `paths[0].details` | szczegóły wzdłuż trasy (`road_class`, `toll`) jako przedziały indeksów punktów |
| `info.copyrights` | atrybucja danych do pokazania użytkownikowi |
| `map_matching.original_distance` | dystans surowego śladu dla `/match` w metrach |

### 6.9. Pytania, które padają najczęściej

**Dlaczego czas jest krótszy niż w nawigacji telefonu?**
GraphHopper liczy przejazd swobodny, bez korków i świateł. Podaj klientowi czas jako „około, bez ruchu” albo z
narzutem 10–30% w miastach.

**Dlaczego trasa zaczyna się daleko od adresu?**
Punkt został przyciągnięty do najbliższej drogi dostępnej dla profilu. Sprawdź `snapped_waypoints` i popraw
współrzędne z geokodera.

**Czy mogę policzyć macierz 100 na 100?**
Tak, serią zapytań `/route` (sekcja 6.7). Przy CH to około minuty.

**Jak wykluczyć autostrady albo płatne odcinki?**
Modelem własnym (`scripts/model-wlasny.py`) z wyłączonym CH.

**Czy serwer może działać stale?**
Nie na tym serwerze. Instancja działa per projekt i jest zatrzymywana po pracy; stałe wdrożenie to osobna decyzja.

**Co robić, gdy punkt leży poza obszarem danych?**
Powiększyć wycinek `.osm.pbf`. Przesunięcie punktu zafałszuje wynik.

**Czy wynik można pokazać klientowi na mapie?**
Tak, z atrybucją „© OpenStreetMap contributors” (sekcja 12).

## 7. Wydajność

| Tryb | Czas jednej trasy Opole do Nysy |
|---|---|
| CH (speed mode) | 5 ms |
| LM (hybrid) | 7 ms |
| elastyczny (`ch.disable=true&lm.disable=true`) | 19 ms |

Import województwa opolskiego (54,5 MB danych) z grafem car, foot i bike oraz CH i LM dla car trwał 14 s i dał
graf 55 MB. Izochrona 15 minut z trzema pasmami: 376 ms. Pełna Polska (około 1,9 GB) daje graf około 3 GB i
wymaga `GH_JAVA_OPTS=-Xmx8g`. Serię 100 na 100 par przy CH policzysz w około minutę.

## 8. Przepisy

Przepisy uruchamiane nie budują grafu ani nie uruchamiają serwera. Sprawdzają konfigurację, narzędzia kontrolne
i generowanie treści zapytań. Zapytania do działającego serwera są w sekcji 6.

**Przepis 1. Test działania programu**

```bash przepis
graphhopper --help >/dev/null 2>&1 && echo dziala
# oczekiwane: dziala
```

**Przepis 2. Współczynnik objazdu: trasa Opole do Nysy**

```bash przepis
python3 $SKILL_DIR/scripts/kontrola-trasy.py objazd 50.6668 17.9236 50.4741 17.3328 58.3
# oczekiwane: wspolczynnik=1.24
# oczekiwane: ocena=OK
```

Linia prosta wynosi około 46,9 km, a trasa 58,3 km, więc współczynnik 1,24 mieści się w typowym zakresie
1,15–1,45 dla dróg regionalnych.

**Przepis 3. Zbyt duży współczynnik objazdu sygnalizuje zły punkt**

```bash przepis
python3 $SKILL_DIR/scripts/kontrola-trasy.py objazd 50.6668 17.9236 50.4741 17.3328 120
# oczekiwane: ocena=PODEJRZANY
```

Dystans 120 km przy linii prostej 46,9 km daje współczynnik 2,56. Tak wysoka wartość wskazuje punkt po złej
stronie rzeki albo brak połączenia w wycinku danych.

**Przepis 4. Kontrola przyciągnięcia punktu do grafu**

```bash przepis
python3 $SKILL_DIR/scripts/kontrola-trasy.py snap 50.7 18.0 50.71 18.0
# oczekiwane: odleglosc_m=1112
# oczekiwane: ocena=PODEJRZANY
```

Przesunięcie o 0,01 stopnia szerokości to około 1112 m. Próg podejrzenia to 200 m.

**Przepis 5. Zapytanie z modelem własnym: bez autostrad**

```bash przepis
python3 $SKILL_DIR/scripts/model-wlasny.py --od 50.8615,17.4705 --do 50.4920,18.0230 --bez-autostrad > zapytanie.json
python3 -c "import json; d=json.load(open('zapytanie.json')); print(d['custom_model']['priority'][0]['if'], d['points'][0])"
# oczekiwane: road_class == MOTORWAY
# oczekiwane: [17.4705, 50.8615]
```

Skrypt zapisuje punkty w kolejności `[lon, lat]`, tak jak wymaga treść POST, i wyłącza tryb CH, którego modele
własne nie wspierają. Zapytanie wysyłasz poleceniem `curl -X POST -H 'Content-Type: application/json' "$B/route" -d @zapytanie.json`.

**Przepis 6. Pary punktów do macierzy odległości**

```bash przepis
printf '%s\n' 'opole,50.6668,17.9236' 'nysa,50.4741,17.3328' 'brzeg,50.8615,17.4705' > punkty.csv
python3 $SKILL_DIR/scripts/pary-punktow.py punkty.csv > pary.csv
wc -l < pary.csv
# oczekiwane: 6
```

Trzy punkty dają sześć uporządkowanych par. Na standardowy błąd skrypt wypisuje `pary=6`.

**Przepis 7. Konfiguracja z szablonu**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-konfiguracje.sh opolskie.osm.pbf 25130 25131 graf
grep -o "port: 25130" config.yml
grep -c "bind_host: 127.0.0.1" config.yml
# oczekiwane: port: 25130
# oczekiwane: 2
```

Oba złącza (aplikacji i administracyjne) słuchają tylko na 127.0.0.1.

**Przepis 8. Porty z zakresu usług serwera są odrzucane**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-konfiguracje.sh opolskie.osm.pbf 8989 8990 2>&1 || echo odrzucono
# oczekiwane: odrzucono
```

Domyślne porty 8989 i 8990 wymienia rejestr programu jako zajęte. Używaj portów powyżej 20000.

**Przepis 9. Budowa grafu**

```bash przepis-bez-uruchomienia
# powód: wymaga pliku opolskie.osm.pbf z Geofabrik (sieć), pamięci i kilkunastu sekund pracy Javy
cd projekt
GH_JAVA_OPTS=-Xmx3g nice -n 19 ionice -c3 timeout 1200 graphhopper import config.yml > import.log 2>&1
```

Import województwa opolskiego z CH i LM dla `car` trwał 14 s (sprawdzone 2 października 2026).

**Przepis 10. Serwer i trasa**

```bash przepis-bez-uruchomienia
# powód: wymaga zbudowanego grafu i uruchomionego serwera na wolnym porcie
GH_JAVA_OPTS=-Xmx2g nohup graphhopper server config.yml > serwer.log 2>&1 &
until curl -sf http://127.0.0.1:25131/healthcheck >/dev/null; do sleep 1; done
curl -s "http://127.0.0.1:25130/route?point=50.6668,17.9236&point=50.4741,17.3328&profile=car&locale=pl&points_encoded=false" | jq '.paths[0].distance'
```

W próbie: 362 m z instrukcją „Kontynuuj na Floriańska” na wycinku Krakowa oraz 58,3 km / 51,6 min dla Opole do
Nysy na grafie województwa opolskiego.

## 9. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| trasa startuje kilometr od adresu | punkt przyciągnięty do odległej drogi (jezioro, pole, teren zamknięty) | `snapped_waypoints`, `/nearest`; popraw współrzędne z geokodera |
| objazd ×2 i więcej | punkt po złej stronie rzeki lub autostrady, zła droga dojazdowa | sprawdź snap, użyj `point_hint=<nazwa ulicy>` |
| `out of bounds` | punkt poza wycinkiem `.osm.pbf` | większy wycinek, nie przesuwaj punktu |
| `Cannot find CH/LM preparation` | profil bez przygotowania | `ch.disable=true&lm.disable=true` albo dodaj profil do `profiles_ch` |
| model własny „nie działa” | włączony CH | `ch.disable=true`; sprawdź `details.road_class` |
| trasa w złym miejscu świata | pomylona kolejność `lat,lon` i `[lon,lat]` | jeden format w całym projekcie |
| `Missing 'import.osm.ignored_highways'` | brak pola w konfiguracji | `import.osm.ignored_highways: proposed,construction` |
| `Encoded values missing` | niepełna lista `encoded_values` | wklej listę z komunikatu |
| serwer odmawia startu po zmianie profili | niezgodny graf | usuń katalog `graph.location` i zbuduj graf od nowa |
| `/matrix` zwraca 404 | otwarty GraphHopper nie ma tego punktu | seria `/route` (`scripts/pary-punktow.py`) |

Domyślne porty 8989 i 8990 zajmują inne usługi: w `config.yml` ustaw `bind_host: 127.0.0.1` i wolne porty
powyżej 20000, a po pracy zatrzymaj proces.

Czego nie robić:

- nie uruchamiaj serwera na stałe ani na domyślnych portach 8989 i 8990;
- nie zatrzymuj procesów poleceniem `pkill`, tylko po PID odczytanym z `ss`;
- nie podawaj klientowi czasu przejazdu swobodnego jako gwarantowanego;
- nie przesuwaj punktu poza wycinek danych, tylko powiększ wycinek;
- nie mieszaj kolejności `lat,lon` w GET i `[lon,lat]` w POST;
- nie pokazuj map z danymi OSM bez atrybucji.

## 10. Weryfikacja wyniku

1. Współczynnik objazdu każdej trasy: `kontrola-trasy.py objazd`; poza zakresem 1,0–2,0 sprawdź punkty.
2. Odległość `snapped_waypoints` od punktów wejściowych: `kontrola-trasy.py snap`; powyżej 200 m popraw punkt.
3. Kierunek współrzędnych: trasa leży w obszarze danych, nie na innym kontynencie.
4. Przy modelu własnym: `details.road_class` nie zawiera wykluczonej klasy.
5. Czasy: opisz jako przejazd swobodny; dla klienta dodaj narzut uzasadniony ruchem.
6. Brak połączenia (puste `paths`): zapisz jawnie, nie jako zero.
7. Atrybucja danych: każda mapa lub lista tras pokazywana użytkownikom niesie „© OpenStreetMap contributors”
   (GraphHopper zwraca ją w `info.copyrights`).

## 11. Łączenie z innymi programami

- `osmium` (skill `geoprzestrzenne-dane-i-kafelki`): wycinki `extract -b` lub `-p wielokat.geojson` i filtrowanie
  tagów przed importem.
- `photon`: adresy klienta na współrzędne; wynik geokodowania waliduj przed trasowaniem.
- `duckdb`: tabela adresów, zestawienia wyników i haversine jako kontrola współczynnika objazdu.
- `tippecanoe`, `pmtiles`, `qgis_process`: izochrony i trasy jako warstwy mapy.
- `jq`: wyciąganie pól z odpowiedzi; `ogr2ogr`: konwersja GeoJSON do GPKG lub Shapefile dla klienta.

## 12. Licencja programu

GraphHopper i jego zależności: Apache-2.0. Dane OpenStreetMap: ODbL 1.0, co wymaga uznania autorstwa
„© OpenStreetMap contributors” przy pokazywaniu map, tras i list wyników. Udostępnienie samej bazy pochodnej
(na przykład tabeli wszystkich wyników jako zbioru danych) podlega share-alike. Zaznacz to klientowi.

## 13. Pliki paczki

- `references/dane-i-konfiguracja.md` — sięgnij przy wyborze obszaru i źródła danych, szacowaniu kosztu importu, pisaniu `config.yml`, wyborze trybu CH lub LM oraz przy błędach startu serwera.
- `assets/config.yml` — szablon konfiguracji dla car, foot i bike; użyj go przez `przygotuj-konfiguracje.sh`.
- `scripts/przygotuj-konfiguracje.sh` — zapisuje `config.yml` z szablonu i pilnuje portów powyżej 20000.
- `scripts/kontrola-trasy.py` — liczy współczynnik objazdu i odległość przyciągnięcia punktu; użyj po każdym zestawie tras.
- `scripts/model-wlasny.py` — buduje treść zapytania POST z modelem własnym.
- `scripts/pary-punktow.py` — buduje listę par punktów do macierzy odległości z serii zapytań.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `graphhopper` · danaco-id-0138 · plik `SKILL.md`
