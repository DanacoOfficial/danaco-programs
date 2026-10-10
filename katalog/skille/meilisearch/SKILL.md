---
name: meilisearch
description: "Uruchamia i konfiguruje wyszukiwarkę pełnotekstową Meilisearch 1.54 sterowaną REST API (JSON): import dokumentów jako zadania asynchroniczne (202 nie znaczy sukces), ustawienia indeksu (atrybuty przeszukiwane, filtry, sortowanie, fasety, synonimy, tolerancja literówek, reguły rankingu), wyszukiwanie z filtrem, sortowaniem, podświetleniem i stronicowaniem, klucze API tylko do wyszukiwania dla frontendu. Instancja per projekt na 127.0.0.1 z kluczem głównym. Używaj zawsze, gdy zlecenie brzmi: wyszukiwarka w sklepie lub serwisie, wyszukiwanie z literówkami, search-as-you-type, fasety i filtry wyników, albo gdy po imporcie brak dokumentów, „lodz” nie znajduje „Łódź”, filtr zgłasza invalid_search_filter lub frontend dostaje invalid_api_key. Wyszukiwanie znaczeniowe to qdrant, pełny tekst w jednej bazie bez serwera to SQLite FTS5 albo PostgreSQL."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, usługa w tle na 127.0.0.1 na czas pracy projektu; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0150
  program: meilisearch
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.54.0"
---

# meilisearch

Meilisearch 1.54.0 trzyma kopię danych przygotowaną do wyszukiwania „w trakcie pisania”: wyniki w
milisekundach, literówki, fasety i filtry. Dane źródłowe zostają w bazie sklepu lub CMS, a do Meilisearch
trafiają przez REST API. Każdy zapis (dokumenty, ustawienia, usunięcie) to zadanie w kolejce — odpowiedź 202
oznacza tylko przyjęcie.

## Kiedy meilisearch, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| wyszukiwarka produktów lub artykułów dla użytkowników, literówki, fasety | `meilisearch` |
| wyszukiwanie znaczeniowe, RAG | `qdrant` |
| pełny tekst w bazie aplikacji bez osobnego serwera | SQLite FTS5 (`sqlite3`), PostgreSQL (`psql`) |
| analityka i agregacje | `duckdb`, PostgreSQL |

## Uruchomienie

```bash
umask 077; head -c 24 /dev/urandom | base64 > klucz          # klucz główny ≥ 16 bajtów, plik 0600
MEILI_MASTER_KEY="$(cat klucz)" meilisearch --db-path ./dane --http-addr 127.0.0.1:17090 \
  --env production --no-analytics --max-indexing-threads 2 > meilisearch.log 2>&1 &
curl -s --noproxy '*' http://127.0.0.1:17090/health          # {"status":"available"}
```

| Opcja | Znaczenie |
|---|---|
| `--db-path` | katalog danych; bez opcji `./data.ms` w bieżącym katalogu |
| `--http-addr 127.0.0.1:PORT` | tylko lokalnie, port powyżej 17000 z własnego zakresu |
| `MEILI_MASTER_KEY` | klucz główny zmienną środowiskową (opcja `--master-key` widoczna w `ps`) |
| `--env production` | wymusza klucze na każdym żądaniu, wyłącza podgląd w przeglądarce |
| `--max-indexing-threads N`, `--max-indexing-memory` | ograniczenie obciążenia współdzielonego serwera |
| `--dump-dir`, `--import-dump` | zrzut i odtworzenie, także między wersjami |

## Najważniejsze wywołania API

| Żądanie | Znaczenie |
|---|---|
| `POST /indexes/I/documents?primaryKey=id` | import dokumentów (JSON, NDJSON, CSV) — zwraca `taskUid` |
| `GET /tasks/UID` | stan zadania: `enqueued`, `processing`, `succeeded`, `failed` z `error.code` |
| `PATCH /indexes/I/settings` | `searchableAttributes`, `filterableAttributes`, `sortableAttributes`, `synonyms`, `typoTolerance`, `rankingRules` |
| `POST /indexes/I/search` | `q`, `filter`, `sort`, `facets`, `attributesToHighlight`, `limit`/`offset` albo `hitsPerPage`/`page` |
| `POST /keys` | klucz o wybranych akcjach i indeksach |
| `GET /indexes/I/stats` | `numberOfDocuments` do kontroli importu |

## Zasady i pułapki

