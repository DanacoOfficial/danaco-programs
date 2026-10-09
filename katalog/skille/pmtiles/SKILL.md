---
name: pmtiles
description: "pmtiles (go-pmtiles 1.31.2) obsługuje archiwa kafelków PMTiles: podgląd metadanych (show, TileJSON), weryfikacja spójności nagłówka (verify), wycinanie regionu z większego archiwum (extract), konwersja z MBTiles (convert) i lokalny serwer kafli Z/X/Y (serve). Sięgaj po ten skill przy zleceniach: wytnij region z PMTiles, sprawdź plik kafelków, zamień MBTiles na PMTiles, podejrzyj metadane i atrybucję mapy, uruchom lokalny podgląd kafelków, napraw błąd MinZoom nie zgadza się z kafelkami. Sam pmtiles kafelków nie tworzy: z GeoJSON buduje je tippecanoe, z danych OSM planetiler."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program pmtiles (go-pmtiles): BSD-3-Clause; dane OpenStreetMap: ODbL"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0190
  program: pmtiles
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.31.2"
---

# pmtiles

Skill programu `pmtiles`: narzędzie do archiwów kafelków PMTiles. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/`, `scripts/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `pmtiles`

`pmtiles` to narzędzie wiersza poleceń (program w Go) do samego formatu archiwum PMTiles: pojedynczego pliku
z kafelkami mapy, wygodnego do hostowania statycznego.

Co robi `pmtiles`:

- pokazuje metadane archiwum (`show`): zakres powiększenia, obwiednię, warstwy, atrybucję,
- sprawdza spójność nagłówka z zawartością (`verify`),
- wycina region z większego archiwum (`extract`),
- zamienia MBTiles na PMTiles (`convert`),
- uruchamia lokalny serwer HTTP kafli Z/X/Y (`serve`) do podglądu.

Czego `pmtiles` nie robi:

- nie tworzy kafelków: z GeoJSON buduje je `tippecanoe`, z `.osm.pbf` `planetiler`,
- nie przygotowuje danych OSM (do tego `osmium`),
- nie jest serwerem produkcyjnym (do tego `caddy`).

## 2. Kiedy użyć `pmtiles`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| wytnij region z PMTiles | `pmtiles extract` |
| sprawdź plik kafelków | `pmtiles verify`, `pmtiles show` |
| MBTiles do PMTiles | `pmtiles convert` |
| podgląd kafelków lokalnie | `pmtiles serve` |
| kafelki z GeoJSON | `tippecanoe` |
| kafelki z danych OSM | `planetiler` |
| filtr i wycinek danych OSM | `osmium` |
| serwowanie plików statycznych | `caddy` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `pmtiles` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/pmtiles` |
| binarka | `/danaco-nexus/danaco-programs/kod/pmtiles/program/pmtiles` (statyczna, Go) |
| wersja | 1.31.2 |
| dziedzina w rejestrze | dane |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `pmtiles version` (nie `--version`) |
| powiązane programy | `tippecanoe`, `planetiler`, `caddy` |

Komunikaty diagnostyczne idą na stderr z datą i nazwą pliku źródłowego.

Gdzie działa:

- na `danaco-nexus` polecenie `pmtiles` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Podpolecenia

```bash
pmtiles show mapa.pmtiles
pmtiles verify mapa.pmtiles
pmtiles convert wejscie.mbtiles wyjscie.pmtiles --force
pmtiles extract wejscie.pmtiles wyjscie.pmtiles --bbox=LEWY,DOLNY,PRAWY,GORNY
pmtiles serve . --interface=127.0.0.1 --port=20810 --public-url="http://127.0.0.1:20810/"
```

| Podpolecenie | Działanie | Uwaga |
|---|---|---|
| `version` | wersja programu | zamiast `--version` |
| `show plik` | metadane | `--tilejson` pełny TileJSON 3.0.0, `--metadata` surowy JSON |
| `verify plik` | spójność nagłówka z zawartością | kod 0 poprawne, kod 1 błąd |
| `convert wejście wyjście` | MBTiles na PMTiles | `--force` przy istniejącym wyniku |
| `extract wejście wyjście --bbox=...` | wycinek regionu | brak `--force`, nadpisuje bez pytania |
| `serve katalog` | lokalny serwer kafli | `--public-url` wymagany dla TileJSON |

Pełne opcje i pomiary: `references/podpolecenia-pmtiles.md`. Budowa archiwów, bramka jakości i publikacja:
`references/budowa-i-publikacja-kafelkow.md`.

## 5. Zasady działania

1. Po każdej budowie archiwum `pmtiles verify`. To jedyne narzędzie, które wprost wychwytuje niespójność
   nagłówka (`header MinZoom=0 does not match min tile z N`).
2. `pmtiles serve` domyślnie słucha na `0.0.0.0:8080`, czyli jest dostępny z internetu. Zawsze
   `--interface=127.0.0.1` i wolny port powyżej 20000; po pracy zatrzymaj proces.
3. `convert` wymaga `--force` przy istniejącym wyniku, `extract` nie ma tej flagi. Sprawdzaj `--help` per
   podpolecenie, nie zakładaj spójności.
4. Bez `--public-url` żądanie `/NAZWA.json` zwraca 501.
5. Przed publikacją sprawdź atrybucję OSM w `pmtiles show --tilejson`.
6. `show --tilejson` bez `--public-url` wstawia placeholder `https://example.com/{z}/{x}/{y}.mvt`.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Skrypt
`zbuduj-archiwa.sh` buduje z małego pliku OSM dwa archiwa kafelków (`mapa.pmtiles` i `mapa.mbtiles`) programem
`planetiler`, bo `pmtiles` sam kafelków nie tworzy.

