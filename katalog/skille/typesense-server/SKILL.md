---
name: typesense-server
description: "Uruchamia wyszukiwarkę pełnotekstową Typesense 30.2 jako tymczasową usługę na 127.0.0.1: kolekcje ze schematem, import JSONL, wyszukiwanie z tolerancją literówek i prefiksem, facety, filtry, sortowanie, synonimy w zestawach, wyszukiwanie wektorowe, klucze API z ograniczeniem do wyszukiwania, kopia stanu i eksport. Sięgaj po ten skill, gdy trzeba zbudować albo sprawdzić wyszukiwarkę produktów sklepu lub treści witryny, obsłużyć polskie zapytania bez ogonków i z literówkami, dodać filtry kategorii i ceny albo przygotować bezpieczny klucz dla frontu. Prostszą wyszukiwarkę daje meilisearch, same wektory qdrant, mały zbiór FTS5 w sqlite3."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0228
  program: typesense-server
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "30.2"
---

# typesense-server

Jedna binarka, indeks w pamięci, dane w `--data-dir`, całe API po HTTP z nagłówkiem
`X-TYPESENSE-API-KEY`. Na tym serwerze instancja jest tymczasowa i należy do projektu:
`scripts/typesense.sh start` zakłada katalog danych, losowy klucz w pliku 0600, wolne porty na
127.0.0.1 i czeka na `/health`; `stop` zatrzymuje po PID i sprząta.

## Kiedy typesense-server, a kiedy inny program

| Zadanie | Program |
|---|---|
| wyszukiwarka sklepu lub witryny: literówki, facety, filtry, synonimy, wektory | `typesense-server` |
| prostsza wyszukiwarka pełnotekstowa bez schematu | `meilisearch` (jedna z dwóch na projekt, nie obie) |
| same wektory, filtrowanie po metadanych | `qdrant` |
| mały zbiór, zapytania SQL | FTS5 w `sqlite3`, `duckdb` |

## Przepisy

### Start, kolekcja, import i wyszukiwanie bez ogonków

```bash przepis
# limit: 120
bash "$SKILL_DIR/scripts/typesense.sh" start > /dev/null && . ./ts.env
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh" > /dev/null
printf 'X-TYPESENSE-API-KEY: %s\n' "$(cat ts.klucz)" > naglowek.txt
curl -s -X POST "$TS_URL/collections" -H @naglowek.txt -H 'Content-Type: application/json' -d @schemat.json | jq -r .name
curl -s -X POST "$TS_URL/collections/produkty/documents/import?action=upsert" -H @naglowek.txt --data-binary @produkty.jsonl | grep -c '"success":true'
for q in debowe polka krzesko; do echo "$q: $(curl -s "$TS_URL/collections/produkty/documents/search?q=$q&query_by=nazwa" -H @naglowek.txt | jq -r '[.hits[].document.nazwa] | join(", ")')"; done
bash "$SKILL_DIR/scripts/typesense.sh" stop > /dev/null
# oczekiwane: produkty
# oczekiwane: 4
# oczekiwane: debowe: Krzesło dębowe
# oczekiwane: polka: Półka ścienna
# oczekiwane: krzesko: Krzesło dębowe, Krzesło łazienkowe
```

Klucz idzie w nagłówku z pliku (`-H @naglowek.txt`), nie w argumentach widocznych w `ps`.

### Filtr ceny, sortowanie, facety i wektor

```bash przepis
# limit: 120
. "$SKILL_DIR/scripts/kolekcja-wzorcowa.sh" > /dev/null
curl -s "$TS_URL/collections/produkty/documents/search?q=*&query_by=nazwa&filter_by=cena:<500&sort_by=cena:asc&facet_by=kategoria" -H @naglowek.txt \
  | jq -r '"\(.found): \([.hits[].document.nazwa] | join(", ")) | \([.facet_counts[0].counts[] | "\(.value) \(.count)"] | join(", "))"'
curl -s -X POST "$TS_URL/multi_search" -H @naglowek.txt -H 'Content-Type: application/json' \
  -d '{"searches":[{"collection":"produkty","q":"*","vector_query":"wektor:([0.85,0.15,0], k:1)"}]}' | jq -r '.results[0].hits[0].document.nazwa'
bash "$SKILL_DIR/scripts/typesense.sh" stop > /dev/null
# oczekiwane: 3: Półka ścienna, Krzesło łazienkowe, Krzesło dębowe | Krzesła 2, Półki 1
# oczekiwane: Krzesło dębowe
```

