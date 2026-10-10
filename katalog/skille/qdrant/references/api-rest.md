---
skill: qdrant
danaco-id: danaco-id-0202
program: qdrant
plik: references/api-rest.md
temat: "API REST Qdrant: kolekcje, punkty, wyszukiwanie, scroll, recommend, indeksy payload, filtry, usuwanie, snapshoty, asynchroniczność"
---

# API REST Qdrant w praktyce

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy tworzysz kolekcję, wstawiasz punkty, wyszukujesz po podobieństwie, filtrujesz po
metadanych, usuwasz dane albo robisz migawkę, i potrzebujesz dokładnego kształtu żądania. Uruchomienie
instancji opisuje `references/instancja-i-konfiguracja.md`.

## Spis treści

1. Wywołania w skrócie
2. Kolekcja i metryka
3. Punkty: upsert
4. Wyszukiwanie
5. Filtry payload
6. Scroll i recommend
7. Indeks pola payload
8. Usuwanie i asynchroniczność
9. Status kolekcji
10. Snapshoty
11. Błędy

## 1. Wywołania w skrócie

Wszystkie przykłady używają skryptu `$SKILL_DIR/scripts/api.sh PORT METODA SCIEZKA [JSON]`.

| Wywołanie | Działanie |
|---|---|
| `PUT /collections/NAZWA` | tworzy kolekcję `{"vectors":{"size":N,"distance":"Cosine"}}` |
| `GET /collections/NAZWA` | status, liczba punktów, konfiguracja |
| `PUT /collections/NAZWA/points?wait=true` | wstawia lub nadpisuje punkty |
| `POST /collections/NAZWA/points/search` | najbliższe wektory |
| `POST /collections/NAZWA/points/scroll` | przegląd punktów z filtrem, bez podobieństwa |
| `POST /collections/NAZWA/points/recommend` | punkty podobne do znanych (po ID) |
| `PUT /collections/NAZWA/index` | indeks pola payload |
| `POST /collections/NAZWA/points/delete?wait=true` | usuwa punkty po ID |
| `POST /collections/NAZWA/snapshots` | migawka kolekcji |

## 2. Kolekcja i metryka

```
bash $SKILL_DIR/scripts/api.sh 17490 PUT /collections/dokumenty '{"vectors":{"size":4,"distance":"Cosine"}}'
```

Metryki: `Cosine`, `Euclid`, `Dot`, `Manhattan`. `Cosine` jest bezpiecznym wyborem dla większości modeli
osadzeń tekstu, a `Dot` bywa szybsze, jeśli model normalizuje wektory do długości 1. Rozmiar `size` musi
zgadzać się z wymiarem modelu embeddera (np. 384, 768, 1024, 1536). Wymiar testowy 4 służy tylko do
pokazania mechaniki.

## 3. Punkty: upsert

```
{"points":[{"id":1,"vector":[0.1,0.2,0.3,0.4],"payload":{"tytul":"Umowa najmu","jezyk":"pl"}}]}
```

`PUT .../points?wait=true` wstawia punkty; istniejące ID są nadpisywane. Odpowiedź z `wait=true` ma
`"status":"completed"`. Bez `wait=true` odpowiedź ma `"status":"acknowledged"`, co nie gwarantuje, że
kolejny odczyt zobaczy zmianę.

## 4. Wyszukiwanie

```
POST /collections/dokumenty/points/search
{"vector":[0.1,0.2,0.3,0.4],"limit":2,"with_payload":true}
```

Wynik: lista punktów malejąco po `score` (przy Cosine im bliżej 1.0, tym bardziej podobne). Dla
wektora identycznego z istniejącym `score` wynosi 1.0. Parametr `"params":{"exact":true}` wymusza
dokładne, pełne przeszukanie i służy jako wzorzec trafności przy pomiarze recall.

## 5. Filtry payload

Filtr działa w `search`, `scroll` i `recommend`.

| Klucz | Znaczenie |
|---|---|
| `must` | wszystkie warunki (AND) |
| `should` | co najmniej jeden warunek (OR) |
| `must_not` | wykluczenie |
| `{"key":"pole","match":{"value":X}}` | dopasowanie dokładne |
| `{"key":"pole","range":{"gte":X,"lte":Y}}` | zakres liczbowy |

Przykład: wyszukiwanie semantyczne zawężone do klienta 7:
`{"vector":[...],"limit":10,"filter":{"must":[{"key":"klient","match":{"value":7}}]}}`. Filtrowanie w
Qdrant nie gubi wyników, bo planer łączy filtr z grafem HNSW.

## 6. Scroll i recommend

`scroll` przegląda punkty spełniające filtr bez liczenia podobieństwa; wynik jest w polu
`result.points`. Służy do eksportu i przeglądu, nie do wyszukiwania semantycznego.

`recommend` z `{"positive":[1],"limit":2}` zwraca punkty podobne do punktu o ID 1 bez podawania wektora
zapytania; opcjonalne `"negative":[ID,...]` odrzuca kierunek.

## 7. Indeks pola payload

```
PUT /collections/dokumenty/index
{"field_name":"jezyk","field_schema":"keyword"}
```

Typy schematu: `keyword`, `integer`, `float` i inne. Bez indeksu filtrowanie wymaga przejrzenia punktów;
z indeksem jest szybkie. Zakładaj indeks na każdym polu używanym w filtrach na kolekcjach powyżej
kilku tysięcy punktów, a dla izolacji danych klientów jest obowiązkowy (zob.
`references/wydajnosc-i-indeksowanie.md`).

## 8. Usuwanie i asynchroniczność

`POST .../points/delete` z `{"points":[2]}` jest asynchroniczne: bez `?wait=true` odpowiedź to
`acknowledged`, a `points_count` zaraz po niej może pokazywać starą liczbę. Zawsze dodawaj
`?wait=true` do zapisu i usuwania, jeśli kolejny krok skryptu natychmiast odczytuje wynik.

## 9. Status kolekcji

`GET /collections/NAZWA` zwraca między innymi `status` (`green` oznacza zdrową), `points_count`,
`indexed_vectors_count` i konfigurację HNSW. `green` nie znaczy „zaindeksowane”: porównaj
`indexed_vectors_count` z `points_count`.

## 10. Snapshoty

`POST /collections/NAZWA/snapshots` tworzy plik `.snapshot` w `storage_path/snapshots/NAZWA/` i zwraca
nazwę, rozmiar i sumę kontrolną. Odtworzenie: `POST /collections/NAZWA/snapshots/recover` z
`{"location":"file:///sciezka/do/pliku.snapshot"}` na docelowej instancji. Sprawdź niezerowy rozmiar
pliku przed uznaniem kopii za wiarygodną.

## 11. Błędy

| Odpowiedź | Przyczyna |
|---|---|
| `{"status":{"error":"Wrong input: ..."}}` | wektor o złym wymiarze albo błędne żądanie |
| brak odpowiedzi | instancja nie działa albo zły port |
| stary `points_count` po usunięciu | brak `wait=true` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qdrant` · danaco-id-0202 · plik `references/api-rest.md`
