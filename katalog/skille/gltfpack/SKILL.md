---
name: gltfpack
description: "Kompresuje i optymalizuje modele glTF, GLB i OBJ pod publikację w przeglądarce: geometria meshopt, tekstury KTX2 (BasisU) albo WebP, uproszczenie siatki, kwantyzacja wierzchołków i animacji, raport JSON z liczbami trójkątów i rozmiarem buforów. Jedyna droga do tekstur KTX2 na serwerze. OBOWIĄZKOWO użyj, gdy model 3D produktu, sceny, skanu albo awatara ma trafić na stronę lub do aplikacji, a plik GLB jest za duży, ma za dużo trójkątów albo zbyt ciężkie tekstury; przy zleceniach „zmniejsz model 3D”, „skompresuj GLB”, „tekstury do KTX2”, „uprość siatkę”, „zamień OBJ na GLB”, „model na landing page”. Kompresję Draco i edycję struktury modelu robi gltf-transform, geometrię i materiały edytuje blender."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program gltfpack (część meshoptimizer): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0019
  program: gltfpack
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "1.2"
---

# gltfpack: kompresja modeli glTF, GLB i OBJ do publikacji w sieci

Ten skill opisuje program `gltfpack` w wersji 1.2 zainstalowany na serwerze danaco-nexus. Liczby, komunikaty i
kody wyjścia podane niżej pochodzą ze sprawdzeń na modelu próbnym tworzonym przez skrypty z paczki
(`scripts/generuj-kule.py`, `scripts/generuj-scene.py`) oraz na modelach z zasobów serwera
(`/danaco-nexus/danaco-programs/zasoby/3d/gltf-sample-assets`). Rdzeń paczki zawiera najważniejsze opcje i dziesięć
przepisów. Pełny wykaz opcji, scenariusze pracy z budżetami rozmiaru i tablica diagnostyczna oraz przepisy
dodatkowe leżą w plikach z katalogu `references/` (sekcja „Pliki paczki” na końcu).

## 1. Do czego służy `gltfpack` i kiedy go użyć

`gltfpack` przepisuje gotowy model 3D do postaci, którą przeglądarka pobiera szybko i ładuje bez zacięć. Wejściem
jest plik `.gltf`, `.glb` albo prosty `.obj`, wyjściem plik `.gltf` albo `.glb`. Program nie renderuje, nie
modeluje i nie naprawia geometrii: zmienia sposób zapisu tego, co już jest w modelu, oraz opcjonalnie zmniejsza
liczbę trójkątów i rozdzielczość tekstur. Struktura sceny (hierarchia węzłów, materiały, animacje, szkielety)
zostaje zachowana w zakresie, w jakim nie koliduje z wybranymi opcjami.

Co potrafi `gltfpack`:

- **Kompresja geometrii meshopt** (`-c`, `-cc`, `-cz`): pozycje, normalne, współrzędne tekstury i indeksy
  zapisane w układzie, który przeglądarka dekoduje bardzo szybko. Wymaga dekodera meshopt po stronie strony.
- **Tekstury KTX2 z BasisU** (`-tc`, `-tu`) albo **WebP** (`-tw`): to zwykle one decydują o rozmiarze pliku.
  KTX2 robi na serwerze wyłącznie `gltfpack`, bo `gltf-transform` nie ma narzędzia `toktx`.
- **Uproszczenie siatki** (`-si`, `-se`, `-sp`): docelowy ułamek trójkątów z kontrolą błędu.
- **Kwantyzacja** wierzchołków (`-vp`, `-vt`, `-vn`, `-vc`) i animacji (`-at`, `-ar`, `-as`, `-af`).
- **Raport JSON** (`-r`): liczby węzłów, siatek, materiałów, animacji, trójkątów i bajtów w buforach, do
  maszynowej kontroli wyniku bez otwierania pliku.
- **Szybkość**: natywny program C++, model testowy z 4096 trójkątami i teksturą 512 na 512 piksli przechodzi pełny
  przebieg z KTX2 w około jednej sekundy, a model BoomBox z czterema teksturami 2048 na 2048 w około pięciu.