### Synonimy w zestawie i klucz tylko do wyszukiwania

```bash przepis
# limit: 120
. "$SKILL_DIR/scripts/kolekcja-wzorcowa.sh" > /dev/null; J='Content-Type: application/json'
curl -s -X PUT "$TS_URL/synonym_sets/meble" -H @naglowek.txt -H "$J" -d '{"items":[{"id":"siedzisko","synonyms":["krzesło","taboret"]}]}' > /dev/null
curl -s -X PATCH "$TS_URL/collections/produkty" -H @naglowek.txt -H "$J" -d '{"synonym_sets":["meble"]}' > /dev/null
curl -s "$TS_URL/collections/produkty/documents/search?q=taboret&query_by=nazwa" -H @naglowek.txt | jq -r '"taboret: \(.found)"'
(umask 077; curl -s -X POST "$TS_URL/keys" -H @naglowek.txt -H "$J" -d '{"description":"sklep","actions":["documents:search"],"collections":["produkty"]}' | jq -r '"X-TYPESENSE-API-KEY: \(.value)"' > front.txt)
curl -s -o /dev/null -w "front szukanie %{http_code}\n" "$TS_URL/collections/produkty/documents/search?q=krzeslo&query_by=nazwa" -H @front.txt
curl -s -o /dev/null -w "front usuwanie %{http_code}\n" -X DELETE "$TS_URL/collections/produkty" -H @front.txt
bash "$SKILL_DIR/scripts/typesense.sh" stop > /dev/null
# oczekiwane: taboret: 2
# oczekiwane: front szukanie 200
# oczekiwane: front usuwanie 401
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Data directory … does not exist` | katalog danych nie istnieje | `mkdir -p` przed startem (skrypt robi to sam) |
| serwer widoczny z sieci, kolizja portów 8108 i 8107 | wartości domyślne | `--api-address 127.0.0.1`, wolne porty API i peeringu |
| `debowe`, `polka` bez wyników | pole z `"locale": "pl"` | bez `locale` (`references/polski-i-trafnosc.md`) |
| `Not Found` przy `/collections/…/synonyms/…` | Typesense 30 ma zestawy synonimów | `/synonym_sets/…` i `synonym_sets` w kolekcji |
| import „przeszedł”, a dokumentów brak | HTTP 200 także przy błędach wierszy | licz `"success":false` w odpowiedzi |
| dokument odrzucony: `default sorting field … not found` | brak pola z `default_sorting_field` | uzupełnij pole albo usuń je ze schematu |
| front ma pełne prawa | klucz główny w kodzie | klucz z `actions: ["documents:search"]` |
| 401 | brak lub zły nagłówek `X-TYPESENSE-API-KEY` | nagłówek z pliku 0600 |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/typesense.sh` | start i stop tymczasowej instancji (127.0.0.1, wolne porty, klucz w pliku 0600, zatrzymanie po PID) |
| `scripts/kolekcja-wzorcowa.sh` | wczytywany `.`: instancja tymczasowa, nagłówek z kluczem w `naglowek.txt`, kolekcja `produkty` z danymi wzorcowymi |
| `scripts/dane-wzorcowe.sh` | schemat kolekcji produktów i cztery produkty z polskimi nazwami i wektorami do prób |
| `references/schemat-i-zapytania.md` | typy pól, import JSONL, parametry wyszukiwania, facety, filtry, sortowanie, wektory |
| `references/polski-i-trafnosc.md` | polskie znaki i `locale` z pomiarem, synonimy w zestawach, ocena trafności listą zapytań |
| `references/operacje-i-bezpieczenstwo.md` | opcje uruchomienia, klucze API, kopia stanu i eksport, metryki i zasoby |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typesense-server` · danaco-id-0228 · plik `SKILL.md`
