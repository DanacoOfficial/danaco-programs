---
name: gltfpack
description: Kompresuje i optymalizuje modele glTF/GLB pod publikację w przeglądarce — kompresja geometrii meshopt, tekstury KTX2 (BasisU) lub WebP, uproszczenie siatki, kwantyzacja wierzchołków i animacji. Program `gltfpack` (wersja 1.2, natywny) na serwerze Danaco. Użyj, gdy model 3D produktu/awatara/sceny wygenerowany w Blenderze, FreeCAD, COLMAP czy pobrany z biblioteki zasobów ma trafić na stronę WWW albo do aplikacji i jego rozmiar/liczba trójkątów jest za duża do płynnego ładowania — gltfpack potrafi zmniejszyć plik GLB nawet kilkukrotnie przy minimalnej stracie jakości wizualnej. Nie do konwersji formatów niezwiązanych z glTF (od tego Blender/FreeCAD eksport), nie do edycji geometrii/materiałów (od tego Blender), nie do samego podglądu/renderu modelu (od tego `f3d`) — gltfpack tylko kompresuje i optymalizuje gotowy plik glTF/GLB/OBJ, nie tworzy ani nie edytuje treści 3D.
---

# gltfpack — kompresja modeli glTF/GLB do WWW

## 1. Do czego służy i mocne strony

`gltfpack` (część projektu meshoptimizer) bierze gotowy model 3D w formacie glTF/GLB (albo prosty OBJ) i
produkuje wersję zoptymalizowaną pod transfer sieciowy i szybkie ładowanie w przeglądarce/WebGL/WebGPU —
bez utraty struktury sceny (hierarchia węzłów, materiały, animacje, szkielety) używanej przez silniki
renderujące po stronie klienta (three.js, Babylon.js, model-viewer, Blender/Unity/Unreal przy imporcie).

**Mocne strony:**

- **Kompresja geometrii meshopt** (`-c`/`-cc`/`-cz`) — koduje pozycje, normalne, UV i indeksy w formacie
  zoptymalizowanym pod dekompresję na GPU, typowo redukując rozmiar geometrii kilkukrotnie względem
  surowego glTF.
- **Kompresja tekstur do KTX2/BasisU** (`-tc`) lub **WebP** (`-tw`) — teksturowe dane rastrowe bywają
  największą częścią pliku modelu; odpowiedni wybór formatu i jakości potrafi drastycznie zmniejszyć wagę.
- **Uproszczenie siatki** (`-si <R>`) — redukcja liczby trójkątów do zadanego procentu przy kontrolowanym
  błędzie geometrycznym (`-se`) — przydatne dla modeli o zbyt wysokiej szczegółowości do realtime (np. skan
  fotogrametryczny z COLMAP+OpenMVS).
- **Kwantyzacja** (`-vp`/`-vt`/`-vn`/`-vc`, `-at`/`-ar`/`-as`) — precyzyjna kontrola liczby bitów na atrybut
  wierzchołka/animacji, dodatkowa redukcja rozmiaru przy akceptowalnej stracie precyzji.
- **Raport JSON** (`-r plik.json`) — maszynowo czytelne podsumowanie liczby trójkątów, węzłów, materiałów i
  rozmiaru poszczególnych buforów danych po przetworzeniu — do automatycznej kontroli jakości wyniku bez
  otwierania pliku.
- Bardzo szybki (natywny kod C++) — w testach kompresja modelu kilkudziesięciokilobajtowego zajmowała
  pojedyncze milisekundy, a z pełnym przetwarzaniem tekstur KTX2 wciąż poniżej sekundy.

### Kiedy NIE używać i czym zastąpić

- **Tworzenie/edycja geometrii, materiałów, riggingu, animacji od podstaw** — `blender` (eksport do GLB
  dopiero na końcu procesu, gltfpack przychodzi po nim).
- **Konwersja z formatów innych niż OBJ/glTF/GLB** (np. FBX, STL, STEP) — najpierw eksport do glTF/GLB przez
  `blender`/`freecadcmd`, dopiero potem gltfpack.
