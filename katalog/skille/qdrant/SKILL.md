---
name: qdrant
description: "Wektorowa baza danych Qdrant 1.19 (REST na 6333, gRPC na 6334) do wyszukiwania semantycznego i RAG — przechowuje osadzenia (embeddingi) dokumentów/fragmentów tekstu z metadanymi (payload) i znajduje najbardziej podobne wektory do zapytania. Sięgaj po ten skill, gdy trzeba zbudować indeks semantyczny dokumentów (wyszukiwanie „po znaczeniu\", nie po dokładnym słowie), wspomóc odpowiedź modelu językowego kontekstem z bazy wiedzy (RAG), albo znaleźć podobne rekordy po osadzeniu wektorowym. UWAGA: port 6333/6334 może być zajęty inną, produkcyjną instancją Qdrant tego serwera (dane innego projektu Danaco) — nie zakładaj z góry, że jest wolny ani że jest zajęty, zawsze sprawdź (sekcja 2) i nigdy nie łącz się testowo z instancją, której nie uruchomiłeś sam; do prób zawsze uruchamiaj własną, odizolowaną instancję na innym porcie z własnym katalogiem danych."
---

# qdrant — wektorowa baza danych do wyszukiwania semantycznego i RAG

## 1. Do czego służy, mocne strony, kiedy NIE używać

Qdrant to baza danych wyspecjalizowana w przechowywaniu i przeszukiwaniu wektorów (osadzeń/embeddingów) —
liczbowych reprezentacji znaczenia tekstu (albo obrazu, dźwięku), produkowanych przez model osadzeń
(embedder). Zamiast szukać dokumentów po dokładnym dopasowaniu słów (jak `grep`/SQL `LIKE`), Qdrant
znajduje dokumenty, których wektor jest **najbliżej** wektora zapytania w przestrzeni wielowymiarowej —
czyli dokumenty o zbliżonym ZNACZENIU, nawet gdy nie dzielą ani jednego wspólnego słowa. Wersja na
serwerze: **1.19.1** (`qdrant --version`).

**Mocne strony:**
- **Wyszukiwanie po podobieństwie semantycznym** (`/points/search`) — rdzeń dowolnego systemu RAG
  (Retrieval-Augmented Generation): znajdź `N` fragmentów najbardziej związanych z pytaniem, wstaw je
  do kontekstu modelu językowego przed wygenerowaniem odpowiedzi.
- **Payload obok wektora** — każdy punkt (wektor) niesie dowolne metadane JSON (tytuł, źródło, data,
  język, uprawnienia dostępu) — wyszukiwanie można łączyć z filtrem po tych polach (`must`/`should`/
  `must_not`) — sprawdzone w próbie: filtr `jezyk = "pl"` na `scroll` zwrócił poprawnie dopasowane punkty.
- **Indeksowanie pól payload** (`/collections/.../index`) — przyspiesza filtrowanie po konkretnym polu
  na dużych kolekcjach, tak jak indeks w bazie relacyjnej.
- **`recommend`** — znajdź punkty podobne do już znanych punktów (po ID), bez konieczności ponownego
  liczenia wektora zapytania — użyteczne do „pokaż więcej takich jak ten”.
- **Migawki (`snapshots`)** — kopia zapasowa całej kolekcji do pliku, do przenoszenia/odtwarzania.
- **REST (port 6333) i gRPC (port 6334)** — REST wystarcza do większości zadań (prosty JSON przez `curl`),
  gRPC dla bibliotek klienckich wymagających wydajniejszego protokołu binarnego przy dużym ruchu.

**Kiedy NIE używać / czym zastąpić:**
- **Do prostego cache/kolejki/licznika** — od tego jest **`valkey`** (osobny skill), nie Qdrant.
- **Do dokładnego wyszukiwania tekstowego (słowo, fraza, regex)** — `grep`/`rg`/pełnotekstowe indeksy
  bazy relacyjnej są prostsze i szybsze dla dopasowania dosłownego; Qdrant ma sens dopiero, gdy zapytanie
  i dokument mogą być sformułowane różnymi słowami o tym samym znaczeniu.
