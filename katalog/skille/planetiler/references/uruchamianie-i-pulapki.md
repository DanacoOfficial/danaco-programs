---
skill: planetiler
danaco-id: danaco-id-0189
program: planetiler
plik: references/uruchamianie-i-pulapki.md
temat: "Uruchamianie planetiler: pamięć, wątki, katalog tymczasowy, pobieranie przez Javę, niespójny minzoom, kolejność identyfikatorów"
---

# Uruchamianie `planetiler` i pułapki

## Kiedy czytać ten plik

Czytaj go przed pierwszym uruchomieniem na większym pliku, gdy `planetiler` przerywa z błędem, gdy
`pmtiles verify` zgłasza niespójność, gdy trzeba ustawić pamięć i wątki albo gdy źródło danych trzeba
pobrać w piaskownicy z pośrednikiem.

## Jak działa wrapper

`planetiler` to skrypt powłoki, który woła `java -jar planetiler.jar "$@"`:

| Element | Wartość |
|---|---|
| jar | `/danaco-nexus/danaco-programs/kod/planetiler/program/planetiler.jar` |
| Java | JDK 21 z serwera (`$DANACO_JAVA_HOME`, domyślnie `/danaco-nexus/danaco-programs/kod/java/jdk-21`) |
| pamięć | `PLANETILER_JAVA_OPTS`, domyślnie `-Xmx4g` |
| wersja | 0.10.2 |

Domyślne 4 GB to nadmiar dla wycinka wielkości miasta lub kraju, a dla całych kontynentów może być za mało.
Przy większych zadaniach ustawiaj pamięć jawnie: `PLANETILER_JAVA_OPTS=-Xmx8g`.

## Argumenty istotne w praktyce

| Argument | Znaczenie |
|---|---|
| `generate-custom --schema=plik.yml` | kafelki według własnego schematu YAML |
| `--osm-path=plik.osm.pbf` | lokalny plik źródłowy |
| `--download=false` | nie pobieraj; wymagane razem z `--osm-path` w piaskownicy |
| `--area=nazwa` | etykieta obszaru; przy lokalnym pliku tylko opisowa |
| `--output=plik.pmtiles` | plik wynikowy; rozszerzenie (`pmtiles`, `mbtiles`) decyduje o formacie |
| `--minzoom=N`, `--maxzoom=N` | globalny zakres powiększenia archiwum |
| `--threads=N` | liczba wątków; domyślnie liczba rdzeni |
| `--force` | nadpisz istniejący plik wynikowy |
| `--tmpdir=katalog` | katalog tymczasowy, gdy nie chcesz `data/tmp` w bieżącym katalogu |

Pełna lista: `planetiler --help` (setki pozycji).

## Pułapka: niespójny nagłówek minzoom

`planetiler` deklaruje w nagłówku archiwum globalny `minzoom=0`, niezależnie od `min_zoom` w schemacie. Gdy
najniższy `min_zoom` schematu to 8, kafelki z0 do z7 nie istnieją, a nagłówek twierdzi, że powinny.

Objaw: `pmtiles verify` kończy się kodem 1 i komunikatem:

```text
Failed to verify archive, invalid: header MinZoom=0 does not match min tile z 8
```

Naprawa: dodaj `--minzoom=8` (zgodne z najniższym `min_zoom` schematu). Archiwum przechodzi wtedy `pmtiles
verify` z kodem 0. `planetiler` nie waliduje tej zgodności sam, a `pmtiles serve` na wadliwym archiwum nie
zgłasza błędu, tylko cicho zwraca 404 dla kafla z0. Dlatego `pmtiles verify` jest obowiązkową kontrolą po
każdej budowie. Zawsze ustawiaj `--minzoom` i `--maxzoom` jawnie, zgodnie z rzeczywistym zakresem warstw.

## Pułapka: kolejność identyfikatorów

Plik `.osm.pbf` musi być posortowany po identyfikatorach węzłów. W przeciwnym razie `planetiler` przerywa:

```text
Nodes must be sorted ascending by ID
```

Naprawa: `osmium sort wejscie.osm.pbf -o posortowany.osm.pbf`.

## Pułapka: katalog roboczy

`planetiler` zakłada katalog `data/tmp` w bieżącym katalogu. Uruchamiaj go z katalogu projektu albo podaj
`--tmpdir`, nie z katalogu domowego.

## Pobieranie danych w piaskownicy

- Klient HTTP Javy nie czyta automatycznie zmiennych `http_proxy` i `https_proxy`, a pośrednik piaskownicy to
  `127.0.0.1:3128` na portach 80 i 443.
- Zalecany sposób: pobierz ekstrakt samodzielnie przez `curl -L -o plik.osm.pbf ADRES` (rozmiar wcześniej
  sprawdź `curl -I`), a do `planetiler` podaj `--osm-path=plik.osm.pbf --download=false`.
- Profil OpenMapTiles bez `--download=false` próbuje pobrać dodatkowe źródła.
- Jawne właściwości JVM dla pośrednika (`-Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=3128` w
  `PLANETILER_JAVA_OPTS`) nie były sprawdzone.

## Wydajność

| Przypadek | Czas |
|---|---|
| cały plik Monako (około 42 tys. węzłów), schemat dwuwarstwowy | około 1,9 s (`osm_pass1` 0,5 s, `osm_pass2` 0,2 s, zapis 1,2 s) |
| ten sam schemat na wycinku bbox z `osmium extract` | około 1,3 s, plik 58 910 B wobec 111 704 B |

Zasada: najpierw `osmium extract` i `tags-filter` do minimalnego obszaru i zestawu tagów, dopiero potem
budowa kafelków. Przy dużych źródłach różnica czasu i miejsca jest znacznie większa niż w tym przykładzie.

## Piaskownica agenta

- Domyślny limit czasu uruchomienia to 600 s, najwyżej 40 plików wyniku i 1,5 GB łącznie.
- Ze standardowego wyjścia wraca tylko ostatnie 6000 znaków; dziennik `planetiler` przekierowuj do pliku
  (`> planetiler.log 2>&1`) i czytaj wycinkiem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `planetiler` · danaco-id-0189 · plik `references/uruchamianie-i-pulapki.md`
