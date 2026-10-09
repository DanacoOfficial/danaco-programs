---
name: photon
description: "Photon 1.3.0, geokoder na danych OpenStreetMap z wbudowanym OpenSearch, uruchamiany poleceniem photon: adres na współrzędne, współrzędne na adres, podpowiedzi z tolerancją literówek, filtry obszaru i typu obiektu, zapytania tekstowe i strukturalne. Indeks trzeba najpierw zaimportować ze zrzutu Nominatim poleceniem import, instancja działa per projekt i nie na stałe. Sięgaj po ten skill, gdy zlecenie brzmi: zamień listę adresów klienta na współrzędne, znajdź adres mimo literówki, podpowiadaj adres w formularzu, ustal adres dla współrzędnych, zgeokoduj wsadowo dane poufne bez wysyłania ich na zewnątrz. Trasy i czasy dojazdu liczy graphhopper, wycinki map osmium."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program photon: Apache-2.0; dane OpenStreetMap: ODbL 1.0"
compatibility: "danaco-nexus: uruchamianie po nazwie photon; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom; wymaga Javy i zaimportowanego indeksu"
metadata:
  danaco-id: danaco-id-0188
  program: photon
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.3.0"
---

# photon — geokodowanie na danych OpenStreetMap

## 1. Do czego służy i kiedy go użyć

`photon` 1.3.0 to geokoder napisany w Javie, z wbudowanym OpenSearch. Odpowiada na zapytania HTTP:

- adres na współrzędne (`/api` dla tekstu, `/structured` dla zapytań z kolumnami);
- współrzędne na adres (`/reverse`);
- podpowiedzi adresów z tolerancją literówek;
- filtry obszaru (`bbox`), preferencja położenia (`lat`, `lon`) i typu obiektu (`osm_tag`).

Użyj `photon`, gdy:

- trzeba uzyskać współrzędne dla listy adresów klienta (od dziesiątek adresów wzwyż);
- dane są poufne i nie mogą wyjść na publiczny Nominatim ani publiczny Photon;
- formularz ma podpowiadać adres;
- trzeba ustalić adres w miejscu o znanych współrzędnych;
- adresy mają literówki albo brak polskich znaków.

Photon nie czyta `.osm.pbf`. Importuje zrzut Nominatim w postaci `.jsonl.zst`. Na serwerze nie ma żadnego indeksu,
więc przed pierwszym zapytaniem trzeba go zbudować (`references/import-i-indeks.md`). Instancję uruchamia się per
projekt i zatrzymuje po pracy.

## 2. Kiedy innego programu

| Sytuacja | Program |
|---|---|
| kilka adresów jednorazowo, bez wymogu prywatności | publiczny Nominatim lub Photon (limity; dane wychodzą na zewnątrz) |
| trasa, czas dojazdu, instrukcje nawigacji | `graphhopper` |
| wycinanie obszarów z `.osm.pbf`, filtrowanie tagów | `osmium` |
| odległość w linii prostej | haversine w Pythonie albo `duckdb` |
| rysowanie mapy, kafelki | `qgis_process`, `tippecanoe`, `pmtiles` |
| tabela adresów klienta i zestawienia | `duckdb` |

## 3. Wiedza dziedzinowa: jakość geokodowania

Przykłady wyników pochodzą z prób z 2 października 2026 na indeksie województwa opolskiego.

### 3.1. Pierwszy wynik nie jest poprawny z definicji

Pierwszy wynik to najlepiej dopasowany tekstowo, a nie poprawny. Zapytanie `Opol Krakowska 15` (literówka w
mieście) zwróciło jako pierwszy Krakowską 15 w Namysłowie, a nie w Opolu. W geokodowaniu wsadowym każdy wynik
waliduj: miasto, kod pocztowy, typ i odległość od oczekiwanego obszaru.

### 3.2. Typ trafienia