- **Sam podgląd/render modelu do obrazu (miniatura, kontrola wizualna)** — `f3d`, nie gltfpack (gltfpack nic
  nie renderuje, tylko przepisuje plik). Uwaga: `f3d` w testach **nie potrafił otworzyć** pliku
  skompresowanego przez gltfpack (nawet z `-cf`, fallbackiem) — patrz rozdz. 5, pułapki. Rób podgląd PRZED
  kompresją albo w docelowym silniku WWW (three.js), nie przez f3d na pliku już skompresowanym.
- **Optymalizacja modeli pod druk 3D / CAD** — kompresja meshopt jest pod renderowanie WebGL czasu
  rzeczywistego, nie pod drukarki 3D (te chcą pełnej precyzji geometrii, np. STL bez kompresji stratnej).
- **Walidacja zgodności ze specyfikacją glTF** — `gltf-transform validate` (npm, dostępny na serwerze) daje
  pełniejszy raport zgodności niż sam gltfpack.

## 2. Uruchamianie na serwerze Nexusa

- Polecenie: `gltfpack` w `/danaco/programy/bin` (PATH), natywny binarny program (nie wymaga Node/Python).
- Wersja: **1.2** (`gltfpack -v`, bez innych opcji).
- Brak modeli AI, brak danych domenowych na dysku poza samym plikiem modelu. Modele źródłowe zwykle
  pochodzą z `/danaco/programy/zasoby/3d/` (Kenney, glTF Sample Assets, Poly Haven, ambientCG) albo
  z eksportu `blender`/`freecadcmd`/`colmap`+OpenMVS — katalog programu to
  `/danaco/programy/3d/gltfpack/program`, ale samo polecenie `gltfpack` wystarczy przez PATH.
- Praca bez okna, CPU, bardzo szybka dla typowych modeli produktowych/scen (dziesiątki–setki KB do
  pojedynczych MB) — nie wymaga `nice`/`ionice`/`timeout` w praktyce. Dla bardzo dużych modeli (dziesiątki
  MB, np. surowy skan fotogrametryczny) warto mimo to dodać `timeout 900` zgodnie z ogólną zasadą serwera,
  bo kompresja tekstur KTX2 na dużej liczbie/rozdzielczości tekstur może wydłużyć czas przetwarzania.

## 3. Przegląd opcji istotnych w praktyce

Wzorzec: `gltfpack -i wejscie.glb -o wyjscie.glb [opcje]`.

**Podstawy:**

| Opcja | Znaczenie |
|---|---|
| `-i plik` | wejście: `.obj`, `.gltf`, `.glb` |
| `-o plik` | wyjście: `.gltf` lub `.glb` (GLB = jeden plik binarny, zalecany do WWW) |
| `-c` / `-cc` / `-cz` | kompresja meshopt geometrii, rosnący stopień kompresji (kosztem czasu) |
| `-cf` | kompresja z buforem zapasowym (fallback) dla loaderów bez wsparcia meshopt — **nie łączy się z `-cc`, tylko z `-c`** (potwierdzone w teście) |

**Tekstury:**

| Opcja | Znaczenie |
|---|---|
| `-tc` | konwersja tekstur do KTX2/BasisU (ETC1S — mały rozmiar, kompresja GPU) |
| `-tu` | UASTC zamiast ETC1S — dużo wyższa jakość, dużo większy rozmiar (do tekstur normal map, gdzie ETC1S psuje detale) |
| `-tw` | konwersja do WebP zamiast KTX2 — czasem lepszy stosunek jakość/rozmiar dla małych/prostych tekstur (patrz przepis 2) |
| `-tq N` | jakość kodowania tekstur, 1–10 (domyślnie 8) |
| `-tl N` | limit wymiarów tekstury w px (np. `-tl 1024` dla modeli webowych — **wymaga włączonej kompresji `-tc`/`-tu`/`-tw`**, inaczej błąd, patrz rozdz. 5) |
| `-ts R` | skalowanie wymiarów tekstury przez współczynnik R |

