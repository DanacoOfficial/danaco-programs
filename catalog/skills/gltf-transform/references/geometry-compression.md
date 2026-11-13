---
skill: gltf-transform
danaco-id: danaco-id-0017
program: gltf-transform
plik: references/geometry-compression.md
temat: "Draco i Meshopt: porównanie, wybór dla typu modelu, wymagania po stronie odbiorcy, ryzyka"
---

# Kompresja geometrii: Draco i Meshopt

## Kiedy czytać ten plik

Czytaj go, gdy musisz wybrać kodek geometrii dla `--compress`, gdy odbiorca modelu zgłasza, że model
się nie wczytuje albo wczytuje się za wolno, albo gdy model ma trafić do zastosowania, w którym
precyzja pozycji wierzchołków ma znaczenie.

## Porównanie

| | Draco | Meshopt |
|---|---|---|
| Siła kompresji geometrii | zwykle mocniejsza, mniejszy plik | nieco słabsza, nadal wyraźna |
| Koszt dekompresji w przeglądarce | wyższy: dekoder WASM, zauważalny czas na słabszych urządzeniach | niższy: szybsza dekompresja, lżejszy dekoder |
| Współpraca z kompresją serwera (gzip, brotli) | dane po Draco kompresują się już słabo | dane po Meshopt są przygotowane tak, że dobrze znoszą dodatkowy gzip lub brotli |
| Wsparcie w bibliotekach | bardzo szerokie od dawna (three.js, Babylon.js, `model-viewer`) | szerokie, ale starsze wersje bibliotek klienta trzeba sprawdzić |
| Dekoder w three.js | `DRACOLoader` | `MeshoptDecoder` |
| Dobry wybór dla | modeli statycznych, gdy liczy się waga pobierania | modeli animowanych i interaktywnych, gdy liczy się czas wczytania i reakcji |

Wynik pomiaru na realnym modelu (hełm, 14 556 wierzchołków, tekstury WebP): Draco dało plik
1 340 320 B, Meshopt 1 443 004 B. Różnica około 8 procent na korzyść Draco przy 15 tysiącach
wierzchołków. Przy tak małej geometrii kompresja geometrii w ogóle jest drobiazgiem w porównaniu z
teksturami (patrz `references/strategies-and-order.md`), więc o wyborze decyduje bardziej
dekoder i animacja niż kilkadziesiąt kilobajtów.

## Jak wybrać

1. Model ma animacje albo dużo wierzchołków, a odbiorca na pewno ładuje `MeshoptDecoder` — Meshopt.
2. Model statyczny w galerii, wczytywany raz i oglądany długo, wolne łącza lub wiele modeli na
   stronie — Draco.
3. Konfigurator z częstą zmianą wariantów, gdzie priorytetem jest szybkość reakcji — Meshopt.
4. Nie wiadomo, co ładuje odbiorca — zapytaj o to, zanim skompresujesz; plik z kodekiem, którego
   odbiorca nie obsługuje, nie wczyta się wcale.
5. Odbiorca nie obsługuje żadnego z kodeków albo geometria ma pozostać bez zmian — pomiń
   `--compress` i oszczędzaj na teksturach.

Oba kodeki można stosować w jednym projekcie do różnych zastosowań: Draco dla galerii produktów,
Meshopt dla konfiguratora.

## Wywołania

Pełny łańcuch z `optimize`:

```
gltf-transform optimize we.glb wy.glb --compress draco --texture-compress webp
gltf-transform optimize we.glb wy.glb --compress meshopt --texture-compress webp
```

Sama kompresja Draco bez innych zmian (do izolowanego pomiaru):

```
gltf-transform draco we.glb wy.glb
```

Przy pierwszym wdrożeniu na nowym typie modelu zmierz oba warianty i porównaj `wc -c`, czas
wczytania w docelowej bibliotece i render. Reguła z tabeli jest punktem wyjścia, nie dowodem.

## Skutki dla odbiorcy

- Plik po kompresji deklaruje użyte rozszerzenie glTF. Przeglądarka, silnik albo narzędzie bez
  obsługi tego rozszerzenia odmówi wczytania albo pokaże pustą scenę. Objaw: błąd `loadfailure`
  w `model-viewer`, gdy nie ma dekodera Meshopt.
- W three.js dekodery podłączasz jawnie: `DRACOLoader` dla Draco i `MeshoptDecoder` dla Meshopt.
  Dekodery powinny być ładowane lokalnie z paczki projektu, a nie z obcego CDN.
- `f3d` (podgląd na serwerze) nie otwiera plików z Draco ani Meshopt; kończy się komunikatem
  o nieudanym wczytaniu sceny. Do kontroli wizualnej służy `model-viewer-kadr`
  z porównaniem PSNR (`magick compare -metric PSNR przed.png po.png null:`).

## Strata dokładności

Draco i Meshopt kwantyzują atrybuty wierzchołków, więc pozycje po dekompresji nie są identyczne z
oryginalnymi. Przy podglądzie na stronie różnica jest niewidoczna, a pomiar renderu hełmu dał PSNR
39,4 dB dla Draco z WebP i 39,0 dB dla Meshopt z WebP względem oryginału. Gdy model idzie do druku
3D, do pomiarów albo do dalszej obróbki w programie CAD, zachowaj nieskompresowany plik źródłowy i
skompresowany wydawaj wyłącznie do wyświetlania.

## Rozszerzenia w pliku

Po kompresji `gltf-transform inspect` w sekcji `OVERVIEW` pokazuje użyte rozszerzenia. To najszybszy
sposób, by stwierdzić, czy plik jest już skompresowany i czym: ponowne `optimize --compress` na pliku
skompresowanym wymaga dekompresji i kodowania od nowa i daje dodatkową stratę, więc kompresuj zawsze
z nieskompresowanego źródła, nie z poprzedniego wyniku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-transform` · danaco-id-0017 · plik `references/geometry-compression.md`
