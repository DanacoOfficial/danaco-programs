---
name: planetiler
description: "planetiler 0.10.2 buduje kafelki wektorowe PMTiles i MBTiles wprost z pliku .osm.pbf według własnego schematu YAML (generate-custom) albo profilu OpenMapTiles: własne mapy na strony bez Google Maps i Mapbox, warstwy budynków i dróg z atrybutami, zakresy powiększenia, atrybucja OSM w metadanych. Sięgaj po ten skill przy zleceniach: zrób własną mapę na stronę, zbuduj kafelki wektorowe regionu, kafelki z danych OSM bez dostawcy map, napraw błąd Nodes must be sorted ascending by ID, popraw niespójny minzoom archiwum. Dane źródłowe w GeoJSON to tippecanoe, wycinanie regionu z gotowego archiwum to pmtiles extract, przygotowanie danych OSM to osmium."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program planetiler: Apache-2.0; dane OpenStreetMap: ODbL"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0189
  program: planetiler
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.10.2"
---

# planetiler

Skill programu `planetiler`: kafelki wektorowe wprost z danych OpenStreetMap. Ten plik jest rdzeniem i mapą
paczki; szczegóły tematyczne leżą w plikach `references/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `planetiler`

`planetiler` 0.10.2 czyta plik `.osm.pbf` i zapisuje kafelki wektorowe w archiwum PMTiles albo MBTiles.
Układ warstw opisuje własny schemat YAML (podpolecenie `generate-custom`) albo wbudowany profil OpenMapTiles.
Wynik wyświetla biblioteka kliencka po stronie przeglądarki (na przykład MapLibre GL JS), bez dostawcy
zewnętrznego.

Co robi `planetiler`:

- buduje kafelki wektorowe z `.osm.pbf` w sekundach dla małych regionów,
- pozwala zdefiniować warstwy, geometrie, warunki i atrybuty w schemacie YAML,
- zapisuje atrybucję OSM w metadanych archiwum,
- wybiera format wyjścia z rozszerzenia (`.pmtiles`, `.mbtiles`).

Czego `planetiler` nie robi:

- nie czyta GeoJSON (do tego `tippecanoe`),
- nie wycina regionu z gotowego archiwum (do tego `pmtiles extract`),
- nie filtruje ani nie sortuje danych OSM (do tego `osmium`),
- nie renderuje kafelków rastrowych.

## 2. Kiedy użyć `planetiler`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| własna mapa na stronę, kafelki wektorowe regionu | `planetiler` |
| mapa bez Google Maps | `planetiler` |
| źródłem jest GeoJSON | `tippecanoe` |
| wycięcie regionu z gotowego archiwum | `pmtiles extract` |
| sprawdzenie spójności archiwum | `pmtiles verify` |
| filtr tagów, wycinek obwiednią, sortowanie PBF | `osmium` |
| wyznaczanie tras | `graphhopper` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `planetiler` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/planetiler` |
| jar | `/danaco-nexus/danaco-programs/kod/planetiler/program/planetiler.jar` |
| wersja | 0.10.2 |
| Java | JDK 21 serwera (`$DANACO_JAVA_HOME`) |
| pamięć | `PLANETILER_JAVA_OPTS`, domyślnie `-Xmx4g` |
| dziedzina w rejestrze | dane |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `planetiler --help` |
| powiązane programy | `tippecanoe`, `pmtiles`, `osmium` |

Gdzie działa:

- na `danaco-nexus` polecenie `planetiler` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Składnia

```bash
planetiler generate-custom --schema=schemat.yml --osm-path=plik.osm.pbf --output=mapa.pmtiles \
  --download=false --area=nazwa --minzoom=N --force
```

### Argumenty istotne w praktyce

| Argument | Znaczenie |
|---|---|
| `generate-custom --schema=plik.yml` | kafelki według własnego schematu YAML |
| `--osm-path=plik.osm.pbf` | lokalny plik źródłowy |
| `--download=false` | nie pobieraj; wymagane razem z `--osm-path` w piaskownicy |
| `--area=nazwa` | etykieta obszaru |
| `--output=plik` | plik wynikowy; `.pmtiles` albo `.mbtiles` |
| `--minzoom=N`, `--maxzoom=N` | globalny zakres powiększenia archiwum |
| `--threads=N` | liczba wątków |
| `--force` | nadpisz istniejący wynik |
| `--tmpdir=katalog` | katalog tymczasowy |