**Uproszczenie i precyzja:**

| Opcja | Znaczenie |
|---|---|
| `-si R` | docelowy stosunek liczby trójkątów (0–1) po uproszczeniu |
| `-se E` | maksymalny dopuszczalny błąd geometryczny uproszczenia (domyślnie 0.01 = 1%) |
| `-vp/-vt/-vn/-vc N` | bity kwantyzacji pozycji/UV/normalnych/kolorów wierzchołków |
| `-at/-ar/-as N` | bity kwantyzacji translacji/rotacji/skali animacji |
| `-af N` | częstotliwość resamplingu animacji w Hz (domyślnie 30) |

**Scena i diagnostyka:**

| Opcja | Znaczenie |
|---|---|
| `-kn` | zachowaj nazwane węzły (do zewnętrznej transformacji przez kod aplikacji) |
| `-mm` | scal instancje tej samej siatki, gdy to możliwe |
| `-r plik.json` | raport JSON z liczbami trójkątów/węzłów/rozmiarem buforów po przetworzeniu |
| `-v` | tryb gadatliwy (verbose) |

## 4. Przepisy krok po kroku

Przepisy niżej pochodzą z etapu przed przeprowadzką serwera (ścieżki i przykłady zaktualizowane 28.09.2026); w tej weryfikacji ponownie sprawdzono tylko, że polecenie się uruchamia (`--version`), nie każdy przepis od nowa, na modelu `Fox.glb`
(163 KB, animowana siatka z teksturą, 3 animacje, ze zbioru glTF Sample Assets w
`/danaco/programy/zasoby/3d/`).

### Przepis 1 — podstawowa kompresja geometrii pod WWW (pierwszy krok zawsze)

```bash
gltfpack -i model.glb -o model-web.glb -cc
```

**Wynik próby**: 0,003 s, **162 852 B → 58 948 B** (redukcja ~64%) — sama kompresja meshopt geometrii i
animacji bez ruszania tekstur, już daje istotną redukcję. Domyślny, bezpieczny punkt startowy dla każdego
modelu trafiającego na stronę WWW.

### Przepis 2 — sprawdzenie, czy kompresja tekstur w ogóle się opłaca (nie zawsze!)

```bash
gltfpack -i model.glb -o model-ktx2.glb -cc -tc     # KTX2/BasisU
gltfpack -i model.glb -o model-webp.glb -cc -tw     # WebP
```

**Wynik próby** (ta sama tekstura źródłowa, mała, 26,7 KB surowych danych obrazu w raporcie): `-tc` dało
**70 552 B** (większy niż bez kompresji tekstur — 58 948 B!), `-tw` dało **79 244 B** (jeszcze większy).
**Wniosek praktyczny**: dla MAŁYCH tekstur narzut nagłówków formatu KTX2/WebP i utrata kompresji względem
oryginalnego PNG/JPEG osadzonego w GLB może przewyższyć zysk — **zawsze porównaj rozmiar wynikowy z i bez
`-tc`/`-tw` na konkretnym modelu**, nie zakładaj automatycznie, że kompresja tekstur pomaga. Dla DUŻYCH
tekstur (typowe modele produktowe 2K–4K) `-tc`/`-tw` niemal zawsze się opłaca — efekt jest odwrotny przy
bardzo małych/prostych teksturach jak w tym teście.

### Przepis 3 — uproszczenie geometrii modelu o nadmiarowej szczegółowości

```bash
gltfpack -i model.glb -o model-simplified.glb -cc -si 0.5
```

**Wynik próby**: 0,002 s, wynik 57 876 B (podobny rząd wielkości jak sama kompresja bez uproszczenia — model
testowy miał tylko 576 trójkątów wg raportu, więc uproszczenie do 50% nie miało dużego pola do popisu).
Na modelach o dziesiątkach/setkach tysięcy trójkątów (np. skan fotogrametryczny z `colmap`+OpenMVS) efekt
`-si` jest znacznie bardziej odczuwalny — testuj wartość docelową iteracyjnie, sprawdzając wizualnie
(przepis 6) czy jakość jest wciąż akceptowalna.