### Przepis 1: test działania

```bash przepis
pmtiles version
# oczekiwane: 1.31.2
```

### Przepis 2: metadane archiwum

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-archiwa.sh
pmtiles show mapa.pmtiles
# limit: 300
# oczekiwane: tile type: mvt
```

### Przepis 3: TileJSON z warstwami

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-archiwa.sh
pmtiles show mapa.pmtiles --tilejson 2>/dev/null
# limit: 300
# oczekiwane: vector_layers
# oczekiwane: budynki
```

### Przepis 4: weryfikacja spójności

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-archiwa.sh
pmtiles verify mapa.pmtiles && echo archiwum-spojne
# limit: 300
# oczekiwane: archiwum-spojne
```

### Przepis 5: wycinek regionu i brak flagi --force

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-archiwa.sh
pmtiles extract mapa.pmtiles wycinek.pmtiles --bbox=7.415,43.725,7.425,43.735
test -s wycinek.pmtiles && echo wycinek-gotowy
pmtiles extract mapa.pmtiles wycinek.pmtiles --bbox=7.415,43.725,7.425,43.735 --force 2>&1 | grep -o 'unknown flag --force'
# limit: 300
# oczekiwane: wycinek-gotowy
# oczekiwane: unknown flag --force
```

### Przepis 6: konwersja MBTiles na PMTiles

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-archiwa.sh
pmtiles convert mapa.mbtiles z-mbtiles.pmtiles --force
test -s z-mbtiles.pmtiles && echo konwersja-gotowa
# limit: 300
# oczekiwane: konwersja-gotowa
```

### Przepis 7: lokalny serwer kafli z adresem publicznym i bez

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-archiwa.sh
pmtiles serve . --interface=127.0.0.1 --port=20810 --public-url="http://127.0.0.1:20810/" > serve.log 2>&1 &
echo $! > serve.pid
sleep 2
echo z-public-url=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:20810/mapa.json)
kill $(cat serve.pid)
pmtiles serve . --interface=127.0.0.1 --port=20811 > serve2.log 2>&1 &
echo $! > serve.pid
sleep 2
echo bez-public-url=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:20811/mapa.json)
kill $(cat serve.pid)
# limit: 300
# oczekiwane: z-public-url=200
# oczekiwane: bez-public-url=501
```

### Przepis 8: pobranie wycinka z adresu HTTP

