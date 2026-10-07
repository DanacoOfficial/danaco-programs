---
name: flux-kontext
description: "FLUX.1 Kontext [dev] (Black Forest Labs, GGUF Q4_K_M) przez sd-cpp (sd-cli) na CPU: edycja zdjęcia poleceniem po angielsku z zachowaniem twarzy, kompozycji i reszty kadru — zmiana ubioru, tła, stylu, napisu albo dodanie obiektu. Gotowe polecenie flux-kontext (-r wejście, -p polecenie, -o wyjście); domyślnie 512×512, 8 kroków, CFG 1, guidance 2,5. Sięgaj, gdy pada „edytuj zdjęcie opisem”, „zmień ubranie/tło/styl na zdjęciu”, „dodaj obiekt zachowując twarz”, „FLUX Kontext”. Generowanie obrazu od zera — sd-cpp; drugi silnik edycji opisem bez ograniczeń licencyjnych — Qwen-Image-Edit (skill sd-cpp)."
license: "nakładka — narzędzie Danaco; silnik sd-cpp (MIT); model FLUX.1 Kontext [dev] — licencja Non-Commercial (właściciel dopuścił użycie przed wydaniem aplikacji)."
---

# flux-kontext — edycja zdjęcia poleceniem na CPU

## 1. Do czego i kiedy
`flux-kontext` edytuje istniejące zdjęcie według polecenia tekstowego po angielsku, zachowując twarz,
kompozycję i resztę kadru, jeśli polecenie każe je zachować. Typowe zmiany: ubiór, tło, styl, napis,
dodanie lub usunięcie obiektu. To nakładka na `sd-cpp` (binarka `sd-cli`) z modelem FLUX.1 Kontext [dev]
w formacie GGUF Q4_K_M; działa na CPU, bez GPU.

Kiedy nie używać:
- generowanie obrazu od zera (bez wejściowego zdjęcia) — `sd-cpp`, `sd-cpp-serwer`, `comfyui-mcp`;
- edycja opisem bez ograniczeń licencyjnych (Apache-2.0), także po chińsku i z długim tekstem na
  obrazie — Qwen-Image-Edit 2511 (opisany w skillu `sd-cpp`, przepis 14b);
- szybkie, lokalne poprawki bez modelu dyfuzyjnego — `iopaint` (usuwanie obiektu), `rembg` (tło),
  `sam3` (maska).

## 2. Wywołanie
```sh
flux-kontext -r zdjecie.png -p "make the man wear a red cap, keep everything else unchanged" -o wynik.png
flux-kontext -h            # krótka pomoc, kod wyjścia 0
```
Polecenie przekazuje wszystkie argumenty do `sd-cli` z gotowym zestawem modelu i parametrów, więc
dodatkowe opcje podane po `-p`/`-r`/`-o` (np. `-W`, `-H`, `--steps`, `--seed`) nadpisują wartości
domyślne. Pełny wykaz opcji silnika — skill `sd-cpp` (sekcja „Przegląd opcji”).

Domyślne parametry nakładki: `-W 512 -H 512`, `--steps 8`, `--cfg-scale 1.0`, `--guidance 2.5`,
`--sampling-method euler`, `--diffusion-fa`, 16 wątków. Liczbę wątków zmienia zmienna `KONTEXT_WATKI`.

## 3. Jak pisać polecenie (prompt)
- Polecenie po angielsku; opisuj zmianę i wprost wskazuj, co ma zostać bez zmian, np.
  „…, keep his face, glasses and the background unchanged”.
- `--cfg-scale` zostaw na 1 — model ma własne prowadzenie przez `--guidance`; prompt negatywny przy
  CFG 1 nie działa.
- Ten sam `--seed` daje wynik powtarzalny bajt w bajt (sprawdzone na różnych kontach).

## 4. Modele i silnik (tylko do odczytu, właściciel root)
| Element | Ścieżka |
|---|---|
| model dyfuzyjny | `/danaco/programy/modele/obraz/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf` (ok. 6,5 GB) |
| VAE | `/danaco/programy/modele/obraz/vae-flux/split_files/vae/ae.safetensors` |
| enkoder CLIP-L | `/danaco/programy/modele/obraz/enkodery/clip_l.safetensors` |
| enkoder T5-XXL | `/danaco/programy/modele/obraz/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf` |
| silnik | `/danaco/programy/obraz/sd-cpp/program/src/build/bin/sd-cli` |

Ten sam GGUF jest dostępny w ComfyUI przez `UnetLoaderGGUF` — katalog `unet` wskazany w
`/danaco/programy/obraz/comfyui/program/extra_model_paths.yaml`.

## 5. Wydajność (512×512, sprawdzone 02.10.2026)
| Kroki | Czas | RAM | Wynik |
|---|---:|---:|---|
| 8 (domyślnie) | 236–247 s | 14,1 GB | zmiana wprowadzona, twarz i tło bez zmian |
| 16 | 456 s | 14,1 GB | praktycznie ten sam obraz co przy 8 krokach |

Zwiększanie liczby kroków powyżej 8 nie poprawia zauważalnie wyniku. Jeden proces dyfuzyjny naraz.

## 6. Kody wyjścia
- `0` — sukces (również `-h`/brak argumentów: wypisuje pomoc i kończy 0);
- niezerowy — błąd dziedziczony z `sd-cli` (brak pliku wejściowego, zła ścieżka modelu, brak pamięci).

## 7. Powiązane programy
`sd-cpp` i `sd-cpp-serwer` (generowanie obrazu, pełny warsztat edycji opisem — przepis 14),
`comfyui-mcp` (ten sam model w grafie ComfyUI), `iopaint`, `rembg`, `sam3` (szybkie poprawki bez dyfuzji).
