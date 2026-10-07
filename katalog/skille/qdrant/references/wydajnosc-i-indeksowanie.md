---
skill: qdrant
danaco-id: danaco-id-0202
program: qdrant
plik: references/wydajnosc-i-indeksowanie.md
temat: "Wydajność Qdrant: indeksowanie HNSW, indexing_threshold, indeks pola payload, recall, pomiary na 50 000 wektorów, skrypt obciazenie-qdrant.py"
---

# Wydajność i indeksowanie Qdrant

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zapytania są wolne, gdy `indexed_vectors_count` jest zerem, gdy filtrowanie po
polu payload trwa długo albo gdy chcesz zmierzyć trafność (recall) wyszukiwania na własnych danych.

## Spis treści

1. Pomiary z 02.10.2026
2. Stan indeksu po imporcie
3. Wymuszenie budowy indeksu
4. Indeks pola payload
5. Trafność (recall)
6. Dysk i pamięć
7. Skrypt obciazenie-qdrant.py
8. Typowe błędy

## 1. Pomiary z 02.10.2026

Qdrant 1.19.1. Kolekcja `dok`: 50 000 wektorów 384-wymiarowych (`Cosine`, dane skupione wokół 500
centrów, jak osadzenia zdań), payload `klient` (100 wartości), import partiami po 1000 punktów z
`?wait=true`: 3,9 s, katalog danych 150 MB. Wzorzec trafności: to samo zapytanie z `"params":{"exact":true}`.

| Stan | recall@10 | czas na zapytanie |
|---|---|---|
| zaraz po imporcie: `indexed_vectors_count: 0`, 8 segmentów poniżej progu `indexing_threshold` 10000 KB | 1,000 (przeszukiwanie pełne) | 1,9 ms |
| po `PATCH /collections/dok` z `{"optimizers_config":{"indexing_threshold":1000}}`: `indexed_vectors_count: 50000` | 1,000 | 1,6 ms |
| filtr `klient = 7` (1% punktów), bez indeksu pola | 10 z 10, recall 1,000 | 3,7 ms |
| ten sam filtr po indeksie pola `klient` (integer) | 10 z 10 | 0,5 ms |

## 2. Stan indeksu po imporcie

`status: green` nie znaczy „zaindeksowane”. Po imporcie segmenty mniejsze niż próg
`indexing_threshold` nie mają grafu HNSW: `indexed_vectors_count` wynosi 0, a Qdrant przeszukuje
dane liniowo. To zamierzone zachowanie, nie błąd. Do kilkudziesięciu tysięcy punktów pełne przeszukiwanie
jest wystarczająco szybkie. Dla setek tysięcy punktów i więcej upewnij się, że indeks powstał:
porównaj `indexed_vectors_count` z `points_count` w `GET /collections/NAZWA` i sprawdź
`optimizer_status`.

## 3. Wymuszenie budowy indeksu

```
bash $SKILL_DIR/scripts/api.sh 25353 PATCH /collections/dok '{"optimizers_config":{"indexing_threshold":1000}}'
```

Obniżenie progu powoduje zbudowanie HNSW dla mniejszych segmentów. Po zmianie poczekaj na optymalizator i
sprawdź `indexed_vectors_count`. Trafność mierz zawsze po tej zmianie.

## 4. Indeks pola payload

```
bash $SKILL_DIR/scripts/api.sh 25353 PUT /collections/dok/index '{"field_name":"klient","field_schema":"integer"}'
```

Indeks pola przyspieszył filtr z 3,7 ms do 0,5 ms (7 razy) bez utraty wyników. Dla izolacji danych
klientów (RAG per klient) jest obowiązkowy.

## 5. Trafność (recall)

Metoda: dla zestawu zapytań porównaj wynik zwykły z wynikiem `"exact":true`; recall@10 to średni odsetek
identycznych identyfikatorów w pierwszej dziesiątce. Cel: co najmniej 0,95. Przy spadku podnieś
`hnsw_ef` w zapytaniu (`"params":{"hnsw_ef":...}`) albo `m` i `ef_construct` kolekcji. Mierz na własnych
danych: rozkład wektorów wpływa na trafność.

## 6. Dysk i pamięć

- Magazyn rośnie z liczbą i wymiarem wektorów (50 000 wektorów 384D to ok. 150 MB danych).
- Przestrzeń serwera jest współdzielona; do prób używaj małego, osobnego katalogu i usuń go po pracy.
- Zwykłe `rm` przenosi dane do kosza, więc miejsce zwalnia się po jego opróżnieniu.
- Duże importy rób partiami (np. po 500–1000 punktów) z `?wait=true`.

## 7. Skrypt obciazenie-qdrant.py

```
python3 $SKILL_DIR/scripts/obciazenie-qdrant.py --port 25353 --punkty 2000 --wymiar 32 --zapytania 20 --k 10
```

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `--port` | wymagany | port REST własnej instancji |
| `--punkty` | `2000` | liczba wektorów do zaimportowania |
| `--wymiar` | `32` | wymiar wektorów |
| `--zapytania` | `20` | liczba zapytań pomiarowych |
| `--k` | `10` | liczba wyników na zapytanie |

Wyjście: `zaimportowano: <N> punktów w <czas> s`, `punkty w kolekcji: ..., zaindeksowane wektory: ...`,
`średni czas zapytania: <ms> ms`, `recall@<k>: <wartość>`. Skrypt tworzy kolekcję `obciazenie`, generuje
wektory skupione wokół 50 środków (dane powtarzalne, ziarno 7), a trafność liczy względem zapytań z
`"exact":true`. Dla zbiorów małych recall wynosi 1,000, bo Qdrant przeszukuje je w całości.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `indexed_vectors_count` równe 0 | segmenty poniżej progu | to norma dla małych kolekcji; próg w `optimizers_config` |
| wolne filtrowanie | brak indeksu pola payload | `PUT .../index` |
| spadek trafności | niski `hnsw_ef` lub parametry HNSW | podnieś `hnsw_ef`, mierz recall |
| odczyt starej liczby punktów | brak `wait=true` | `?wait=true` |
| brak miejsca na dysku | duży magazyn | mały katalog prób, sprzątanie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qdrant` · danaco-id-0202 · plik `references/wydajnosc-i-indeksowanie.md`
