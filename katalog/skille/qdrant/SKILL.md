---
name: qdrant
description: "qdrant: Qdrant 1.19.1, wektorowa baza danych do wyszukiwania semantycznego i RAG: kolekcje osadzeń (embeddingów) z payloadem, filtry, snapshoty, REST (domyślnie 6333) i gRPC (6334). Instancja per projekt z własnym plikiem config (storage_path, porty, host 127.0.0.1), nie stała usługa. Sięgaj po ten skill przy zleceniach: indeks wektorowy dokumentów do RAG, wyszukiwanie po podobieństwie znaczenia, rekomendacje podobnych produktów po wektorach, RAG per klient z filtrem, kopia kolekcji, dlaczego indexed_vectors_count wynosi 0. Dla małego zbioru wektorów obok danych relacyjnych wystarczy pgvector w postgres, dla tekstu z literówkami typesense-server lub meilisearch."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie qdrant; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0202
  program: qdrant
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.19.1"
---

# qdrant — wektorowa baza danych

Qdrant przechowuje wektory (osadzenia, embeddingi), czyli liczbowe reprezentacje znaczenia tekstu,
obrazu lub dźwięku, razem z metadanymi (payload) i znajduje wektory najbliższe wektorowi zapytania. Zamiast
szukać dokumentów po dokładnym słowie, zwraca dokumenty o zbliżonym znaczeniu, nawet gdy nie mają
wspólnego słowa z zapytaniem. To rdzeń systemu RAG (wyszukiwanie fragmentów wiedzy, które trafiają do
kontekstu modelu językowego).

Polecenie `qdrant` uruchamia serwer. Nie jest stałą usługą serwera: uruchamiasz własną instancję dla
projektu, z własnym plikiem konfiguracji, katalogiem danych i portami, na czas pracy.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `qdrant`, jak uruchomić i zatrzymać własną instancję,
jak działa API i jakie są pułapki. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na
końcu.

## 1. Do czego służy `qdrant`

- Indeks wektorowy dokumentów do RAG.
- Wyszukiwanie po podobieństwie znaczenia (embeddingi).
- Rekomendacje podobnych produktów po wektorach (`recommend`).
- Wyszukiwanie semantyczne zawężone filtrem po metadanych (np. klient, język).
- Kopia zapasowa kolekcji (migawka).

## 2. Kiedy inny program zamiast `qdrant`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Mały zbiór wektorów obok danych relacyjnych | pgvector w `postgres` | jedna baza |
| Wyszukiwanie pełnotekstowe z literówkami | `typesense-server`, `meilisearch` | inne mechanizmy |
| Dokładne słowo, fraza, wyrażenie | `grep`, `rg`, indeksy pełnotekstowe bazy | prostsze i szybsze |
| Cache, kolejka, licznik | `valkey` | nie wektory |
| Główny magazyn danych transakcyjnych | `postgres` | Qdrant to nie zamiennik bazy relacyjnej |
| Liczenie osadzeń z tekstu | model osadzeń (skill `osadzenia-pl`) | Qdrant sam ich nie liczy |

Wybierz `qdrant`, gdy zapytanie i dokument mogą być sformułowane różnymi słowami o tym samym znaczeniu.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `qdrant`, plik `/danaco-nexus/danaco-programs/bin/qdrant` |
| Wersja | 1.19.1 |
| Dział | dane |
| Wywołanie | `qdrant --config-path /danaco-nexus/danaco-projects/wiedza/qdrant.yaml --disable-telemetry` |
| Sprawdzenie działania | `qdrant --version` |
| Porty domyślne | REST 6333, gRPC 6334 |
| Powiązane | `postgres`, `typesense-server`, `meilisearch`, `python-wiedza` |
| Serwer | tylko danaco-nexus |

Dane i pliki instancji trzymaj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do
zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Trzy zasady uruchamiania

1. **Zawsze własny config albo zmienne `QDRANT__*`.** Bez `--config-path` Qdrant szuka
   `config/config.yaml` i zapisuje dane w `./storage` oraz `./snapshots` bieżącego katalogu.