Format schematu YAML: `references/schemat-yaml.md`. Uruchamianie, pamięć, pułapki:
`references/uruchamianie-i-pulapki.md`.

## 5. Zasady działania

1. Plik `.osm.pbf` musi być posortowany po identyfikatorach węzłów. Inaczej błąd „Nodes must be sorted
   ascending by ID”; naprawa: `osmium sort`.
2. `--minzoom` musi być równy najniższemu `min_zoom` w schemacie. `planetiler` domyślnie deklaruje `minzoom=0`,
   więc archiwum bez tej opcji nie przejdzie `pmtiles verify`.
3. Zawsze `--osm-path` razem z `--download=false`. Pobieranie przez Javę nie korzysta z pośrednika piaskownicy;
   ekstrakt pobierz `curl`.
4. Uruchamiaj z katalogu projektu (powstaje `data/tmp`), nie z katalogu domowego.
5. Najpierw zmniejsz dane `osmium extract` i `osmium tags-filter`, dopiero potem buduj kafelki.
6. Po każdej budowie `pmtiles verify`.
7. Wpisz `attribution` w schemacie: dane OSM wymagają atrybucji.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Plik
`assets/maly.osm` zawiera budynek `Dom`, ulicę i kawiarnię; `osmium cat` zamienia go na `.osm.pbf`.

### Przepis 1: test działania

```bash przepis
planetiler --help > /dev/null 2>&1 && echo dziala
# oczekiwane: dziala
```

### Przepis 2: kafelki jednej warstwy z lokalnego pliku

```bash przepis
cp $SKILL_DIR/assets/maly.osm $SKILL_DIR/assets/schemat-budynki.yml .
osmium cat maly.osm -o maly.osm.pbf
planetiler generate-custom --schema=schemat-budynki.yml --osm-path=maly.osm.pbf \
  --output=budynki.pmtiles --download=false --area=maly --threads=2 --minzoom=12 --force > planetiler.log 2>&1
test -s budynki.pmtiles && echo kafelki-utworzone
# limit: 300
# oczekiwane: kafelki-utworzone
```

### Przepis 3: archiwum spójne po ustawieniu minzoom

```bash przepis
cp $SKILL_DIR/assets/maly.osm $SKILL_DIR/assets/schemat-budynki.yml .
osmium cat maly.osm -o maly.osm.pbf
planetiler generate-custom --schema=schemat-budynki.yml --osm-path=maly.osm.pbf \
  --output=budynki.pmtiles --download=false --area=maly --threads=2 --minzoom=12 --force > planetiler.log 2>&1
pmtiles verify budynki.pmtiles && echo archiwum-spojne
# limit: 300
# oczekiwane: archiwum-spojne
```

### Przepis 4: dwie warstwy z osobnym min_zoom

```bash przepis
cp $SKILL_DIR/assets/maly.osm $SKILL_DIR/assets/schemat-budynki-drogi.yml .
osmium cat maly.osm -o maly.osm.pbf
planetiler generate-custom --schema=schemat-budynki-drogi.yml --osm-path=maly.osm.pbf \
  --output=dwie.pmtiles --download=false --area=maly --threads=2 --minzoom=8 --force > planetiler.log 2>&1
pmtiles show dwie.pmtiles --tilejson 2>/dev/null
# limit: 300
# oczekiwane: vector_layers
# oczekiwane: budynki
# oczekiwane: drogi
```

Metadane TileJSON zawierają warstwy `budynki` i `drogi` z polami według schematu oraz atrybucję.

### Przepis 5: pułapka minzoom bez opcji

```bash przepis
cp $SKILL_DIR/assets/maly.osm $SKILL_DIR/assets/schemat-budynki-drogi.yml .
osmium cat maly.osm -o maly.osm.pbf
planetiler generate-custom --schema=schemat-budynki-drogi.yml --osm-path=maly.osm.pbf \
  --output=bez-minzoom.pmtiles --download=false --area=maly --threads=2 --force > planetiler.log 2>&1
pmtiles verify bez-minzoom.pmtiles 2>&1 | grep -o 'MinZoom=0 does not match min tile z 8'
# limit: 300
# oczekiwane: MinZoom=0 does not match min tile z 8
```

### Przepis 6: plik nieposortowany i jego naprawa

