---
skill: gltfpack
danaco-id: danaco-id-0019
program: gltfpack
plik: references/options-and-parameters.md
temat: "Wykaz opcji gltfpack: wejście i wyjście, kompresja, tekstury, uproszczenie, kwantyzacja, animacje, scena, diagnostyka"
---

# Opcje i parametry `gltfpack`

## Spis treści

1. Wejście i wyjście
2. Kompresja geometrii
3. Tekstury
4. Uproszczenie siatki
5. Kwantyzacja wierzchołków i animacji
6. Scena i zachowanie struktury
7. Raport i tryb szczegółowy
8. Zależności między opcjami
9. Komunikaty błędów i kody wyjścia
10. Raport JSON: pola i ich użycie

## Kiedy czytać ten plik

Czytaj ten plik, gdy `SKILL.md` nie wystarcza: gdy potrzebujesz dokładnego opisu opcji, jej zależności od innej
opcji, wartości domyślnej albo komunikatu, który program wypisuje przy błędzie. Opis dotyczy wersji 1.2
(`gltfpack -v`). Pełną angielską pomoc programu daje `gltfpack -h` (kończy się kodem 1, patrz `SKILL.md`).
Opcji nieobecnych w tym wykazie nie stosuj bez sprawdzenia w pomocy programu.

## 1. Wejście i wyjście

| Opcja | Znaczenie |
|---|---|
| `-i plik` | wejście: `.obj`, `.gltf` albo `.glb` |
| `-o plik` | wyjście: `.gltf` albo `.glb` |

- `.glb` to jeden plik binarny z osadzonymi buforami i teksturami. To zalecany format publikacji w sieci.
- `.gltf` zapisuje plik JSON oraz osobne pliki towarzyszące: `.bin` z buforami, pliki obrazów, a z opcją `-cf`
  także `.fallback.bin`. Przy publikacji trzeba skopiować wszystkie te pliki razem.
- Dla wejścia `.obj` program czyta materiał z pliku `.mtl` obok i odwołane w nim tekstury. Przepisy w paczce
  tworzą `kula.obj`, `kula.mtl` i `tekstura.png` w jednym katalogu właśnie dlatego.
- Brak opcji `-o` kończy się wypisaniem sposobu użycia i kodem 1. Brak pliku wejściowego kończy się komunikatem
  `Error loading <plik>: file not found` i kodem 2.

## 2. Kompresja geometrii

| Opcja | Znaczenie | Rozmiar na modelu próbnym (kula, 4096 trójkątów) |
|---|---|---|
| `-c` | kompresja meshopt | plik 648 704 B przy teksturze bez kompresji |
| `-cc` | wyższy stopień kompresji | 643 644 B |
| `-cz` | najwyższy stopień kompresji | 641 804 B |
| `-cf` | dodatkowy bufor zapasowy bez kompresji | tylko z `-c` |

- Rosnący stopień oznacza mniejszy bufor wierzchołków kosztem dłuższego przetwarzania. Na kuli bufor wierzchołków
  miał 20 972 B po `-c`, 16 261 B po `-cc` i 14 423 B po `-cz` (przy kompresji tekstur WebP).
- Kompresja geometrii niczego nie usuwa: liczba trójkątów po samym `-cc` jest równa liczbie na wejściu.
- Wynik z `-c`, `-cc` albo `-cz` zawiera rozszerzenie `EXT_meshopt_compression`. Czytnik na stronie musi je znać
  (dekoder meshopt).
- `-cf` z `-cc` kończy się błędem `Option -cf can not be used together with -cc`. Zapasowy bufor jest dużo
  większy od głównego, więc plik z `-cf` wymaga więcej transferu.

## 3. Tekstury

| Opcja | Znaczenie |
|---|---|
| `-tc` | tekstury do KTX2 z BasisU w trybie ETC1S: najmniejszy rozmiar, jakość stratna |
| `-tu` | tekstury do KTX2 w trybie UASTC: wyższa jakość, dużo większe pliki; do map normalnych |
| `-tw` | tekstury do WebP |
| `-tq N` | jakość kodowania, od 1 do 10, domyślnie 8 |
| `-tl N` | limit boku tekstury w pikselach |
| `-ts R` | skala wymiarów tekstury przez współczynnik R |
| `-tr` | zostaw odwołania do plików tekstur zamiast osadzać obrazy |