```bash przepis-bez-uruchomienia
# powód: wymaga dostępu do sieci i archiwum PMTiles pod adresem HTTP
pmtiles extract https://przyklad.pl/mapa.pmtiles wycinek.pmtiles --bbox=7.415,43.725,7.425,43.735
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `verify`: „MinZoom=0 does not match min tile z N” | archiwum z `planetiler` bez `--minzoom` | zbuduj z `--minzoom=N` |
| `pmtiles: error: unknown flag --force` przy `extract` | `extract` nie ma tej flagi | pomiń flagę; wynik i tak jest nadpisywany |
| `convert` odmawia zapisu | wynik istnieje, brak `--force` | `--force` |
| `/NAZWA.json` zwraca 501 | brak `--public-url` | `--public-url="http://127.0.0.1:PORT/"` |
| kafel z0 zwraca 404 | archiwum zaczyna się od wyższego powiększenia | zachowanie poprawne po naprawie nagłówka |
| `serve` dostępny z internetu | domyślnie `0.0.0.0:8080` | `--interface=127.0.0.1`, port powyżej 20000 |
| proces `serve` został po pracy | brak zatrzymania | `kill $PID` |
| `pmtiles --version` nie działa | wersja przez podpolecenie | `pmtiles version` |
| `extract` z HTTP się nie udaje | pośrednik serwera | pobierz najpierw cały plik |
| placeholder `example.com` w TileJSON | brak `--public-url` | nadpisz `tiles` przy wdrożeniu |

## 8. Weryfikacja wyniku

1. `pmtiles version` wypisuje 1.31.2.
2. `pmtiles verify archiwum.pmtiles` kończy się kodem 0.
3. `pmtiles show archiwum.pmtiles`: `tile type`, `min zoom`, `max zoom`, `bounds` zgodne z oczekiwaniem.
4. `pmtiles show archiwum.pmtiles --tilejson`: warstwy, pola i atrybucja zgodne ze schematem.
5. Wycinek: `bounds` w `show` odpowiada żądanej obwiedni.
6. Serwer: `/NAZWA.json` zwraca 200 z `--public-url`; proces zatrzymany po teście.

## 9. Scenariusze zleceń

### Scenariusz A: kontrola archiwum po budowie

1. `pmtiles verify archiwum.pmtiles`; przy błędzie `MinZoom` zbuduj ponownie z `--minzoom`.
2. `pmtiles show archiwum.pmtiles --tilejson`, sprawdź warstwy i atrybucję.

### Scenariusz B: wycinek regionu

1. Ustal obwiednię `LEWY,DOLNY,PRAWY,GORNY` w stopniach.
2. `pmtiles extract duze.pmtiles maly.pmtiles --bbox=...`.
3. `pmtiles show maly.pmtiles`, sprawdź `bounds`.

### Scenariusz C: archiwum ze starszego formatu

1. `pmtiles convert stare.mbtiles nowe.pmtiles --force`.
2. `pmtiles verify nowe.pmtiles`.
3. Metadane budowy (`generator_options`) zostają zachowane.

### Scenariusz D: podgląd lokalny

1. Wybierz wolny port powyżej 20000.
2. `pmtiles serve . --interface=127.0.0.1 --port=PORT --public-url="http://127.0.0.1:PORT/"` w tle.
3. Sprawdź `curl http://127.0.0.1:PORT/NAZWA.json`.
4. Zatrzymaj proces po PID.

## 10. Lista kontrolna

Przed uruchomieniem:

- [ ] archiwum zbudowane programem `tippecanoe` albo `planetiler`,
- [ ] dla `serve`: `--interface=127.0.0.1`, port powyżej 20000, wolny,
- [ ] dla `convert`: `--force`, jeśli wynik istnieje,
- [ ] dla `extract`: obwiednia w stopniach, bez `--force`.

Po pracy:

- [ ] `verify` zwraca 0,
- [ ] atrybucja OSM w metadanych,
- [ ] proces `serve` zatrzymany,
- [ ] pliki tymczasowe i dzienniki usunięte.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| PMTiles | archiwum kafelków w jednym pliku |
| MBTiles | archiwum kafelków w bazie SQLite |
| kafelek (tile) | fragment mapy dla jednego z, x, y |
| TileJSON | dokument z metadanymi kafelków |
| `minzoom`, `maxzoom` | najniższe i najwyższe powiększenie archiwum |
| `bounds` | obwiednia danych archiwum |
| `mvt` | wektorowy format kafelków |
| `--public-url` | publiczny adres bazowy w TileJSON |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| sprawdzić wersję | `pmtiles version` |
| zobaczyć metadane | `pmtiles show plik.pmtiles` |
| zobaczyć TileJSON | `pmtiles show plik.pmtiles --tilejson` |
| zobaczyć surowe metadane | `pmtiles show plik.pmtiles --metadata` |
| sprawdzić spójność | `pmtiles verify plik.pmtiles` |
| wyciąć region | `pmtiles extract wejście wyjście --bbox=L,D,P,G` |
| zamienić MBTiles | `pmtiles convert wejście.mbtiles wyjście.pmtiles --force` |
| podglądać lokalnie | `pmtiles serve . --interface=127.0.0.1 --port=20810 --public-url=...` |