```bash przepis
cat > nieposortowany.osm <<'EOF'
<?xml version='1.0' encoding='UTF-8'?>
<osm version="0.6" generator="danaco-skill">
  <node id="2" version="1" timestamp="2026-01-01T00:00:00Z" uid="1" user="d" changeset="1" lat="43.7300" lon="7.4210"/>
  <node id="1" version="1" timestamp="2026-01-01T00:00:00Z" uid="1" user="d" changeset="1" lat="43.7300" lon="7.4200"/>
</osm>
EOF
cp $SKILL_DIR/assets/schemat-budynki.yml .
osmium cat nieposortowany.osm -o nieposortowany.osm.pbf
planetiler generate-custom --schema=schemat-budynki.yml --osm-path=nieposortowany.osm.pbf \
  --output=x.pmtiles --download=false --threads=2 --force 2>&1 | grep -o 'Nodes must be sorted ascending by ID'
osmium sort nieposortowany.osm -o posortowany.osm.pbf
test -s posortowany.osm.pbf && echo po-sortowaniu
# limit: 300
# oczekiwane: Nodes must be sorted ascending by ID
# oczekiwane: po-sortowaniu
```

### Przepis 7: kafelki w formacie MBTiles

```bash przepis
cp $SKILL_DIR/assets/maly.osm $SKILL_DIR/assets/schemat-budynki.yml .
osmium cat maly.osm -o maly.osm.pbf
planetiler generate-custom --schema=schemat-budynki.yml --osm-path=maly.osm.pbf \
  --output=budynki.mbtiles --download=false --area=maly --threads=2 --minzoom=12 --force > planetiler.log 2>&1
test -s budynki.mbtiles && echo mbtiles-utworzone
# limit: 300
# oczekiwane: mbtiles-utworzone
```

### Przepis 8: pobieranie danych przez planetiler

```bash przepis-bez-uruchomienia
# powód: wymaga sieci; klient HTTP Javy nie korzysta z pośrednika piaskownicy, więc ekstrakt pobiera się curl
planetiler generate-custom --schema=schemat-budynki.yml --area=monaco --output=monaco.pmtiles --download=true
```

## 7. Potok

```text
osmium tags-filter / extract     zmniejsz dane
osmium sort                      jeśli plik nieposortowany
planetiler generate-custom ...   kafelki z --minzoom zgodnym ze schematem
pmtiles verify kafelki.pmtiles   bramka jakości
pmtiles show kafelki.pmtiles --tilejson   metadane, atrybucja
```

Gałąź `planetiler` wprost z PBF i gałąź `osmium export` oraz `tippecanoe` z GeoJSON to alternatywy:
`planetiler` wybierasz przy schemacie wielowarstwowym z atrybutami, gdy źródłem jest wyłącznie OSM.

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Nodes must be sorted ascending by ID” | plik nieposortowany | `osmium sort` |
| `pmtiles verify`: „MinZoom=0 does not match min tile z N” | brak `--minzoom` | `--minzoom=N` zgodne ze schematem |
| próba pobierania i błąd sieci | brak `--download=false` | `--osm-path` z `--download=false` |
| `data/tmp` w katalogu domowym | uruchomienie z `~` | uruchom z katalogu projektu albo `--tmpdir` |
| za mało pamięci na dużym pliku | domyślne 4 GB | `PLANETILER_JAVA_OPTS=-Xmx8g` |
| wszystkie rdzenie zajęte | domyślna liczba wątków | `--threads=N` |
| wynik nie nadpisany | brak `--force` | `--force` |
| profil OpenMapTiles pobiera dodatkowe źródła | brak `--download=false` | `--download=false` |
| długi dziennik ucina się | w piaskownicy wraca 6000 znaków | przekieruj do pliku |
| brak atrybucji w kafelkach | brak `attribution` w schemacie | dopisz pole |

## 9. Weryfikacja wyniku

1. `planetiler --help` kończy się bez błędu.
2. Plik wynikowy niepusty: `test -s wynik.pmtiles`.
3. `pmtiles verify wynik.pmtiles` kończy się kodem 0.
4. `pmtiles show wynik.pmtiles --tilejson`: warstwy, pola, zakresy powiększenia i atrybucja zgodne ze
   schematem.
5. Liczba obiektów w źródle zgodna z oczekiwaną (`osmium fileinfo -e`).

## 10. Scenariusze zleceń

### Scenariusz A: własna mapa budynków i dróg regionu

