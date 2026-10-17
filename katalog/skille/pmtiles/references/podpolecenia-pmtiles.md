---
skill: pmtiles
danaco-id: danaco-id-0190
program: pmtiles
plik: references/podpolecenia-pmtiles.md
temat: "Podpolecenia pmtiles: show, verify, convert, extract, serve; flagi, różnice między nimi i wyniki pomiarów"
---

# Podpolecenia `pmtiles`

## Kiedy czytać ten plik

Czytaj go, gdy sprawdzasz plik kafelków, wycinasz region z większego archiwum, zamieniasz MBTiles na
PMTiles albo uruchamiasz lokalny serwer kafelków i potrzebujesz dokładnych opcji oraz różnic między
podpoleceniami.

## Podpolecenia

| Podpolecenie | Działanie | Uwaga |
|---|---|---|
| `version` | wypisuje wersję (zamiast `--version`) | test działania |
| `show plik.pmtiles` | metadane archiwum: typ kafli, zakres powiększenia, obwiednia, atrybucja | `--tilejson` daje dokument TileJSON 3.0.0, `--metadata` surowy JSON |
| `verify plik.pmtiles` | sprawdza spójność nagłówka z zawartością | kod 0 poprawne, kod 1 błąd |
| `convert wejscie.mbtiles wyjscie.pmtiles` | konwersja MBTiles na PMTiles | wymaga `--force` przy istniejącym wyniku |
| `extract wejscie.pmtiles wyjscie.pmtiles --bbox=L,D,P,G` | wycinek regionu z archiwum | nie ma `--force`, nadpisuje bez pytania |
| `serve KATALOG --port=N` | lokalny serwer HTTP kafli Z/X/Y | bez `--public-url` plik `.json` zwraca 501 |

## `show`

- Tekstowe podsumowanie: `tile type: mvt`, `min zoom`, `max zoom`, `addressed tiles count`, atrybucja oraz
  znaczniki źródła (`planetiler:githash`, `planetiler:version`, `planetiler:osm:osmosisreplicationtime`).
- `--tilejson` wypisuje pełny dokument TileJSON 3.0.0 z sekcją `vector_layers`: pola i zakres powiększenia na
  warstwę.
- Bez `--public-url` `show --tilejson` wypisuje ostrzeżenie „no --public-url specified; using placeholder
  tiles URL” i wstawia `https://example.com/{z}/{x}/{y}.mvt`. Przy inspekcji jest nieszkodliwe, przy
  wdrożeniu nadpisz `tiles` w metadanych.

## `verify`

Jedyne narzędzie rodziny, które wprost wychwytuje niespójność nagłówka. Przykład błędu:

```text
Failed to verify archive, invalid: header MinZoom=0 does not match min tile z 8
```

Przyczyna: archiwum zbudowane `planetiler` bez `--minzoom` deklaruje `minzoom=0`, a najniższy kafel ma z8.
Naprawa: zbuduj ponownie z `--minzoom=8`. Po naprawie `verify` kończy się kodem 0 w mikrosekundach.

`pmtiles serve` na wadliwym archiwum nie zgłasza błędu, tylko cicho zwraca 404 dla brakującego kafla. Dlatego
`verify` uruchamiaj po każdej budowie archiwum, przed wdrożeniem.

## `convert`

- Wejście MBTiles (na przykład z `tippecanoe`), wyjście PMTiles.
- Zachowuje metadane źródła: `generator`, `generator_options` z dosłownym poleceniem budowy, `tilestats` i
  `strategies`.
- Wymaga `--force`, gdy plik wynikowy już istnieje. Bez niej kończy się odmową nadpisania.
- Przykład z rejestru: `pmtiles convert pkt.mbtiles pkt2.pmtiles` dał plik 969 B.

## `extract`

- Wycina region (`--bbox=LEWY,DOLNY,PRAWY,GÓRNY`) i opcjonalnie zakres powiększenia z większego archiwum.
- `--force` nie istnieje: `pmtiles: error: unknown flag --force`. Powtórne uruchomienie na istniejącym pliku
  nadpisuje go bez pytania, co jest inne niż w `convert`.
- `show` na wyniku potwierdza żądaną obwiednię jako nowe `bounds`.
- Z adresu HTTP pobiera tylko potrzebne kafelki, ale przez pośrednika serwera; przy błędzie pobierz najpierw
  cały plik.

## `serve`

| Opcja | Znaczenie |
|---|---|
| `KATALOG` | katalog z plikami `.pmtiles` |
| `--interface=ADRES` | adres nasłuchu; domyślnie `0.0.0.0` |
| `--port=N` | port; domyślnie 8080 |
| `--public-url=ADRES` | publiczny adres bazowy dla TileJSON |

Domyślnie `serve` słucha na `0.0.0.0:8080`, czyli jest dostępny z internetu. Zawsze podawaj
`--interface=127.0.0.1` i wolny port powyżej 20000, a po pracy zatrzymaj proces (`kill $PID`).

Adresy: `/NAZWA.json` zwraca TileJSON (200 z `--public-url`, 501 bez niego), `/NAZWA/z/x/y` zwraca kafel
(404, gdy kafla brak).

## Pomiary

Na archiwach rzędu setek kilobajtów `show`, `verify`, `extract` i `convert` trwają od mikro- do milisekund:
praktycznie darmowa kontrola jakości.

| Operacja | Wynik |
|---|---|
| `verify` poprawnego archiwum | 46 µs, kod 0 |
| `convert` MBTiles (11 kafli) | 2,24 ms |
| `extract` regionu (17 kafli w regionie, 9 wpisów wyniku) | 0,43 ms, 187 332 B |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pmtiles` · danaco-id-0190 · plik `references/podpolecenia-pmtiles.md`
