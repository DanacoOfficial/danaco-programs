---
skill: gltf-transform
danaco-id: danaco-id-0017
program: gltf-transform
plik: references/opcje-wiersza-polecen.md
temat: "Polecenia i opcje gltf-transform: składnia, działanie każdego polecenia, kroki optimize, kiedy które"
---

# Polecenia i opcje gltf-transform

## Kiedy czytać ten plik

Czytaj go, gdy `SKILL.md` nie wystarcza: potrzebujesz opisu działania konkretnego polecenia, wiesz,
że zadanie wymaga pojedynczej operacji zamiast całego `optimize`, albo chcesz zrozumieć, co `optimize`
robi krok po kroku. Wszystkie polecenia i opcje poniżej pochodzą z wpisu rejestru i zweryfikowanej
instrukcji programu; czego tam nie ma, tego tu nie ma.

## Spis treści

1. Składnia i zasady wspólne
2. Polecenia diagnostyczne
3. Polecenie optimize i jego kroki
4. Polecenia porządkowe (bezstratne)
5. Polecenia zmniejszające szczegółowość
6. Polecenia kompresji
7. Polecenia strukturalne
8. Dobór polecenia do zadania

## 1. Składnia i zasady wspólne

```
gltf-transform <polecenie> <wejście> <wyjście> [opcje]
```

- Wejście i wyjście to ścieżki plików `.glb` albo `.gltf`. Format wyjścia wynika z rozszerzenia.
- Program zawsze zapisuje do nowego pliku. Nie nadpisuj oryginału: wynik trzymaj pod inną nazwą,
  a oryginał w katalogu projektu, bo wszystkie kompresje geometrii są stratne albo trudne do
  odwrócenia.
- Polecenia można łączyć łańcuchem: wyjście jednego jest wejściem następnego. Po każdym kroku
  powstaje pełny plik, więc łańcuch z wielu poleceń jest wolniejszy i zostawia pliki pośrednie
  do posprzątania. Gdy zadanie mieści się w `optimize`, używaj `optimize`.
- Bez okna i bez GPU: operacje działają na danych binarnych pliku.
- Czas operacji rośnie z rozmiarem modelu. Na małym modelu testowym pełne `optimize` z Draco i WebP
  trwa ułamek sekundy (127 ms); AVIF na modelu z pięcioma teksturami 2048 pikseli trwał ponad 9 s.
  Dla bardzo dużych plików uruchamiaj z niskim priorytetem (`nice -n 19`) i limitem czasu
  (`timeout`), bo serwer jest wspólny.

## 2. Polecenia diagnostyczne

### inspect

```
gltf-transform inspect model.glb
```

Wypisuje raport w tabelach. Sekcje, które się w nim pojawiają:

| Sekcja | Co zawiera | Po co ją czytać |
|---|---|---|
| `OVERVIEW` | wersja glTF, generator, użyte rozszerzenia | generator zdradza pochodzenie pliku (np. starszy eksport COLLADA2GLTF), a lista rozszerzeń mówi, czy plik jest już skompresowany |
| `SCENES` | obwiednia sceny, liczba wierzchołków | orientacja w skali modelu |
| `MESHES` | rozmiar każdej siatki | czy waga leży w geometrii |
| `MATERIALS` | lista materiałów | liczba materiałów wpływa na liczbę wywołań rysowania |
| `TEXTURES` | typ obrazu, rozdzielczość, rozmiar na dysku, szacowane zużycie VRAM | czy waga leży w teksturach i ile pamięci GPU zajmą |
| `ANIMATIONS` | animacje | decyzja o Meshopt zamiast Draco |

W kolumnie rozmiaru tekstur są dwie liczby, które łatwo pomylić: rozmiar na dysku (waga skompresowanego
obrazu) i `gpuSize` (pamięć po zdekodowaniu do bitmapy). Przykład z pomiaru: tekstura PNG 256 na 256
miała 3,75 KB na dysku i 349,52 KB szacowanego VRAM. Kompresja WebP zmniejszyła pierwszą liczbę,
a drugiej nie ruszyła.