- Po każdym zapisie czekaj na `succeeded` (`scripts/czekaj-na-zadanie.sh`): dokument bez klucza głównego
  daje 202, a zadanie kończy się `failed` (`index_primary_key_no_candidate_found` albo
  `missing_document_id`). Zapytanie wysłane przed końcem zadania ustawień daje wyniki sprzed zmiany.
- Filtr i sortowanie działają tylko po atrybutach zadeklarowanych w ustawieniach; inaczej
  `invalid_search_filter` z nazwą atrybutu.
- Litera ł nie jest sprowadzana do l: „lodz” nie znajduje „Łódź”. Brak też odmiany („kubków” nie znajduje
  „kubek”). Poprawki — pole ASCII i synonimy w obie strony (`references/trafnosc-i-klucze.md`).
- Kody produktów są dzielone na słowa (`KUB-300` pasuje do wszystkich `KUB-…`): dokładne wyszukanie kodu
  filtrem `sku = "…"`.
- Wyszukiwanie sięga najwyżej 1000 trafień (`maxTotalHits`); eksport całości przez API dokumentów.
- Frontend dostaje wyłącznie klucz z akcją `search` dla właściwego indeksu; klucz główny tylko na serwerze,
  w pliku 0600. Klucze nie trafiają na ekran ani do dziennika.
- Instancja działa na czas pracy projektu: po zakończeniu zatrzymaj proces, nie zostawiaj usług bez właściciela.

## Przepisy

Przepisy uruchamiają instancję próbną skryptem `scripts/instancja-probna.sh` (dane i losowy klucz w katalogu
bieżącym, 127.0.0.1, `--env production`) i zatrzymują ją pułapką `trap`. Dane: `scripts/produkty-probne.sh`.

Import z kontrolą zadania, nieudany import bez klucza głównego i pułapka litery ł:

```bash przepis
sh "$SKILL_DIR/scripts/instancja-probna.sh" start "$PWD" 17601
trap 'sh "$SKILL_DIR/scripts/instancja-probna.sh" stop "$PWD"' EXIT
U=http://127.0.0.1:17601; A="Authorization: Bearer $(cat klucz)"
sh "$SKILL_DIR/scripts/produkty-probne.sh" produkty.json
echo "import: $(sh "$SKILL_DIR/scripts/importuj.sh" "$U" klucz produkty produkty.json)"
T=$(curl -s --noproxy '*' -X POST "$U/indexes/inne/documents" -H "$A" -H 'Content-Type: application/json' -d '[{"nazwa":"bez id"}]' \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["taskUid"])')
echo "bez klucza: $(sh "$SKILL_DIR/scripts/czekaj-na-zadanie.sh" "$U" klucz "$T")"
for q in Łodz lodz; do
  curl -s --noproxy '*' -X POST "$U/indexes/produkty/search" -H "$A" -H 'Content-Type: application/json' -d "{\"q\":\"$q\"}" \
    | python3 -c "import json, sys; print('$q:', [h['id'] for h in json.load(sys.stdin)['hits']])"
done
# oczekiwane: import: succeeded
# oczekiwane: bez klucza: failed index_primary_key_no_candidate_found
# oczekiwane: Łodz: [1]
# oczekiwane: lodz: []
```

Ustawienia: pole ASCII, synonimy w obie strony, filtr z sortowaniem i fasety; zestaw kontrolny trafności:

```bash przepis
sh "$SKILL_DIR/scripts/instancja-probna.sh" start "$PWD" 17603
trap 'sh "$SKILL_DIR/scripts/instancja-probna.sh" stop "$PWD"' EXIT
U=http://127.0.0.1:17603; A="Authorization: Bearer $(cat klucz)"; Z="$SKILL_DIR/scripts/czekaj-na-zadanie.sh"
sh "$SKILL_DIR/scripts/produkty-probne.sh" zrodlo.json
python3 "$SKILL_DIR/scripts/dodaj-pole-ascii.py" zrodlo.json produkty.json nazwa opis
sh "$SKILL_DIR/scripts/importuj.sh" "$U" klucz produkty produkty.json
sh "$Z" "$U" klucz "$(curl -s --noproxy '*' -X PATCH "$U/indexes/produkty/settings" -H "$A" -H 'Content-Type: application/json' -d '{"searchableAttributes":["nazwa","sku","opis","szukaj_ascii"],"filterableAttributes":["kategoria","cena","sku"],"sortableAttributes":["cena"],"synonyms":{"kubek":["kubki","kubków"],"kubki":["kubek"],"kubków":["kubek"]}}' | python3 -c 'import json, sys; print(json.load(sys.stdin)["taskUid"])')"
curl -s --noproxy '*' -X POST "$U/indexes/produkty/search" -H "$A" -H 'Content-Type: application/json' -d '{"q":"kubek","filter":"cena < 50","sort":["cena:asc"],"facets":["kategoria"]}' \
  | python3 -c 'import json, sys; d = json.load(sys.stdin); print("tanie kubki:", [h["id"] for h in d["hits"]], d["facetDistribution"])'
printf 'lodz\t1\nkubków\t1\nmagnes\t6\nfortepian\t-\n' > zapytania.tsv
sh "$SKILL_DIR/scripts/kontrola-trafnosci.sh" "$U" klucz produkty zapytania.tsv
# oczekiwane: tanie kubki: [5, 1] {'kategoria': {'kubki': 2}}
# oczekiwane: OK   lodz
# oczekiwane: OK   kubków
# oczekiwane: OK   fortepian
```