- **Bez wcześniej policzonych wektorów** — Qdrant sam NIE liczy osadzeń z tekstu; potrzebny osobny model
  embeddera (np. skill `osadzenia-pl` — MMLW RoBERTa large, `/danaco/programy/modele/tekst/mmlw-retrieval-roberta-large`
  — albo biblioteka `transformers`/`sentence-transformers` w odpowiednim środowisku Python) PRZED wstawieniem
  punktów. Ten skill dotyczy samej bazy wektorowej, nie liczenia osadzeń.
- **Jako główny magazyn danych biznesowych** — payload w Qdrant jest wygodny do metadanych powiązanych
  z wektorem, ale to nie zamiennik PostgreSQL dla danych transakcyjnych/relacyjnych.
- **Testowo na porcie produkcyjnym 6333/6334** — patrz ostrzeżenie we frontmatterze; zawsze osobna
  instancja testowa (sekcja 2).

## 2. Uruchamianie na serwerze Nexusa

```
/danaco/programy/serwery/qdrant/qdrant --version   # qdrant 1.19.1
```
Polecenie jest w PATH jako `qdrant`; program leży pod `/danaco/programy/serwery/qdrant/qdrant`.

**Port 6333 (REST) i 6334 (gRPC) mogą być zajęte przez inną, produkcyjną instancję** z realnymi
kolekcjami innego projektu Danaco — nie zakładaj z góry ani że są wolne, ani że są zajęte. **Zawsze sprawdź to przed pracą**:
```bash
ss -tlnp | grep -E '6333|6334'
curl -s http://127.0.0.1:6333/collections   # jeśli odpowiada — to NIE Twoja instancja testowa
```
Do prób uruchamiaj WŁASNĄ instancję na wysokich portach, z własnym katalogiem magazynu:
```bash
mkdir -p przechowywanie
cat > config.yaml <<EOF
storage:
  storage_path: $(pwd)/przechowywanie
service:
  http_port: 16333
  grpc_port: 16334
  host: 127.0.0.1
log_level: WARN
EOF
qdrant --config-path config.yaml &
```
Bez sieci zewnętrznej — Qdrant nie łączy się z niczym poza swoim własnym API; bezpieczne w piaskownicy,
o ile port i katalog danych są własne, izolowane od instancji produkcyjnej.

## 3. Przegląd API istotnego w praktyce (REST, port testowy 16333)

| Wywołanie | Działanie |
|---|---|
| `PUT /collections/NAZWA` z `{"vectors":{"size":N,"distance":"Cosine"}}` | Tworzy kolekcję o wektorach wymiaru `N` i metryce podobieństwa (`Cosine`, `Euclid`, `Dot`, `Manhattan`). Rozmiar `N` musi zgadzać się z wymiarem osadzeń modelu embeddera (np. 384, 768, 1024, 1536 — zależnie od modelu). |
| `PUT /collections/NAZWA/points?wait=true` z `{"points":[{"id":..,"vector":[...],"payload":{...}}]}` | Wstawia/aktualizuje punkty (upsert — istniejące ID nadpisuje). `wait=true` czeka na potwierdzenie zapisu przed odpowiedzią — ważne przy skryptach, które od razu odpytują dane. |
| `POST /collections/NAZWA/points/search` z `{"vector":[...],"limit":N,"with_payload":true}` | Zwraca `N` punktów najbliższych podanemu wektorowi, posortowanych malejąco po `score` (im bliżej 1.0 przy Cosine, tym bardziej podobne). |
| `POST /collections/NAZWA/points/scroll` z `{"filter":{...},"limit":N}` | Przegląda punkty spełniające filtr payload (bez liczenia podobieństwa wektorowego) — do przeglądania/eksportu danych, nie do wyszukiwania semantycznego. |
| `POST /collections/NAZWA/points/recommend` z `{"positive":[ID,...],"limit":N}` | Zwraca punkty podobne do już istniejących (po ID), opcjonalnie z `"negative":[ID,...]` do odrzucenia kierunku. |
| `PUT /collections/NAZWA/index` z `{"field_name":"pole","field_schema":"keyword"/"integer"/"float"/...}` | Zakłada indeks na polu payload — przyspiesza filtrowanie na dużych kolekcjach. |
| `POST /collections/NAZWA/points/delete` z `{"points":[ID,...]}` | Usuwa punkty po ID (asynchronicznie — `status:"acknowledged"` nie gwarantuje natychmiastowej widoczności, patrz pułapki). |
| `GET /collections/NAZWA` | Status kolekcji: liczba punktów, konfiguracja HNSW, stan optymalizatora (`status:"green"` = zdrowa). |
| `POST /collections/NAZWA/snapshots` | Tworzy migawkę kolekcji do pliku w `storage_path/snapshots/NAZWA/` — kopia zapasowa/eksport. |
| `filter.must`/`should`/`must_not` | Logika filtra payload: `must` = warunek wymagany (AND), `should` = co najmniej jeden (OR), `must_not` = wykluczenie. Wewnątrz: `{"key":"pole","match":{"value":X}}` (dopasowanie dokładne), `{"key":"pole","range":{"gte":X,"lte":Y}}` (zakres liczbowy). |