Raport można przepuścić przez `grep -A5 "MESHES\|TEXTURES"`, żeby zobaczyć tylko sekcje wagi, albo
zapisać do pliku (`> raport.txt`) i dołączyć do dokumentacji modelu.

### validate

```
gltf-transform validate model.glb
```

Sprawdza zgodność ze specyfikacją glTF 2.0 i drukuje błędy, ostrzeżenia oraz informacje. Czysty model
daje komunikat „No errors found. No warnings found. No infos found.” Waliduj przed i po każdej
większej transformacji: agresywne przekształcenia potrafią wprowadzić subtelne niezgodności, a
walidacja po fakcie pokazuje, który krok je spowodował. Osobny, szerszy raport zgodności robi
program `gltf-waliduj`.

## 3. Polecenie optimize i jego kroki

```
gltf-transform optimize we.glb wy.glb --compress draco --texture-compress webp --texture-size 2048
```

To polecenie z wpisu rejestru i punkt wyjścia dla większości zleceń. Dziennik wykonania pokazuje
kroki w stałej kolejności:

| Krok | Działanie |
|---|---|
| `flatten` | spłaszcza hierarchię sceny tam, gdzie to bezpieczne |
| `join` | łączy siatki o zgodnych materiałach, co zmniejsza liczbę wywołań rysowania |
| `weld` | scala identyczne wierzchołki |
| `simplify` | zmniejsza liczbę trójkątów (domyślnie włączone) |
| `resample` | upraszcza klatki animacji |
| `prune` | usuwa nieużywane dane |
| `sparse` | zapisuje akcesory rzadkie, gdy się opłaca |
| `textureCompress` | konwertuje tekstury i zmniejsza ich rozmiar |
| `meshopt` albo `draco` | kompresja geometrii, gdy podano `--compress` |

Opcje, które zweryfikowano:

| Opcja | Wartości | Działanie |
|---|---|---|
| `--compress` | `draco`, `meshopt` | wybiera kodek geometrii |
| `--texture-compress` | `webp`, `avif` | wybiera format tekstur |
| `--texture-size` | liczba pikseli | ogranicza dłuższy bok tekstur |
| `--simplify` | `false` | wyłącza upraszczanie |

Co to daje w liczbach, pokazuje `references/strategie-i-kolejnosc.md`. Dwie rzeczy do zapamiętania:

- `simplify` domyślnie zmniejsza liczbę wierzchołków niewiele. Na modelu 14 556 wierzchołków dało
  14 175 (minus 2,6 procent); z `--simplify false` zostało 14 356. Silne upraszczanie to osobne
  polecenie `simplify` z jawnym `--ratio`.
- Bez `--compress` i `--texture-compress` `optimize` nie kompresuje niczego, co ma wagę, więc
  przy małych modelach wynik bywa większy niż wejście.

## 4. Polecenia porządkowe (bezstratne)

Te trzy polecenia nie zmieniają wyglądu modelu. Stosuj je na początku łańcucha.

| Polecenie | Działanie | Kiedy daje efekt |
|---|---|---|
| `dedup` | scala identyczne akcesory, materiały i tekstury odwoływane z wielu miejsc | eksporty z wielu instancjami tego samego materiału lub tekstury; na prostym sześcianie dało tylko 5,96 KB do 5,82 KB |
| `prune` | usuwa osierocone węzły, materiały i tekstury | po ręcznych edycjach i po eksporcie z narzędzi, które zostawiają niewykorzystane zasoby |
| `weld` | scala wierzchołki o identycznych atrybutach | siatki rozbite na trójkąty bez wspólnych wierzchołków |

Kolejność `dedup`, `prune`, `weld` jest bezpieczna: najpierw usuwasz duplikaty, potem to, co zostało
bez odwołań, na końcu scalasz geometrię.

## 5. Polecenia zmniejszające szczegółowość

Zmieniają model świadomie: wynik jest lżejszy, ale mniej szczegółowy.

### simplify