Pole `type` w odpowiedzi opisuje, co znaleziono: `house` (obiekt z numerem), `street` (ulica) albo `city`
(miejscowość). Nieistniejący numer (`Krakowska 999`) zwrócił samą ulicę, czyli środek odcinka, a nie błąd. Do
dostaw liczy się tylko `house`; pozostałe typy to trafienia przybliżone, które oznaczasz w wyniku.

### 3.3. Zapytanie strukturalne a tekstowe

Gdy dane klienta mają kolumny, używaj zapytania strukturalnego: `/structured?city=…&street=…&housenumber=…`. Z
literówką `Opol` w mieście znalazło ono poprawną Krakowską 15 w Opolu, a zapytanie tekstowe pomyliło się na
Namysłów. Zapytanie tekstowe `/api?q=` nadaje się do pojedynczych adresów wpisywanych przez człowieka i do
podpowiedzi w formularzu.

### 3.4. Ograniczenie obszaru

Ograniczenie obszaru odcina homonimy: w Polsce są dziesiątki „Krakowskich 15”.

| Parametr | Zachowanie |
|---|---|
| `bbox=lon1,lat1,lon2,lat2` | twardy filtr: poza prostokątem brak wyników |
| `lat=…&lon=…` | preferencja odległości, nie filtr |
| `osm_tag=shop` | ogranicza do obiektów z danym tagiem |

### 3.5. Pokrycie danych

Dom bez numeru w OSM nie znajdzie się nigdy. Odsetek wyników typu `house` w geokodowaniu wsadowym jest główną
metryką jakości. Niski odsetek oznacza raczej luki w danych OSM albo błędy w danych wejściowych (pomieszane
kolumny, skrócone nazwy ulic) niż błąd Photona.

### 3.6. Porównanie jakości zapytań

| Zapytanie | Pierwszy wynik |
|---|---|
| `/api?q=Opole Krakowska 15` | Krakowska 15, Opole: poprawnie |
| `/api?q=Opol Krakowska 15` (literówka) | Krakowska 15, Namysłów: błędnie |
| `/structured?city=Opol&street=Krakowska&housenumber=15` | Krakowska 15, Opole: poprawnie |
| `/api?q=Krakowska 15` z `lat/lon` Nysy | Otmuchów (najbliższy), Grodków, Opole: preferencja odległości |
| `/api?q=Krakowska 99&bbox=…Opole` | brak wyników: `bbox` to twardy filtr |
| `/structured?…&housenumber=999` | sama ulica Krakowska, `type=street` |
| `/api?q=ul. Ozimska 10, 45-057 Opole` | Ozimska 10, Opole, `type=house` |
| `/api?q=Kedzierzyn Kozle` (bez diakrytyków) | Kędzierzyn-Koźle |

### 3.7. Walidacja wsadowa i flagi

Dla każdego adresu zapisz: zapytanie, pierwszy wynik, `type`, `city`, `postcode`, współrzędne i flagę:

- `OK`: `type=house`, miasto i kod zgodne z wejściem;
- `PRZYBLIZONY`: `type=street` albo `city` (brak numeru w OSM albo nieistniejący numer);
- `PODEJRZANY`: inne miasto niż w wejściu albo odległość od centroidu gminy z wejścia większa niż przyjęty próg;
- `BRAK`: pusta odpowiedź.

Klasyfikację na zapisanych odpowiedziach wykonuje `scripts/waliduj-geokodowanie.py`; sprawdza zgodność miasta i
kodu, ale nie liczy odległości, którą dopisz w razie potrzeby.

### 3.8. Metryki do raportu

- odsetek `OK` (trafienia dokładne);
- lista `PODEJRZANY` do ręcznego przejrzenia;
- liczba `PRZYBLIZONY` i `BRAK` z przyczyną (brak numeru w OSM, błąd w danych wejściowych).

Liczba z flagą `PODEJRZANY` po zmianie z `/api` na `/structured` powinna spaść. Jeśli nie, problem leży w danych
wejściowych. Lokalny Photon ma sens od dziesiątek adresów albo przy danych poufnych: dane klienta nie wychodzą
wtedy na zewnątrz, w przeciwieństwie do publicznego Nominatim lub Photona.

