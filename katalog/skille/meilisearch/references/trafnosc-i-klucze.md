---
skill: meilisearch
danaco-id: danaco-id-0150
program: meilisearch
plik: references/trafnosc-i-klucze.md
temat: "Trafność po polsku, reguły rankingu, stronicowanie i limit 1000, klucze API i duże importy"
---

# Meilisearch — trafność, ranking, klucze

Kiedy czytać ten plik: gdy wyszukiwarka sklepu lub serwisu ma dobrze działać po polsku (litera ł, odmiana,
kody produktów), gdy trzeba promować produkty w wynikach, stronicować dalej niż 1000 trafień, wydać klucz
dla frontendu albo wczytać duży katalog. Wyniki z Meilisearch 1.54.0, sprawdzone 02.10 i 10.10.2026 na
katalogu z `scripts/produkty-probne.sh`.

## 1. Polski tekst przy ustawieniach domyślnych

| Zapytanie | Wynik (id) | Przyczyna |
|---|---|---|
| `Łodz`, `Łódź` | [1] | ó sprowadzane do o |
| `lodz`, `lodzki` | [] | **ł nie jest sprowadzane do l**, a 4 litery to za mało na literówkę |
| `krakow`, `bawelna`, `Wroclaw` | trafienia | słowa od 5 znaków ratuje tolerancja jednej literówki |
| `kubków` | [2] | brak odmiany: tylko dokument z dokładnie tą formą |
| `KUB-300` | [1, 2, 5] | kod dzielony na `KUB` i `300`; `KUB` pasuje do wszystkich kubków |

Poprawki:

- **Pole ASCII** (`scripts/dodaj-pole-ascii.py`): kopia nazwy i opisu z zamianą ąćęłńóśźż na litery
  podstawowe, dodana na końcu `searchableAttributes` — `lodz` znajduje „Łódź”. Pole nie musi być
  wyświetlane (`displayedAttributes` bez niego).
- **Synonimy form fleksyjnych** najważniejszych słów (kategorie, typy produktów). Synonim działa od słowa
  w zapytaniu do słowa w dokumencie — wpisuj oba kierunki: `{"kubek": ["kubki", "kubków"], "kubki": ["kubek"],
  "kubków": ["kubek"]}`.
- **Kod produktu**: dokładne dopasowanie filtrem `"filter": "sku = \"KUB-300-LDZ\""` (atrybut w
  `filterableAttributes`); `typoTolerance.disableOnAttributes: ["sku"]` wyłącza literówki dla kodów, ale nie
  dzielenie na słowa.

## 2. Reguły rankingu

Domyślnie: `words, typo, proximity, attribute, sort, exactness`. Promowanie produktów: atrybut liczbowy
(np. `popularnosc`) i reguła `"popularnosc:desc"` na końcu listy — działa po trafności tekstowej. Przeniesienie
`sort` na początek sprawia, że jawne sortowanie („od najtańszych”) wygrywa z trafnością i tani, słabo
pasujący produkt wyprzedza dokładne trafienie.

## 3. Stronicowanie i limit 1000

- `limit` i `offset` zwracają `estimatedTotalHits` (szacunek) — do przewijania w nieskończoność.
- `hitsPerPage` i `page` zwracają dokładne `totalHits` i `totalPages` — do numerowanych stron.
- Domyślnie `pagination.maxTotalHits = 1000`: dalej wyszukiwanie nie sięga. Eksport całości:
  `GET /indexes/{indeks}/documents?limit=…&offset=…`, nie wyszukiwanie.
- Kilka indeksów jednym żądaniem: `POST /multi-search`.

## 4. Klucze API

Przy `--env production` każde żądanie poza `/health` wymaga klucza (bez klucza 401 `missing_authorization_header`).
Klucz główny służy tylko do zarządzania kluczami; dla aplikacji wydaj klucze o wąskich uprawnieniach:

```json
{"name": "frontend-sklep", "actions": ["search"], "indexes": ["produkty"], "expiresAt": null}
```

Klucz `search` w innym indeksie lub przy zapisie dostaje 403 `invalid_api_key`. Klucze zapisuj do plików 0600,
nie wypisuj ich na ekran ani do dziennika; w wierszu poleceń widać je w `ps`, dlatego serwer dostaje klucz
główny zmienną `MEILI_MASTER_KEY`. Dane wielu klientów w jednym indeksie: tokeny tenant z filtrem zaszytym
w tokenie.

## 5. Duże importy

Import 100 000 prostych dokumentów (8,8 MB JSON) jednym żądaniem: zadanie 12,8 s, potem zapytania w kilka
milisekund, indeks ok. 51 MB. Duże katalogi wysyłaj partiami po 10–50 tys. dokumentów, każdą z kontrolą
zadania (`scripts/czekaj-na-zadanie.sh`). Zmiana `searchableAttributes`, `filterableAttributes` i synonimów
przebudowuje indeks — na dużych zbiorach trwa minuty. Na współdzielonym serwerze ograniczaj
`--max-indexing-threads`.

## 6. Kopie i przenoszenie

`POST /dumps` zapisuje zrzut w katalogu `--dump-dir` (zadanie asynchroniczne); nowa instancja wczytuje go
opcją `--import-dump PLIK` przy pierwszym starcie z pustym `--db-path`. Zrzut przenosi dane między wersjami
Meilisearch; katalogu `--db-path` nie kopiuj między wersjami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `meilisearch` · danaco-id-0150 · plik `references/trafnosc-i-klucze.md`