### Kiedy innego programu z serwera

| Zadanie | Program |
|---|---|
| Kompresja Draco, łączenie modeli, zmiana nazw, usuwanie nieużywanych obiektów, deduplikacja | `gltf-transform` |
| Pełny raport zgodności ze specyfikacją glTF, tabela zawartości modelu | `gltf-transform validate`, `gltf-transform inspect` |
| Tworzenie i edycja geometrii, materiałów, szkieletu, animacji, eksport do GLB | `blender` |
| Konwersja STEP, STL lub FBX do glTF | najpierw `blender` albo `freecadcmd`, dopiero potem `gltfpack` |
| Miniatura i podgląd modelu do PNG | `f3d` (patrz pułapka z podglądem w rozdziale 6) |
| Model do druku 3D | nie `gltfpack`: kwantyzacja i kompresja szkodzą precyzji geometrii |

Reguła wyboru: jeżeli plik ma trafić do przeglądarki i ma być jak najmniejszy, zaczynasz od `gltfpack`. Jeżeli
trzeba zmienić strukturę modelu (połączyć kilka plików, przemianować materiały, usunąć niepotrzebne węzły), robisz
to w `gltf-transform` przed `gltfpack`, bo `gltfpack` takich operacji nie ma.

## 2. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `gltfpack` (w `PATH`, `/danaco-nexus/danaco-programs/bin/gltfpack`) |
| Katalog programu | `/danaco-nexus/danaco-programs/3d/gltfpack/program` |
| Wersja | `gltfpack -v` wypisuje `gltfpack 1.2` |
| Pomoc | `gltfpack -h` (angielska, wszystkie opcje) |
| Środowisko | natywny plik wykonywalny, bez Node.js i Pythona, praca bez okna, procesor |
| Modele z zasobów | `/danaco-nexus/danaco-programs/zasoby/3d/gltf-sample-assets/Models/<Nazwa>/glTF-Binary/<Nazwa>.glb` |
| Inne zasoby 3D | `/danaco-nexus/danaco-programs/zasoby/3d/` (ambientcg, blender-studio, kenney, polyhaven) |

Program zapisuje wyłącznie tam, gdzie wskaże opcja `-o` (i obok niej pliki towarzyszące: `.bin`, obrazy,
`.fallback.bin`), oraz plik raportu z opcji `-r`. Nie potrzebuje katalogu domowego, więc działa bez zmiany
zmiennych środowiska. Pliki wyjściowe i próby trzymaj w katalogu projektu albo w `$TMPDIR`, nie w
`/danaco-nexus/danaco-programs`.

Pierwsze sprawdzenie, że wszystko gra:

```bash przepis
gltfpack -v
gltfpack -h > pomoc.txt 2>&1 || echo "pomoc konczy sie kodem $?"
grep -m1 Usage pomoc.txt
# oczekiwane: gltfpack 1.2
# oczekiwane: pomoc konczy sie kodem 1
# oczekiwane: Usage: gltfpack [options] -i input -o output
```

Uwaga: `gltfpack -h` kończy się kodem 1, choć wypisuje poprawną pomoc. W skrypcie z `set -e` albo
`set -o pipefail` zapisuj pomoc do pliku i sprawdzaj kod świadomie, jak wyżej.

## 3. Najważniejsze opcje

Składnia: `gltfpack [opcje] -i wejście -o wyjście`. Poniżej tylko opcje, po które sięga się w praktyce. Pełny
wykaz z zachowaniem sprawdzonym na serwerze jest w `references/opcje-i-parametry.md`.