Klucz tylko do wyszukiwania w jednym indeksie: wyszukiwanie tak, zapis i inny indeks nie, bez klucza 401:

```bash przepis
sh "$SKILL_DIR/scripts/instancja-probna.sh" start "$PWD" 17605
trap 'sh "$SKILL_DIR/scripts/instancja-probna.sh" stop "$PWD"' EXIT
U=http://127.0.0.1:17605; A="Authorization: Bearer $(cat klucz)"
sh "$SKILL_DIR/scripts/produkty-probne.sh" produkty.json
sh "$SKILL_DIR/scripts/importuj.sh" "$U" klucz produkty produkty.json > /dev/null
curl -s --noproxy '*' -X POST "$U/keys" -H "$A" -H 'Content-Type: application/json' \
  -d '{"name":"frontend-sklep","actions":["search"],"indexes":["produkty"],"expiresAt":null}' \
  | python3 -c 'import json, sys; open("klucz-frontend", "w").write(json.load(sys.stdin)["key"])'
F="Authorization: Bearer $(cat klucz-frontend)"
curl -s --noproxy '*' -o /dev/null -w 'wyszukiwanie: %{http_code}\n' -X POST "$U/indexes/produkty/search" -H "$F" -H 'Content-Type: application/json' -d '{"q":"kubek"}'
curl -s --noproxy '*' -o /dev/null -w 'zapis: %{http_code}\n' -X POST "$U/indexes/produkty/documents" -H "$F" -H 'Content-Type: application/json' -d '[{"id":9}]'
curl -s --noproxy '*' -o /dev/null -w 'bez klucza: %{http_code}\n' -X POST "$U/indexes/produkty/search" -H 'Content-Type: application/json' -d '{"q":"kubek"}'
# oczekiwane: wyszukiwanie: 200
# oczekiwane: zapis: 403
# oczekiwane: bez klucza: 401
```

Instancja projektu (ilustracja, wartości ze zlecenia; klucz w pliku 0600 projektu):

```bash
MEILI_MASTER_KEY="$(cat /danaco-nexus/danaco-projects/sklep/meili/klucz)" meilisearch \
  --db-path /danaco-nexus/danaco-projects/sklep/meili/dane --http-addr 127.0.0.1:17700 --env production --no-analytics &
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/instancja-probna.sh` | gdy potrzebna jest instancja do próby: `start KATALOG PORT`, `stop KATALOG`; klucz w `KATALOG/klucz` |
| `scripts/czekaj-na-zadanie.sh` | po każdym zapisie: `czekaj-na-zadanie.sh ADRES PLIK_KLUCZA UID [LIMIT_S]` wypisuje `succeeded` albo `failed KOD` |
| `scripts/dodaj-pole-ascii.py` | gdy wyszukiwanie ma działać bez polskich znaków: `dodaj-pole-ascii.py WEJŚCIE WYJŚCIE POLE…` dodaje `szukaj_ascii` |
| `scripts/kontrola-trafnosci.sh` | po każdej zmianie ustawień: zestaw fraz z oczekiwanym pierwszym wynikiem, kod 1 przy błędzie |
| `scripts/importuj.sh` | import pliku JSON z czekaniem na zadanie: `importuj.sh ADRES PLIK_KLUCZA INDEKS PLIK.json` |
| `scripts/produkty-probne.sh` | katalog próbny do prób i testów trafności: 6 produktów z polskimi nazwami, kodami SKU, cenami, kategoriami |
| `references/trafnosc-i-klucze.md` | gdy chodzi o trafność po polsku, reguły rankingu, stronicowanie za 1000, klucze API, duże importy i zrzuty |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `meilisearch` · danaco-id-0150 · plik `SKILL.md`