Web UI (panel przeglądarkowy) dostępny pod `http://ADRES:PORT/dashboard`, o ile katalog statyczny
interfejsu jest obecny w instalacji — w próbie na tym serwerze log ostrzegał „Static content folder for
Web UI './static' does not exist”, więc na danaco-nexus dashboard **nie działa** — zarządzanie wyłącznie
przez API (`curl`/klient biblioteczny), nie przez przeglądarkę.

## 4. Przepisy krok po kroku (instancja testowa port 16333)

Wektory testowe
mają celowo mały wymiar (4) tylko do zademonstrowania mechaniki API — w realnym użyciu wymiar wynika
z modelu embeddera (typowo 384–1536).

Przepisy z linią „Wynik próby" zostały faktycznie uruchomione na tym serwerze w tej sesji; pozostałe
(11, 12) to udokumentowane wzorce poleceń, nieprzetestowane osobnym uruchomieniem — rozróżniaj je po
obecności tej linii.

### Przepis 1 — uruchomić izolowaną instancję i sprawdzić, że żyje

```bash
qdrant --config-path config.yaml &
sleep 2
curl -s http://127.0.0.1:16333/
```
Wynik próby: baner startowy z wersją `1.19.1`, potem `{"title":"qdrant - vector search engine",
"version":"1.19.1",...}` — gotowy do przyjmowania żądań ok. 2 sekundy od startu.

### Przepis 2 — założyć kolekcję z metryką dopasowaną do modelu embeddera

```bash
curl -s -X PUT http://127.0.0.1:16333/collections/dokumenty -H 'Content-Type: application/json' -d '{
  "vectors": {"size": 4, "distance": "Cosine"}
}'
```
Wynik próby: `{"result":true,"status":"ok",...}`. **Cosine** jest domyślnym, bezpiecznym wyborem dla
większości modeli osadzeń tekstu (mierzy kąt między wektorami, niewrażliwe na długość wektora); `Dot`
bywa szybsze obliczeniowo, jeśli model embeddera z góry normalizuje wektory do długości 1.

### Przepis 3 — wstawić punkty (wektory + metadane)

