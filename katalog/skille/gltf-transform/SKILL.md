---
name: gltf-transform
description: "Inspekcja, walidacja i optymalizacja modeli 3D w formacie glTF/GLB poleceniem `gltf-transform` na serwerze Danaco Nexus (geometria, tekstury, kompresja Draco/Meshopt/WebP). Użyj tego skilla, gdy trzeba: sprawdzić, co zawiera model 3D przed publikacją na stronie (`gltf-transform inspect`), zweryfikować zgodność ze specyfikacją glTF (`gltf-transform validate`), zmniejszyć wagę modelu do publikacji web (`gltf-transform optimize`), skompresować geometrię (Draco/Meshopt) albo tekstury (WebP/AVIF), zmniejszyć rozdzielczość tekstur (`resize`), scalić kilka modeli w jeden plik (`merge`), albo zdiagnozować, dlaczego optymalizacja **zwiększyła** rozmiar pliku zamiast go zmniejszyć. Sięgaj po ten skill przy KAŻDYM modelu `.glb`/`.gltf` trafiającym na stronę web Danaco — surowe eksporty z Blendera/programów CAD są niemal zawsze znacznie cięższe niż potrzeba dla przeglądarki."
---

# gltf-transform na serwerze Danaco Nexus

## 1. Do czego to służy

gltf-transform to zestaw narzędzi do pracy z plikami glTF 2.0 (`.gltf`/`.glb`) — formatem
standardowym dla modeli 3D w web (Three.js, Babylon.js, `<model-viewer>`) i grach. Pozwala
zainspekcjonować zawartość modelu (liczba wierzchołków, materiały, tekstury, rozmiar per komponent),
zwalidować zgodność ze specyfikacją, i zastosować dziesiątki transformacji optymalizujących: kompresję
geometrii (Draco, Meshopt), kompresję/zmniejszenie tekstur (WebP, AVIF, zmiana rozdzielczości),
usunięcie nieużywanych danych (`prune`), deduplikację (`dedup`), spłaszczenie hierarchii sceny
(`flatten`), łączenie siatek dla mniejszej liczby wywołań rysowania (`join`).

**Mocne strony:** kompletny zestaw operacji w jednym narzędziu (nie trzeba osobno Blendera do prostej
optymalizacji wagi pliku), polecenie `optimize` łączące najważniejsze kroki w jedną komendę,
`inspect`/`validate` do szybkiej diagnostyki przed jakąkolwiek zmianą, natywna praca z formatem web
(bez okna, bez GPU — czysto na danych binarnych pliku).

**Kiedy NIE używać / czym zastąpić:**
- Do tworzenia/edycji geometrii modelu (modelowanie, UV mapping, rigging) — to `blender` (pełny
  pakiet 3D), gltf-transform tylko przekształca/optymalizuje **istniejący** plik, nie tworzy nowej
  geometrii od zera.
- Do konwersji formatów CAD (STEP, IGES) na glTF — to `freecadcmd`/`openscad` (eksport) albo
  Blender jako pośrednik; gltf-transform pracuje tylko na plikach już w formacie glTF/GLB.
- Do renderowania podglądu/miniatury modelu jako obraz — to `f3d` (szybki podgląd) albo `blender`
  (pełny render); gltf-transform nie renderuje obrazu, tylko przekształca dane modelu.
- Do fotogrametrii (tworzenia modelu 3D ze zdjęć) — to `colmap`/`DensifyPointCloud` (OpenMVS);
  gltf-transform działa na już istniejącym modelu 3D, nie tworzy go ze zdjęć.

## 2. Wersja i uruchamianie na serwerze Nexusa

Ścieżka na serwerze testowym: `/danaco/programy/kod/node/bin/gltf-transform`. Zweryfikowana wersja
(28.09.2026): **4.5.0**.

Program leży w katalogu ekosystemu node: `/danaco/programy/kod/node/bin/gltf-transform`. Przykładowe
modele testowe (glTF Sample Assets, Kenney, Poly Haven) leżą pod `/danaco/programy/zasoby/3d` —
używaj ich do testów zamiast pobierać coś z sieci.

