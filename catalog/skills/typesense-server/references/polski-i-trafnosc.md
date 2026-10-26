---
skill: typesense-server
danaco-id: danaco-id-0228
program: typesense-server
plik: references/polski-i-trafnosc.md
temat: "Polskie znaki i locale, literówki, synonimy w zestawach (Typesense 30), ocena trafności listą zapytań"
---

# Polskie wyszukiwanie i trafność

Kiedy czytać ten plik: gdy wyszukiwarka ma obsłużyć polskich klientów (zapytania bez ogonków,
literówki, różne nazwy tej samej rzeczy) albo trzeba ocenić i poprawić trafność wyników.

## Polskie znaki: bez `locale`

Pomiar 10.10.2026 na produktach „Krzesło dębowe”, „Stół jesionowy”, „Krzesło łazienkowe”, „Półka ścienna”:

| Zapytanie | pole bez `locale` | pole z `"locale": "pl"` |
|---|---|---|
| `krzeslo` | oba krzesła | oba krzesła (dzięki tolerancji literówki) |
| `krzesko` (literówka) | oba krzesła | — |
| `debowe` | Krzesło dębowe | **brak wyników** |
| `polka` | Półka ścienna | **brak wyników** |
| `stol` | Stół jesionowy | **brak wyników** |
| `lazienk` (prefiks) | Krzesło łazienkowe | — |

Bez `locale` Typesense zdejmuje znaki diakrytyczne przy indeksowaniu i zapytaniu, więc „debowe” trafia
w „dębowe”. Z `locale: "pl"` diakrytyki zostają, a różnica dwóch znaków przekracza tolerancję
literówek. Klienci w Polsce często piszą bez ogonków — zostaw `locale` puste.

## Synonimy: zestawy (Typesense 30)

Typesense 30 przeniósł synonimy z kolekcji do zestawów: stary adres `PUT /collections/NAZWA/synonyms/ID`
zwraca `Not Found`. Działa:

```
PUT  /synonym_sets/meble            {"items": [{"id": "siedzisko", "synonyms": ["krzesło", "siedzisko", "taboret"]}]}
GET  …/search?q=taboret&query_by=nazwa&synonym_sets=meble
PATCH /collections/produkty         {"synonym_sets": ["meble"]}     (zestaw na stałe dla kolekcji)
```

Sprawdzone: `q=taboret` zwróciło oba krzesła, zarówno z parametrem `synonym_sets`, jak i po przypięciu
zestawu do kolekcji. `root` w elemencie daje synonim jednokierunkowy: `{"id": "fotel", "root": "fotel", "synonyms": ["krzesło"]}`
sprawia, że `q=fotel` znajduje krzesła, a `q=krzesło` nie rozszerza się na fotele.

## Ocena trafności

1. Spisz 20–30 typowych zapytań klienta: bez ogonków, z literówką, w liczbie mnogiej, nazwą potoczną,
   z marką, z kodem produktu.
2. Do każdego wpisz oczekiwany pierwszy wynik.
3. Uruchom wszystkie przez `multi_search` i licz, ile razy pierwszy wynik się zgadza; zapisz wynik przed
   i po każdej zmianie (synonimy, wagi `query_by_weights`, `num_typos`, `prefix`).
4. Zapytania bez trafień (`found: 0`) zbieraj z logów aplikacji — to lista brakujących synonimów.

Liczba mnoga i odmiana (krzesła, krzeseł) bywa łapana tylko przez literówki i prefiks; ważne odmiany
dodaj jako synonimy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typesense-server` · danaco-id-0228 · plik `references/polski-i-trafnosc.md`