## 4. Instalacja, ścieżki i zmienne

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/photon` |
| uruchamia | `java ${PHOTON_JAVA_OPTS:--Xmx4g} -jar photon-1.3.0.jar` |
| wersja | 1.3.0 (z nazwy pliku JAR; `photon --version` nie istnieje) |
| pomoc | `photon -h` |
| zmienna pamięci | `PHOTON_JAVA_OPTS`, domyślnie sterta 4 GB |
| test działania | `photon -h 2>&1 \| grep -q geocoding` |
| domyślny adres serwera | 127.0.0.1:2322 |

Polecenie `photon --version` kończy się błędem `Expected a command`: wersję podaje tylko nazwa pliku JAR. Podkomendy
wypisuje `photon -h`: `import`, `update`, `update-init`, `dump-nominatim-db` i `serve`. Zapis kieruj do katalogu
projektu; `/danaco-nexus/danaco-programs` jest tylko do odczytu. Serwer uruchamiaj na wolnym porcie powyżej 20000 i zatrzymuj po
pracy.

## 5. Opcje poleceń

Import:

| Opcja | Znaczenie |
|---|---|
| `-import-file PLIK` | zrzut JSON Nominatim do zaimportowania |
| `-data-dir KATALOG` | katalog danych; domyślnie bieżący, więc zawsze podawaj jawnie |
| `-languages pl,en` | języki nazw w indeksie; bez `pl` polskie nazwy nie trafią do indeksu |
| `-j N` | liczba wątków importu |

Serwer:

| Opcja | Znaczenie |
|---|---|
| `-data-dir KATALOG` | katalog z indeksem (podkatalog `photon_data`) |
| `-listen-ip ADRES` | adres nasłuchu; używaj 127.0.0.1 |
| `-listen-port PORT` | port; na tym serwerze wolny, powyżej 20000 |

Parametry zapytań HTTP:

| Parametr | Znaczenie |
|---|---|
| `q` | tekst zapytania w `/api` |
| `city`, `street`, `housenumber` | pola zapytania `/structured` |
| `lon`, `lat` | w `/reverse` punkt; w `/api` preferencja położenia |
| `lang=pl` | język nazw w odpowiedzi |
| `limit` | liczba wyników |
| `bbox` | prostokąt `lon1,lat1,lon2,lat2` jako twardy filtr |
| `osm_tag` | filtr tagu, na przykład `shop` |
| `radius` | promień w kilometrach w `/reverse` |

## 6. Zapytania do działającego serwera

Przykłady są ilustracjami z wynikami sprawdzonymi 2 października 2026 na indeksie województwa opolskiego; nie są
przepisami uruchamianymi przez test, bo wymagają serwera z indeksem.

### 6.1. Zapytanie tekstowe

```bash
PHOTON_JAVA_OPTS=-Xmx2g nohup photon serve -data-dir ph -listen-ip 127.0.0.1 -listen-port 15120 > serve.log 2>&1 &
until curl -sf "http://127.0.0.1:15120/api?q=x&limit=1" >/dev/null; do sleep 1; done
curl -s "http://127.0.0.1:15120/api?q=ul.%20Ozimska%2010,%2045-057%20Opole&lang=pl&limit=2" \
  | jq -c '.features[] | [.properties.street, .properties.housenumber, .properties.city,
           .properties.postcode, .properties.type, .geometry.coordinates]'