2. **Własne porty, host `127.0.0.1`, `--disable-telemetry`.** Na danaco-nexus działają produkcyjne
   instancje Qdrant usług Nexusa (sprawdzone 2026-10-10: `127.0.0.1:6335`/`6336` i staging
   `6345`/`6346`), a porty domyślne 6333 i 6334 może zająć inny projekt. Nigdy nie łącz się testowo
   z instancją, której sam nie uruchomiłeś, i nie zapisuj do jej katalogu danych.
3. **Uruchom na czas pracy i zatrzymaj po niej.** Zatrzymuj po PID. Ostrzeżenie o braku `./static`
   (panel WWW) jest nieszkodliwe; zarządzanie odbywa się przez API.

Szczegóły konfiguracji, zmiennych środowiska i porządku po pracy:
`references/instancja-i-konfiguracja.md`.

## 5. Szybki start

```bash
S=$SKILL_DIR/scripts
bash $S/uruchom-qdrant.sh 17490 17491 instancja
bash $S/api.sh 17490 GET /collections
bash $S/zatrzymaj-qdrant.sh instancja
```

Pierwszy wiersz ustawia katalog skryptów. Drugi uruchamia własną instancję na portach 17490 i 17491 w
katalogu `instancja`. Trzeci wysyła żądanie REST, czwarty zatrzymuje instancję po PID. W projekcie użyj
portów przydzielonych projektowi; przed startem sprawdź `ss -ltn`, czy są wolne.

## 6. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/uruchom-qdrant.sh` | `PORT_REST PORT_GRPC KATALOG` | tworzy config, startuje w tle, czeka na gotowość; odrzuca porty 6333 i 6334 oraz zajęte |
| `scripts/zatrzymaj-qdrant.sh` | `KATALOG` | zatrzymuje instancję po PID z `qdrant.pid` |
| `scripts/api.sh` | `PORT METODA SCIEZKA [JSON]` | żądanie REST do własnej instancji, odpowiedź w jednym wierszu |
| `scripts/obciazenie-qdrant.py` | `--port` i opcje | import losowych wektorów i pomiar czasu oraz recall |

## 7. API w skrócie

| Wywołanie | Działanie |
|---|---|
| `PUT /collections/NAZWA` z `{"vectors":{"size":N,"distance":"Cosine"}}` | tworzy kolekcję; `N` to wymiar embeddera |
| `PUT /collections/NAZWA/points?wait=true` | wstawia lub nadpisuje punkty |
| `POST /collections/NAZWA/points/search` | najbliższe wektory (`limit`, `with_payload`, `filter`) |
| `POST /collections/NAZWA/points/scroll` | przegląd z filtrem, bez podobieństwa |
| `POST /collections/NAZWA/points/recommend` | podobne do znanych punktów (`positive`, `negative`) |
| `PUT /collections/NAZWA/index` | indeks pola payload |
| `POST /collections/NAZWA/points/delete?wait=true` | usuwa punkty po ID |
| `GET /collections/NAZWA` | status, `points_count`, `indexed_vectors_count` |
| `POST /collections/NAZWA/snapshots` | migawka kolekcji |

Pełne kształty żądań, filtry (`must`, `should`, `must_not`), metryki i błędy: `references/api-rest.md`.

## 8. Pułapki, które decydują o poprawności

1. **Asynchroniczność zapisu bez `wait=true`.** Odpowiedź `acknowledged` nie gwarantuje, że kolejny odczyt
   zobaczy zmianę. W skryptach liniowych zawsze `?wait=true` (odpowiedź `completed`).
2. **Niezgodny wymiar wektora.** Wektor o innej długości niż `vectors.size` kończy się błędem 400
   `Wrong input`. Ustal wymiar embeddera przed importem.
3. **Mieszanie modeli osadzeń.** Wektory zapytania i dokumentów muszą pochodzić z dokładnie tego samego
   modelu. Mieszanie daje bezsensowne wyniki bez błędu.
4. **`green` to nie „zaindeksowane”.** Po imporcie `indexed_vectors_count` może wynosić 0 (segmenty poniżej
   `indexing_threshold`); dla małych kolekcji to norma.
