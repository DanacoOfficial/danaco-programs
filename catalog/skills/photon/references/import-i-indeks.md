---
skill: photon
danaco-id: danaco-id-0188
program: photon
plik: references/import-i-indeks.md
temat: "Dane Photona: zrzut Nominatim, import do indeksu OpenSearch, rozmiary i czasy, język nazw, pamięć, pułapki katalogu danych"
---

# Import i indeks Photona

## Kiedy czytać ten plik

Czytaj go, gdy trzeba przygotować indeks adresów dla Photona: pobrać zrzut, ograniczyć go do jednego
województwa, uruchomić `photon import`, oszacować czas, pamięć i miejsce na dysku albo zdiagnozować błąd
`photon serve` na katalogu bez indeksu. Wartości pochodzą z prób z 2 października 2026 na danaco-nexus.

## Spis treści

1. Czego Photon potrzebuje
2. Rozmiary i czasy
3. Indeks dla jednego województwa
4. Języki nazw
5. Pamięć i procesor
6. Katalog danych
7. Błędy startu serwera

## 1. Czego Photon potrzebuje

Photon nie czyta `.osm.pbf`. Importuje zrzut JSON Nominatim w postaci `.jsonl.zst` (strumień wierszy JSON
skompresowany `zstd`), publikowany pod adresem `download1.graphhopper.com`. Na serwerze nie ma żadnego indeksu:
`photon serve` bez wcześniejszego `photon import` kończy się wyjątkiem w `Server.<init>`. Indeks buduje się per
projekt i nie uruchamia na stałe.

Zrzut zaczyna się od dwóch wierszy specjalnych, `NominatimDumpFile` i `CountryInfo`. Muszą zostać na początku
każdego pliku przekazywanego do importu, bo bez nich import się nie uda.

## 2. Rozmiary i czasy

| Dane | Źródło | Rozmiar | Czas przygotowania (nice, 8 wątków) |
|---|---|---|---|
| zrzut Photon, cała Polska | `download1.graphhopper.com/public/europe/poland/photon-dump-poland-1.0-latest.jsonl.zst` | około 850 MB | pełny import około 35–40 min, indeks około 5 GB |
| jedno województwo (opolskie) | strumień zrzutu i filtr `awk` | 283 179 dokumentów | strumień 80 s, import 14 s (około 30 tys. dokumentów na sekundę), indeks 94 MB |

Strumień całego kraju po rozpakowaniu miał 283 236 wierszy dla województwa i 976 MB nieskompresowanego JSON, bo
rekordy niosą nazwy w kilkudziesięciu językach. Z potoku nic nie zostaje na dysku poza wynikiem filtrowania.

## 3. Indeks dla jednego województwa

```bash
curl -s https://download1.graphhopper.com/public/europe/poland/photon-dump-poland-1.0-latest.jsonl.zst \
  | nice -n 19 zstd -dc \
  | nice -n 19 bash "$SKILL_DIR/scripts/filtruj-zrzut.sh" "województwo opolskie" > opolskie.jsonl
PHOTON_JAVA_OPTS=-Xmx4g nice -n 19 ionice -c3 timeout 1800 \
  photon import -import-file opolskie.jsonl -data-dir ph -languages pl,en -j 8 > import.log 2>&1
grep "Finished import" import.log
```

W logu pojawia się wiersz `Finished import of 283179 photon documents (Total processing time: 9s)`. Filtr
`scripts/filtruj-zrzut.sh` zachowuje dwa pierwsze wiersze i wszystkie wiersze z polem `state:pl` równym
podanemu województwu. Dla kilku województw użyj alternatywy w `awk`.

Nie bierz „pierwszych N wierszy” zrzutu jako próbki. Plik nie jest ułożony geograficznie ani od największych
miejsc: próbka 8000 wierszy z 28 września nie zawierała Warszawy. Filtr po `state:pl` łapie obiekty z
przypisanym województwem.

## 4. Języki nazw

Opcja `-languages pl,en` decyduje, które warianty nazw trafiają do indeksu. Bez `pl` polskie nazwy (`name:pl`)
nie trafią do indeksu, a wyszukiwanie po polsku będzie gorsze. Przy zapytaniach podawaj `lang=pl`.

## 5. Pamięć i procesor

- Domyślna sterta to 4 GB; zmienia ją `PHOTON_JAVA_OPTS=-Xmx…`. Nakładka `/danaco-nexus/danaco-programs/bin/photon`
  uruchamia `java ${PHOTON_JAVA_OPTS:--Xmx4g} -jar photon-1.3.0.jar`.
- Import pracuje równolegle: opcja `-j 8` ustawia liczbę wątków. Uruchamiaj z `nice -n 19 ionice -c3`.
- Serwer słucha domyślnie na 127.0.0.1:2322. Na tym serwerze używaj wolnego portu powyżej 20000 i zatrzymuj
  proces po pracy.

## 6. Katalog danych

Domyślny `-data-dir` to bieżący katalog (pomoc pokazuje na przykład `default: /danaco-nexus/danaco-cache/accounts/danaco-official/.`).
Uruchomione z katalogu domowego zapisze tam bazę, więc zawsze podawaj `-data-dir` w katalogu projektu. Baza
leży w podkatalogu `photon_data`. `photon serve` na katalogu bez niego kończy się
`IOException: OpenSearch database not found`.

## 7. Błędy startu serwera

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wyjątek w `Server.<init>` | brak indeksu | `photon import` w tym samym `-data-dir` |
| `IOException: OpenSearch database not found` | katalog bez podkatalogu `photon_data` | wskaż `-data-dir` z indeksem |
| `Expected a command` przy `photon --version` | polecenie `--version` nie istnieje | wersja z nazwy JAR (1.3.0); pomoc `photon -h` |
| import kończy się błędem na początku | brak dwóch pierwszych wierszy zrzutu | zachowaj `NominatimDumpFile` i `CountryInfo` |
| baza w katalogu domowym | domyślny `-data-dir` to katalog bieżący | zawsze podawaj `-data-dir` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `photon` · danaco-id-0188 · plik `references/import-i-indeks.md`