```

Gotowość następuje po około 3 s. Pełny adres z prefiksem „ul.” i kodem dał `Ozimska 10, Opole, type=house` (obok
Galeria Muzeum Śląska Opolskiego pod tym samym adresem). `Opole` dało jako pierwsze `place=city`, potem granice
administracyjne. `Kedzierzyn Kozle` (bez znaków diakrytycznych i łącznika) dało `Kędzierzyn-Koźle`. Wydajność: 200
zapytań sekwencyjnie w 4,0 s, czyli około 20 ms na zapytanie.

### 6.2. Zapytanie strukturalne i ograniczenie obszaru

```bash
curl -s "http://127.0.0.1:15120/structured?city=Opole&street=Krakowska&housenumber=15&lang=pl"
curl -s "http://127.0.0.1:15120/api?q=Biedronka&osm_tag=shop&bbox=17.8,50.6,18.0,50.75&lang=pl&limit=5"
curl -s "http://127.0.0.1:15120/api?q=Krakowska%2015&lat=50.47&lon=17.33&lang=pl"
```

Pierwsze zapytanie to wsad z kolumnami, drugie szuka sklepów w prostokącie, trzecie preferuje wyniki blisko
punktu (to nie filtr). Tabela porównań jakości zapytań jest w sekcji 3.6.

### 6.3. Geokodowanie odwrotne

```bash
curl -s "http://127.0.0.1:15120/reverse?lon=17.9237&lat=50.6676&lang=pl&limit=2"
```

Wynik: najbliższe obiekty z adresem (Krakowska 8–10, Opole, 45-018). Punkt poza zaimportowanym obszarem zwraca
pustą `FeatureCollection`, a nie błąd. Parametr `radius` (w kilometrach) ogranicza promień.

### 6.4. Jak czytać odpowiedź

| Pole | Znaczenie |
|---|---|
| `features[].geometry.coordinates` | współrzędne w kolejności `[lon, lat]` |
| `features[].properties.type` | `house`, `street`, `city` i inne typy obiektów |
| `features[].properties.street`, `housenumber` | ulica i numer |
| `features[].properties.city`, `postcode` | miejscowość i kod pocztowy |
| puste `features` | brak wyniku: zapisz flagę `BRAK` |

## 7. Procedura pracy od zlecenia do wyniku

1. Ustal obszar adresów klienta (jedno lub kilka województw) i język nazw.
2. Pobierz zrzut Nominatim i ogranicz go do obszaru: `scripts/filtruj-zrzut.sh`.
3. Zaimportuj indeks: `photon import -import-file … -data-dir ph -languages pl,en -j 8`.
4. Uruchom serwer na wolnym porcie powyżej 20000, tylko na 127.0.0.1.
5. Zgeokoduj dane: dla danych z kolumnami użyj `/structured`, dla pojedynczych tekstów `/api`.
6. Zapisz odpowiedzi i sklasyfikuj je: `scripts/waliduj-geokodowanie.py`.
7. Przejrzyj listę `PODEJRZANY`, popraw dane wejściowe i powtórz zapytania.
8. Zatrzymaj serwer po PID i zapisz w raporcie: obszar, wersję zrzutu, odsetek `OK`, listę wyjątków.

## 8. Przepisy

Przepisy uruchamiane sprawdzają pomoc programu, komunikaty błędów i skrypty paczki. Nie budują indeksu i nie
uruchamiają serwera z danymi.

**Przepis 1. Test działania programu**

```bash przepis
photon -h 2>&1 | grep -q geocoding && echo dziala
# oczekiwane: dziala
```

**Przepis 2. Podkomendy na liście pomocy**

```bash przepis
photon -h 2>&1 | grep -o -E "import|serve" | sort -u
# oczekiwane: import
# oczekiwane: serve
```

**Przepis 3. Brak polecenia --version**

```bash przepis
photon --version 2>&1 | grep -o "Expected a command"
# opcja-spoza-pomocy: --version — opcja nie istnieje; przepis sprawdza komunikat błędu
# oczekiwane: Expected a command
```

Wersja programu wynika z nazwy pliku JAR (1.3.0), nie z polecenia.

**Przepis 4. Serwer bez indeksu kończy się wyjątkiem**

```bash przepis
mkdir pusty
timeout 150 photon serve -data-dir pusty -listen-port 25480 2>&1 | grep -o -m 1 "Exception"
# oczekiwane: Exception
# limit: 200
```

Na serwerze nie ma żadnego indeksu, więc `photon serve` bez wcześniejszego `photon import` kończy się wyjątkiem w
`Server.<init>`. Przepis nie otwiera portu nasłuchu na dłużej niż do chwili wyjątku.

**Przepis 5. Filtr zrzutu zachowuje wiersze nagłówkowe i wybrane województwo**

```bash przepis
printf '%s\n' '{"type":"NominatimDumpFile"}' '{"type":"CountryInfo"}' \
  '{"name":{"default":"Opole"},"state:pl":"województwo opolskie"}' \
  '{"name":{"default":"Kraków"},"state:pl":"województwo małopolskie"}' \
  '{"name":{"default":"Nysa"},"state:pl":"województwo opolskie"}' > zrzut.jsonl