- `-tl`, `-ts` i `-tq` działają tylko razem z trybem kompresji tekstur (`-tc`, `-tu` albo `-tw`). Bez niego
  program kończy się błędem `Texture processing is only supported when texture compression is enabled via
  -tc/-tu/-tw` i kodem 1.
- Brak opcji `-tc`, `-tu` i `-tw` oznacza, że tekstury zostają w oryginalnym kodowaniu z pliku wejściowego, a
  kompresji podlega tylko geometria i animacje. To właściwy wybór, gdy tekstury zoptymalizowano osobno (na
  przykład `oxipng` albo `cwebp` przed osadzeniem).
- Wynik z `-tc` albo `-tu` zawiera rozszerzenie `KHR_texture_basisu`. Strona musi mieć transkoder BasisU.
- Na gładkiej, syntetycznej teksturze 512 na 512 WebP dał mniejszy plik niż ETC1S (31 396 B wobec 57 108 B). Na
  zdjęciowych teksturach modelu BoomBox KTX2 był mniejszy od WebP. Zawsze porównaj oba na własnym modelu.
- `-tl 128` zmniejszyło wynik na kuli z 57 108 B do 27 088 B. Na modelu BoomBox `-tl 1024` zmniejszyło wynik z
  789 032 B do 257 244 B.
- KTX2 pozostaje skompresowany także w pamięci karty graficznej. WebP po wczytaniu rozpakowuje się do pełnych
  pikseli, więc przy wielu dużych teksturach zużywa więcej pamięci GPU.

## 4. Uproszczenie siatki

| Opcja | Znaczenie |
|---|---|
| `-si R` | docelowy ułamek trójkątów, od 0 do 1 |
| `-se E` | maksymalny dopuszczalny błąd uproszczenia, domyślnie 0.01 (1 procent) |
| `-sp` | tryb zachowawczy, ostrożniejszy na krawędziach materiałów i nieciągłościach tekstury |

- Program zatrzymuje się, gdy dalsza redukcja przekroczyłaby błąd `-se`. Dlatego `-si 0.1` na kuli dało 408
  trójkątów, a nie 410 (4096 razy 0.1) ani mniej, a przy `-se 0.001` cel `-si 0.5` zatrzymał się na 3058
  trójkątach zamiast na 2048.
- `-si 0.5` na kuli dało dokładnie 2048 trójkątów, `-si 0.25` dało 1024.
- Wartość `-si` spoza zakresu od 0 do 1 (na przykład 2) program przyjął bez błędu i nie zmienił siatki. Pilnuj
  zakresu w skrypcie.
- Uproszczenie działa na pełnej precyzji danych, przed kwantyzacją i kompresją.
- Na modelu o kilkuset trójkątach (Fox, 576 trójkątów) `-si 0.5` zmienia rozmiar minimalnie. Opcja ma sens od
  modeli rzędu dziesiątek tysięcy trójkątów.

## 5. Kwantyzacja wierzchołków i animacji

| Opcja | Znaczenie |
|---|---|
| `-vp N` | bity kwantyzacji pozycji (domyślnie 14) |
| `-vt N` | bity kwantyzacji współrzędnych tekstury (domyślnie 12) |
| `-vn N` | bity kwantyzacji normalnych |
| `-vc N` | bity kwantyzacji kolorów wierzchołków |
| `-at N` | bity kwantyzacji translacji animacji |
| `-ar N` | bity kwantyzacji rotacji animacji |
| `-as N` | bity kwantyzacji skali animacji |
| `-af N` | częstotliwość próbkowania animacji w Hz, domyślnie 30 |
| `-noq` | wyłącz kwantyzację |

- Opcje `-vp`, `-vt`, `-vn` i `-vc` zmieniają bufor wierzchołków dopiero z `-c`, `-cc` albo `-cz`. Na kuli
  `-vp 10 -vt 10 -vn 6` zmniejszyło bufor z 16 261 B do 13 048 B, a bez kompresji bufor miał w obu wariantach
  34 320 B.