## 13. Pomiary

Sprawdzone 02.10.2026:

| Operacja | Wynik |
|---|---|
| `verify` poprawnego archiwum | 46 µs, kod 0 |
| `verify` bez `--minzoom` w budowie | kod 1, `header MinZoom=0 does not match min tile z 8` |
| `convert` MBTiles (11 kafli) | 2,24 ms |
| `extract` regionu | 0,43 ms |
| `serve` z `--public-url` | `/NAZWA.json` 200, TileJSON 841 B |
| `serve` bez `--public-url` | `/NAZWA.json` 501 |

## 14. Czego nie robić

- Nie uruchamiaj `serve` bez `--interface=127.0.0.1`.
- Nie zostawiaj `serve` uruchomionego po pracy.
- Nie wdrażaj archiwum bez `verify`.
- Nie dodawaj `--force` do `extract`.
- Nie publikuj kafelków bez atrybucji OSM.

## 15. Łączenie z innymi programami

- `tippecanoe`: kafelki z GeoJSON do `.pmtiles` albo `.mbtiles`.
- `planetiler`: kafelki wprost z `.osm.pbf`.
- `osmium`: przygotowanie danych OSM.
- `caddy`: serwowanie plików statycznych.
- `tippecanoe-decode`: zawartość kafli.

## 16. Wzorce wywołań

Metadane i TileJSON do pliku (komunikaty diagnostyczne idą na stderr):

```bash
pmtiles show mapa.pmtiles > metadane.txt
pmtiles show mapa.pmtiles --tilejson > tilejson.json 2>/dev/null
```

Bramka jakości po budowie:

```bash
pmtiles verify mapa.pmtiles && pmtiles show mapa.pmtiles --tilejson 2>/dev/null
```

Wycinek regionu:

```bash
pmtiles extract mapa.pmtiles miasto.pmtiles --bbox=7.415,43.729,7.430,43.739
```

Konwersja ze starszego formatu:

```bash
pmtiles convert stare.mbtiles nowe.pmtiles --force
```

Lokalny podgląd z zapisem PID:

```bash
pmtiles serve . --interface=127.0.0.1 --port=20810 --public-url="http://127.0.0.1:20810/" > serve.log 2>&1 &
echo $! > serve.pid
```

Zatrzymanie podglądu:

```bash
kill $(cat serve.pid)
```

Porty i nazwy plików dostosuj do zlecenia. Port dla `serve` sprawdź przed startem: `ss -ltn | grep -q ":20810 "`.

## 17. Co czytać w wyniku `show`

| Element | Znaczenie |
|---|---|
| `tile type` | `mvt` oznacza kafelki wektorowe |
| `min zoom`, `max zoom` | zakres powiększenia z nagłówka |
| `addressed tiles count` | liczba zaadresowanych kafli |
| `bounds` | obwiednia danych |
| atrybucja | tekst atrybucji z metadanych |
| `planetiler:version`, `planetiler:githash` | ślad programu, który zbudował archiwum |
| `vector_layers` (w `--tilejson`) | warstwy, pola i zakres powiększenia na warstwę |

Reguły czytania:

1. `min zoom` w nagłówku musi zgadzać się z najniższym powiększeniem, dla którego istnieją kafle
   (kontroluje to `verify`).
2. Pola w `vector_layers[].fields` muszą zawierać oczekiwane atrybuty.
3. Atrybucja nie może być pusta dla danych OSM.
4. `bounds` po `extract` ma odpowiadać żądanej obwiedni.

## 18. Diagnoza problemów w kolejności kontroli

1. **Plik nie otwiera się.** Sprawdź, że to archiwum PMTiles, a nie MBTiles; MBTiles najpierw `convert`.
2. **`verify` kończy się kodem 1.** Przeczytaj komunikat; przy `MinZoom` zbuduj archiwum ponownie z
   `--minzoom=N` (`planetiler`).