```
gltf-transform simplify we.glb wy.glb --ratio 0.5 --error 0.001
```

`--ratio` to docelowa frakcja pozostających trójkątów (0,5 to połowa). `--error` to największy
dopuszczalny błąd geometryczny względem oryginału: mniejsza wartość oznacza wierniejszy kształt i
mniejszą redukcję, większa — agresywniejsze upraszczanie z ryzykiem utraty detali. Przy pierwszym
użyciu na nowym typie modelu wyrenderuj przed i po i skalibruj `--error` na oko oraz PSNR.

### resize

```
gltf-transform resize we.glb wy.glb --width 1024 --height 1024
```

Zmniejsza rozdzielczość wszystkich tekstur. To jedyna operacja z tego programu, która obniża zużycie
pamięci GPU, bo zmniejsza liczbę pikseli, a nie tylko wagę skompresowanego pliku. W `optimize` ten sam
efekt daje `--texture-size`.

## 6. Polecenia kompresji

| Polecenie | Działanie |
|---|---|
| `draco we.glb wy.glb` | sama kompresja geometrii kodekiem Draco, bez innych zmian |
| `webp we.glb wy.glb` | sama konwersja tekstur do WebP, bez innych zmian |
| `gzip we.glb` | bezstratny gzip całego pliku do `we.glb.gz` (tylko jeden argument; drugi kończy się błędem „Too many argument(s)”) |

Pojedyncze polecenia służą do izolowanego pomiaru wpływu jednego kroku. Na sześcianie z jedną teksturą
PNG sam `webp` dał 5,96 KB do 5,32 KB (minus 10,7 procent), a po sprawdzeniu `inspect` typ tekstury
zmienił się z `image/png` na `image/webp`, rozmiar tekstury z 3,75 KB na 3,12 KB, a `gpuSize` został
bez zmian.

`gzip` ma sens tylko wtedy, gdy serwer WWW nie kompresuje odpowiedzi w locie. Skompresowany Draco albo
Meshopt plik gzipuje się słabo, a podwójna kompresja czasem szkodzi. Wybór kodeków i ich skutki:
`references/kompresja-geometrii.md`, `references/tekstury.md`.

## 7. Polecenia strukturalne

| Polecenie | Działanie | Zastosowanie |
|---|---|---|
| `copy we.glb wy.glb` | przepisuje plik z minimalnymi zmianami | konwersja `.gltf` na `.glb`, normalizacja, pierwszy krok naprawczy po błędach walidacji |
| `merge a.glb b.glb wy.glb` | łączy kilka modeli w jeden plik | warianty produktu ładowane jednym żądaniem HTTP |
| `center we.glb wy.glb` | przesuwa scenę względem punktu 0,0,0 | modele z nietypowym początkiem układu po imporcie |
| `instance we.glb wy.glb` | zamienia powtórzone siatki na instancje GPU | sceny z wieloma identycznymi obiektami (krzesła, drzewa) |

`merge` bierze dowolną liczbę wejść, a plik wyjściowy podajesz jako ostatni argument. Scalone modele
trafiają do jednego pliku, ale zachowują osobne węzły, więc nazwy węzłów warto mieć unikalne już
w plikach źródłowych: ułatwia to późniejsze wybieranie wariantu w kodzie strony.

## 8. Dobór polecenia do zadania

| Zadanie | Polecenie |
|---|---|
| „co jest w tym pliku” | `inspect` |
| „czy plik jest poprawny” | `validate` |
| „zrób lżejszy model na stronę” | `optimize` z jawnym `--compress` i `--texture-compress` |
| „tylko tekstury” | `webp` albo `optimize --texture-compress` |
| „tylko geometria” | `draco` albo `optimize --compress` |
| „za duża pamięć GPU” | `resize` albo `--texture-size` |
| „za dużo trójkątów” | `simplify` |
| „kilka wariantów w jednym pliku” | `merge` |
| „plik .gltf z zasobami na jeden GLB” | `copy` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-transform` · danaco-id-0017 · plik `references/opcje-wiersza-polecen.md`
