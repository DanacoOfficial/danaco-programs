---
skill: model-viewer-kadr
danaco-id: danaco-id-0023
program: model-viewer-kadr
plik: references/modele-skompresowane-i-wydajnosc.md
temat: "Modele skompresowane (Draco, Meshopt, WebP, AVIF), kontrola jakości kompresji, czas i wydajność wsadu, diagnostyka niepowodzeń"
---

# Modele skompresowane i wydajność

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy model przekazany poleceniu `model-viewer-kadr` został skompresowany (geometria Draco lub Meshopt, tekstury WebP lub AVIF), gdy chcesz ocenić, czy kompresja nie pogorszyła wyglądu, gdy planujesz kadrowanie wielu modeli albo gdy kadr kończy się niepowodzeniem. Plik nie opisuje opcji wyglądu (to `opcje-kadru.md`) ani doboru ustawień do materiału (to `kadr-produktowy.md`).

## Spis treści

1. Obsługa kompresji w tej wersji
2. Kontrola jakości kompresji
3. Wyniki pomiarów
4. Czas pojedynczego kadru
5. Planowanie wsadu
6. Praca w tle i zasoby
7. Diagnostyka niepowodzeń
8. Ograniczenia

## 1. Obsługa kompresji w tej wersji

Od 1 października 2026 polecenie `model-viewer-kadr` ładuje dekodery lokalnie: dekoder Draco z biblioteki three (katalog `three/examples/jsm/libs/draco/gltf/`), dekoder Meshopt z modułu `meshopt_decoder.module.js` przez podkładkę, a ścieżka dla KTX2 jest ustawiona na `libs/basis/`. Dlatego modele z geometrią skompresowaną Draco lub Meshopt oraz z teksturami WebP lub AVIF kadrują się poprawnie. Wcześniej modele z Meshopt kończyły się niepowodzeniem ładowania (`blad: model-viewer: loadfailure`).

Ścieżka KTX2 nie była testowana: do wytworzenia takiego pliku potrzebne jest narzędzie `toktx`, którego na serwerze brakuje. Nie obiecuj więc poprawnego kadru modelu z teksturami KTX2 bez próby na konkretnym pliku. Kopia pliku programu sprzed zmiany leży w katalogu weryfikacji z 1 października 2026 (`/danaco-nexus/danaco-programs/katalog/weryfikacja-2026-10-01/kopie-programow/model-viewer-kadr.mjs.przed`); to informacja historyczna, nie ścieżka do używania w pracy.

## 2. Kontrola jakości kompresji

Po kompresji poleceniem `gltf-transform` albo `gltfpack` warto sprawdzić, czy model wygląda tak samo. Metoda: zrób kadr oryginału i kadr modelu po obróbce z identycznymi ustawieniami i porównaj je wskaźnikiem PSNR.

```bash
env -u DISPLAY model-viewer-kadr helmet.glb    -o przed.png --szer 512 --wys 512
env -u DISPLAY model-viewer-kadr helmet-mo.glb -o po.png    --szer 512 --wys 512
magick compare -metric PSNR przed.png po.png null:
```

Wskaźnik PSNR podaje, jak bardzo obraz po obróbce różni się od wzorca; wyższa wartość w decybelach oznacza obraz bliższy oryginałowi. Wartość nieskończona oznacza obrazy identyczne. Warunek konieczny porównania to te same wymiary, ta sama orbita i to samo światło w obu wywołaniach; zmiana któregokolwiek ustawienia zafałszuje wynik. Przed kompresją model powinien przejść `gltf-waliduj`, a po niej walidację należy powtórzyć na wyniku.

Próg akceptacji zależy od zastosowania i ustala go projekt, nie ten skill. Praktyka: ustal próg na kilku znanych modelach, zapisz go razem z ustawieniami kompresji i stosuj konsekwentnie w całym katalogu.

## 3. Wyniki pomiarów

Pomiar wykonano 1 października 2026 na modelu DamagedHelmet.glb (3,8 MB), kadry 512 na 512, każdy w czasie od 3,7 do 4,1 s, także na koncie `agent` z kodem wyjścia 0. PSNR względem oryginału:

| Wariant kompresji | PSNR względem oryginału |
|---|---|
| Draco i WebP | 39,4 dB |
| Meshopt i WebP | 39,0 dB |
| Meshopt i AVIF | 42,1 dB |
| Meshopt i WebP z teksturami 1K | 36,5 dB |

Wnioski z tego pomiaru: wariant z AVIF dał obraz najbliższy oryginałowi, a zmniejszenie tekstur do 1K obniżyło wskaźnik najbardziej. Są to wartości dla jednego modelu, więc potraktuj je jako punkt odniesienia, nie jako gwarancję dla innych modeli. Progi i dobór wariantów kompresji są domeną programu `gltf-transform`; to on odpowiada za wybór ustawień obróbki, a `model-viewer-kadr` służy do oceny jej skutku.