5. **Filtr bez indeksu pola** jest wolniejszy (3,7 ms wobec 0,5 ms na 50 000 punktów); dla RAG per klient
   indeks pola jest obowiązkowy.
6. **Cudza instancja.** Porty 6333 i 6334 mogą należeć do innego projektu, a 6335/6336 i 6345/6346 to
   produkcja usług Nexusa; odpowiedź na porcie nie znaczy, że to Twoja instancja.

## 9. Przepisy

Każdy przepis uruchamia własną instancję w katalogu `inst` na własnej parze portów (REST i gRPC, od
17460 do 17485), żeby przepisy uruchamiane równolegle się nie zderzały. `trap ... EXIT` zatrzymuje
instancję także wtedy, gdy któreś żądanie się nie powiedzie. Przepisy działają w pustym katalogu;
zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja

```bash przepis
qdrant --version
# oczekiwane: 1.19.1
```

### Przepis 2: uruchomienie izolowanej instancji i odpowiedź główna

Instancja jest gotowa po ok. 2 sekundach.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17460 17461 inst
bash $S/api.sh 17460 GET /
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: qdrant - vector search engine
# oczekiwane: 1.19.1
# oczekiwane: qdrant zatrzymany
```

### Przepis 3: kolekcja z metryką Cosine

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17462 17463 inst
bash $S/api.sh 17462 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}'
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: "result":true
```

### Przepis 4: punkty z wait=true

Z `wait=true` odpowiedź ma status `completed`.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17464 17465 inst
bash $S/api.sh 17464 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}'
bash $S/api.sh 17464 PUT '/collections/dokumenty/points?wait=true' '{"points":[
  {"id":1,"vector":[0.1,0.2,0.3,0.4],"payload":{"tytul":"Umowa najmu","jezyk":"pl"}},
  {"id":2,"vector":[0.9,0.8,0.1,0.0],"payload":{"tytul":"Faktura VAT","jezyk":"pl"}},
  {"id":3,"vector":[0.15,0.25,0.28,0.42],"payload":{"tytul":"Aneks do umowy","jezyk":"pl"}}]}'
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: "status":"completed"
```

### Przepis 5: wyszukiwanie najbliższych

Zapytanie identyczne z punktem 1 daje trafienie 1 (wynik 1.0) i bardzo bliski punkt 3. Punkt 2 jest
odległy i pominięty przez `limit: 2`.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17466 17467 inst
bash $S/api.sh 17466 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}' > /dev/null
bash $S/api.sh 17466 PUT '/collections/dokumenty/points?wait=true' '{"points":[
  {"id":1,"vector":[0.1,0.2,0.3,0.4],"payload":{"tytul":"Umowa najmu","jezyk":"pl"}},
  {"id":2,"vector":[0.9,0.8,0.1,0.0],"payload":{"tytul":"Faktura VAT","jezyk":"pl"}},
  {"id":3,"vector":[0.15,0.25,0.28,0.42],"payload":{"tytul":"Aneks do umowy","jezyk":"pl"}}]}' > /dev/null
bash $S/api.sh 17466 POST /collections/dokumenty/points/search '{"vector":[0.1,0.2,0.3,0.4],"limit":2,"with_payload":true}'
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: "id":1
# oczekiwane: Aneks do umowy
# oczekiwane: qdrant zatrzymany
```

### Przepis 6: filtr po metadanych w scroll

Wszystkie trzy punkty mają `jezyk` równe `pl`.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17468 17469 inst
bash $S/api.sh 17468 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}' > /dev/null
bash $S/api.sh 17468 PUT '/collections/dokumenty/points?wait=true' '{"points":[
  {"id":1,"vector":[0.1,0.2,0.3,0.4],"payload":{"jezyk":"pl"}},
  {"id":2,"vector":[0.9,0.8,0.1,0.0],"payload":{"jezyk":"pl"}},
  {"id":3,"vector":[0.15,0.25,0.28,0.42],"payload":{"jezyk":"pl"}}]}' > /dev/null