bash $SKILL_DIR/scripts/filtruj-zrzut.sh "województwo opolskie" < zrzut.jsonl > opolskie.jsonl
wc -l < opolskie.jsonl
grep -c "Kraków" opolskie.jsonl || true
# oczekiwane: 4
# oczekiwane: 0
```

Dwa pierwsze wiersze (`NominatimDumpFile`, `CountryInfo`) muszą zostać na początku pliku, bo bez nich import się
nie uda. Z trzech wierszy danych zostają dwa z województwa opolskiego.

**Przepis 6. Walidacja wyniku geokodowania wsadowego**

```bash przepis
cat > wyniki.json <<'JSONEOF'
[
{"zapytanie":"Opole Krakowska 15","oczekiwane_miasto":"Opole","odpowiedz":{"features":[{"properties":{"type":"house","city":"Opole","postcode":"45-018"}}]}},
{"zapytanie":"Opol Krakowska 15","oczekiwane_miasto":"Opole","odpowiedz":{"features":[{"properties":{"type":"house","city":"Namysłów"}}]}},
{"zapytanie":"Krakowska 999 Opole","oczekiwane_miasto":"Opole","odpowiedz":{"features":[{"properties":{"type":"street","city":"Opole"}}]}},
{"zapytanie":"Nieistniejaca 1","odpowiedz":{"features":[]}}
]
JSONEOF
python3 $SKILL_DIR/scripts/waliduj-geokodowanie.py wyniki.json
# oczekiwane: odsetek_ok=25.0
# oczekiwane: PODEJRZANY
# oczekiwane: PRZYBLIZONY
# oczekiwane: BRAK
```

Przykład odtwarza wyniki z prób: literówka w mieście dała trafienie w Namysłowie (`PODEJRZANY`), nieistniejący
numer samą ulicę (`PRZYBLIZONY`), a nieistniejąca ulica pustą odpowiedź (`BRAK`). Odsetek trafień dokładnych to
jeden z czterech.

**Przepis 7. Walidacja kodu pocztowego**

```bash przepis
cat > kod.json <<'JSONEOF'
[
{"zapytanie":"Ozimska 10 Opole","oczekiwane_miasto":"Opole","oczekiwany_kod":"45-057","odpowiedz":{"features":[{"properties":{"type":"house","city":"Opole","postcode":"45-057"}}]}},
{"zapytanie":"Ozimska 10 Opole zly kod","oczekiwane_miasto":"Opole","oczekiwany_kod":"45-999","odpowiedz":{"features":[{"properties":{"type":"house","city":"Opole","postcode":"45-057"}}]}}
]
JSONEOF
python3 $SKILL_DIR/scripts/waliduj-geokodowanie.py kod.json
# oczekiwane: ok=1 przyblizony=0 podejrzany=1
```

**Przepis 8. Import indeksu dla województwa**

```bash przepis-bez-uruchomienia
# powód: wymaga pobrania zrzutu (sieć, około 850 MB strumienia), pamięci i kilkunastu sekund pracy Javy
curl -s https://download1.graphhopper.com/public/europe/poland/photon-dump-poland-1.0-latest.jsonl.zst \
  | nice -n 19 zstd -dc | nice -n 19 bash "$SKILL_DIR/scripts/filtruj-zrzut.sh" "województwo opolskie" > opolskie.jsonl
PHOTON_JAVA_OPTS=-Xmx4g nice -n 19 ionice -c3 timeout 1800 \
  photon import -import-file opolskie.jsonl -data-dir ph -languages pl,en -j 8 > import.log 2>&1