**Warunki pracy:** bez okna, **tylko CPU** — wszystkie operacje (Draco, Meshopt, kompresja tekstur)
działają na danych binarnych, bez potrzeby GPU ani renderowania. Bardzo szybkie nawet dla operacji
kompresji: pełny `optimize` z Draco+WebP na małym modelu testowym zajął **127 ms**.

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `gltf-transform inspect plik.glb` | Raport: sceny, siatki, materiały, tekstury, animacje — liczby wierzchołków, rozmiary, rozdzielczości. **Zawsze zaczynaj od tego** na nieznanym pliku. |
| `gltf-transform validate plik.glb` | Sprawdza zgodność ze specyfikacją glTF 2.0 — błędy/ostrzeżenia/informacje. |
| `gltf-transform optimize wejście.glb wyjście.glb` | Łańcuch najważniejszych optymalizacji naraz (flatten, join, weld, simplify, resample, prune, sparse, textureCompress, meshopt) — punkt startowy dla większości przypadków. |
| `--compress draco\|meshopt` | Z `optimize` — dodaje kompresję geometrii (Draco: mocniejsza kompresja, kosztem czasu dekompresji w przeglądarce; Meshopt: szybsza dekompresja, nieco słabsza kompresja). |
| `--texture-compress webp\|avif` | Z `optimize` — konwertuje tekstury do nowoczesnego formatu (mniejsze pliki niż PNG/JPEG przy porównywalnej jakości). |
| `gltf-transform dedup plik.glb wyjście.glb` | Usuwa duplikaty danych (identyczne accessory/tekstury odwoływane z wielu miejsc, scalone w jedną kopię). |
| `gltf-transform prune plik.glb wyjście.glb` | Usuwa nieużywane/nieodwoływane właściwości (osierocone węzły, materiały, tekstury). |
| `gltf-transform weld plik.glb wyjście.glb` | Scala identyczne wierzchołki (redukuje liczbę wierzchołków bez zmiany kształtu). |
| `gltf-transform resize plik.glb wyjście.glb --width N --height N` | Zmniejsza rozdzielczość wszystkich tekstur do podanego rozmiaru. |
| `gltf-transform webp plik.glb wyjście.glb` | Sama konwersja tekstur do WebP, bez innych zmian — do izolowanego pomiaru wpływu tego jednego kroku. |
| `gltf-transform draco plik.glb wyjście.glb` | Sama kompresja geometrii Draco, bez innych zmian. |
| `gltf-transform merge a.glb b.glb wyjście.glb` | Łączy kilka modeli w jeden plik (np. warianty produktu w jednej scenie). |
| `gltf-transform gzip plik.glb wyjście.glb.gz` | Bezstratna kompresja gzip całego pliku (dodatkowa warstwa obok kompresji geometrii/tekstur — przydatna, jeśli serwer WWW nie kompresuje odpowiedzi w locie). |
| `gltf-transform center plik.glb wyjście.glb` | Centruje scenę względem punktu (0,0,0) — przydatne po imporcie modeli z niestandardowym origin. |
| `gltf-transform instance plik.glb wyjście.glb` | Zamienia powtórzone siatki (np. wiele identycznych drzew w scenie) na instancje GPU — mniej pamięci, szybsze renderowanie wielu kopii tego samego obiektu. |

## 4. Przepisy krok po kroku (przetestowane 28.09.2026)

Katalog prób: `.../skille/gltf-transform/proby/`, plik testowy: `BoxTextured.glb` z
`/danaco/programy/zasoby/3d/gltf-sample-assets/Models/BoxTextured/glTF-Binary/` (5,96 KB, tekstura
PNG 256×256, prosta geometria sześcianu).

**1. Wersja.**
```bash
gltf-transform --version
```
Wynik: `4.5.0`.

