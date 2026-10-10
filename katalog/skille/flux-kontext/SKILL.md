---
name: flux-kontext
description: "flux-kontext edytuje istniejące zdjęcie poleceniem po angielsku modelem FLUX.1 Kontext dev (GGUF Q4_K_M) przez stable-diffusion.cpp na CPU: zmiana koloru, ubioru, tła, stylu albo napisu i dodanie obiektu z zachowaniem twarzy, kompozycji i reszty kadru. Gotowe polecenie z kompletem modeli (-r zdjęcie, -p polecenie, -o wynik; domyślnie 512×512, 8 kroków, CFG 1, guidance 2,5) i skrypt porównania oryginału z wynikiem. Użyj zawsze, gdy pada: edytuj zdjęcie opisem, zmień ubranie, tło, kolor albo styl na zdjęciu, dodaj obiekt zachowując twarz, popraw napis na zdjęciu, FLUX Kontext. Generowanie obrazu od zera to sd-cpp, usuwanie obiektu maską iopaint, wycięcie tła rembg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, 13–14 GB RAM); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0035
  program: flux-kontext
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "FLUX.1 Kontext dev Q4_K_M, sd-cpp master-908"
---

# flux-kontext — edycja zdjęcia poleceniem

Model dostaje zdjęcie (`-r`) i polecenie po angielsku (`-p`) i zwraca to samo zdjęcie z wprowadzoną
zmianą. Twarz, kadr i tło zostają, jeśli polecenie każe je zachować. Działa na CPU przez
`sd-cli` (stable-diffusion.cpp), bez sieci.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/flux-kontext` → `obraz/sd-cpp/program/src/build/bin/sd-cli` z kompletem modeli |
| model | `modele/obraz/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf` (6,93 GB) + VAE `ae.safetensors`, CLIP-L, T5-XXL Q8_0 |
| domyślne | 512×512, 8 kroków, CFG 1, guidance 2,5, euler, `--diffusion-fa`, 16 wątków (`KONTEXT_WATKI`) |
| czas i pamięć | 256 px, 4 kroki, 8 wątków: 2 min 15 s, 12,7 GB; 512 px, 8 kroków: około 4 min, 14,1 GB |
| pomoc | `flux-kontext -h` albo bez argumentów — krótka pomoc, kod 0 |

## Kiedy flux-kontext, a kiedy inny program

| Zadanie | Program |
|---|---|
| zmiana koloru, ubioru, tła, stylu, napisu z zachowaniem reszty | `flux-kontext` |
| obraz od zera z opisu | `sd-cpp`, `python-obrazy` (szkice SDXL-Turbo) |
| edycja w grafie z maskami i ControlNet | `comfyui`, `comfyui-mcp` |
| usunięcie obiektu według maski | `iopaint` |
| wycięcie tła, maska obiektu | `rembg`, `sam3` |
| retusz, kadrowanie, napis typograficzny | `magick`, `gimp` |

## Przepisy

### Pomoc

```bash przepis
flux-kontext -h > pomoc.txt 2>&1; echo "kod=$?"
grep -c 'flux-kontext -r' pomoc.txt
flux-kontext > bez-argumentow.txt 2>&1; echo "bez argumentow kod=$?"
# oczekiwane: kod=0
# oczekiwane: 1
# oczekiwane: bez argumentow kod=0
```

### Komplet plików modelu

```bash przepis
M=/danaco-nexus/danaco-programs/modele/obraz
test -s $M/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf && test -s $M/vae-flux/split_files/vae/ae.safetensors \
  && test -s $M/enkodery/clip_l.safetensors && test -s $M/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf && echo modele-sa
test -x /danaco-nexus/danaco-programs/obraz/sd-cpp/program/src/build/bin/sd-cli && echo silnik-jest
# oczekiwane: modele-sa
# oczekiwane: silnik-jest
```

### Edycja: zmiana koloru obiektu z zachowaniem tła

```bash przepis
# limit: 600
magick -size 256x256 xc:white -fill '#1f4fd8' -draw 'circle 128,128 128,48' kolo.png
KONTEXT_WATKI=8 flux-kontext -r kolo.png -p "make the circle red, keep the white background unchanged" -o wynik.png -W 256 -H 256 --steps 4 --seed 42 > edycja.log 2>&1
magick wynik.png -format 'czerwony %[fx:mean.r>0.9] niebieski %[fx:mean.b<0.8]\n' info:
bash "$SKILL_DIR/scripts/porownanie.sh" kolo.png wynik.png
# oczekiwane: czerwony 1 niebieski 1
# oczekiwane: zmienione piksele:
```

Zmieniło się 31,5% pikseli — dokładnie obszar koła. Szkic edycji w 256 px i 4 krokach, finał
w 512 px i 8 krokach z tym samym ziarnem (`references/parametry-i-czasy.md`).

### Edycja zdjęcia w jakości finalnej

```bash przepis-bez-uruchomienia
# powód: około 4 min i 14 GB RAM na 512×512 oraz zdjęcie klienta jako wejście
flux-kontext -r zdjecie.png -p "make the man wear a red cap, keep his face, glasses and the background unchanged" -o wynik.png --seed 42
bash "$SKILL_DIR/scripts/porownanie.sh" zdjecie.png wynik.png zestawienie.png
```

## Jak pisać polecenie

1. Po angielsku: zmiana jednym zdaniem i drugie zdanie o tym, co zostaje bez zmian.
2. Jedna zmiana na edycję; kolejne na wyniku poprzedniej.
3. `--cfg-scale` zostaw 1 — model prowadzi `--guidance`; negatywny prompt przy CFG 1 nie działa.

Przykłady zmian i ocena wyniku: `references/polecenia-edycji.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zmienił się cały kadr | polecenie nie mówi, co zostaje | dopisz `keep … unchanged` |
| zmiana nie zaszła | polecenie po polsku albo zbyt ogólne | po angielsku, konkretny obiekt i cecha |
| wynik zawsze ten sam | domyślne ziarno 42 w sd-cli | inne `--seed`, a wybrany wariant zapisz |
| proces zabity, brak pamięci | kilka procesów dyfuzyjnych naraz | jeden naraz, `free -g` przed startem |
| edycja trwa bardzo długo | 16 wątków na zajętym serwerze, 512 px przy szkicu | `KONTEXT_WATKI=8`, szkic 256 px i 4 kroki |
| więcej kroków nie poprawia | model zbiega w 8 krokach | 8 kroków w finale |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/polecenia-edycji.md` | formułowanie polecenia, przykłady typowych zmian, ocena wyniku |
| `references/parametry-i-czasy.md` | parametry nakładki, czasy i pamięć, drugi silnik i ComfyUI |
| `scripts/porownanie.sh` | zestawienie oryginału z wynikiem i udział zmienionych pikseli |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `SKILL.md`
