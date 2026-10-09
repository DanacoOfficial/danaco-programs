---
name: flux-kontext
description: "FLUX.1 Kontext [dev] (Black Forest Labs, GGUF Q4_K_M) przez sd-cpp (sd-cli) na CPU: edycja zdjęcia poleceniem po angielsku z zachowaniem twarzy, kompozycji i reszty kadru, czyli zmiana ubioru, tła, stylu, napisu albo dodanie obiektu. Gotowe polecenie flux-kontext (-r zdjęcie wejściowe, -p polecenie, -o wynik); domyślnie 512×512, 8 kroków, CFG 1, guidance 2,5. Użyj, gdy pada edytuj zdjęcie opisem, zmień ubranie, tło lub styl na zdjęciu, dodaj obiekt zachowując twarz, FLUX Kontext. Generowanie obrazu od zera to sd-cpp; edycja modelem Qwen-Image-Edit opisana jest w skillu sd-cpp."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program flux-kontext: nakładka Danaco; silnik sd-cpp: MIT; model FLUX.1 Kontext [dev]: Black Forest Labs"
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, około 14 GB RAM); pozostałe serwery: serwer MCP danaco-ai, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0035
  program: flux-kontext
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "FLUX.1 Kontext [dev] Q4_K_M"
---

# flux-kontext

## Do czego służy

Polecenie `flux-kontext` edytuje istniejące zdjęcie według polecenia tekstowego po angielsku.
Zachowuje twarz, kompozycję i resztę kadru, jeśli polecenie każe je zachować. Typowe zmiany:
ubiór, tło, styl, napis, dodanie albo usunięcie obiektu. To nakładka na `sd-cpp` (binarka
`sd-cli`) z modelem FLUX.1 Kontext [dev] w formacie GGUF Q4_K_M; działa na CPU, bez GPU.

Rejestr podaje wynik weryfikacji z 2026-10-02: program działa, polecenie i model leżą na dysku,
ścieżki `sd-cli` są poprawne, a sama edycja została sprawdzona wcześniej tego dnia w skillu
`sd-cpp` (przepis 14). Model do edycji opisem pozostaje aktywny (decyzja właściciela z 02.10.2026).

## Kiedy `flux-kontext`, a kiedy inny program

| Zadanie | Użyj | Uwaga |
|---|---|---|
| edycja zdjęcia opisem z zachowaniem twarzy i kadru | `flux-kontext` | polecenie po angielsku |
| zmiana ubioru, tła, stylu albo napisu na zdjęciu | `flux-kontext` | opisz zmianę i to, co ma zostać |
| generowanie obrazu od zera | `sd-cpp`, `sd-cpp-serwer`, `comfyui-mcp` | `flux-kontext` wymaga zdjęcia wejściowego |
| edycja opisem drugim modelem | Qwen-Image-Edit 2511 | opisany w skillu `sd-cpp` |
| edycja w grafie ComfyUI | `comfyui-mcp` | ten sam GGUF przez `UnetLoaderGGUF` |
| usuwanie obiektu bez modelu dyfuzyjnego | `iopaint` | szybsze, lokalne |
| usunięcie tła | `rembg` | maska zamiast edycji opisem |
| maska obiektu | `sam3` | segmentacja |

## Instalacja i ścieżki na serwerze

- Polecenie: `/danaco-nexus/danaco-programs/bin/flux-kontext` (PATH na danaco-nexus).
- Silnik: `/danaco-nexus/danaco-programs/obraz/sd-cpp/program/src/build/bin/sd-cli`.
- Model dyfuzyjny: `/danaco-nexus/danaco-programs/modele/obraz/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf`.
- VAE i enkodery CLIP-L i T5-XXL: tabela modeli w skillu `sd-cpp` (wiersz FLUX.1 Kontext dev); użycie w ComfyUI: skill `comfyui`.
- Wszystkie te ścieżki są tylko do odczytu; nie zapisuj w nich niczego.

## Wywołanie i opcje

```sh
flux-kontext -r zdjecie.png -p "make the man wear a red cap, keep everything else unchanged" -o wynik.png
```

| Opcja | Znaczenie |
|---|---|
| `-r plik` | zdjęcie wejściowe do edycji |
| `-p "tekst"` | polecenie edycji po angielsku |
| `-o plik` | plik wynikowy |
| `-W`, `-H` | szerokość i wysokość wyniku (domyślnie 512 i 512) |
| `--steps` | liczba kroków (domyślnie 8) |
| `--seed` | ziarno; to samo ziarno daje wynik powtarzalny |
| `-h` | krótka pomoc, kod wyjścia 0 |