```bash
curl -s -X PUT "http://127.0.0.1:16333/collections/dokumenty/points?wait=true" \
  -H 'Content-Type: application/json' -d '{
    "points": [
      {"id": 1, "vector": [0.1,0.2,0.3,0.4], "payload": {"tytul": "Umowa najmu", "jezyk": "pl"}},
      {"id": 2, "vector": [0.9,0.8,0.1,0.0], "payload": {"tytul": "Faktura VAT", "jezyk": "pl"}},
      {"id": 3, "vector": [0.15,0.25,0.28,0.42], "payload": {"tytul": "Aneks do umowy", "jezyk": "pl"}}
    ]
  }'
```
Wynik próby: `{"result":{"operation_id":1,"status":"completed"},"status":"ok",...}` — `wait=true`
zapewnił, że `status` to `"completed"`, nie tylko `"acknowledged"` (patrz pułapki, punkt o asynchroniczności).

### Przepis 4 — wyszukać najbardziej podobne dokumenty do zapytania

```bash
curl -s -X POST http://127.0.0.1:16333/collections/dokumenty/points/search \
  -H 'Content-Type: application/json' -d '{
    "vector": [0.1,0.2,0.3,0.4], "limit": 2, "with_payload": true
  }'
```
Wynik próby: punkt `id:1` (`score: 1.0` — identyczny wektor) i `id:3` (`score: 0.9929` — bardzo bliski),
punkt `id:2` (odległy wektor, "Faktura VAT") poprawnie pominięty przez `limit: 2`. To rdzeń RAG: wektor
zapytania (policzony tym samym modelem embeddera co dokumenty) → `N` najbardziej trafnych fragmentów →
wstawione do kontekstu modelu językowego przed odpowiedzią.

### Przepis 5 — połączyć wyszukiwanie semantyczne z filtrem po metadanych

```bash
curl -s -X POST http://127.0.0.1:16333/collections/dokumenty/points/scroll \
  -H 'Content-Type: application/json' -d '{
    "filter": {"must": [{"key": "jezyk", "match": {"value": "pl"}}]},
    "limit": 10, "with_payload": true
  }'
```
Wynik próby: wszystkie 3 punkty (wszystkie mają `jezyk: "pl"`). Ten sam wzorzec filtra `filter` działa
też wewnątrz `/points/search` (wyszukiwanie semantyczne ZAWĘŻONE do podzbioru spełniającego warunek —
np. „znajdź najbardziej podobne dokumenty, ale tylko po polsku” albo „tylko dla klienta X”).

### Przepis 6 — założyć indeks na polu payload przed filtrowaniem na dużej kolekcji

```bash
curl -s -X PUT http://127.0.0.1:16333/collections/dokumenty/index \
  -H 'Content-Type: application/json' -d '{"field_name": "jezyk", "field_schema": "keyword"}'
```
Wynik próby: `{"result":{"operation_id":3,"status":"acknowledged"},...}`. Bez indeksu filtrowanie po
polu payload wymaga przejrzenia wszystkich punktów (liniowo); z indeksem — szybkie wyszukanie. Zakładaj
indeks na każdym polu payload używanym w `filter` na kolekcjach powyżej kilku tysięcy punktów.

### Przepis 7 — znaleźć punkty podobne do już znanych (recommend)

```bash
curl -s -X POST http://127.0.0.1:16333/collections/dokumenty/points/recommend \
  -H 'Content-Type: application/json' -d '{"positive": [1], "limit": 2, "with_payload": true}'
```
Wynik próby: `id:3` (`score: 0.9929`, "Aneks do umowy") — najbliższy do punktu `id:1` ("Umowa najmu"),
bez podawania jawnego wektora zapytania. Wzorzec „pokaż więcej takich jak ten dokument” — użyteczny w
interfejsie, gdzie użytkownik wskazuje istniejący element, nie wpisuje zapytania tekstowego.

### Przepis 8 — usunąć punkty i zweryfikować efekt (uwaga na asynchroniczność)

