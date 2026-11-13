---
skill: graphhopper
danaco-id: danaco-id-0138
program: graphhopper
plik: references/data-and-configuration.md
temat: "Dane OSM, koszty przygotowania grafu, config.yml, encoded values, tryby CH i LM, uruchamianie i zatrzymywanie serwera"
---

# Dane i konfiguracja GraphHoppera

## Kiedy czytać ten plik

Czytaj go, gdy trzeba dobrać obszar i źródło danych `.osm.pbf`, oszacować czas i pamięć importu, napisać lub
poprawić `config.yml`, wybrać tryb obliczeń (CH, LM, elastyczny), albo gdy start serwera kończy się błędem
konfiguracji. Wartości pochodzą z prób wykonanych 2 października 2026 na danaco-nexus.

## Spis treści

1. Dane i koszt przygotowania
2. Wybór obszaru
3. Konfiguracja config.yml
4. Błędy konfiguracji
5. Tryby obliczeń
6. Start i zatrzymanie serwera

## 1. Dane i koszt przygotowania

Na serwerze nie ma gotowych grafów. Każde zadanie buduje graf w swoim katalogu projektu (instancja per projekt).
Sieć do Geofabrik działa.

| Dane | Źródło | Rozmiar | Czas przygotowania (nice, 8 wątków) |
|---|---|---|---|
| województwo opolskie `.osm.pbf` | `download.geofabrik.de/europe/poland/opolskie-latest.osm.pbf` | 54,5 MB | pobranie poniżej 5 s; graf car, foot i bike z CH i LM dla car: 14 s, 55 MB |
| cała Polska `.osm.pbf` | `…/europe/poland-latest.osm.pbf` | około 1,9 GB | graf około 3 GB, potrzeba `GH_JAVA_OPTS=-Xmx8g` |
| własny prostokąt | `osmium extract -b 17.78,50.58,18.04,50.77 opolskie.osm.pbf -o opole.osm.pbf -s smart` | 6,8 MB (miasto Opole) | 1,1 s |

Nakładka `/danaco-nexus/danaco-programs/bin/graphhopper` uruchamia `java ${GH_JAVA_OPTS:--Xmx8g} -jar graphhopper-web-11.0.jar`.
Domyślnie rezerwuje więc 8 GB sterty. Dla województwa wystarcza `-Xmx3g`, a przy małych wycinkach ustaw
`GH_JAVA_OPTS=-Xmx1g`, żeby nie zajmować pamięci współdzielonego serwera. Polecenie `--version` nie wypisuje
numeru: wersja wynika z nazwy pliku JAR (11.0).

## 2. Wybór obszaru

Bierz najmniejszy obszar, który zawiera wszystkie punkty zadania plus margines, bo trasy wychodzą poza granice
gmin. Zapytanie spoza grafu kończy się jasnym błędem:
`Point 0 is out of bounds: 52.2297,21.0122, the bounds are: 16.89,18.74,49.95,51.20`. Wtedy powiększ wycinek, a
nie przesuwaj punktu. Granica regionu przecina drogi: trasy blisko krawędzi wycinka mogą być dłuższe niż w
rzeczywistości, bo brakuje skrótu przez sąsiednie województwo.

## 3. Konfiguracja config.yml

Szablon z sprawdzonymi ustawieniami leży w `assets/config.yml`, a `scripts/przygotuj-konfiguracje.sh` podstawia
plik danych, katalog grafu i porty. Kluczowe elementy:

- `datareader.file`: plik `.osm.pbf` z danymi;
- `graph.location`: katalog grafu (usuwany po zmianie profili lub `encoded_values`);
- `import.osm.ignored_highways: proposed,construction`: pole wymagane;
- `graph.encoded_values`: lista wartości kodowanych w grafie;
- `profiles`: `car`, `foot`, `bike`, każdy z wbudowanym modelem (`car.json`, `foot.json`, `bike.json`);
- `profiles_ch` i `profiles_lm`: przygotowania przyspieszeń, tutaj tylko dla `car`;
- `server.application_connectors` i `admin_connectors`: porty z `bind_host: 127.0.0.1`.

Modele `car.json`, `foot.json`, `bike.json`, `racingbike.json` i `cargo_bike.json` są wbudowane w JAR. Porty
wybieraj z zakresu powyżej 20000 (domyślne 8989 i 8990 zajmują inne usługi) i zatrzymuj proces po pracy.
`toll`, `surface`, `max_weight`, `max_height`, `max_width` i `roundabout` dodaj do `encoded_values` od razu, jeśli
zapytania mają ich używać w modelach własnych; bez nich model własny się nie skompiluje.

## 4. Błędy konfiguracji

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `IllegalArgumentException: Missing 'import.osm.ignored_highways'` | brak pola wymaganego | dodaj `import.osm.ignored_highways: proposed,construction` |
| `Encoded values missing: hike_rating, country, …` | niepełne `encoded_values` | wklej listę podaną w komunikacie |
| serwer odmawia startu po zmianie profili | graf niezgodny z nową konfiguracją | usuń (`rm`) katalog `graph.location` i zbuduj graf od nowa |

Polecenie `graphhopper check config.yml` sprawdza tylko składnię YAML, nie dane ani `encoded_values`.

## 5. Tryby obliczeń

| Tryb | Konfiguracja | Czas jednej trasy Opole do Nysy | Kiedy |
|---|---|---|---|
| CH (speed mode) | `profiles_ch` | 5 ms | dużo zapytań, stały profil |
| LM (hybrid) | `profiles_lm`, zapytanie `ch.disable=true` | 7 ms | modele własne per zapytanie, alternatywy |
| Dijkstra i A* (flexible) | `ch.disable=true&lm.disable=true` | 19 ms | profil bez CH i LM, jednorazowo |

Pułapki:

- profil bez przygotowania CH, gdy inne profile je mają, wymaga obu flag; sama `ch.disable=true` dla `foot` dała
  `Cannot find LM preparation for the requested profile: 'foot' … lm.disable=true`;
- model własny przy włączonym CH kończy się komunikatem
  `The 'custom_model' parameter is currently not supported for speed mode, you need to disable speed mode with ch.disable=true`.

## 6. Start i zatrzymanie serwera

```bash
cd /sciezka/projektu
GH_JAVA_OPTS=-Xmx3g nice -n 19 ionice -c3 timeout 1200 graphhopper import config.yml > import.log 2>&1
GH_JAVA_OPTS=-Xmx2g nohup graphhopper server config.yml > serwer.log 2>&1 &
until curl -sf http://127.0.0.1:15131/healthcheck >/dev/null; do sleep 1; done
kill "$(ss -ltnp | grep -o ':15130 .*pid=[0-9]*' | grep -o '[0-9]*$')"
```

Gotowość następuje po 1–3 s, jeśli graf jest już zbudowany. Drugi wiersz uruchamia serwer w tle, trzeci czeka na
`healthcheck` na porcie administracyjnym, czwarty zatrzymuje proces po PID odczytanym z `ss`. Nigdy nie używaj
`pkill`, bo zatrzymałby cudzą instancję. Polecenie `server` na nieistniejącym grafie samo robi import; przy dużym
obszarze rozdziel to na dwa kroki, żeby `timeout` i log dotyczyły importu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `graphhopper` · danaco-id-0138 · plik `references/data-and-configuration.md`