- `-af 10` zmniejszyło próbkowanie animacji z 31 do 11 klatek i bufor animacji z 287 do 179 B. Przy szybkich
  ruchach obniżanie `-af` widać jako gubienie szczegółów, więc sprawdź animację w przeglądarce.
- `-noq` daje plik większy, ale bez rozszerzeń kwantyzacji; takie wyjście wczytuje `f3d` (przepis „podgląd modelu do PNG przez wariant bez kwantyzacji” w `additional-recipes.md`).
- Ponowne przetwarzanie pliku już skwantyzowanego daje ostrzeżenie `increased quantization error`.

## 6. Scena i zachowanie struktury

| Opcja | Znaczenie |
|---|---|
| `-kn` | zachowaj nazwane węzły |
| `-mm` | scal instancje tej samej siatki, gdy to możliwe |

- Bez `-kn` program może scalić albo uprościć hierarchię węzłów tam, gdzie nie zmienia to wyglądu. Jeżeli kod
  strony (na przykład three.js) odwołuje się do węzła po nazwie, dopisz `-kn`. W przepisie „animacje, próbkowanie i nazwy węzłów w pliku `.gltf`” z `SKILL.md` po przetworzeniu
  zostały nazwy `lewy`, `srodek` i `prawy`.
- `-mm` zmniejsza narzut geometrii powtarzanej wielokrotnie, na przykład rzędu identycznych krzeseł w
  wizualizacji wnętrza.

## 7. Raport i tryb szczegółowy

| Opcja | Znaczenie |
|---|---|
| `-r plik.json` | zapisuje raport JSON |
| `-v` | tryb szczegółowy: podsumowanie wejścia i wyjścia |
| `-h` | pomoc (kończy się kodem 1) |
| `-v` bez innych opcji | wypisuje wersję `gltfpack 1.2` |

## 8. Zależności między opcjami

| Opcja | Wymaga | Skutek braku |
|---|---|---|
| `-tl`, `-ts`, `-tq` | `-tc`, `-tu` albo `-tw` | błąd, kod 1 |
| `-cf` | `-c` (bez `-cc`) | błąd `Option -cf can not be used together with -cc` |
| `-vp`, `-vt`, `-vn`, `-vc` | `-c`, `-cc` albo `-cz` | opcja bez efektu na bufor |
| `-i` | istniejący plik | `Error loading ...: file not found`, kod 2 |
| `-o` | podana nazwa wyjścia | sposób użycia, kod 1 |

## 9. Komunikaty błędów i kody wyjścia

| Sytuacja | Komunikat | Kod |
|---|---|---|
| powodzenie | brak błędów | 0 |
| brak `-o` | `Usage: gltfpack [options] -i input -o output` i lista opcji | 1 |
| pomoc `-h` | ta sama lista | 1 |
| `-tl` bez trybu tekstur | `Texture processing is only supported when texture compression is enabled via -tc/-tu/-tw` | 1 |
| `-cf` z `-cc` | `Option -cf can not be used together with -cc` | 1 |
| brak pliku wejściowego | `Error loading nie-ma.obj: file not found` | 2 |
| przetwarzanie pliku już skwantyzowanego | ostrzeżenie `increased quantization error`, plik zapisany | 0 |

## 10. Raport JSON: pola i ich użycie

Raport z `-r` ma trzy grupy pól.

- `scene`: `nodeCount`, `meshCount`, `materialCount`, `textureCount`, `animationCount`.
- `render`: `drawCount`, `instanceCount`, `triangleCount`.
- `data`: `json`, `binary` oraz `buffers` z rozbiciem na `vertex`, `index`, `animation`, `transform` i `image`
  (bajty).

Zastosowania: kontrola, że `triangleCount` po samej kompresji równa się wejściu; kontrola, że `animationCount`
i `materialCount` się nie zmieniły; wybór opcji po tym, który bufor dominuje (`image` oznacza, że opłaca się
tekstura, `vertex` — kwantyzacja i uproszczenie); zestawianie wyników serii plików (przepis „przetwarzanie wielu plików w pętli” w
`references/additional-recipes.md`). Dla modelu Fox raport zawierał 27 węzłów, jedną siatkę, jeden materiał,
jedną teksturę, trzy animacje i 576 trójkątów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltfpack` · danaco-id-0019 · plik `references/options-and-parameters.md`