Polecenie przekazuje wszystkie argumenty do `sd-cli` z gotowym zestawem modelu i parametrów, więc
opcje podane po `-p`, `-r` i `-o` nadpisują wartości domyślne. Zmienna `KONTEXT_WATKI` ustawia
liczbę wątków (domyślnie 16). Pełny wykaz opcji silnika, parametrów i czasów znajdziesz w skillu
`sd-cpp` (przepis 14).

Domyślne parametry nakładki: `-W 512 -H 512`, `--steps 8`, `--cfg-scale 1.0`, `--guidance 2.5`,
`--sampling-method euler`, `--diffusion-fa`, 16 wątków.

## Jak pisać polecenie

1. Pisz po angielsku; opisz zmianę jednym zdaniem.
2. Wskaż wprost, co ma zostać bez zmian: `keep his face, glasses and the background unchanged`.
3. Zostaw `--cfg-scale` na 1; model prowadzi się przez `--guidance`, a prompt negatywny przy CFG 1
   nie działa.
4. Zmieniaj jedną rzecz na edycję; kolejne zmiany rób kolejnymi edycjami.

## Przepisy

Edycja trwa około 4 minut i zajmuje 14,1 GB pamięci, więc przepisy uruchamiane sprawdzają
instalację, pomoc i kody wyjścia, a pełną edycję opisuje przepis bez uruchomienia.

### Pomoc i kod wyjścia

```bash przepis
flux-kontext -h > pomoc.txt 2>&1
echo kod=$?
test -s pomoc.txt && echo pomoc-niepusta
# oczekiwane: kod=0
# oczekiwane: pomoc-niepusta
```

### Brak argumentów wypisuje pomoc

```bash przepis
flux-kontext > /dev/null 2>&1
echo kod=$?
# oczekiwane: kod=0
```

### Zmienna liczby wątków

```bash przepis
KONTEXT_WATKI=4 flux-kontext -h > /dev/null 2>&1 && echo watki-przyjete
# oczekiwane: watki-przyjete
```

### Model dyfuzyjny na dysku

```bash przepis
test -s /danaco-nexus/danaco-programs/modele/obraz/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf && echo model-jest
# oczekiwane: model-jest
```

### VAE i enkodery na dysku

```bash przepis
test -s /danaco-nexus/danaco-programs/modele/obraz/vae-flux/split_files/vae/ae.safetensors \
  && test -s /danaco-nexus/danaco-programs/modele/obraz/enkodery/clip_l.safetensors \
  && test -s /danaco-nexus/danaco-programs/modele/obraz/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf \
  && echo pliki-pomocnicze-sa
# oczekiwane: pliki-pomocnicze-sa
```

### Silnik sd-cli wykonywalny

```bash przepis
test -x /danaco-nexus/danaco-programs/obraz/sd-cpp/program/src/build/bin/sd-cli && echo silnik-jest
# oczekiwane: silnik-jest
```

### Edycja zdjęcia

```bash przepis-bez-uruchomienia
# powód: około 240 s i 14,1 GB RAM na edycję 512×512 oraz wymagane zdjęcie wejściowe, którego przepis nie wytworzy
flux-kontext -r zdjecie.png -p "make the man wear a red cap, keep everything else unchanged" -o wynik.png
test -s wynik.png && echo wynik-utworzony
```

### Edycja z własnym rozmiarem i ziarnem

```bash przepis-bez-uruchomienia
# powód: pełna edycja na CPU trwa kilka minut i wymaga zdjęcia wejściowego
flux-kontext -r zdjecie.png -p "change the background to a quiet street at dusk, keep the person unchanged" -o wynik.png -W 512 -H 512 --steps 8 --seed 42
```

## Najczęstsze pułapki

- Polecenie po angielsku; inny język może nie dać zmiany.
- Powyżej 8 kroków wynik praktycznie się nie poprawia, a czas rośnie.
- Jeden proces dyfuzyjny naraz: edycja zajmuje 14,1 GB pamięci.
- `--cfg-scale` powyżej 1 wymaga innego ustawienia modelu; nie podnoś go bez potrzeby.

## Weryfikacja wyniku

1. Kod wyjścia `0`, a plik wynikowy istnieje i nie jest pusty (`test -s wynik.png`).
2. Zmiana jest widoczna, a twarz, kadr i tło są takie jak w oryginale.
3. Powtórzenie z tym samym `--seed` daje identyczny plik.
4. Wynik porównaj z oryginałem obok siebie przed przekazaniem dalej.

## Licencja programu

Silnik `sd-cpp` jest wydawany na licencji MIT. Model FLUX.1 Kontext [dev] pochodzi od Black Forest
Labs. Nakładka `flux-kontext` jest narzędziem Danaco. Pliki modelu: skill `sd-cpp` (tabela modeli).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `SKILL.md`