```bash
curl -s -X POST http://127.0.0.1:16333/collections/dokumenty/points/delete \
  -H 'Content-Type: application/json' -d '{"points": [2]}'
# {"result":{"operation_id":4,"status":"acknowledged"}} — BEZ wait=true!
curl -s http://127.0.0.1:16333/collections/dokumenty | python3 -c \
  "import json,sys; print(json.load(sys.stdin)['result']['points_count'])"
```
Wynik próby: `status:"acknowledged"` (nie `"completed"`) bez `wait=true` w URL, i bezpośrednio po tym
`points_count` może jeszcze pokazywać starą liczbę (operacja w toku). **Zawsze dodawaj `?wait=true`
do URL operacji zapisu/usunięcia** (`points/delete?wait=true`, `points?wait=true`), jeśli kolejny krok
skryptu natychmiast odpytuje wynik tej zmiany — inaczej możliwy odczyt stanu sprzed zakończenia operacji.

### Przepis 9 — kopia zapasowa kolekcji (migawka)

```bash
curl -s -X POST http://127.0.0.1:16333/collections/dokumenty/snapshots
```
Wynik próby: `{"result":{"name":"dokumenty-...-2026-09-28-08-41-32.snapshot","size":248320,
"checksum":"4fa43ff3..."},"status":"ok",...}` — plik `.snapshot` zapisany w
`storage_path/snapshots/dokumenty/`. Do odtworzenia: `POST /collections/NAZWA/snapshots/recover` z
`{"location":"file:///sciezka/do/pliku.snapshot"}` na docelowej instancji.

### Przepis 10 — sprawdzić stan zdrowia kolekcji przed poleganiem na wyniku

```bash
curl -s http://127.0.0.1:16333/collections/dokumenty | python3 -m json.tool
```
Kluczowe pola do sprawdzenia: `status` (`"green"` = zdrowa, `"yellow"`/`"red"` = optymalizacja w toku/
problem), `points_count` (rzeczywista liczba punktów), `indexed_vectors_count` (ile wektorów ma już
zbudowany indeks HNSW — przy małych kolekcjach może być `0`, bo Qdrant przechodzi na dokładne
przeszukanie liniowe poniżej progu `full_scan_threshold`, co jest zamierzonym zachowaniem, nie błędem).

### Przepis 11 — łańcuch pełnego przepływu RAG (szkic integracji)

```bash
# 1. policz osadzenie fragmentu tekstu modelem embeddera (poza tym skillem — środowisko z modelem)
# 2. wstaw wektor + tekst źródłowy w payload:
curl -s -X PUT "http://127.0.0.1:16333/collections/wiedza/points?wait=true" \
  -H 'Content-Type: application/json' -d '{"points":[{"id":101,"vector":[...],"payload":{"tekst":"...","zrodlo":"plik.md"}}]}'
# 3. w chwili pytania użytkownika policz wektor pytania tym samym modelem, wyszukaj:
curl -s -X POST "http://127.0.0.1:16333/collections/wiedza/points/search" \
  -H 'Content-Type: application/json' -d '{"vector":[...],"limit":5,"with_payload":true}'
# 4. wklej payload.tekst znalezionych punktów do kontekstu modelu językowego przed wygenerowaniem odpowiedzi
```
Kluczowa zasada: **wektor zapytania i wektory dokumentów muszą pochodzić z DOKŁADNIE TEGO SAMEGO modelu
embeddera** — mieszanie modeli (albo nawet różnych wersji tego samego modelu) daje wektory w
niekompatybilnych przestrzeniach, a wynik wyszukiwania staje się losowy bez błędu ostrzegawczego.

### Przepis 12 — sprzątanie instancji testowej po zakończeniu zadania

```bash
pgrep -af "/danaco/programy/serwery/qdrant/qdrant"   # znajdź PID własnej instancji testowej po pełnej ścieżce
kill PID
ss -tlnp | grep -E '16333|16334' || echo "zatrzymany"
curl -s http://127.0.0.1:6333/collections     # potwierdzenie: produkcyjna instancja nietknięta
```
Wynik próby: instancja testowa zatrzymana, port zwolniony; jeśli w danym momencie na 6333 działa też
instancja produkcyjna innego projektu, ten sam `curl` po zamknięciu instancji testowej nadal zwraca jej
kolekcje bez zmian — potwierdzenie pełnej izolacji między testem a produkcją. **Zawsze dopasowuj `pgrep`
po pełnej ścieżce binarium, nie po samym słowie „qdrant”** — luźny wzorzec może przypadkowo dopasować
niepowiązany proces powłoki zawierający to słowo w treści polecenia.