### Przepis 4 — limit rozdzielczości tekstur pod konkretny cel (np. miniatura w interfejsie)

```bash
gltfpack -i model.glb -o model-mala-tekstura.glb -cc -tc -tl 512 -tq 6
```

**Pułapka potwierdzona w teście**: samo `-tl 512` BEZ `-tc`/`-tu`/`-tw` zwraca błąd
`Texture processing is only supported when texture compression is enabled via -tc/-tu/-tw` — limit i skala
tekstur działają wyłącznie w połączeniu z jednym z trybów kompresji tekstur, nie jako samodzielna opcja.

### Przepis 5 — agresywna kompresja z obniżoną precyzją wierzchołków (maksymalna redukcja)

```bash
gltfpack -i model.glb -o model-agresywny.glb -cc -vp 10 -vt 10 -vn 6
```

**Wynik próby**: 0,002 s, 58 304 B — na małym modelu testowym różnica względem domyślnej kwantyzacji (14-bit
pozycje, 12-bit UV) była minimalna (58 304 vs 58 948 B), bo model już był prosty geometrycznie. Na modelach
o dużej liczbie wierzchołków obniżenie precyzji z `-vp 14` do `-vp 10` daje zauważalnie większą redukcję —
zawsze testuj na docelowym modelu, efekt silnie zależy od jego złożoności.

### Przepis 6 — kontrola wizualna PRZED kompresją (bo PO kompresji f3d nie otworzy pliku)

```bash
f3d --output=podglad.png --resolution=800,600 model.glb
```

**Wynik próby**: na oryginalnym, nieskompresowanym `fox.glb` render się powiódł (PNG 8,4 KB). **Na wersji
skompresowanej meshopt (`-cc`) f3d zwrócił `failed to load scene` — potwierdzone, że loader glTF w tej
wersji f3d nie obsługuje rozszerzenia `EXT_meshopt_compression`, nawet z buforem zapasowym `-cf`** (test z
`-c -cf` również się nie powiódł w f3d). **Wzorzec pracy**: zawsze wygeneruj podgląd wizualny z oryginału
PRZED kompresją (albo z pośredniej wersji BEZ `-c`/`-cc`/`-cz`, czysto zoptymalizowanej geometrycznie przez
`-si`), a po kompresji poleganie na raporcie JSON (przepis 7) i walidacji strukturalnej (rozdz. 6) zamiast
próby podglądu przez f3d.

### Przepis 7 — raport JSON do automatycznej kontroli jakości bez otwierania pliku

```bash
gltfpack -i model.glb -o model-web.glb -cc -r raport.json
cat raport.json
```

**Wynik próby**: raport zawierał `nodeCount: 27`, `meshCount: 1`, `materialCount: 1`, `textureCount: 1`,
`animationCount: 3`, `triangleCount: 576`, oraz rozbicie rozmiaru bufora na `vertex/index/animation/
transform/image` w bajtach. Agent może porównać te liczby przed/po (np. czy `animationCount` się zgadza z
oczekiwaniem — kompresja nie powinna nigdy zgubić animacji) bez wizualnego podglądu.

### Przepis 8 — model bez kompresji tekstur, tylko geometria (gdy tekstury mają zostać bit-identyczne)

```bash
gltfpack -i model.glb -o model-tekstury-oryginalne.glb -cc
```

(To ten sam przepis co 1 — podkreślenie, że **brak `-tc`/`-tu`/`-tw` oznacza, że tekstury pozostają w
oryginalnym formacie/kodowaniu z pliku wejściowego**, kompresji podlega tylko geometria/animacje.) Użyteczne,
gdy tekstury są już wstępnie zoptymalizowane osobno (np. przez `oxipng`/`cwebp` przed osadzeniem w modelu).

### Przepis 9 — zachowanie nazwanych węzłów do sterowania z kodu aplikacji WWW