bash $S/api.sh 17468 POST /collections/dokumenty/points/scroll '{"filter":{"must":[{"key":"jezyk","match":{"value":"pl"}}]},"limit":10}' \
  | python3 -c "import json,sys; print('punkty:', len(json.load(sys.stdin)['result']['points']))"
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: punkty: 3
```

### Przepis 7: recommend

Punkt 3 jest najbliższy punktowi 1 i zwracany bez podawania wektora zapytania.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17470 17471 inst
bash $S/api.sh 17470 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}' > /dev/null
bash $S/api.sh 17470 PUT '/collections/dokumenty/points?wait=true' '{"points":[
  {"id":1,"vector":[0.1,0.2,0.3,0.4],"payload":{"tytul":"Umowa najmu"}},
  {"id":2,"vector":[0.9,0.8,0.1,0.0],"payload":{"tytul":"Faktura VAT"}},
  {"id":3,"vector":[0.15,0.25,0.28,0.42],"payload":{"tytul":"Aneks do umowy"}}]}' > /dev/null
bash $S/api.sh 17470 POST /collections/dokumenty/points/recommend '{"positive":[1],"limit":1,"with_payload":true}'
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: "id":3
```

### Przepis 8: usunięcie z wait=true i kontrola liczby punktów

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17472 17473 inst
bash $S/api.sh 17472 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}' > /dev/null
bash $S/api.sh 17472 PUT '/collections/dokumenty/points?wait=true' '{"points":[
  {"id":1,"vector":[0.1,0.2,0.3,0.4]},{"id":2,"vector":[0.9,0.8,0.1,0.0]},{"id":3,"vector":[0.15,0.25,0.28,0.42]}]}' > /dev/null
bash $S/api.sh 17472 POST '/collections/dokumenty/points/delete?wait=true' '{"points":[2]}' > /dev/null
bash $S/api.sh 17472 GET /collections/dokumenty | python3 -c "import json,sys; print('punkty po usunięciu:', json.load(sys.stdin)['result']['points_count'])"
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: punkty po usunięciu: 2
```

### Przepis 9: zły wymiar wektora

Wektor trzywymiarowy w kolekcji czterowymiarowej kończy się błędem.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17474 17475 inst
bash $S/api.sh 17474 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}' > /dev/null
bash $S/api.sh 17474 PUT '/collections/dokumenty/points?wait=true' '{"points":[{"id":1,"vector":[0.1,0.2,0.3]}]}'
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: Wrong input
```

### Przepis 10: indeks pola payload

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17476 17477 inst
bash $S/api.sh 17476 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}' > /dev/null
bash $S/api.sh 17476 PUT '/collections/dokumenty/index?wait=true' '{"field_name":"jezyk","field_schema":"keyword"}'
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: "status":"ok"
```

### Przepis 11: migawka kolekcji

Odpowiedź zawiera nazwę pliku `.snapshot`, rozmiar i sumę kontrolną.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17478 17479 inst
bash $S/api.sh 17478 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}' > /dev/null
bash $S/api.sh 17478 PUT '/collections/dokumenty/points?wait=true' '{"points":[{"id":1,"vector":[0.1,0.2,0.3,0.4]}]}' > /dev/null
bash $S/api.sh 17478 POST /collections/dokumenty/snapshots
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: .snapshot
# oczekiwane: checksum
```

### Przepis 12: status kolekcji

`green` oznacza zdrową kolekcję, ale nie mówi nic o indeksowaniu wektorów.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17480 17481 inst
bash $S/api.sh 17480 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}' > /dev/null
bash $S/api.sh 17480 GET /collections/dokumenty
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: "status":"green"
```

### Przepis 13: wyszukiwanie dokładne

Parametr `exact` wymusza pełne przeszukiwanie i służy jako wzorzec trafności.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17482 17483 inst
bash $S/api.sh 17482 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}' > /dev/null
bash $S/api.sh 17482 PUT '/collections/dokumenty/points?wait=true' '{"points":[{"id":1,"vector":[0.1,0.2,0.3,0.4]}]}' > /dev/null
bash $S/api.sh 17482 POST /collections/dokumenty/points/search '{"vector":[0.1,0.2,0.3,0.4],"limit":1,"params":{"exact":true}}'
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: "score"
```