3. **Serwer zwraca 501 na `.json`.** Dodaj `--public-url`.
4. **Serwer zwraca 404 na kafel.** Sprawdź zakres powiększenia w `show`; kafla poniżej `min zoom` nie ma.
5. **Port zajęty.** `ss -ltnp | grep :PORT`, wybierz inny powyżej 20000.
6. **Zbyt wiele komunikatów na ekranie.** Przekieruj stderr do pliku.
7. **`extract` z adresu HTTP się nie udaje.** Pobierz najpierw cały plik.

## 19. Szablon notatki z kontroli archiwum

Dla każdego archiwum zapisz w tej samej kolejności:

1. Nazwa pliku, rozmiar i program, który je zbudował.
2. Wynik `verify` (kod wyjścia).
3. Zakres powiększenia i obwiednia z `show`.
4. Warstwy i pola z `vector_layers`.
5. Atrybucja.
6. Decyzja: do wdrożenia albo do ponownej budowy, z powodem.

Zasady notatki:

- liczby i komunikaty podawaj z poleceń kontrolnych,
- pliki wynikowe nazywaj treścią zbioru, bez numerów wersji,
- notatkę trzymaj obok archiwum w katalogu projektu.

## 20. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| dane źródłowe w GeoJSON | zbuduj `tippecanoe`, potem `verify` |
| dane źródłowe w OSM | zbuduj `planetiler` z `--minzoom`, potem `verify` |
| archiwum w MBTiles | `convert` do PMTiles |
| potrzebny mniejszy obszar | `extract` z `--bbox` |
| potrzebny podgląd lokalny | `serve` z `127.0.0.1` |
| archiwum ma zostać na stronie | sprawdź atrybucję i rozmiar, hostuj plik statycznie |
| starszy serwer kafelków | zostaw MBTiles |

## 20a. Zasady bezpieczeństwa serwera kafli

- `serve` domyślnie nasłuchuje na `0.0.0.0:8080` i jest dostępny z internetu; zawsze `--interface=127.0.0.1`.
- Port wybieraj powyżej 20000 i sprawdź, że jest wolny, zanim go użyjesz.
- Serwuj tylko katalog z archiwami przeznaczonymi do podglądu; `serve .` udostępnia wszystkie pliki `.pmtiles`
  z bieżącego katalogu.
- Nie zostawiaj procesu po pracy: zapisz PID i zatrzymaj go poleceniem `kill`.
- Dla publikacji produkcyjnej użyj serwera plików statycznych (`caddy`), nie `pmtiles serve`.
- Dziennik serwera przekieruj do pliku i usuń po zakończeniu zadania.
- Sprawdź, że adres nasłuchu to loopback: `ss -ltn | grep ":20810 "` ma pokazać `127.0.0.1:20810`.
- Zapytania do serwera wykonuj z tego samego komputera, na którym działa proces.
- Gdy serwer ma być oglądany z innego komputera, użyj tunelu SSH do portu, nie zmieniaj adresu nasłuchu.
- Po zatrzymaniu procesu sprawdź, że port jest wolny.
- Nie serwuj katalogu domowego ani katalogów z innymi danymi niż archiwa przeznaczone do podglądu.

## 21. Licencja programu

`pmtiles` (go-pmtiles): BSD-3-Clause, © 2021 Protomaps LLC. Dane OpenStreetMap w kafelkach: ODbL, wymagana
atrybucja „© OpenStreetMap contributors”.

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/podpolecenia-pmtiles.md` | gdy potrzebujesz dokładnych opcji podpoleceń i różnic między nimi |
| `references/budowa-i-publikacja-kafelkow.md` | gdy archiwum trzeba zbudować, porównać z MBTiles, skontrolować lub opublikować |
| `scripts/zbuduj-archiwa.sh` | gdy potrzebujesz próbnych archiwów `mapa.pmtiles` i `mapa.mbtiles` (przepisy 2 do 7) |
| `assets/maly.osm` | gdy potrzebujesz małego pliku OSM do budowy próbnych archiwów |
| `assets/schemat-budynki-drogi.yml` | gdy potrzebujesz schematu `planetiler` użytego w skrypcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pmtiles` · danaco-id-0190 · plik `SKILL.md`