grep "Finished import" import.log
```

Wynik z 2 października 2026: `Finished import of 283179 photon documents`, indeks 94 MB.

**Przepis 9. Serwer i zapytanie strukturalne**

```bash przepis-bez-uruchomienia
# powód: wymaga zaimportowanego indeksu i serwera na wolnym porcie
PHOTON_JAVA_OPTS=-Xmx2g nohup photon serve -data-dir ph -listen-ip 127.0.0.1 -listen-port 15120 > serve.log 2>&1 &
until curl -sf "http://127.0.0.1:15120/api?q=x&limit=1" >/dev/null; do sleep 1; done
curl -s "http://127.0.0.1:15120/structured?city=Opole&street=Krakowska&housenumber=15&lang=pl" | jq '.features[0].properties.type'
```

**Przepis 10. Geokodowanie odwrotne**

```bash przepis-bez-uruchomienia
# powód: wymaga działającego serwera z indeksem
curl -s "http://127.0.0.1:15120/reverse?lon=17.9237&lat=50.6676&lang=pl&limit=2" | jq -c '.features[].properties | [.street, .housenumber, .city]'
```

## 9. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| geokoder zwraca inne miasto | literówka w mieście, homonimy ulic | `/structured`, `bbox`, walidacja (przepis 6) |
| „znalazł”, ale to tylko ulica | brak numeru w OSM | flaga `PRZYBLIZONY` |
| wyjątek w `Server.<init>` | brak indeksu | `photon import` w tym samym `-data-dir` |
| `IOException: OpenSearch database not found` | katalog bez `photon_data` | wskaż katalog z indeksem |
| `Expected a command` | użyto `--version` | `photon -h`; wersja z nazwy JAR |
| import się nie udaje | zrzut bez dwóch wierszy nagłówkowych | zachowaj `NominatimDumpFile` i `CountryInfo` |
| polskie nazwy nie trafiają do indeksu | import bez `-languages pl` | powtórz import z `-languages pl,en` |
| baza w katalogu domowym | domyślny `-data-dir` to katalog bieżący | zawsze podawaj `-data-dir` |
| próbka pierwszych N wierszy bez Warszawy | zrzut nie jest ułożony geograficznie | filtruj po `state:pl` |
| punkt poza obszarem w `/reverse` | indeks obejmuje tylko import | pusta `FeatureCollection`: powiększ obszar importu |

### 9.1. Pytania, które padają najczęściej

**Ile adresów opłaca się geokodować lokalnym Photonem?**
Od dziesiątek wzwyż albo zawsze, gdy dane są poufne. Kilka adresów jednorazowo można sprawdzić w publicznym
serwisie, o ile nie wymaga to ujawnienia danych klienta.

**Dlaczego pierwszy wynik jest w innym mieście?**
Photon zwraca najlepiej dopasowany tekstowo wynik. Przy literówce w mieście przejdź na `/structured` albo zawęź
obszar parametrem `bbox`.

**Skąd wziąć dane do importu?**
Ze zrzutu Nominatim w postaci `.jsonl.zst` (strumień wierszy JSON skompresowany `zstd`). Photon nie czyta
`.osm.pbf`; dla całego kraju zrzut ma około 850 MB.

**Czy mogę użyć jednego indeksu dla wielu klientów?**
Instancję uruchamia się per projekt. Indeks zawiera tylko dane OSM, ale zapytania i wyniki klienta trzymaj w
jego katalogu projektu.

**Jak przyspieszyć wsad?**
Zapytania sekwencyjne mają około 20 ms. Dla dużych list uruchom kilka procesów `curl` równolegle, nie przekraczając
rozsądnego obciążenia współdzielonego serwera.

**Czy wynik nadaje się do trasowania?**
Tak, po walidacji. Współrzędne z Photona mają kolejność `[lon, lat]`; `graphhopper` w zapytaniach GET oczekuje
`lat,lon`.

### 9.2. Czego nie robić

- nie uruchamiaj `photon serve` bez zaimportowanego indeksu ani na domyślnym porcie 2322 na stałe;
- nie zostawiaj `-data-dir` domyślnego: baza zapisze się w katalogu bieżącym;
- nie bierz „pierwszych N wierszy” zrzutu jako próbki geograficznej;
- nie traktuj pierwszego wyniku jako poprawnego bez walidacji;
- nie wysyłaj poufnych adresów klienta do publicznych geokoderów;
- nie pokazuj wyników na mapie bez atrybucji „© OpenStreetMap contributors”.

## 10. Weryfikacja wyniku

1. Każdy wynik przepuść przez klasyfikację `scripts/waliduj-geokodowanie.py`.
2. Raportuj odsetek `OK` i listę `PODEJRZANY` do ręcznego przejrzenia.
3. Po zmianie z `/api` na `/structured` liczba `PODEJRZANY` powinna spaść; jeśli nie, sprawdź dane wejściowe.
4. Współrzędne mają kolejność `[lon, lat]`; przed trasowaniem w `graphhopper` zamień na `lat,lon`.
5. Sprawdź, czy punkty leżą w oczekiwanym obszarze (na przykład w prostokącie województwa).
6. Zapisz wersję zrzutu i datę importu, bo dane OSM się zmieniają.

## 11. Wydajność

| Operacja | Wartość |
|---|---|
| zapytanie `/api` | około 20 ms (200 zapytań sekwencyjnie w 4,0 s) |
| gotowość serwera | około 3 s |
| import województwa | 283 179 dokumentów w 14 s, indeks 94 MB |
| import całej Polski | około 35–40 min, indeks około 5 GB |
| strumień zrzutu krajowego z filtrem | 80 s |

Domyślna sterta to 4 GB; dla serwera obsługującego jedno województwo wystarcza `-Xmx2g`.

## 12. Łączenie z innymi programami

- `graphhopper`: współrzędne z Photona jako punkty tras; sprawdź przyciągnięcie punktów do dróg.
- `osmium` (skill `geoprzestrzenne-dane-i-kafelki`): wycinki obszarów i filtrowanie tagów.
- `duckdb`: tabela adresów klienta, zestawienie flag walidacji, obliczenia odległości.
- `jq`: wyciąganie pól z odpowiedzi; `ogr2ogr`: konwersja wyników do GPKG lub Shapefile dla klienta.
- `zstd` i `curl`: strumień zrzutu bez zapisu pełnego pliku na dysk.
- `awk`: filtr wierszy zrzutu po polu `state:pl` (zawiera go `scripts/filtruj-zrzut.sh`).
- `python3`: klasyfikacja wyników (`scripts/waliduj-geokodowanie.py`) i własne zestawienia.
- `nice` i `ionice`: import i strumień zrzutu uruchamiaj z niskim priorytetem na serwerze współdzielonym.
- `timeout`: ogranicza czas importu i przepisów, które mogłyby zawiesić sesję.

## 13. Licencja programu

Photon i wbudowany OpenSearch: Apache-2.0. Dane OpenStreetMap: ODbL 1.0, co wymaga uznania autorstwa
„© OpenStreetMap contributors” przy pokazywaniu wyników użytkownikom. Udostępnienie samej bazy pochodnej (na
przykład tabeli wszystkich zgeokodowanych adresów jako zbioru danych) podlega share-alike. Zaznacz to klientowi.

## 14. Pliki paczki

- `references/import-i-indeks.md` — sięgnij przy przygotowaniu indeksu: zrzut, rozmiary i czasy, filtr województwa, języki, pamięć, katalog danych i błędy startu serwera.
- `scripts/filtruj-zrzut.sh` — ogranicza zrzut do jednego województwa z zachowaniem wierszy nagłówkowych.
- `scripts/waliduj-geokodowanie.py` — klasyfikuje odpowiedzi geokodera i liczy odsetek trafień dokładnych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `photon` · danaco-id-0188 · plik `SKILL.md`
