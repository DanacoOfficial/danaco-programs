---
skill: gltf-transform
danaco-id: danaco-id-0017
program: gltf-transform
plik: references/strategie-i-kolejnosc.md
temat: "Strategie optymalizacji dla produktu, sceny i skanu fotogrametrycznego, kalibracja simplify, kolejność operacji, pomiary na DamagedHelmet"
---

# Strategie optymalizacji i kolejność operacji

## Kiedy czytać ten plik

Sięgnij tu, gdy dobierasz łańcuch poleceń do typu modelu (produkt, scena, skan ze zdjęć), gdy
kalibrujesz `simplify`, gdy układasz własny łańcuch zamiast `optimize` albo gdy potrzebujesz
liczb z pomiaru na realnym modelu.

## Pomiar na realnym modelu (10.10.2026)

DamagedHelmet z `zasoby/3d/gltf-sample-assets` (GLB 3 773 916 B, 5 tekstur JPEG 2048 px):

| Wywołanie | Wynik | Czas |
|---|---|---|
| `optimize --compress draco --texture-compress webp` | 1 340 320 B (35%) | 1,5 s |
| `optimize --compress meshopt --texture-compress webp` | 1 443 004 B (38%) | 4,1 s |
| `optimize --compress draco --texture-compress webp --texture-size 1024` | 442 328 B (12%) | 5,6 s |

Największy zysk daje zmniejszenie tekstur — przy 2048 px waga siedzi w obrazach, a nie w siatce.
Na modelu bez kompresji obrazów (kula z teksturą PNG 1024 px, 2,16 MB) samo `optimize` bez opcji
kompresji dało 2,03 MB.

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
renderuj przed i po (`f3d` dla modelu bez kompresji) przy pierwszym użyciu na nowym typie modelu, żeby skalibrować, jaka wartość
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

Polecenie `optimize` **już stosuje tę kolejność wewnętrznie** (flatten → join → weld → simplify → resample → prune → sparse → textureCompress → meshopt/draco)
— ręczne układanie kolejności ma znaczenie głównie wtedy, gdy budujesz własny, niestandardowy pipeline
z pojedynczych komend zamiast polegać na gotowym `optimize`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-transform` · danaco-id-0017 · plik `references/strategie-i-kolejnosc.md`