1. Pobierz wycinek `.osm.pbf` (`curl -I`, potem `curl -L -o`).
2. Zmniejsz dane: `osmium extract -b ...`, ewentualnie `osmium sort`.
3. Skopiuj `assets/schemat-budynki-drogi.yml`, dostosuj warstwy.
4. Zbuduj z `--minzoom` zgodnym z najniższym `min_zoom`.
5. `pmtiles verify`, potem `pmtiles show --tilejson`.

### Scenariusz B: mapa jednej warstwy

1. Skopiuj `assets/schemat-budynki.yml`, zmień tag w `include_when`.
2. Zbuduj z `--minzoom` równym `min_zoom` warstwy.

### Scenariusz C: plik odrzucany

1. Błąd „Nodes must be sorted ascending by ID”.
2. `osmium sort wejscie.osm.pbf -o posortowany.osm.pbf`.
3. Ponów budowę.

### Scenariusz D: archiwum niespójne

1. `pmtiles verify` zgłasza `MinZoom=0 does not match min tile z N`.
2. Zbuduj ponownie z `--minzoom=N`.
3. Zweryfikuj ponownie.

## 11. Lista kontrolna

Przed budową:

- [ ] plik posortowany po identyfikatorach węzłów,
- [ ] `--osm-path` razem z `--download=false`,
- [ ] `--minzoom` równy najniższemu `min_zoom` schematu,
- [ ] `attribution` w schemacie,
- [ ] uruchomienie z katalogu projektu,
- [ ] dziennik przekierowany do pliku.

Po budowie:

- [ ] `pmtiles verify` zwraca 0,
- [ ] `pmtiles show --tilejson` pokazuje oczekiwane warstwy,
- [ ] atrybucja OSM w metadanych,
- [ ] pliki tymczasowe `data/tmp` usunięte.

## 12. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| kafelek wektorowy | fragment mapy z geometrią i atrybutami zamiast obrazu |
| PMTiles | archiwum kafelków w jednym pliku |
| MBTiles | archiwum kafelków w bazie SQLite |
| schemat | plik YAML z układem warstw |
| warstwa | zbiór obiektów jednego rodzaju w kafelku |
| `min_zoom` | najniższe powiększenie, od którego cecha trafia do kafelków |
| TileJSON | dokument z metadanymi kafelków |
| OpenMapTiles | wbudowany profil schematu |
| ODbL | licencja danych OSM |

## 13. Mapa: cel i argument

| Cel | Argument |
|---|---|
| własny schemat | `generate-custom --schema=plik.yml` |
| lokalne dane | `--osm-path=plik.osm.pbf --download=false` |
| plik PMTiles | `--output=wynik.pmtiles` |
| plik MBTiles | `--output=wynik.mbtiles` |
| zakres powiększenia | `--minzoom=N --maxzoom=M` |
| nadpisanie wyniku | `--force` |
| ograniczenie wątków | `--threads=N` |
| więcej pamięci | `PLANETILER_JAVA_OPTS=-Xmx8g` |
| katalog tymczasowy | `--tmpdir=katalog` |
| etykieta obszaru | `--area=nazwa` |

## 14. Pomiary

Sprawdzone 02.10.2026 na wycinku Monako (691 393 B):

| Przypadek | Wynik |
|---|---|
| schemat jednowarstwowy, cały plik | zakończony kodem 0, wynik 111 704 B |
| schemat dwuwarstwowy, cały plik | około 1,9 s, wynik 276 248 B |
| schemat jednowarstwowy na wycinku bbox z `osmium extract` | około 1,3 s, wynik 58 910 B |
| `pmtiles verify` bez `--minzoom` | kod 1, MinZoom=0 nie zgadza się z z8 |
| `pmtiles verify` z `--minzoom=8` | kod 0 |

Przykład z rejestru: `planetiler generate-custom` ze schematem warstwy dróg na posortowanym pliku dał
archiwum z 8 kafelkami i powiększeniem do 14.

## 15. Czego nie robić

- Nie uruchamiaj `planetiler` z katalogu domowego.
- Nie pomijaj `pmtiles verify` po budowie.
- Nie zostawiaj domyślnego `--minzoom` przy schemacie z wyższym `min_zoom`.
- Nie polegaj na pobieraniu danych przez Javę w piaskownicy.
- Nie publikuj kafelków bez atrybucji OSM.
- Nie wypisuj dziennika `planetiler` na ekran w piaskownicy.

## 16. Łączenie z innymi programami