| Opcja | Znaczenie | Uwaga sprawdzona na serwerze |
|---|---|---|
| `-i plik` | wejście `.obj`, `.gltf`, `.glb` | brak pliku: `Error loading ...: file not found`, kod 2 |
| `-o plik` | wyjście `.gltf` albo `.glb` | `.gltf` zapisuje obok `.bin` i obrazy |
| `-c`, `-cc`, `-cz` | kompresja meshopt, rosnący stopień | na modelu próbnym 648704, 643644 i 641804 B |
| `-cf` | kompresja z buforem zapasowym | tylko z `-c`; z `-cc` błąd `Option -cf can not be used together with -cc` |
| `-tc` | tekstury do KTX2, ETC1S | najmniejszy rozmiar, jakość stratna |
| `-tu` | tekstury do KTX2, UASTC | dużo większe pliki, wyższa jakość (mapy normalnych) |
| `-tw` | tekstury do WebP | często najmniejszy wynik dla prostych tekstur |
| `-tq N` | jakość tekstur 1 do 10, domyślnie 8 | najsilniejsza dźwignia rozmiaru po `-tl` |
| `-tl N` | limit boku tekstury w pikselach | wymaga `-tc`, `-tu` albo `-tw`, inaczej błąd |
| `-ts R` | skala wymiarów tekstury | jak `-tl`, wymaga trybu kompresji tekstur |
| `-tr` | zostaw odwołania do plików tekstur | nic nie osadza w pliku wyjściowym |
| `-si R` | docelowy ułamek trójkątów | `-si 0.5` dało dokładnie połowę trójkątów kuli |
| `-se E` | maksymalny błąd uproszczenia, domyślnie 0.01 | niski błąd blokuje redukcję |
| `-sp` | tryb zachowawczy uproszczenia | dla twardej powierzchni z ostrymi krawędziami materiałów |
| `-vp`, `-vt`, `-vn`, `-vc` | bity kwantyzacji | działają dopiero z `-c`, `-cc` albo `-cz` |
| `-af N` | próbkowanie animacji w Hz, domyślnie 30 | `-af 10` zmniejszyło bufor animacji z 287 do 179 B |
| `-kn` | zachowaj nazwane węzły | potrzebne, gdy kod strony szuka węzłów po nazwie |
| `-mm` | scal instancje tej samej siatki | sceny z powtarzającymi się obiektami |
| `-noq` | wyłącz kwantyzację | plik większy, ale bez rozszerzeń glTF |
| `-r plik.json` | raport JSON | liczby sceny, renderu i buforów |
| `-v` | tryb szczegółowy | z innymi opcjami wypisuje podsumowanie wejścia i wyjścia |

Kolejność przetwarzania w programie jest stała: wczytanie, uproszczenie siatki, kwantyzacja, kompresja
geometrii, kodowanie tekstur, zapis. Dlatego `-si` działa na pełnej precyzji, a `-vp` dotyczy już uproszczonej
siatki.

## 4. Przepisy krok po kroku

Każdy blok oznaczony `przepis` jest uruchamiany przez `danaco-skill-test` w pustym katalogu. Dane wejściowe
tworzy skrypt z paczki, wskazany zmienną `SKILL_DIR`. Skrypt `generuj-kule.py` zapisuje `kula.obj`, `kula.mtl`
i `tekstura.png` (kula z 4096 trójkątami, 2145 wierzchołkami i teksturą 512 na 512), a `generuj-scene.py` zapisuje
`scena.gltf` (trzy nazwane węzły, jedna siatka, jedna animacja z 31 klatkami). Przepisy 12 do 16 (bufor zapasowy,
ponowne przetwarzanie, podgląd, kody błędów, pętla po plikach) leżą w `references/przepisy-dodatkowe.md`.

### Przepis 1: OBJ do GLB z pełną kompresją pod stronę

Punkt wyjścia dla każdego modelu: kompresja geometrii i tekstur w jednym przebiegu.

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o kula-web.glb -cc -tc
test "$(wc -c < kula-web.glb)" -lt "$(wc -c < tekstura.png)" && echo "wynik mniejszy niz sama tekstura"
# oczekiwane: wynik mniejszy niz sama tekstura
```

W próbie plik PNG ma 620 859 B, a cały model po `-cc -tc` 57 108 B, czyli około dziewięciu procent samej
tekstury wejściowej.

### Przepis 2: raport JSON jako kontrola jakości

Raport pozwala sprawdzić liczby bez otwierania pliku. Liczba trójkątów po samej kompresji musi być równa liczbie
na wejściu, bo kompresja geometrii niczego nie usuwa.

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o kula-web.glb -cc -tw -r raport.json
jq -r '"trojkaty=\(.render.triangleCount) materialy=\(.scene.materialCount) animacje=\(.scene.animationCount)"' raport.json
# oczekiwane: trojkaty=4096 materialy=1 animacje=0
```

