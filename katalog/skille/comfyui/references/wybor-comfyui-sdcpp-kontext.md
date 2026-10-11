---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/wybor-comfyui-sdcpp-kontext.md
temat: "Kiedy ComfyUI, kiedy sd-cpp, a kiedy flux-kontext: decyzja z pomiarów na tym serwerze i koszt grafu"
---
# ComfyUI, sd-cpp czy flux-kontext

## Kiedy czytać ten plik

Czytaj przed pierwszym poleceniem w zadaniu z obrazem. Zły wybór kosztuje budowę grafu, serwer i kwadrans CPU, a daje to samo, co jedno polecenie `sd-cpp`.
Paczki `sd-cpp` i `flux-kontext` opisują swoje programy do końca; tu tylko granica i dowody.

## Pytanie rozstrzygające

**Czy wynik zależy od czegoś więcej niż opis na obraz?** Jeśli nie (opis, rozmiar, ziarno), idź do `sd-cpp`. Jeśli zadanie ma maskę, kilka kroków, kilka modeli w łańcuchu,
powtarzaną serię z podmianą pól albo wynik jednego kroku wchodzi do następnego, graf ma sens.

| Zadanie | Program | Dlaczego |
|---|---|---|
| jeden obraz lub seria wariantów z opisu | `sd-cpp` | jedno polecenie, kierunki i plansza w skryptach tamtej paczki |
| zmiana zdjęcia gotowym poleceniem słownym | `flux-kontext` | zestaw plików i parametry sprawdzone, bez grafu |
| zmiana poleceniem, ale ze słabym trafieniem w „zostaw resztę” | `comfyui`, graf Qwen-Image-Edit | drugi silnik edycji; wynik porównaj z `flux-kontext` na tym samym zdjęciu |
| zmiana tylko wskazanego obszaru, reszta co do piksela | `comfyui`, inpainting z maską | `references/inpainting-z-maska.md`; wynik wklejany w oryginał |
| powiększenie z dopracowaniem treści (`img2img`) | `comfyui` | `references/powiekszanie-i-img2img.md` |
| powiększenie bez zmiany treści | `powieksz-spandrel` (polecenie) albo węzeł `ImageUpscaleWithModel` w grafie, gdy to jeden z kroków | polecenie jest prostsze; węzeł wygrywa tylko w łańcuchu |
| sterowanie kompozycją szkicem, głębią, pozą lub stylem z obrazu | `comfyui` (ControlNet, IP-Adapter) | `sd-cpp` ma te opcje, ale bez plików modeli dla Z-Image |
| ten sam przepływ na dziesiątkach plików lub tekstów | `comfyui`, kolejka | model zostaje w pamięci między zadaniami |
| napis, logo, dane na obrazie | `magick`, `inkscape` | generator myli litery |

## Dowody z pomiarów (CPU, Ryzen 9 9950X, 8 wątków, serwer mocno obciążony)

| Pomiar | Wynik | Źródło |
|---|---|---|
| Z-Image Turbo przez `sd-cpp`, seria ośmiu obrazów | 61–176 s na obraz, średnio ok. 110 s | `sd-cpp`, `references/modele.md`, 10.10.2026 |
| Z-Image Turbo przez ComfyUI, 576 × 320, 8 kroków | 140–234 s na szkic; pierwsze zadanie po starcie dłużej o wczytanie modeli | `comfyui`, `references/modele-i-czasy.md`, 10.10.2026 |
| start serwera ComfyUI | 12 s przy pustym serwerze, 111 s przy obciążeniu 200 (ten pomiar) | 11.10.2026 |
| powiększenie siecią HAT w grafie, 192 × 128 do 384 × 256 | 105 s w kolejce z websocketem przy obciążeniu 200 | 11.10.2026, ten pomiar |
| Qwen-Image 2512 z Lightning przez `sd-cpp`, 512 × 288 | 1316 s | `sd-cpp`, 10.10.2026 |

Wniosek z liczb: dla pojedynczego obrazu ComfyUI nie jest szybszy od `sd-cpp` (ten sam model, podobny rząd czasu), a dokłada start serwera i zarządzanie nim. Zysk pojawia się dopiero,
gdy serwer obsłuży wiele zadań: model Z-Image (ok. 11 GB) wczytuje się raz, a kolejne zadania tego samego modelu płacą tylko próbkowanie. Przy trzech i więcej zadaniach
tego samego modelu graf z kolejką jest opłacalny; przy jednym obrazie nie.

## Koszt grafu, który trzeba doliczyć

1. Start serwera i katalog zadania (`comfy.py start`), zatrzymanie po PID z `trap`.
2. Dodatkowe ścieżki modeli dla powiększania, LoRA i enkodera Qwen: bez nich listy są puste (`assets/extra-model-paths-wzor.yaml`).
3. Kontrola grafu (`przeplyw.py sprawdz`) i oglądanie wyników; graf, który przeszedł kontrolę, może dać zły obraz.
4. Jeden serwer naraz i 8 wątków; drugi serwer to kolejne 11 GB i podział procesora.

## Reguła przekazania

Zacznij od `sd-cpp` albo `flux-kontext`. Przejdź do `comfyui` dopiero po jednym z sygnałów: potrzebna maska; potrzebny łańcuch, którego nie da się zrobić jednym poleceniem;
dwie próby tamtym programem nie dały wymaganej kontroli nad obrazem; zleceń tego samego rodzaju jest kilka. Zapisz w karcie koncepcji, który sygnał zadecydował.

## Powiązane

`sd-cpp` (generowanie jednym poleceniem), `flux-kontext` (edycja poleceniem), `powieksz-spandrel` (powiększanie), `iopaint` (usuwanie obiektu z maską), `magick` (kadr, napisy).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/wybor-comfyui-sdcpp-kontext.md`
