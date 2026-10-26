---
skill: typesense-server
danaco-id: danaco-id-0228
program: typesense-server
plik: references/schemat-i-zapytania.md
temat: "Schemat kolekcji, import JSONL, parametry wyszukiwania, facety, filtry, sortowanie, wektory i multi_search"
---

# Schemat i zapytania Typesense 30.2

Kiedy czytać ten plik: gdy projektujesz kolekcję dla sklepu lub witryny, importujesz dane, układasz
zapytanie z filtrami i facetami albo dodajesz wyszukiwanie wektorowe.

## Schemat

| Element | Uwagi |
|---|---|
| `type` | `string`, `string[]`, `int32`, `int64`, `float`, `bool`, `geopoint`, `float[]` (wektor z `num_dim`), `object` |
| `facet: true` | pole do liczników i filtrów kategorii; tylko tam, gdzie potrzebne (zajmuje pamięć) |
| `optional: true` | dokument bez pola nie zostanie odrzucony przy imporcie |
| `default_sorting_field` | pole liczbowe sortujące wyniki przy remisie trafności; dokument bez tego pola jest odrzucany (`declared as a default sorting field, but is not found`) |
| `locale` | tokenizacja językowa; dla polskiego sklepu zostaw puste (`references/polski-i-trafnosc.md`) |
| `id` w dokumencie | napis; ten sam `id` z `action=upsert` nadpisuje dokument |

Pola spoza schematu są przechowywane i zwracane, ale nie da się po nich szukać ani filtrować. Zmiana
schematu istniejącej kolekcji: `PATCH /collections/NAZWA` z listą pól do dodania lub `drop: true`.

## Import

`POST /collections/NAZWA/documents/import?action=create|upsert|update|emplace` z treścią JSONL
(`--data-binary @plik.jsonl`, jeden dokument w wierszu). Odpowiedź to JSONL z `{"success":true}` albo
`{"success":false,"error":…}` dla każdego wiersza, kod HTTP 200 także przy błędach pojedynczych
dokumentów — licz `success:false`. Odpowiedź nie kończy się znakiem nowego wiersza. Eksport całej
kolekcji: `GET /collections/NAZWA/documents/export` (JSONL).

## Wyszukiwanie

`GET /collections/NAZWA/documents/search` albo `POST /multi_search` (kilka zapytań naraz, wektory, długie parametry).

| Parametr | Przykład | Działanie |
|---|---|---|
| `q`, `query_by` | `q=krzeslo&query_by=nazwa,opis` | tekst i pola; `q=*` — wszystkie dokumenty |
| `query_by_weights` | `3,1` | waga pól |
| `num_typos` | `2` | dopuszczalne literówki na słowo (domyślnie 2) |
| `prefix` | `true` | dopasowanie początku ostatniego słowa (wyszukiwanie w trakcie pisania) |
| `filter_by` | `cena:<500 && kategoria:=Krzesła` | filtr dokładny |
| `facet_by` | `kategoria` | liczniki wartości w `facet_counts` |
| `sort_by` | `cena:asc,_text_match:desc` | sortowanie |
| `per_page`, `page` | `20`, `2` | stronicowanie (najwyżej 250 na stronę) |
| `highlight_fields` | `nazwa` | fragmenty z `<mark>` w `highlights` |
| `vector_query` | `wektor:([0.85,0.15,0], k:10)` | najbliżsi sąsiedzi; w wyniku `vector_distance` |

Sprawdzone 10.10.2026: `filter_by=cena:<500&sort_by=cena:asc&facet_by=kategoria` dało trzy pozycje od
najtańszego i facety `Krzesła 2`, `Półki 1`; zapytanie wektorowe `[0.85,0.15,0]` zwróciło najpierw
„Krzesło dębowe” (odległość 0,002), potem „Krzesło łazienkowe”. Wektory liczysz sam (model osadzeń
poza Typesense) i zapisujesz w polu `float[]`; łączenie tekstu i wektora daje `q` z `vector_query`
w jednym zapytaniu `multi_search`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typesense-server` · danaco-id-0228 · plik `references/schemat-i-zapytania.md`
