# Draco vs Meshopt, formaty tekstur i strategie per typ modelu — pogłębienie

## Draco vs Meshopt — kiedy które

| | Draco | Meshopt |
|---|---|---|
| Siła kompresji geometrii | Zwykle mocniejsza (mniejszy plik) | Nieco słabsza, ale wciąż znacząca |
| Koszt dekompresji w przeglądarce | Wyższy (dekoder WASM, zauważalny czas na słabszych urządzeniach) | Niższy (szybsza dekompresja, lżejszy dekoder) |
| Wsparcie w bibliotekach | Bardzo szerokie (Three.js, Babylon.js, `<model-viewer>` od dawna) | Szerokie, ale sprawdź wersję biblioteki klienta przy starszych projektach |
| Dobry wybór dla | Modeli statycznych, gdzie waga pliku do pobrania jest priorytetem (wolne łącza, dużo modeli na stronie) | Modeli animowanych/interaktywnych, gdzie czas dekompresji przy każdym wczytaniu ma znaczenie (konfiguratory z częstą zmianą modelu) |

Można łączyć oba w jednym pipeline dla różnych zastosowań w tym samym projekcie Danaco — np. Draco
dla galerii produktów (raz wczytane, oglądane długo) i Meshopt dla konfiguratora (częste przełączanie
wariantów, priorytet szybkości reakcji nad absolutnie minimalnym rozmiarem).

## Formaty kompresji tekstur — WebP, AVIF, KTX2

- **WebP** (`gltf-transform webp`/`optimize --texture-compress webp`) — szerokie wsparcie
  przeglądarek, dobry kompromis kompresja/jakość, prosta integracja — domyślny, bezpieczny wybór dla
  większości projektów web Danaco.
- **AVIF** (`optimize --texture-compress avif`) — lepsza kompresja niż WebP przy tej samej jakości
  wizualnej, ale **wolniejsze kodowanie** (dłuższy czas przetwarzania) i nieco węższe wsparcie w
  starszych przeglądarkach/silnikach renderujących 3D niż WebP — testuj kompatybilność z konkretną
  biblioteką renderującą (Three.js/Babylon.js) używaną w projekcie, zanim przyjmiesz AVIF jako
  domyślny.
- **KTX2/BasisU** — format skompresowany "GPU-ready" (dekompresja bezpośrednio na GPU, bez
  dekodowania do pełnej bitmapy w pamięci CPU najpierw) — **najniższe zużycie VRAM** spośród tych
  trzech opcji, ale `gltf-transform` sam z siebie go nie generuje w tej wersji; na serwerze Danaco do
  tego służy `gltfpack` (`/danaco-nexus/danaco-programs/bin/gltfpack`, natywny, osobne narzędzie) z
  `-tc` (kompresja tekstur KTX2/BasisU). Dla scen z bardzo wieloma teksturami jednocześnie w pamięci
  (rozbudowane środowiska 3D, nie pojedynczy produkt) różnica w zużyciu VRAM między WebP a KTX2 bywa
  decydująca dla płynności na słabszych urządzeniach klienta.

## Strategia optymalizacji per typ modelu

**Prosty produkt (kilka tysięcy wierzchołków, 1–2 tekstury, np. mebel, akcesorium):**
```bash
gltf-transform optimize wejscie.glb wyjscie.glb --compress meshopt --texture-compress webp
```
Meshopt (szybka dekompresja — produkt ma być wczytany błyskawicznie w konfiguratorze/galerii), WebP
wystarczające dla prostych tekstur bazowych.

**Złożona scena (środowisko 3D, wiele obiektów, architektura wnętrz):**
```bash
gltf-transform optimize wejscie.glb tmp.glb --compress draco --texture-compress webp
gltf-transform instance tmp.glb wyjscie.glb  # jeśli scena ma powtórzone obiekty (np. wiele identycznych krzeseł)
```
Draco dla maksymalnej redukcji wagi całej sceny (priorytet: czas pierwszego wczytania), `instance`
dodatkowo redukuje pamięć GPU przy powtórzonych obiektach.

**Skan fotogrametryczny (bardzo gęsta geometria, tekstury wysokiej rozdzielczości, np. z `colmap`/
`DensifyPointCloud`):**
```bash
gltf-transform simplify wejscie.glb uproszczone.glb --ratio 0.5 --error 0.01
gltf-transform resize uproszczone.glb male-tekstury.glb --width 2048 --height 2048
gltf-transform optimize male-tekstury.glb wyjscie.glb --compress draco --texture-compress webp
```
Skany fotogrametryczne mają zwykle **znacznie więcej** geometrii i rozdzielczości tekstur niż
potrzeba do wyświetlenia w przeglądarce (mierzone w megapikselach dla druku/analizy technicznej, nie
web) — `simplify` (redukcja liczby wielokątów z kontrolą dopuszczalnego błędu) i `resize` przed samą
kompresją to często największy pojedynczy czynnik redukcji, ważniejszy niż sama kompresja Draco/WebP
na końcu.

## Kontrola jakości `simplify` — parametr błędu

```bash
gltf-transform simplify plik.glb wyjscie.glb --ratio 0.5 --error 0.001
```
`--ratio` to docelowa frakcja pozostałych trójkątów (0.5 = połowa), `--error` to maksymalny
dopuszczalny błąd geometryczny względem oryginału (mniejsza wartość = wierniejszy kształt, mniejsza
redukcja; większa wartość = agresywniejsza redukcja, ryzyko widocznej utraty detali). Zawsze
renderuj przed/po (`f3d`) przy pierwszym użyciu na nowym typie modelu, żeby skalibrować, jaka wartość
`--error` jest akceptowalna dla danego poziomu szczegółowości oryginału.

## Kolejność operacji ma znaczenie

Stosowanie transformacji w niewłaściwej kolejności bywa nieoptymalne albo wręcz szkodliwe:

1. **Najpierw** operacje strukturalne bezstratne: `dedup` (usuń duplikaty), `prune` (usuń
   nieużywane), `weld` (scal identyczne wierzchołki).
2. **Potem** operacje redukujące szczegółowość: `simplify` (mniej wielokątów), `resize` (mniejsze
   tekstury) — stosowane na już oczyszczonych danych, nie marnują wysiłku na dane, które i tak zaraz
   zostaną usunięte przez `prune`.
3. **Na końcu** kompresja: `draco`/`meshopt` (geometria), `webp`/`avif` (tekstury) — kompresja
   powinna być ostatnim krokiem, bo operowanie na już skompresowanych danych (np. próba `resize` na
   już zkompresowanej Draco geometrii) jest nieefektywne albo wymaga dekompresji i ponownej kompresji.

Polecenie `optimize` **już stosuje tę kolejność wewnętrznie** (widoczne w logu z przepisu 4 głównego
pliku: flatten → join → weld → simplify → resample → prune → sparse → textureCompress → meshopt/draco)
— ręczne układanie kolejności ma znaczenie głównie wtedy, gdy budujesz własny, niestandardowy pipeline
z pojedynczych komend zamiast polegać na gotowym `optimize`.