## 4. Czas pojedynczego kadru

Czas kadru zdominował start Chrome; sam silnik renderu jest szybki. Pomiary na modelu kaczki 800 na 600:

| Ustawienia | Czas kadru | Rozmiar PNG |
|---|---|---|
| tło w kolorze, bez efektów | 3,22 s | 64 377 B |
| tło przezroczyste, cień, `bloom,ssao,smaa` | 3,85 s | 105 260 B |
| inna orbita, tło w kolorze | 3,59 s | 57 002 B |
| jawna mapa oświetlenia (`neutral` albo `legacy`), ekspozycja 1,4 | około 5,6 s | 57 300 B i 65 950 B |

Wniosek praktyczny: efekty dodają od kilku dziesiątych sekundy do około sekundy, jawna mapa oświetlenia około dwóch sekund; nic z tego nie zmienia rzędu wielkości kosztu, który wynika ze startu Chrome.

## 5. Planowanie wsadu

W tej wersji każde wywołanie polecenia `model-viewer-kadr` to osobny proces, który startuje własny Chrome; nie ma trybu wsadowego w jednym procesie. Koszt startu (około 3 s) powtarza się więc przy każdym kadrze. Reguły planowania:

- liczba kadrów razy około 4 s to rozsądne oszacowanie czasu serii; dla stu produktów w ośmiu kątach to około godziny;
- kadry są niezależne, więc można je dzielić na kilka procesów, uważając na obciążenie serwera: Chrome zajmuje pamięć, a serwer obsługuje też inne zadania;
- uruchamiaj długie serie w tle z zapisem komunikatów do pliku w `$TMPDIR`, a wyniki zapisuj w katalogu projektu;
- nazwy plików buduj z identyfikatora produktu i azymutu, żeby ponowny przebieg po awarii mógł pominąć gotowe pliki (`test -s plik.png || model-viewer-kadr …`);
- przed seriami zmniejsz duże modele: czas ładowania dużego GLB powtarza się przy każdym kadrze.

## 6. Praca w tle i zasoby

Zawsze `env -u DISPLAY`: bez tego wywołanie może próbować połączyć się ze współdzielonym ekranem wirtualnym, który bywa zawieszony przez inne zadania. Polecenie nie wymaga uprawnień administratora ani sieci. Pliki pośrednie trzymaj w `$TMPDIR`, a nie w katalogach programów. Po przerwanym przebiegu sprawdź, czy nie zostały procesy Chrome powiązane z Twoim zadaniem; nie zatrzymuj cudzych procesów.

## 7. Diagnostyka niepowodzeń

| Objaw | Prawdopodobna przyczyna | Co zrobić |
|---|---|---|
| niepowodzenie ładowania modelu | uszkodzony lub niezgodny ze specyfikacją plik | uruchom `gltf-waliduj` na tym samym pliku |
| model poprawny w walidatorze, ale niepowodzenie w kadrze | rozszerzenie bez dostępnego dekodera (na przykład KTX2) | sprawdź `extensionsUsed`, zrób kadr wersji bez tej kompresji |
| bardzo długi czas kadru | duży model lub tekstury | zmniejsz poleceniem `gltf-transform` albo `gltfpack`, potem powtórz |
| wywołanie wisi | zajęty ekran wirtualny | użyj `env -u DISPLAY` |
| pusty lub nieoczekiwany obraz | kamera nie obejmuje modelu albo model ma skalę nietypową | zmień `--orbita`, porównaj dwa kadry poleceniem `magick compare` |
| kolory inne niż oczekiwane | mapowanie tonalne, bloom lub mapa oświetlenia | wróć do `--ton commerce`, `--otoczenie neutral`, bez efektów |

## 8. Ograniczenia

- Brak trybu wsadowego w jednym procesie; koszt startu Chrome powtarza się przy każdym kadrze.
- Ścieżka KTX2 nie była testowana (brak `toktx` na serwerze).
- Efekty i mapa oświetlenia wydłużają czas kadru, a zmieniają wygląd w sposób, który wymaga oceny wzrokowej.
- To podgląd w przeglądarce, nie renderer fotorealistyczny: szkło, złożone odbicia i światło studyjne wymagają `blender`.
- Wskaźniki jakości (PSNR) mierzą różnicę obrazów, nie ich estetykę; ocena końcowa należy do człowieka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `model-viewer-kadr` · danaco-id-0023 · plik `references/modele-skompresowane-i-wydajnosc.md`