Pola raportu: `scene` (`nodeCount`, `meshCount`, `materialCount`, `textureCount`, `animationCount`), `render`
(`drawCount`, `instanceCount`, `triangleCount`) i `data` (`json`, `binary` oraz `buffers` z rozbiciem na
`vertex`, `index`, `animation`, `transform`, `image`).

### Przepis 3: uproszczenie siatki do połowy trójkątów

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o kula-pol.glb -cc -tw -si 0.5 -r raport.json
jq -r '.render.triangleCount' raport.json
# oczekiwane: 2048
```

Rozsądny cel dobiera się iteracyjnie: `-si 0.25` dało na kuli 1024 trójkąty, a `-si 0.1` tylko 408, co
wskazuje na to, że dopuszczalny błąd `-se` (domyślnie 1 procent) zaczął ograniczać redukcję: przy `-se 0.001`
cel `-si 0.5` zatrzymał się na 3058 trójkątach. Wartość spoza zakresu od 0 do 1, na przykład `-si 2`, program
przyjął w próbie bez błędu i nie zmienił liczby trójkątów, więc zakres sprawdzaj sam.

### Przepis 4: ograniczenie błędu uproszczenia

Niski `-se` jest hamulcem jakości: program zatrzymuje się, zanim siatka zmieni kształt bardziej niż dozwolono.

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o swobodny.glb -cc -tw -si 0.1 -r swobodny.json
gltfpack -i kula.obj -o ostrozny.glb -cc -tw -si 0.1 -se 0.001 -r ostrozny.json
S=$(jq .render.triangleCount swobodny.json)
O=$(jq .render.triangleCount ostrozny.json)
test "$O" -gt "$S" && echo "ostrozny zachowal wiecej trojkatow"
# oczekiwane: ostrozny zachowal wiecej trojkatow
```

W próbie `-si 0.1` dało 408 trójkątów, a to samo z `-se 0.001` zostawiło więcej, bo przy tak małym błędzie nie
dało się dojść do celu.

### Przepis 5: który format tekstur daje najmniejszy plik

Nie zakładaj z góry. Porównaj trzy warianty na własnym modelu.

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o bez.glb -cc
gltfpack -i kula.obj -o ktx2.glb -cc -tc
gltfpack -i kula.obj -o webp.glb -cc -tw
for p in bez ktx2 webp; do echo "$p $(wc -c < $p.glb)"; done
test "$(wc -c < ktx2.glb)" -lt "$(wc -c < bez.glb)" && test "$(wc -c < webp.glb)" -lt "$(wc -c < bez.glb)" && echo "obie kompresje tekstur oplacily sie"
# oczekiwane: obie kompresje tekstur oplacily sie
```

W próbie: bez kompresji tekstur 643 644 B, KTX2 57 108 B, WebP 31 396 B. Na gładkiej, syntetycznej teksturze
WebP wygrywa z ETC1S, na zdjęciowych teksturach modeli (BoomBox) KTX2 był mniejszy od WebP. Na bardzo małej
teksturze (model Fox, tekstura około 27 KB) kompresja tekstur dała wynik większy niż jej brak: 70 552 B z `-tc`
i 79 244 B z `-tw` wobec 58 948 B bez nich. Rozmiar pliku to jedno kryterium, drugie to czas dekodowania i
pamięć karty graficznej: KTX2 zostaje skompresowany także w pamięci GPU, WebP po wczytaniu rozpakowuje się do
pełnych pikseli.

### Przepis 6: limit rozdzielczości tekstur

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o pelna.glb -cc -tc
gltfpack -i kula.obj -o mala.glb -cc -tc -tl 128
A=$(wc -c < pelna.glb)
B=$(wc -c < mala.glb)
echo "pelna=$A mala=$B"
test "$B" -lt "$A" && echo "limit zmniejszyl plik"
# oczekiwane: limit zmniejszyl plik
```

