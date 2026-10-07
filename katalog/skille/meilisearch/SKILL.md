---
name: meilisearch
description: "Meilisearch 1.54 — wyszukiwarka pełnotekstowa z tolerancją literówek dla sklepów i serwisów: izolowana instancja z kluczem głównym, import i zadania asynchroniczne (HTTP 202 nie znaczy sukces — zadanie bywa failed), ustawienia indeksu (searchableAttributes, filtry, sortowanie, fasety, synonimy, reguły rankingu, typoTolerance), klucze API tylko do wyszukiwania dla frontendu, stronicowanie i limit 1000. Uczy jakości wyszukiwania po polsku: litera ł nie jest sprowadzana do l („lodz” nie znajduje „Łódź”), brak odmiany („kubków”), kody SKU dzielone na słowa — z poprawkami sprawdzonymi na serwerze. Sięgaj, gdy pada: wyszukiwarka, Meilisearch, wyszukiwanie w sklepie, literówki w wyszukiwaniu, fasety, filtrowanie wyników, search-as-you-type."
license: "Meilisearch Community Edition — MIT."
---

# meilisearch — wyszukiwarka z tolerancją literówek

## 1. Do czego służy i kiedy sięgać

Meilisearch to serwer wyszukiwania (REST/JSON) zoptymalizowany pod wyszukiwanie „w trakcie
pisania”: wyniki w milisekundach, literówki, fasety, filtry. Dane źródłowe zostają w bazie
sklepu/CMS; Meilisearch trzyma kopię przygotowaną do wyszukiwania.

| Potrzeba | Wybór |
|---|---|
| wyszukiwarka produktów/artykułów dla użytkowników, literówki, fasety | **Meilisearch** |
| wyszukiwanie znaczeniowe („coś na prezent dla mamy”), RAG | `qdrant` (wektory) |
| proste `LIKE` w panelu administracyjnym | PostgreSQL `pg_trgm` (skill `postgresql`) |
| analityka i agregacje | `duckdb`, PostgreSQL |

## 2. Na serwerze (sprawdzone 02.10.2026)

```bash
meilisearch --version                       # meilisearch 1.54.0
MK=$(openssl rand -hex 16); echo "$MK" > .mk; chmod 600 .mk     # klucz główny ≥ 16 bajtów, nigdy na ekran
nohup meilisearch --db-path ./dane --http-addr 127.0.0.1:17090 --master-key "$MK" \
  --no-analytics --env development > ms.log 2>&1 &
curl -s http://127.0.0.1:17090/health      # {"status":"available"} po ~1 s
```

Port z własnego zakresu, nasłuch `127.0.0.1`, dane w katalogu roboczym (100 tys. prostych
dokumentów ≈ 51 MB). Zatrzymanie: PID z `ss -ltnp | /usr/bin/grep :17090`. `--env production`
wymaga klucza głównego i wyłącza podgląd w przeglądarce.

W przykładach: `A="Authorization: Bearer $(cat .mk)"`, `U=http://127.0.0.1:17090`.

## 3. Co odróżnia dobrą wyszukiwarkę

1. **Trafność sprawdzona zestawem zapytań** (prawdziwe frazy użytkowników: bez polskich znaków,
   z literówką, w innej odmianie, kod produktu) z oczekiwanymi wynikami na pierwszych miejscach —
   uruchamianym po każdej zmianie ustawień.
2. **Jawne `searchableAttributes` w kolejności ważności** (nazwa przed opisem) i
   `displayedAttributes` bez danych wewnętrznych.
3. **Filtry i sortowanie zadeklarowane** przed użyciem; fasety do panelu filtrów.
4. **Frontend tylko z kluczem `search`** ograniczonym do indeksu; klucz główny wyłącznie na serwerze.
5. **Każda operacja zapisu potwierdzona statusem zadania**, nie kodem HTTP.

## 4. Przepisy (sprawdzone 02.10.2026)

### 4.1 Import i zadania asynchroniczne

```bash
curl -s -X POST "$U/indexes/produkty/documents?primaryKey=id" -H "$A" -H 'Content-Type: application/json' --data-binary @produkty.json
# HTTP 202 {"taskUid":0,…,"status":"enqueued"}
curl -s $U/tasks/0 -H "$A"      # status: succeeded, duration PT0.28S
```

Każdy zapis (dokumenty, ustawienia, usunięcie) to **zadanie w kolejce**. Odpowiedź 202 oznacza
tylko przyjęcie. Sprawdzone: dokument bez pola `id` → **HTTP 202**, a zadanie →
`failed`, `error.code = missing_document_id`. Skrypt musi odpytywać `GET /tasks/{uid}` do stanu
`succeeded`/`failed`:

```bash
czekaj(){ while :; do s=$(curl -s $U/tasks/$1 -H "$A" | python3 -c "import sys,json;d=json.load(sys.stdin);print(d['status'],(d.get('error') or {}).get('code',''))"); case $s in succeeded*|failed*) echo "$s"; break;; esac; sleep 0.3; done; }
```

Import 100 000 dokumentów (8,8 MB JSON) jednym żądaniem: zadanie **12,8 s**; potem zapytanie
4 ms. Duże katalogi wysyłaj partiami (np. 10–50 tys.), każdą z kontrolą statusu; klucz główny
indeksu ustal przy pierwszym imporcie (`primaryKey`).

### 4.2 Ustawienia indeksu

```bash
curl -s -X PATCH $U/indexes/produkty/settings -H "$A" -H 'Content-Type: application/json' -d '{
  "searchableAttributes": ["nazwa", "sku", "opis", "szukaj_ascii"],
  "displayedAttributes": ["id", "nazwa", "cena", "kategoria", "sku"],
  "filterableAttributes": ["kategoria", "cena", "sku"],
  "sortableAttributes": ["cena"],
  "typoTolerance": {"disableOnAttributes": ["sku"]},
  "synonyms": {"kubek": ["kubki", "kubków"], "kubki": ["kubek"], "kubków": ["kubek"]}
}'
```

Zmiana `searchableAttributes`, `filterableAttributes` i synonimów przebudowuje indeks — na dużych
zbiorach to minuty; czekaj na zadanie. Filtr lub sortowanie po atrybucie niezadeklarowanym kończy
się błędem z nazwą brakującego ustawienia.

### 4.3 Polski: litera ł, odmiana, kody

Katalog 6 produktów („Kubek ceramiczny Łódź”, „Kubki termiczne stalowe”, „Żółty kubek…”, …),
ustawienia domyślne:

| Zapytanie | Wynik (id) | Dlaczego |
|---|---|---|
| `Łódź`, `Łodz` | [1] | dokładne / ó→o normalizowane |
| `lodz`, `Lodz`, `lodzki` | **[]** | **ł nie jest sprowadzane do l**, a 4 litery to za mało na literówkę |
| `krakow`, `bawelna` | [3] | ó, ł w dłuższych słowach ratuje tolerancja 1 literówki (≥ 5 znaków) |
| `Wroclaw` | [6] | jak wyżej |
| `kubków` | [2] | **brak odmiany** — tylko dokument z tą formą w opisie |
| `KUB-300` | [1, 2, 5] | kod dzielony na `KUB` i `300`; `KUB` pasuje do wszystkich kubków |

Poprawki (sprawdzone):
- **Pole ASCII**: przy imporcie dodaj `szukaj_ascii` = nazwa + opis z zamianą
  `ąćęłńóśźż→acelnoszz` i umieść je na końcu `searchableAttributes` → `lodz` znajduje [1].
- **Synonimy dla form fleksyjnych** najważniejszych słów (nazwy kategorii, typy produktów) →
  `kubków` i `kubek` dają [1, 5, 2]. Synonimy działają od słowa w zapytaniu do słowa w dokumencie
  — dla symetrii wpisz oba kierunki (sprawdzone wcześniej: `{"agenta":["asystenta"]}` nie sprawia,
  że zapytanie „asystenta” znajdzie „agenta”).
- **Kod produktu**: dokładne wyszukanie filtrem `"filter": "sku = \"KUB-300-LDZ\""` → [1];
  `typoTolerance.disableOnAttributes: ["sku"]` zapobiega dopasowaniu kodu z literówką, ale nie
  dzieleniu na słowa.

### 4.4 Zapytania: filtr, sortowanie, fasety, podświetlenie

```bash
curl -s -X POST $U/indexes/produkty/search -H "$A" -H 'Content-Type: application/json' \
  -d '{"q":"kubek","filter":"cena < 50","sort":["cena:asc"]}'          # [[5,19.9],[1,39.99]]
  -d '{"q":"","facets":["kategoria"]}'                                  # facetDistribution: {"kubki":3,…}
  -d '{"q":"kubek","attributesToHighlight":["nazwa"]}'                  # _formatted.nazwa z <em>…</em>
  -d '{"q":"","hitsPerPage":2,"page":2}'                                # totalHits 6, totalPages 3, page 2
```

Dwa tryby stronicowania: `limit`/`offset` zwraca `estimatedTotalHits` (szacunek, do „przewijania
w nieskończoność”), `hitsPerPage`/`page` — dokładne `totalHits` i `totalPages` (do numerowanych
stron). Domyślnie `maxTotalHits = 1000` — dalej nie da się przejść; eksport całości przez
`GET /indexes/{i}/documents?limit=…&offset=…`, nie przez wyszukiwanie. Wiele indeksów jednym
żądaniem: `POST /multi-search`.

