---
skill: pmtiles
danaco-id: danaco-id-0190
program: pmtiles
plik: references/budowa-i-publikacja-kafelkow.md
temat: "Skąd archiwum PMTiles: tippecanoe, planetiler, MBTiles; kontrola jakości, atrybucja, zawartość kafli, publikacja"
---

# Budowa, kontrola i publikacja archiwów kafelków

## Kiedy czytać ten plik

Czytaj go, gdy archiwum PMTiles trzeba dopiero zbudować (`pmtiles` kafelków nie tworzy), gdy porównujesz
formaty PMTiles i MBTiles, gdy kontrolujesz zawartość kafli albo gdy przygotowujesz archiwum do publikacji
na stronie.

## Skąd bierze się archiwum

| Źródło danych | Program | Wynik |
|---|---|---|
| GeoJSON | `tippecanoe` | `.pmtiles` albo `.mbtiles` |
| plik `.osm.pbf` | `planetiler` | `.pmtiles` albo `.mbtiles` |
| `.mbtiles` | `pmtiles convert` | `.pmtiles` |
| większe `.pmtiles` | `pmtiles extract` | mniejszy `.pmtiles` |

`pmtiles` obsługuje samo archiwum: metadane, weryfikację, wycinanie, konwersję i lokalny serwer.

## PMTiles czy MBTiles

Na małym zbiorze (3340 obiektów) `tippecanoe` dał `.pmtiles` 320 460 B, a ten sam zbiór jako `.mbtiles`
401 408 B. Kontener SQLite (MBTiles) ma większy narzut niż pojedynczy plik PMTiles. Dla małych i średnich
zbiorów PMTiles jest zwykle korzystniejszy rozmiarowo i wygodny do hostowania statycznego jednym plikiem.
MBTiles ma sens, gdy docelowe narzędzie (starszy serwer kafelków) nie obsługuje PMTiles. Wtedy `pmtiles
convert` zamienia zapis w jedną stronę: MBTiles na PMTiles.

## Kontrola jakości po budowie

1. `pmtiles verify archiwum.pmtiles` musi zakończyć się kodem 0.
2. `pmtiles show archiwum.pmtiles` sprawdź: `tile type`, `min zoom`, `max zoom`, `bounds`.
3. `pmtiles show archiwum.pmtiles --tilejson` sprawdź: `vector_layers[].fields` (czy oczekiwane atrybuty są) i
   `attribution` (czy tekst atrybucji jest w metadanych).
4. Zawartość kafla: `tippecanoe-decode plik` czyta zarówno `.mbtiles`, jak i `.pmtiles` i wypisuje
   `FeatureCollection` z metadanymi (`generator_options`, `vector_layers`).

## Atrybucja

Tekst atrybucji (dla danych OpenStreetMap „© OpenStreetMap contributors”) zapisuje w metadanych archiwum
opcja `-A` tippecanoe albo `attribution` planetilera. Po budowie sprawdź ją w `pmtiles show --tilejson`.

## Podgląd lokalny

```bash
pmtiles serve . --interface=127.0.0.1 --port=20810 --public-url="http://127.0.0.1:20810/" > serve.log 2>&1 &
```

Następnie `curl http://127.0.0.1:20810/NAZWA.json`. Po sprawdzeniu zatrzymaj proces po PID. Proces znika
natychmiast po `kill`, więc nie zostaje osierocony.

## Publikacja na stronie

- Archiwum PMTiles jest pojedynczym plikiem, który można hostować statycznie; serwer musi obsługiwać
  żądania zakresów bajtów (decyzja po stronie hostingu).
- `caddy` jest powiązanym programem do serwowania plików statycznych.
- W metadanych nadpisz adres `tiles` (placeholder `example.com`), jeśli korzystasz z TileJSON.
- Rozmiar sprawdź przed wdrożeniem; archiwa ponad 1,5 GB nie zmieszczą się w limicie wyników zadania w
  piaskownicy agenta.

## Piaskownica agenta

- Domyślny limit czasu uruchomienia to 600 s, najwyżej 40 plików wyniku i 1,5 GB łącznie.
- Ze standardowego wyjścia wraca tylko ostatnie 6000 znaków. Dzienniki serwera i budowy przekierowuj do
  pliku.
- Port dla `serve` wybierz powyżej 20000 i sprawdź, że jest wolny: `ss -ltn | grep -q ":PORT "`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pmtiles` · danaco-id-0190 · plik `references/budowa-i-publikacja-kafelkow.md`