Wynik próby: 57 108 B przy pełnej teksturze i 27 088 B z limitem 128 pikseli (z `-tq 3` jeszcze mniej).
Na modelu BoomBox limit `-tl 1024` zmniejszył wynik z 789 032 B do 257 244 B.

### Przepis 7: limit tekstur bez trybu kompresji kończy się błędem

Opcje `-tl`, `-ts` i `-tq` nie działają same. Program odmawia głośno zamiast po cichu je ignorować.

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o wynik.glb -tl 128 2>&1 || echo "kod=$?"
# oczekiwane: Texture processing is only supported when texture compression is enabled via -tc/-tu/-tw
# oczekiwane: kod=1
```

Naprawa: dopisz `-tc`, `-tu` albo `-tw`.

### Przepis 8: stopnie kompresji geometrii

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o c.glb -c -tw
gltfpack -i kula.obj -o cc.glb -cc -tw
gltfpack -i kula.obj -o cz.glb -cz -tw
echo "c=$(wc -c < c.glb) cc=$(wc -c < cc.glb) cz=$(wc -c < cz.glb)"
test "$(wc -c < c.glb)" -gt "$(wc -c < cc.glb)" && test "$(wc -c < cc.glb)" -gt "$(wc -c < cz.glb)" && echo "kolejnosc c cc cz zgodna"
# oczekiwane: kolejnosc c cc cz zgodna
```

Na kuli bufor wierzchołków miał 20 972 B po `-c`, 16 261 B po `-cc` i 14 423 B po `-cz`. Różnica między
`-cc` a `-cz` to na tej kuli około jedenastu procent bufora wierzchołków i około trzech dziesiątych procenta
całego pliku, więc `-cz` ma sens głównie wtedy, gdy geometria stanowi większość pliku.

### Przepis 9: kwantyzacja wierzchołków działa tylko z kompresją

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o domyslna.glb -cc -tw -r domyslna.json
gltfpack -i kula.obj -o ostra.glb -cc -tw -vp 10 -vt 10 -vn 6 -r ostra.json
echo "domyslna=$(jq .data.buffers.vertex domyslna.json) ostra=$(jq .data.buffers.vertex ostra.json)"
test "$(jq .data.buffers.vertex ostra.json)" -lt "$(jq .data.buffers.vertex domyslna.json)" && echo "ostra kwantyzacja zmniejszyla bufor"
# oczekiwane: ostra kwantyzacja zmniejszyla bufor
```

W próbie bufor wierzchołków spadł z 16 261 B do 13 048 B. Bez `-c` te same opcje nie zmieniły bufora (34 320 B w
obu wariantach), bo zapis nieskompresowany i tak używa pełnych szesnastu bitów.

### Przepis 10: animacje, próbkowanie i nazwy węzłów w pliku `.gltf`

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-scene.py"
gltfpack -i scena.gltf -o pelna.gltf -cc -kn -r pelna.json
gltfpack -i scena.gltf -o rzadka.gltf -cc -kn -af 10 -r rzadka.json
echo "animacje=$(jq .scene.animationCount rzadka.json)"
jq -c '[.accessors[].count]' pelna.gltf rzadka.gltf
jq -c '[.nodes[].name | select(. != null)]' rzadka.gltf
# oczekiwane: animacje=1
# oczekiwane: [4,6,31,31]
# oczekiwane: [4,6,11,11]
# oczekiwane: ["lewy","srodek","prawy"]
```

Animacja miała 31 klatek przy 30 Hz. `-af 10` zredukowało ją do 11 klatek, a bufor animacji zmalał z 287 do 179 B.
Liczba animacji w raporcie (`animationCount`) musi pozostać taka sama jak na wejściu: jeśli spadnie, wejście było
niewłaściwym plikiem.

## 5. Dobór opcji do celu