### 4.5 Reguły rankingu

Domyślnie: `words, typo, proximity, attribute, sort, exactness`. Promowanie produktów:
dodaj atrybut liczbowy (np. `popularnosc`) i regułę `"popularnosc:desc"` na końcu — po trafności
tekstowej. Przesunięcie `sort` na początek sprawia, że jawne sortowanie wygrywa z trafnością
(np. „od najtańszych” pokaże tani, słabo pasujący produkt przed dokładnym trafieniem).

### 4.6 Klucze API

```bash
curl -s $U/keys -H "$A"      # domyślne: Default Search API Key (search, *), Default Admin API Key (*, *), Read-Only Admin, Chat
curl -s -X POST $U/keys -H "$A" -H 'Content-Type: application/json' \
  -d '{"name":"frontend-sklep","actions":["search"],"indexes":["produkty"],"expiresAt":null}' \
  | python3 -c "import sys,json; open('.fk','w').write(json.load(sys.stdin)['key'])"; chmod 600 .fk
```

Sprawdzone z kluczem `frontend-sklep`: wyszukiwanie w `produkty` → 200; dodanie dokumentu →
`invalid_api_key`; wyszukiwanie w innym indeksie → `invalid_api_key`. Klucz zapisuj do pliku 600,
nie wypisuj. Dla danych per klient (multi-tenant) — tokeny tenant z filtrem zaszytym w tokenie.

## 5. Zestaw kontrolny trafności

Plik `zapytania.tsv`: `fraza<TAB>oczekiwane_id_na_1_miejscu`. Po każdej zmianie ustawień:

```bash
while IFS=$'\t' read -r q oczek; do
  pierwszy=$(curl -s -X POST $U/indexes/produkty/search -H "$A" -H 'Content-Type: application/json' \
    -d "{\"q\":\"$q\",\"limit\":1,\"attributesToRetrieve\":[\"id\"]}" | python3 -c "import sys,json;h=json.load(sys.stdin)['hits'];print(h[0]['id'] if h else '-')")
  [ "$pierwszy" = "$oczek" ] && echo "OK   $q" || echo "ŹLE  $q → $pierwszy (oczekiwano $oczek)"
done < zapytania.tsv
```

W zestawie zawsze: frazy bez polskich znaków, z literówką, w liczbie mnogiej/dopełniaczu, kod
produktu, fraza bez wyników (oczekiwane `-`).

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| HTTP 202, a dokumentów nie ma | zadanie `failed` (np. `missing_document_id`) | sprawdź `/tasks/{uid}` |
| filtr działa „raz tak, raz nie” | zapytanie przed końcem zadania ustawień | czekaj na `succeeded` |
| `invalid_search_filter` / atrybut nie jest filtrowalny | brak w `filterableAttributes` | §4.2 |
| „lodz”, „lodzki” bez wyników | ł nie jest normalizowane | pole ASCII (§4.3) |
| odmiana słowa nie znajduje | brak stemmingu polskiego | synonimy / pole z formą podstawową |
| kod produktu zwraca wiele pozycji | podział na słowa | filtr `sku = "…"` |
| nie da się przejść za 1000. wynik | `maxTotalHits` | API dokumentów do eksportu; zmiana ustawienia `pagination` świadomie |
| `invalid_api_key` z frontendu | klucz bez uprawnień do indeksu/akcji | klucz `search` dla właściwego indeksu |
| synonim działa tylko w jedną stronę | kierunek mapowania | oba kierunki |

## 7. Weryfikacja przed oddaniem

- [ ] Każde zadanie importu i ustawień zakończone `succeeded`; liczba dokumentów
      (`GET /indexes/{i}/stats` → `numberOfDocuments`) zgodna ze źródłem.
- [ ] Zestaw kontrolny trafności (§5) — wszystkie `OK`.
- [ ] Frontend ma wyłącznie klucz `search`; klucz główny w pliku 600 / menedżerze sekretów.
- [ ] Instancja próbna zatrzymana, katalog `dane` usunięty.

## 8. Łączenie z innymi programami

- `postgresql` / `strapi-wzorzec` / `payload-wzorzec` / `shopware` — źródło dokumentów;
  synchronizacja przy zmianie (hak, kolejka) albo pełny reindeks nocą.
- `qdrant` — wyszukiwanie znaczeniowe obok pełnotekstowego.
- `newman`/`hurl` — zestaw kontrolny trafności jako testy API w CI.
- `jq` — przegląd odpowiedzi (nie dla kluczy — te tylko do pliku).