### Przepis 14: import i pomiar na losowych wektorach

Tysiąc wektorów 32-wymiarowych: skrypt wypisuje liczbę, czas, średni czas zapytania i recall.

```bash przepis
S=$SKILL_DIR/scripts
trap 'bash $S/zatrzymaj-qdrant.sh inst > /dev/null 2>&1' EXIT
bash $S/uruchom-qdrant.sh 17484 17485 inst
python3 $S/obciazenie-qdrant.py --port 17484 --punkty 1000 --wymiar 32 --zapytania 10
bash $S/zatrzymaj-qdrant.sh inst
# oczekiwane: zaimportowano: 1000
# oczekiwane: recall@10:
# limit: 300
```

### Przepis 15: skrypt odrzuca porty domyślne

```bash przepis
bash $SKILL_DIR/scripts/uruchom-qdrant.sh 6333 6334 inst || echo "kod-$?"
# oczekiwane: kod-2
```

### Przepis 16: start bez konfiguracji

```bash przepis-bez-uruchomienia
# powód: bez --config-path Qdrant zajmuje domyślny port 6333, który może należeć do instancji innego projektu
qdrant --disable-telemetry
```

## 10. Wydajność w skrócie

Zmierzone na 50 000 wektorów 384D (`Cosine`), Qdrant 1.19.1: import partiami po 1000 punktów z
`?wait=true` trwał 3,9 s, katalog danych 150 MB. Czas zapytania 1,6–1,9 ms, recall@10 równe 1,000;
filtr po polu bez indeksu 3,7 ms, z indeksem 0,5 ms. Wnioski, progi i metody pomiaru:
`references/wydajnosc-i-indeksowanie.md`.

## 11. Qdrant w RAG

Przepływ: osadzenia fragmentów (model poza Qdrant), upsert punktów z payloadem, osadzenie pytania tym
samym modelem, wyszukanie `N` najbliższych, wstawienie ich tekstów do kontekstu modelu językowego. Zasady
projektu payloadu, izolacji danych klientów, cache (`valkey`) i bazy relacyjnej (`postgres`) obok:
`references/rag-i-embeddingi.md`.

## 12. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Dane w `./storage` w bieżącym katalogu | start bez `--config-path` | własny config albo `QDRANT__STORAGE__STORAGE_PATH` |
| Połączenie z cudzą instancją | domyślne porty 6333 i 6334 | własne porty, własny katalog |
| Stary `points_count` po usunięciu | brak `wait=true` | `?wait=true` |
| Błąd 400 `Wrong input` | zły wymiar wektora | zgodny `vectors.size` |
| Bezsensowne wyniki wyszukiwania | różne modele osadzeń | jeden model na kolekcję |
| `indexed_vectors_count` równe 0 | segmenty poniżej progu | norma dla małych kolekcji; `indexing_threshold` |
| Wolne filtrowanie | brak indeksu pola | `PUT .../index` |
| Panel `/dashboard` nie działa | brak `./static` | używaj API |
| Port zajęty po próbie | proces nie zatrzymany | `zatrzymaj-qdrant.sh` |
| Polecenie przerwane kodem 144 | `pkill -f` trafił we własną powłokę | zatrzymuj po PID |
| Brak miejsca na dysku | duży magazyn prób | mały katalog, sprzątanie |
| Zapis do `~` odrzucony | katalog domowy zamknięty | katalog projektu lub `$TMPDIR` |

## 13. Weryfikacja wyniku

1. Kolekcja: `GET /collections/NAZWA` pokazuje `"status":"green"`, a `vectors.size` zgadza się z wymiarem
   modelu embeddera.
2. Punkty: `points_count` po operacji z `?wait=true` odpowiada oczekiwanej liczbie.
3. Wyszukiwanie: dla znanego zapytania (wektor identyczny z istniejącym punktem) wynik najlepszego trafienia
   jest bliski 1.0 przy Cosine; w przeciwnym razie sprawdź, czy wektor zapytania pochodzi z tego samego modelu.