| Cel | Zestaw opcji | Kiedy |
|---|---|---|
| Najbezpieczniejszy start | `-cc` | zawsze jako pierwszy krok, tekstury bez zmian |
| Model produktu na stronę | `-cc -tc -tl 2048 -tq 8` | duże tekstury 2K do 4K |
| Pełny wzorzec produkcyjny | `-cc -tc -tq 8 -tl 2048 -si 0.8 -se 0.02` | ekspozycja produktu na stronie docelowej |
| Mały podgląd w interfejsie | `-cc -tc -tl 512 -tq 6` | miniatury 3D, karty, listy |
| Skan fotogrametryczny | `-cc -tc -tl 2048 -si 0.2 -se 0.02` | setki tysięcy trójkątów |
| Tekstury już zoptymalizowane osobno | `-cc` | tekstury zostają w oryginalnym kodowaniu |
| Twarda powierzchnia z ostrymi krawędziami | `-cc -si 0.5 -sp` | produkt, mechanizm |
| Kod strony szuka węzłów po nazwie | `-cc -kn` | sterowanie częściami z kodu |
| Wiele kopii tego samego obiektu | `-cc -mm` | rząd identycznych krzeseł w scenie |
| Starszy czytnik bez meshopt | `-c -cf` | rzadko, kosztuje rozmiar |

Kolumna „Kiedy” opisuje typowy przypadek. Wartości `-si`, `-se`, `-tl` i `-tq` są punktem wyjścia do
iteracji na własnym modelu, nie wartościami gwarantowanymi. Szersze scenariusze z budżetami rozmiaru leżą w
`references/scenariusze-i-diagnostyka.md`.

## 6. Najczęstsze pułapki

- **Kompresja tekstur nie zawsze zmniejsza plik.** Na małych teksturach narzut nagłówków KTX2 i WebP przewyższa
  zysk (przepis 5). Zawsze porównaj rozmiar z `-tc`, z `-tw` i bez nich.
- **`-tl`, `-ts` i `-tq` bez trybu kompresji tekstur** kończą się błędem (przepis 7).
- **`-cf` łączy się wyłącznie z `-c`.** Z `-cc` program odmawia.
- **`-vp`, `-vt`, `-vn`, `-vc` bez `-c`/`-cc`/`-cz` nie zmieniają bufora**, bo zapis nieskompresowany używa
  pełnych szesnastu bitów (przepis 9).
- **`f3d` nie wczytuje wyjścia z kompresją meshopt ani z kwantyzacją** (`failed to load scene`). Podgląd rób z
  oryginału albo z wariantu `-noq` (przepis 14 w `references/przepisy-dodatkowe.md`). To ograniczenie czytnika
  `f3d`, nie błąd pliku: `gltf-transform validate` nie zgłasza błędów.
- **Ponowne przetwarzanie własnego wyniku** nakłada kwantyzację drugi raz i podnosi błąd (przepis 13 w
  `references/przepisy-dodatkowe.md`). Kompresję robisz raz, z oryginału.
- **Za mocne `-si` psuje sylwetkę.** Sprawdź wynik wizualnie na wariancie bez kompresji, a przy twardej
  powierzchni dopisz `-sp`.
- **Niski `-se` blokuje redukcję**: cel `-si` bywa nieosiągalny (przepis 4).
- **Strona musi mieć dekodery**: `-cc` wymaga dekodera meshopt, `-tc` i `-tu` transkodera BasisU. Bez nich model
  się nie załaduje, choć plik jest poprawny.
- **Animacje i szkielety**: porównaj `animationCount` przed i po. Spadek oznacza zły plik wejściowy.
- **Czas**: modele do kilkudziesięciu MB to ułamki sekund do kilku sekund. Dla bardzo dużych scen (setki MB, wiele
  tekstur 4K) dopisz `timeout 900`.

## 7. Weryfikacja wyniku

1. Rozmiar przed i po: `wc -c plik.glb` dla obu plików. Oczekiwana redukcja zależy od zawartości modelu.
2. Raport JSON (`-r`): porównaj `triangleCount`, `nodeCount`, `animationCount` i `materialCount` z wejściem.
   Liczby nie powinny spaść poza świadomym `-si` albo `-mm`.