**2. Inspekcja modelu — pierwszy krok na nieznanym pliku.**
```bash
gltf-transform inspect BoxTextured.glb
```
Wynik: tabele „OVERVIEW" (wersja glTF, generator — tu: COLLADA2GLTF, co samo w sobie mówi, że plik
pochodzi ze starszego eksportu, warto sprawdzić dokładniej), „SCENES" (bounding box, liczba
wierzchołków), „MESHES" (rozmiar per siatka), „MATERIALS", „TEXTURES" (tu: 1 tekstura PNG 256×256,
3,75 KB na dysku, ale **349,52 KB szacowanego zużycia VRAM** po zdekompresowaniu — duża różnica między
wagą pliku a kosztem pamięci GPU, ważne przy wielu modelach na jednej stronie), „ANIMATIONS" (brak w
tym modelu).

**3. Walidacja zgodności ze specyfikacją.**
```bash
gltf-transform validate BoxTextured.glb
```
Wynik: „No errors found. No warnings found. No infos found." — model czysty. Zawsze waliduj **przed
i po** optymalizacji (przepis 5) — transformacje agresywne czasem wprowadzają subtelne niezgodności.

**4. Pełna optymalizacja domyślna — WAŻNA obserwacja: może ZWIĘKSZYĆ rozmiar małego pliku.**
```bash
gltf-transform optimize BoxTextured.glb zoptymalizowany.glb
```
Wynik próby: **5,96 KB → 9,17 KB (+54%)**, mimo że polecenie się powiodło bez błędów (log pokazuje
kroki: flatten, join, weld, simplify, resample, prune, sparse, textureCompress, meshopt — wszystkie
„✔"). Powód: domyślny `optimize` bez `--texture-compress`/`--compress` dodaje metadane rozszerzeń
(np. `meshopt`) i strukturę sparse accessors, których narzut na **bardzo małym** modelu testowym
(pojedynczy sześcian, 24 wierzchołki) przewyższa realne oszczędności — na modelach produkcyjnej
skali (tysiące/miliony wierzchołków, realne tekstury) te same optymalizacje dają wyraźną redukcję.
**Wniosek praktyczny: zawsze mierz rozmiar przed i po, nie zakładaj automatycznie, że `optimize`
zmniejsza plik** — dla bardzo małych modeli testowych może być odwrotnie.

**5. Optymalizacja z jawną kompresją geometrii i tekstur — realna redukcja.**
```bash
gltf-transform optimize BoxTextured.glb zoptymalizowany-draco.glb --compress draco --texture-compress webp
gltf-transform validate zoptymalizowany-draco.glb
```
Wynik próby: **5,96 KB → 4,66 KB (−21,8%)** w 127 ms, walidacja po optymalizacji nadal czysta („No
errors found"). Z jawnymi flagami kompresji nawet mały model testowy pokazuje realną redukcję —
zawsze podawaj `--compress`/`--texture-compress` jawnie zamiast polegać na samych domyślnych
ustawieniach `optimize`.

**6. Izolowany test samej konwersji tekstur do WebP (bez innych zmian).**
```bash
gltf-transform webp BoxTextured.glb tylko-webp.glb
```
Wynik: **5,96 KB → 5,32 KB (−10,7%)** — konwersja tekstur to sam w sobie znaczący, samodzielny
czynnik redukcji, nawet bez kompresji geometrii. Sprawdzone przez `inspect`: tekstura zmieniła
`mimeType` z `image/png` na `image/webp`, rozmiar na dysku spadł z 3,75 KB do 3,12 KB, ale
`gpuSize` (zużycie VRAM po zdekompresowaniu) **pozostało identyczne** (349,52 KB) — kompresja WebP
zmniejsza wagę pliku do pobrania, nie zużycie pamięci GPU po wczytaniu (to zależy od rozdzielczości,
patrz przepis 8).

**7. Deduplikacja danych (usunięcie zduplikowanych accessorów/tekstur).**
```bash
gltf-transform dedup BoxTextured.glb dedup.glb
```
Wynik: 5,96 KB → 5,82 KB (niewielka redukcja na tym prostym modelu bez duplikatów — na modelach z
wieloma instancjami tego samego materiału/tekstury efekt bywa znacznie większy).

**8. Zmniejszenie rozdzielczości tekstur — kontrola nad rzeczywistym zużyciem pamięci GPU.**
```bash
gltf-transform resize BoxTextured.glb mala-tekstura.glb --width 64 --height 64
```
Wynik: 5,96 KB → 5,78 KB na dysku — ale (w przeciwieństwie do samej kompresji WebP w przepisie 6) **to
jest jedyna operacja, która faktycznie zmniejsza `gpuSize`** (zużycie VRAM), bo zmniejsza liczbę
pikseli do zdekodowania, nie tylko wagę skompresowanego pliku. Dla stron z wieloma modelami 3D
jednocześnie (np. konfigurator produktu Danaco z kilkoma wariantami) kontrola rozdzielczości tekstur
jest ważniejsza dla wydajności przeglądarki niż sama waga pliku do pobrania.

**9. Weryfikacja wizualna — render do PNG bez GPU (tylko pliki bez Draco/Meshopt/WebP, patrz 4b).**
```bash
f3d --output podglad.png --resolution 256,256 BoxTextured.glb
```
Wynik: plik PNG 13,6 KB wygenerowany w kilka sekund — użyj `f3d` do wyrenderowania **przed i po**
optymalizacji i porównania wizualnego (np. `magick compare`, analogicznie do przepisu weryfikacyjnego
w skillu `svgo`), zwłaszcza po agresywnej kompresji geometrii (Draco/Meshopt to kompresja **stratna**
dla pozycji wierzchołków przy pewnych ustawieniach — sprawdzaj, czy kształt nie uległ zauważalnej
degradacji).

**10. Sprawdzenie rzeczywistego wpływu na rozmiar per typ danych (geometria vs tekstury).**
```bash
gltf-transform inspect zoptymalizowany-draco.glb | grep -A5 "MESHES\|TEXTURES"
```
Rozbij analizę na komponenty — dla modeli z ciężkimi teksturami (skany fotogrametryczne, realistyczne
materiały PBR z Poly Haven) największą redukcję zwykle daje kompresja/zmniejszenie tekstur, nie
geometrii; dla modeli o wysokiej złożoności geometrycznej (skomplikowane siatki bez tekstur) odwrotnie
— `inspect` przed optymalizacją mówi, gdzie faktycznie jest waga do zredukowania, zamiast optymalizować
na ślepo wszystko naraz.

**11. Łączenie kilku modeli w jeden plik (np. warianty koloru produktu w jednej scenie).**
```bash
gltf-transform merge model-a.glb model-b.glb polaczony.glb
```
Użyteczne przy budowaniu konfiguratorów produktu, gdzie kilka wariantów ma być dostępnych w jednym
pliku ładowanym raz, zamiast osobnych żądań HTTP dla każdego wariantu.

**12. Kompresja gzip jako dodatkowa warstwa (gdy serwer nie kompresuje odpowiedzi w locie).**
```bash
gltf-transform gzip zoptymalizowany-draco.glb zoptymalizowany-draco.glb.gz
```
Sprawdź najpierw, czy serwer WWW (np. `caddy`) już kompresuje odpowiedzi `.glb` w locie (typowe dla
nowoczesnych serwerów) — jeśli tak, ręczna kompresja gzip pliku jest zbędna (podwójna kompresja nie
pomaga, czasem nawet nieznacznie szkodzi).

## 4b. Realny model: co naprawdę daje każda opcja (pomiar 01.10.2026)

Przepisy 4–8 na sześcianie 6 KB nie pokazują proporcji. Ten sam pomiar na `DamagedHelmet.glb`
(`/danaco/programy/zasoby/3d/gltf-sample-assets/Models/DamagedHelmet/glTF-Binary/`, 3 773 916 B,
14 556 wierzchołków, 5 tekstur JPEG 2048², każda 22,37 MB w pamięci GPU):

| `gltf-transform optimize … ` | Plik | Czas | Tekstury / VRAM na teksturę | PSNR renderu* |
|---|---|---|---|---|
| (bez flag) | 2 615 540 B | 0,34 s | JPEG / 22,37 MB | — |
| `--compress draco --texture-compress webp` | 1 340 320 B | 0,60 s | WebP / 22,37 MB | 39,4 dB |
| `--compress meshopt --texture-compress webp` | 1 443 004 B | 0,72 s | WebP / 22,37 MB | 39,0 dB |
| `--compress meshopt --texture-compress avif` | 908 348 B | **9,19 s** | AVIF / 22,37 MB | 42,1 dB |
| `--compress draco --texture-compress webp --texture-size 1024` | 442 328 B | 0,54 s | WebP / **5,59 MB** | 36,8 dB |
| `--compress draco --texture-compress webp --texture-size 512` | 204 844 B | — | WebP / 1,40 MB | 32,9 dB |

\* render 512×512 przez `model-viewer-kadr`, porównanie z oryginałem `magick compare -metric PSNR`.
`simplify` (domyślnie włączone) zmniejszył liczbę wierzchołków tylko do 14 175 (−2,6%); `--simplify false` → 14 356.

Wnioski i decyzje:
1. **Waga pliku to w 90% tekstury.** Kompresja geometrii przy 15 tys. wierzchołków to drobiazg; zaczynaj od
   tekstur. `inspect` (przepis 2) pokaże, gdzie jest waga — jeśli w `MESHES`, liczy się `--compress`
   i `simplify`, jeśli w `TEXTURES` — `--texture-compress` i `--texture-size`.
2. **Rozdzielczość tekstury dobieraj do rozmiaru na ekranie**: model wyświetlany w oknie 500–800 px nie
   potrzebuje 2K — `--texture-size 1024` dało 8,5× mniejszy plik i 4× mniej VRAM przy PSNR 36,8 dB
   (różnica widoczna dopiero w powiększeniu). 2K zostaw dla konfiguratorów z przybliżaniem.
3. **WebP vs AVIF**: AVIF jeszcze o 1/3 mniejszy, ale kodowanie 15× wolniejsze, a dekodowanie w
   przeglądarce wolniejsze i obsługa w silnikach 3D słabsza — domyślnie WebP, AVIF dla katalogów, gdzie
   liczy się każdy KB.
4. **Draco vs Meshopt**: Draco dał tu mniejszy plik (1,34 vs 1,44 MB). Meshopt dekoduje się szybciej i
   lepiej znosi gzip/brotli serwera — wybierz go, gdy model ma animacje albo dużo wierzchołków,
   a odbiorca na pewno ładuje dekoder (three.js `MeshoptDecoder`).
5. **Tylko zmniejszenie rozdzielczości obniża VRAM** — kompresja WebP/AVIF/Draco zmniejsza pobieranie,
   nie pamięć GPU. Na stronie z kilkoma modelami licz sumę `gpuSize`; telefony mają na to setki MB.
   Do zmniejszenia VRAM bez utraty rozdzielczości służy KTX2/Basis (`toktx`) — **tego narzędzia nie ma
   na serwerze** (sprawdzone `which toktx basisu`).
6. **Orientacyjny budżet strony** (reguła praktyczna, nie pomiar): model główny ≤ 2–3 MB, tekstury ≤ 2K,
   ≤ 100 tys. trójkątów na telefony; miniatury w listach ≤ 300 KB z teksturami 512.

**Kontrola wizualna po kompresji — czym renderować (sprawdzone 01.10.2026):**
- `f3d` **nie otwiera** plików z Draco, Meshopt ani z teksturami WebP (`failed to load scene`, kod 1) —
  renderuj nim tylko oryginał (przepis 9 dotyczy pliku przed kompresją).
- `model-viewer-kadr` (Chrome, 4 s na kadr) renderuje oryginał, Draco, Meshopt, WebP i AVIF — od 01.10.2026
  dekodery Draco/Meshopt ładuje lokalnie z `three` (wcześniej Meshopt kończył się `blad: model-viewer:
  loadfailure`, bo model-viewer nie ma domyślnego dekodera Meshopt). Pomiar PSNR kadru 512×512 względem
  oryginału: Draco+WebP 39,4 dB, Meshopt+WebP 39,0 dB, Meshopt+AVIF 42,1 dB, Meshopt+WebP 1K 36,5 dB:
  ```bash
  env -u DISPLAY model-viewer-kadr oryginal.glb -o przed.png --szer 512 --wys 512
  env -u DISPLAY model-viewer-kadr wynik.glb    -o po.png    --szer 512 --wys 512
  magick compare -metric PSNR przed.png po.png null:
  ```
- Próg akceptacji: PSNR ≥ 35 dB względem oryginału w docelowym rozmiarze kadru i brak widocznych zmian
  sylwetki; walidacja `gltf-transform validate` albo `gltf-waliduj` bez błędów.

## 5. Jakość, wydajność, pułapki

**Wydajność na CPU:** wszystkie testowane operacje na małym modelu to rząd 100–150 ms; dla dużych,
realistycznych modeli (miliony wierzchołków, tekstury 4K, np. skany Poly Haven z `/danaco/programy/
zasoby-3d`) czas rośnie znacząco, zwłaszcza dla `simplify` (redukcja liczby wielokątów) i kompresji
tekstur wysokiej rozdzielczości — dla bardzo dużych plików rozważ `nice -n 19` i `timeout`, zgodnie z
ogólną zasadą dla cięższych zadań na tym współdzielonym serwerze.

**Typowe błędy i naprawa:**
- `optimize` zwiększa rozmiar małego pliku — patrz przepis 4; na małych/testowych modelach to
  normalne, zawsze mierz przed/po, nie ufaj ślepo domyślnym ustawieniom.
- Model wygląda zdeformowany po kompresji Draco/Meshopt — te metody są stratne dla precyzji pozycji;
  dla modeli wymagających wysokiej precyzji geometrycznej (np. do druku 3D, nie tylko podglądu web)
  rozważ pominięcie `--compress` albo dokładne porównanie wizualne przed publikacją.
- Tekstura wygląda rozmyta po `resize` do zbyt małej rozdzielczości — dobierz rozdzielczość do
  rzeczywistego rozmiaru wyświetlania na stronie (tekstura 2K na model widoczny jako miniatura 100px
  to marnotrawstwo, ale też odwrotnie: zbyt agresywne zmniejszenie dla modelu wyświetlanego duży na
  ekranie będzie widocznie gorszej jakości).
- Walidacja zgłasza błędy po ręcznej edycji pliku (np. przez inne narzędzie) — uruchom `gltf-transform
  copy` (minimalne zmiany, głównie normalizacja) jako pierwszy krok naprawczy, potem ponów walidację.

**Poziom jakości:** dla materiałów marki Danaco (produkty, konfiguratory) zawsze renderuj podgląd
przed/po (przepis 9) i porównuj wizualnie — sama liczba „X% redukcji rozmiaru" nie mówi nic o
zachowanej jakości wizualnej; oceniaj oba razem.

## 6. Łączenie z innymi programami i weryfikacja wyniku

Typowy łańcuch: eksport z Blendera/CAD → `gltf-transform inspect` (diagnoza, gdzie jest waga) →
`gltf-transform validate` (kontrola zgodności) → `gltf-transform optimize --compress draco
--texture-compress webp` (redukcja) → `gltf-transform validate` ponownie (kontrola po zmianach) →
`f3d` render do PNG (kontrola wizualna, porównanie przez `magick compare`) → włączenie do strony
(przez `<model-viewer>`/Three.js w projekcie `vite`). Weryfikacja wyniku: `validate` bez błędów,
porównanie rozmiaru przed/po (`wc -c`), porównanie wizualne renderu przed/po.

## 7. Licencja

gltf-transform (`@gltf-transform/cli` i pakiety powiązane): licencja MIT — wolna do użytku
komercyjnego. Kodek Draco (Google): licencja Apache 2.0. Meshopt: licencja MIT.

## 8. Materiały uzupełniające

`references/kompresja-i-optymalizacja.md` — pogłębiony przegląd różnic Draco vs Meshopt (kiedy które),
formatów kompresji tekstur (WebP vs AVIF vs KTX2/BasisU — ta ostatnia dostępna przez `gltfpack`, nie
`gltf-transform`, dla porównania), oraz strategii optymalizacji dla różnych typów modeli (produkt
prosty, scena złożona, skan fotogrametryczny).