```bash
gltfpack -i model.glb -o model-interaktywny.glb -cc -kn
```

Bez `-kn` gltfpack może scalić/uprościć hierarchię węzłów tam, gdzie to nie zmienia wyniku wizualnego — jeśli
kod frontendu (three.js) odwołuje się do konkretnego węzła po nazwie (np. żeby animować drzwi osobno od
reszty modelu), `-kn` gwarantuje, że ten węzeł przetrwa nietknięty.

### Przepis 10 — scalanie instancji tej samej siatki (scena z wieloma powtórzeniami obiektu)

```bash
gltfpack -i scena-z-powtorzeniami.glb -o scena-zoptymalizowana.glb -cc -mm
```

Przydatne przy scenach z wieloma kopiami tego samego obiektu (np. rząd identycznych krzeseł w wizualizacji
wnętrza) — `-mm` łączy instancje jednej siatki, redukując narzut danych geometrii powielanej wielokrotnie.

### Przepis 11 — pełny wzorzec produkcyjny pod stronę WWW (geometria + tekstury + limit rozmiaru)

```bash
gltfpack -i produkt-surowy.glb -o produkt-web.glb -cc -tc -tq 8 -tl 2048 -si 0.8 -se 0.02
```

Łączy: kompresję geometrii (`-cc`), kompresję tekstur KTX2 jakości 8 (`-tc -tq 8`), limit rozdzielczości
tekstur do 2K (`-tl 2048`, rozsądne dla ekspozycji produktu w przeglądarce), lekkie uproszczenie siatki do
80% trójkątów z tolerancją błędu 2% (`-si 0.8 -se 0.02`) — typowy „przepis produkcyjny" do materiałów
klienckich (ekspozycja produktu 3D na landing page), do dostrojenia per model po sprawdzeniu wyniku wizualnie
na oryginale i kontroli raportu JSON.

### Przepis 12 — porównanie przed/po jako część automatycznej kontroli jakości

```bash
ORIG=$(stat -c%s model.glb)
NOWY=$(stat -c%s model-web.glb)
echo "Redukcja: $ORIG -> $NOWY ($(( (ORIG-NOWY)*100/ORIG ))%)"
gltf-transform validate model-web.glb
```

Prosty wzorzec skryptowy do raportowania skuteczności kompresji i potwierdzenia poprawności strukturalnej
wyniku (patrz rozdz. 6) — do wpięcia w pipeline masowego przetwarzania wielu modeli naraz.

## 5. Jakość studyjna, wydajność, limity i pułapki

- **Kompresja tekstur NIE zawsze zmniejsza plik** — patrz przepis 2. Zawsze zmierz wynik z i bez `-tc`/`-tw`
  na konkretnym modelu, zamiast zakładać, że więcej opcji kompresji = mniejszy plik.
- **`-tl`/`-ts`/`-tq` wymagają aktywnego trybu kompresji tekstur** (`-tc`/`-tu`/`-tw`) — bez tego program
  zwraca błąd zamiast po cichu je ignorować (dobra, jawna diagnostyka błędu użytkownika).
- **`-cf` (fallback) nie łączy się z `-cc`** — tylko z podstawowym `-c`. Jeśli trzeba wsparcia starszych
  loaderów glTF bez rozszerzenia meshopt, użyj `-c -cf`, zaakceptuj niższy stopień kompresji.
- **`f3d` nie renderuje modeli skompresowanych meshopt** (nawet z fallbackiem) — patrz przepis 6. To
  ograniczenie loadera f3d w tej wersji, nie błąd gltfpack — sam plik jest poprawny glTF (potwierdzone przez
  `gltf-transform validate`), po prostu ten konkretny podgląd offline go nie obsługuje. Do wizualnej kontroli
  finalnego, skompresowanego pliku użyj przeglądarki z three.js/model-viewer albo `gltf-transform` (Node),
  które obsługują rozszerzenie natywnie.