## 4a. Pomiary i decyzje (sprawdzone 02.10.2026, Qdrant 1.19.1)

Kolekcja `dok`: 50 000 wektorów 384D (`Cosine`, dane skupione wokół 500 centrów jak embeddingi
zdań), payload `klient` (100 wartości), import partiami po 1000 punktów z `?wait=true` — **3,9 s**,
katalog danych 150 MB. Wzorzec trafności: to samo zapytanie z `"params": {"exact": true}`.

| Stan | recall@10 | czas / zapytanie |
|---|---|---|
| zaraz po imporcie: `indexed_vectors_count: 0` (8 segmentów poniżej progu `indexing_threshold: 10000` KB) | 1,000 (przeszukiwanie pełne) | 1,9 ms |
| po `PATCH /collections/dok {"optimizers_config": {"indexing_threshold": 1000}}` → `indexed_vectors_count: 50000` | 1,000 | 1,6 ms |
| filtr `klient = 7` (1% punktów), bez indeksu pola | **10/10 wyników**, recall 1,000 | 3,7 ms |
| ten sam filtr po `PUT /collections/dok/index {"field_name": "klient", "field_schema": "integer"}` | 10/10 | **0,5 ms** |

Wnioski:
- `status: green` nie znaczy „zaindeksowane” — sprawdzaj `indexed_vectors_count` względem
  `points_count`. Do kilkudziesięciu tysięcy punktów przeszukiwanie pełne jest wystarczająco
  szybkie; dla setek tysięcy i więcej upewnij się, że HNSW powstał (próg albo czas na optymalizację).
- **Filtrowanie w Qdrant nie gubi wyników** (planer łączy filtr z grafem HNSW) — inaczej niż
  pgvector bez `iterative_scan` (skill `postgresql-rozszerzenia` §4a.2, tam 0 wyników). Dla
  izolacji danych klientów (RAG per klient) indeks pola payload jest obowiązkowy: 7× szybciej.
- Mierz trafność na własnych danych: zapytania z `"exact": true` jako wzorzec, recall@10
  docelowo ≥ 0,95; przy spadku podnieś `hnsw_ef` w zapytaniu lub `m`/`ef_construct` kolekcji.
- Port REST/gRPC dobieraj z przydzielonego zakresu (tu 17096/17097), dane w katalogu roboczym;
  zatrzymanie po PID zapisanym przy starcie.

## 5. Jakość, wydajność, limity i pułapki

- **Wydajność (z prób):** start instancji do gotowości ~2 s, upsert kilku punktów i wyszukiwanie —
  pojedyncze milisekundy. Na realnych kolekcjach z milionami punktów czas wyszukiwania rośnie
  logarytmicznie dzięki indeksowi HNSW (nie liniowo), o ile `indexed_vectors_count` faktycznie dogonił
  `points_count` — po dużym imporcie sprawdź `optimizer_status` przed uznaniem wydajności za docelową.
- **Pułapka — asynchroniczność zapisu bez `wait=true`.** Patrz przepis 8 — operacja może zwrócić
  `"acknowledged"` zanim faktycznie jest widoczna w kolejnym zapytaniu. Zawsze `?wait=true` w skryptach
  liniowych (zapisz → od razu odczytaj).
- **Pułapka — niezgodny wymiar wektora.** Wstawienie punktu z wektorem o innej długości niż
  zadeklarowana przy tworzeniu kolekcji (`vectors.size`) kończy się błędem 400 — zawsze dopasuj wymiar
  kolekcji do wymiaru wyjściowego modelu embeddera PRZED masowym importem, nie po nim.
  Wynik: `{"status":{"error":"Wrong input: ..."}}`.