- `osmium`: przygotowanie danych (filtr, wycinek, sortowanie).
- `pmtiles`: weryfikacja, metadane, wycinanie regionu i serwer lokalny.
- `tippecanoe`: kafelki z GeoJSON, gdy źródłem nie jest OSM.
- `graphhopper`: trasowanie na tych samych danych.
- `ogr2ogr`: konwersje wyeksportowanych warstw.

## 17. Wzorce wywołań

Schemat jednowarstwowy, mały region:

```bash
planetiler generate-custom --schema=schemat-budynki.yml --osm-path=region.osm.pbf \
  --output=budynki.pmtiles --download=false --area=region --threads=4 --minzoom=12 --force > planetiler.log 2>&1
```

Schemat dwuwarstwowy:

```bash
planetiler generate-custom --schema=schemat-budynki-drogi.yml --osm-path=region.osm.pbf \
  --output=mapa.pmtiles --download=false --area=region --threads=4 --minzoom=8 --force > planetiler.log 2>&1
```

Format MBTiles dla starszego serwera kafelków:

```bash
planetiler generate-custom --schema=schemat.yml --osm-path=region.osm.pbf \
  --output=mapa.mbtiles --download=false --minzoom=8 --force > planetiler.log 2>&1
```

Większa sterta dla dużego pliku:

```bash
PLANETILER_JAVA_OPTS=-Xmx8g planetiler generate-custom --schema=schemat.yml --osm-path=kraj.osm.pbf \
  --output=kraj.pmtiles --download=false --minzoom=8 --force > planetiler.log 2>&1
```

Odczyt końca dziennika po budowie:

```bash
tail -n 20 planetiler.log
```

Weryfikacja wyniku:

```bash
pmtiles verify mapa.pmtiles && pmtiles show mapa.pmtiles --tilejson
```

Nazwy plików i wartości `--minzoom` dostosuj do zlecenia. Wartość `--minzoom` odczytaj z najniższego
`min_zoom` schematu.

## 18. Szablon notatki z budowy kafelków

Dla każdej budowy zapisz w tej samej kolejności:

1. Plik źródłowy, jego rozmiar i data ekstraktu.
2. Schemat (nazwa pliku) i najniższy `min_zoom`.
3. Pełne wywołanie `planetiler` z `--minzoom` i `--maxzoom`.
4. Czas budowy i rozmiar wyniku.
5. Wynik `pmtiles verify` (kod wyjścia).
6. Atrybucja zapisana w metadanych.

Zasady notatki:

- liczby podawaj z dziennika i poleceń kontrolnych, nie z pamięci,
- wywołanie zapisz dosłownie, żeby budowę dało się powtórzyć,
- dziennik `planetiler.log` trzymaj obok wyniku i usuń po zakończeniu zadania.

## 19. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| dane źródłowe w GeoJSON | `tippecanoe` |
| potrzebny wycinek z gotowego archiwum | `pmtiles extract` |
| mapa jednej warstwy | schemat jednowarstwowy |
| wiele warstw z atrybutami | schemat wielowarstwowy |
| plik z błędem sortowania | `osmium sort` |
| duży plik wejściowy | `osmium extract` i `osmium tags-filter` przed budową |
| niespójny `minzoom` | `--minzoom` z najniższym `min_zoom` schematu |
| starszy serwer kafelków | MBTiles zamiast PMTiles |
| mała pamięć lub współdzielony serwer | `--threads=N` i `PLANETILER_JAVA_OPTS` |

## 20. Licencja programu

`planetiler`: Apache License 2.0, bez ograniczeń użycia komercyjnego. Dane OpenStreetMap: Open Database
License (ODbL), wymagana atrybucja „© OpenStreetMap contributors” przy publikacji mapy zbudowanej z tych
danych; zapisuj ją w polu `attribution` schematu.

## 21. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/schemat-yaml.md` | gdy piszesz własny schemat warstw albo dobierasz tagi, zakresy powiększenia i atrybuty |
| `references/uruchamianie-i-pulapki.md` | gdy ustawiasz pamięć i wątki, `pmtiles verify` zgłasza niespójność albo plik jest odrzucany jako nieposortowany |
| `assets/maly.osm` | gdy potrzebujesz małego pliku OSM do próby (przepisy 2 do 7) |
| `assets/schemat-budynki.yml` | gdy potrzebujesz wzorca schematu jednowarstwowego |
| `assets/schemat-budynki-drogi.yml` | gdy potrzebujesz wzorca schematu dwuwarstwowego |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `planetiler` · danaco-id-0189 · plik `SKILL.md`