- **Uproszczenie (`-si`) może psuć modele z ostrymi krawędziami/nieciągłościami tekstur** bez `-sp`
  (permissive mode) — dla modeli twardej powierzchni (produkt, mechanizm) zacznij od `-sp` włączonego, żeby
  uniknąć artefaktów na krawędziach materiałów.
- **Modele animowane/szkieletowe**: zawsze sprawdź `animationCount` w raporcie JSON przed/po — kompresja
  nie powinna nigdy zmniejszyć tej liczby; jeśli się zmieniła, to błąd w procesie (np. zły plik wejściowy),
  nie oczekiwane zachowanie gltfpack.
- **Wydajność**: dla modeli rzędu pojedynczych–kilkudziesięciu MB cały proces to ułamki sekund do
  pojedynczych sekund nawet z pełnym przetwarzaniem tekstur; dopiero bardzo duże sceny (setki MB, wiele
  tekstur 4K) uzasadniają `timeout 900` z ogólnej zasady serwera.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuchy:**

1. `blender` (modelowanie/scena) → eksport GLB → `gltfpack` (kompresja) → wdrożenie na stronie WWW
   (three.js/model-viewer).
2. `colmap` + OpenMVS (`DensifyPointCloud`/`ReconstructMesh`/`TextureMesh`) → siatka z teksturą (zwykle
   bardzo szczegółowa, surowa) → `gltfpack -si <niska wartość> -cc -tc` (agresywne uproszczenie i kompresja
   pod publikację skanu fotogrametrycznego w przeglądarce).
3. `freecadcmd` (eksport STEP/STL z modelu CAD) → konwersja do glTF (np. przez `blender` importujący STL) →
   `gltfpack` — CAD sam w sobie nie eksportuje bezpośrednio do glTF, potrzebny krok pośredni.
4. `f3d` (podgląd PRZED kompresją, przepis 6) → `gltfpack` (kompresja) → `gltf-transform validate`
   (kontrola strukturalna PO kompresji, bo f3d już nie pomoże).
5. `gltfpack` → strona WWW z `model-viewer`/three.js → `lighthouse`/`unlighthouse` (kontrola wpływu wagi
   modelu 3D na wynik wydajności strony).

**Weryfikacja wyniku:**

- **Rozmiar pliku przed/po** — zawsze `stat -c%s`/`ls -la` obu plików, oczekiwana redukcja zależna od
  zawartości (patrz przepis 2, nie zawsze kompresja tekstur pomaga).
- **Raport JSON** (`-r`) — porównaj `triangleCount`, `nodeCount`, `animationCount`, `materialCount` przed
  i po; liczba animacji/materiałów/węzłów nie powinna spaść nieoczekiwanie (poza świadomym `-si`/`-mm`).
- **`gltf-transform validate wynik.glb`** — kontrola zgodności ze specyfikacją glTF 2.0; ostrzeżenie
  `UNSUPPORTED_EXTENSION` dla `EXT_meshopt_compression` jest oczekiwane i nieszkodliwe (walidator po prostu
  nie zna tego rozszerzenia, nie znaczy że plik jest zły — sekcja ERROR w raporcie musi być pusta).
- **Podgląd wizualny PRZED kompresją** przez `f3d` (bo PO kompresji f3d zawodzi, patrz rozdz. 5) — jeśli
  konieczny jest podgląd PO kompresji, użyj `gltf-transform` (Node.js, ma własny mechanizm podglądu/inspekcji)
  albo przeglądarki z prawdziwym silnikiem WebGL.

## 7. Licencja

`gltfpack` jest częścią projektu **meshoptimizer**, wydawanego na licencji **MIT** (pełne użycie komercyjne
bez ograniczeń) przez Arseny Kapoulkine. Modele testowe użyte w próbach (glTF Sample Assets, Khronos Group)
są udostępniane na różnych licencjach otwartych (zwykle CC0 lub CC-BY) w zależności od konkretnego modelu —
sprawdź plik licencji dołączony do konkretnego zasobu w `/danaco/programy/zasoby/3d/` przed użyciem w
materiale komercyjnym klienta.