3. Struktura: `gltf-transform validate wynik.glb` musi kończyć się komunikatem `No errors found.`.
   Ostrzeżenia `UNSUPPORTED_EXTENSION` dla `EXT_meshopt_compression` i `KHR_texture_basisu` są oczekiwane.
4. Rozszerzenia: `gltf-transform inspect wynik.glb --format csv` pokazuje `extensionsUsed`.
5. Podgląd wizualny: z oryginału przez `f3d`, wyniku skompresowanego w przeglądarce z three.js albo
   `model-viewer`.

Przepis 11 sprawdza rozszerzenia i poprawność, a przepisy 2 i 10 kontrolują liczby w raporcie.

### Przepis 11: weryfikacja rozszerzeń i poprawności przez `gltf-transform`

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o wynik.glb -cc -tc
gltf-transform inspect wynik.glb --format csv | grep extensionsUsed
gltf-transform validate wynik.glb | grep "No errors found"
# oczekiwane: EXT_meshopt_compression
# oczekiwane: KHR_texture_basisu
# oczekiwane: No errors found.
```

Walidator zgłasza przy tym ostrzeżenia `UNSUPPORTED_EXTENSION` dla `EXT_meshopt_compression` i
`KHR_texture_basisu` oraz `VALUE_NOT_IN_LIST` dla typu `image/ktx2`. Są nieszkodliwe: walidator nie zna tych
rozszerzeń. Liczy się pusta sekcja błędów.

## 8. Łańcuchy z innymi programami

1. `blender` (modelowanie, scena) → eksport GLB → `gltfpack` → wdrożenie na stronie z three.js albo
   `model-viewer`.
2. `colmap` i OpenMVS (siatka z teksturą, zwykle bardzo szczegółowa) → `gltfpack -cc -tc -si <niska wartość>`.
3. `freecadcmd` (STEP albo STL) → `blender` (import i eksport do glTF) → `gltfpack`. CAD nie eksportuje wprost
   do glTF, potrzebny jest krok pośredni.
4. `f3d` (podgląd z oryginału) → `gltfpack` → `gltf-transform validate`.
5. `gltfpack` → strona z modelem → `lighthouse` albo `unlighthouse` (wpływ wagi modelu na wynik wydajności).

## 9. Licencja programu

`gltfpack` jest częścią projektu **meshoptimizer** Arseny'ego Kapoulkine'a, wydawanego na licencji **MIT**, która
dopuszcza użycie komercyjne. Modele z `/danaco-nexus/danaco-programs/zasoby/3d/` mają własne licencje (zwykle CC0 albo
CC-BY, zależnie od modelu); przed użyciem w materiale klienta sprawdź plik licencji dołączony do zasobu.
Licencja skilla jest w polu `license` nagłówka.

## 10. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/opcje-i-parametry.md](references/opcje-i-parametry.md) | gdy trzeba pełnego wykazu opcji, ich zależności, wartości domyślnych i komunikatów błędów |
| [references/scenariusze-i-diagnostyka.md](references/scenariusze-i-diagnostyka.md) | gdy dobierasz zestaw opcji do konkretnego modelu, budżet rozmiaru albo diagnozujesz błąd lub nieoczekiwany wynik |
| [references/przepisy-dodatkowe.md](references/przepisy-dodatkowe.md) | gdy potrzebujesz przepisów 12 do 16: bufor zapasowy, ponowne przetwarzanie, podgląd `f3d`, kody wyjścia, pętla po plikach |
| [scripts/generuj-kule.py](scripts/generuj-kule.py) | gdy przepis albo próba wymaga modelu OBJ z teksturą (kula, 4096 trójkątów) tworzonego w pustym katalogu |
| [scripts/generuj-scene.py](scripts/generuj-scene.py) | gdy przepis albo próba wymaga sceny glTF z nazwanymi węzłami i animacją |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltfpack` · danaco-id-0019 · plik `SKILL.md`