- **Pułapka — mieszanie modeli embedderów w jednej kolekcji** (przepis 11) — brak błędu, ale wyniki
  wyszukiwania stają się bezsensowne. Trzymaj jeden model na kolekcję; przy zmianie modelu embeddera
  zbuduj nową kolekcję i przeindeksuj całość, nie dopisuj nowych wektorów starym modelem do istniejącej.
- **Limit dysku:** na tym serwerze przestrzeń jest współdzielona i ograniczona — magazyn Qdrant (`storage_path`) rośnie z liczbą
  i wymiarem wektorów; przy próbach zawsze osobny, mały katalog w `.tmp/`, usuwany po zakończeniu
  (`/bin/rm -rf przechowywanie/` — pamiętaj, że zwykłe `rm` na tym serwerze przenosi do kosza, nie zwalnia
  faktycznie miejsca).
- **Port 6333/6334 może być zajęty przez inny projekt** — patrz sekcja 2, zawsze sprawdź zamiast zakładać;
  połączenie się z cudzą działającą instancją i praca na niej grozi bezpośrednim uszkodzeniem danych
  innego zespołu (danaco-lex).

## 6. Łączenie z innymi programami serwera

- **Model embeddera** (`osadzenia-pl` — MMLW RoBERTa large, `/danaco/programy/modele/tekst/mmlw-retrieval-roberta-large`) —
  krok PRZED tym skillem: zamiana tekstu na wektor. Qdrant sam nie liczy osadzeń.
- **`valkey`** — warstwa cache PRZED Qdrant dla często powtarzanych zapytań (cache wyniku wyszukiwania po
  hashu zapytania), jeśli obciążenie wyszukiwaniem semantycznym jest wysokie.
- **`postgres`/`psql`** — pełne dane źródłowe dokumentów (treść, uprawnienia, historia); Qdrant trzyma
  wektor + wybrane metadane do filtrowania, nie musi dublować całej treści w payload dla dużych dokumentów
  (payload rozdymia magazyn — lepiej trzymać ID rekordu w PostgreSQL i dociągać pełną treść stamtąd po
  znalezieniu trafienia).
- **`jq`** — przetwarzanie odpowiedzi JSON z API Qdrant w skryptach powłoki bez Pythona.

## 7. Weryfikacja wyniku

1. **Kolekcja utworzona poprawnie:** `GET /collections/NAZWA` → `status:"green"`, `config.params.vectors.
   size` zgodny z wymiarem modelu embeddera.
2. **Punkty faktycznie zapisane:** `points_count` po operacji `?wait=true` odpowiada oczekiwanej liczbie.
3. **Wyszukiwanie zwraca sensowne wyniki:** dla znanego zapytania testowego (np. wektor identyczny z
   istniejącym punktem) `score` najlepszego trafienia powinien być bliski `1.0` (przy metryce Cosine) —
   jeśli nie, sprawdź czy wektor zapytania faktycznie pochodzi z tego samego modelu co dane w kolekcji.
4. **Filtr payload działa zgodnie z oczekiwaniem:** porównaj liczbę wyników `scroll` z filtrem i bez —
   różnica powinna odpowiadać rzeczywistej dystrybucji wartości pola w danych.
5. **Migawka odtwarzalna:** po `POST .../snapshots` sprawdź istnienie pliku w `storage_path/snapshots/`
   i jego niezerowy rozmiar przed uznaniem kopii zapasowej za wiarygodną.

## 8. Licencja

Qdrant jest udostępniony na licencji **Apache License 2.0** (wolna, permisywna licencja open source,
bez ograniczeń komercyjnych) dla silnika samodzielnie hostowanego (self-hosted) — dokładnie tak, jak
jest uruchamiany na serwerze Danaco. (Niektóre dodatkowe funkcje chmurowe oferowane przez firmę Qdrant
jako usługa SaaS mają osobne warunki komercyjne, ale nie dotyczą to samodzielnie uruchomionego silnika
opisanego w tym skillu).