4. Filtr: liczba wyników `scroll` z filtrem i bez niego odpowiada rzeczywistemu rozkładowi wartości pola.
5. Trafność: recall@10 względem `"exact":true` co najmniej 0,95 na własnych danych.
6. Migawka: plik `.snapshot` istnieje i ma niezerowy rozmiar.
7. Po pracy: instancja zatrzymana, port wolny, dane prób usunięte, instancja innego projektu nietknięta.

## 14. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Zbuduj indeks semantyczny dokumentów” | własna instancja, kolekcja o wymiarze embeddera, upsert partiami z `wait=true`, test wyszukiwania |
| „RAG per klient” | pole `klient` w payloadzie, indeks pola, filtr w każdym zapytaniu |
| „Znajdź podobne produkty” | `recommend` po ID albo `search` wektorem produktu |
| „Wyniki są bezsensowne” | sprawdź model osadzeń zapytania i dokumentów, wymiar, metrykę |
| „Zapytania są wolne” | `indexed_vectors_count`, indeks pola, `hnsw_ef`, pomiar `obciazenie-qdrant.py` |
| „Zrób kopię kolekcji” | `POST .../snapshots`, sprawdzenie pliku |
| „Czy wystarczy pgvector?” | mały zbiór obok danych relacyjnych: tak, w `postgres` |
| „Port 6333 albo 6335 odpowiada” | to nie Twoja instancja; uruchom własną na innych portach |

## 15. Pytania i odpowiedzi

**Czy Qdrant liczy osadzenia z tekstu?** Nie. Potrzebny jest osobny model osadzeń; Qdrant przechowuje
i przeszukuje gotowe wektory.

**Jaką metrykę wybrać?** `Cosine` jest bezpiecznym wyborem dla większości modeli tekstu; `Dot` ma sens,
gdy model normalizuje wektory do długości 1.

**Dlaczego `indexed_vectors_count` wynosi 0?** Segmenty są mniejsze niż `indexing_threshold`, więc Qdrant
przeszukuje je liniowo. Dla małych kolekcji to zamierzone zachowanie.

**Czy panel WWW działa na serwerze?** Nie, brakuje katalogu `./static`. Używaj API.

**Czy mogę użyć domyślnych portów?** Nie bez sprawdzenia; mogą należeć do instancji innego projektu.
Używaj własnych portów.

**Jak przenieść kolekcję?** Migawka (`POST .../snapshots`), plik z `storage_path/snapshots/NAZWA/`,
odtworzenie `POST .../snapshots/recover` na docelowej instancji.

**Jak ograniczyć wyniki do jednego klienta?** Pole `klient` w payloadzie, indeks pola i filtr
`must` w każdym zapytaniu.

## 16. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/api-rest.md](references/api-rest.md) | gdy potrzebujesz kształtu żądań: kolekcje, punkty, wyszukiwanie, filtry, snapshoty |
| [references/instancja-i-konfiguracja.md](references/instancja-i-konfiguracja.md) | gdy uruchamiasz instancję, wybierasz porty, katalog danych i zmienne `QDRANT__` |
| [references/rag-i-embeddingi.md](references/rag-i-embeddingi.md) | gdy budujesz RAG, projektujesz payload albo izolację danych klientów |
| [references/wydajnosc-i-indeksowanie.md](references/wydajnosc-i-indeksowanie.md) | gdy zapytania są wolne, mierzysz recall albo ustawiasz indeksowanie |
| [scripts/uruchom-qdrant.sh](scripts/uruchom-qdrant.sh) | gdy uruchamiasz własną instancję w tle |
| [scripts/zatrzymaj-qdrant.sh](scripts/zatrzymaj-qdrant.sh) | gdy zatrzymujesz instancję po PID |
| [scripts/api.sh](scripts/api.sh) | gdy wysyłasz żądania REST do własnej instancji |
| [scripts/obciazenie-qdrant.py](scripts/obciazenie-qdrant.py) | gdy mierzysz czas zapytań i recall na losowych wektorach |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qdrant` · danaco-id-0202 · plik `SKILL.md`
