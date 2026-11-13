---
name: flux-kontext
description: "flux-kontext edytuje istniejące zdjęcie poleceniem po angielsku modelem FLUX.1 Kontext dev (GGUF Q4_K_M) przez stable-diffusion.cpp na CPU: zmiana tła, pory dnia, koloru, ubioru, stylu, napisu i dodanie obiektu z zachowaniem tożsamości i kompozycji. Paczka uczy pracy od koncepcji zmiany (co zostaje, co się zmienia i co to znaczy), 2–3 wariantów szkicu w małej rozdzielczości, oceny okiem i miarą (udział zmienionych pikseli, stałość obszaru, ImageReward, CLIP) oraz finału z wybranego ziarna. Rozstrzyga, kiedy flux-kontext, kiedy sd-cpp (obraz od zera, Qwen-Image-Edit), a kiedy comfyui lub maska. Użyj zawsze, gdy pada: edytuj zdjęcie opisem, zmień tło, ubranie, kolor, pory dnia lub styl na zdjęciu, dodaj obiekt zachowując twarz, FLUX Kontext."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, 13–14 GB RAM na proces); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0035
  program: flux-kontext
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "FLUX.1 Kontext dev Q4_K_M, sd-cpp master-908"
---

# flux-kontext: edycja zdjęcia opisem, od koncepcji do wyboru

Model dostaje zdjęcie (`-r`) i polecenie po angielsku (`-p`) i zwraca to samo zdjęcie ze zmianą. To daje to, czego agent nie zrobi z głowy: zmianę światła, tła i stylu z zachowaniem
tożsamości. Ale model wykona każde polecenie, także banalne, i nie powie, że zmienił za dużo. Wynik jest tak dobry, jak koncepcja zmiany i jak oglądanie po generowaniu.
Pomiar na tej paczce: polecenie „zmień porę dnia na wieczór” w wersji ogólnej przefarbowało **cały kadr na granat i zgasiło blask obiektu** we wszystkich trzech ziarnach
(`references/example-time-of-day-change.md`). To najczęstszy błąd: edycja „zadziałała”, a wynik jest bezużyteczny.

## Jak myśleć o zadaniu

1. **Co zostaje, zanim co się zmienia.** Tożsamość (twarz, produkt, kadr, światło główne) wypisz konkretnie; trafia do drugiego zdania polecenia.
2. **Jedna zmiana z ideą.** „Ładniej” nie jest zmianą. Zmiana ma znaczenie (słoik zostaje jedynym ciepłym światłem, gdy dzień gaśnie), a nie tylko kolor (`references/change-concept.md`).
3. **Najpierw szkice.** Dwa lub trzy ziarna w 256 px i 4 krokach; wybór oglądasz, nie zgadujesz. Finał dopiero z wybranego ziarna.
4. **Oko przed miarą.** Read na planszy i na każdym wariancie; miara pokazuje, czy wariant ruszył resztę kadru, i rozstrzyga remis.
5. **Właściwy program.** Gdy reszta ma zostać co do piksela, potrzebna jest maska, nie opis (`references/program-selection.md`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/flux-kontext` → `obraz/sd-cpp/program/src/build/bin/sd-cli` z kompletem modeli |
| model | `modele/obraz/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf` (6,93 GB) + VAE `ae.safetensors`, CLIP-L, T5-XXL Q8_0 |
| domyślne | 512×512, 8 kroków, CFG 1, guidance 2,5, euler, `--diffusion-fa`, 16 wątków (`KONTEXT_WATKI`) |
| czas i pamięć | 256×144, 4 kroki, 8 wątków: 66–150 s przy obciążeniu; 512 px, 8 kroków: około 4 min; 12,7–14,1 GB RAM |
| pomoc | `flux-kontext -h` albo bez argumentów, kod 0 |

## Kiedy flux-kontext, a kiedy inny program

| Zadanie | Program |
|---|---|
| zmiana koloru, ubioru, tła, pory dnia, stylu, napisu, dodanie obiektu, reszta ma zostać rozpoznawalna | `flux-kontext` |
| obraz od zera z opisu, banery, ilustracje, serie z koncepcją kierunków | `sd-cpp` |
| edycja z długim dokładnym tekstem na obrazie (Qwen-Image-Edit 2511) | `sd-cpp` (przepis w `references/edycja-i-wideo.md` skilla `sd-cpp`) |
| maski, ControlNet, IP-Adapter, kilka modeli w łańcuchu, partie zdjęć | `comfyui`, `comfyui-mcp` |
| usunięcie obiektu, reszta co do piksela | `iopaint` |
| wycięcie tła, maska przedmiotu | `rembg`, `sam3` |
| kadr, krzywe, retusz, napis typograficzny (sekundy) | `magick`, `gimp` |

Szczegółowe drzewo decyzji i tabela zmian, w których opis jest złym wyborem: `references/program-selection.md`.

## Przepływ

Koncepcja zmiany (`karta-zmiany.yaml`) → polecenie z trzech zdań → `scripts/warianty.sh` (2–3 ziarna, plansza) → oglądanie → `scripts/ocena-edycji.sh` → jedna poprawka polecenia
→ finał 384–512 px, 8 kroków → `scripts/porownanie.sh` i karta zmiany. Szczegóły, czasy i budżet: `references/workflow.md`.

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
M=/danaco-nexus/danaco-programs/models/obraz
test -s $M/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf && test -s $M/vae-flux/split_files/vae/ae.safetensors \
  && test -s $M/enkodery/clip_l.safetensors && test -s $M/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf && echo modele-sa
test -x /danaco-nexus/danaco-programs/images/sd-cpp/program/src/build/bin/sd-cli && echo silnik-jest
# oczekiwane: modele-sa
# oczekiwane: silnik-jest
```

### Ocena wariantów gotowej serii (bez generowania)

```bash przepis
bash "$SKILL_DIR/scripts/ocena-edycji.sh" "$SKILL_DIR/assets/przyklady/zrodlo-256.png" "a glass jar of honey on a windowsill, deep blue evening outside the window" \
  "$SKILL_DIR/assets/przyklady/szkic-ogolny-ziarno-2.png" --stale 30%x100%+0+0 --bez-zgodnosci
# oczekiwane: stale_zmienione%
# oczekiwane: szkic-ogolny-ziarno-2.png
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

Zmieniło się 31,5% pikseli, dokładnie obszar koła. Zmiana lokalna ma więc mały udział; zmiana globalna (pora dnia, styl) obejmuje cały kadr i jest oceniana okiem.

### Seria wariantów i finał

```bash przepis-bez-uruchomienia
# powód: kilka generowań po 2–4 min, 13 GB RAM każde; na serwerze obciążonym uruchamiaj z nice -n 10
bash "$SKILL_DIR/scripts/warianty.sh" zdjecie.png "make the man wear a red cap, keep his face, glasses and the background unchanged" szkice --ziarna "1 2 3"
flux-kontext -r zdjecie.png -p "make the man wear a red cap, keep his face, glasses and the background unchanged" -o wynik.png --seed 2
bash "$SKILL_DIR/scripts/porownanie.sh" zdjecie.png wynik.png zestawienie.png
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cały kadr w jednym kolorze, obiekt zgaszony | polecenie o nastroju, bez wskazania, co zostaje | „co się dzieje” i „co zostaje” w dwóch zdaniach, `--guidance 2` |
| zmienił się cały kadr | polecenie nie mówi, co zostaje | dopisz `keep … unchanged` z konkretami |
| zmiana nie zaszła | polecenie po polsku albo zbyt ogólne | po angielsku, konkretny obiekt i cecha |
| wynik zawsze ten sam | domyślne ziarno 42 | inne `--seed`, wybrany zapisz |
| proces zabity, brak pamięci | kilka procesów dyfuzyjnych naraz | jeden naraz, `free -g` przed startem |
| edycja trwa bardzo długo | 16 wątków na zajętym serwerze, 512 px przy szkicu | `KONTEXT_WATKI=8`, szkic 256 px i 4 kroki |
| więcej kroków nie poprawia | model zbiega w 8 krokach | 8 kroków w finale |

Więcej objawów: `references/diagnosis.md`; błędy agenta z przykładami: `references/common-agent-mistakes.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/program-selection.md` | zlecenie niejasne: flux-kontext, sd-cpp, comfyui, maska, magick |
| `references/change-concept.md` | przed pierwszym generowaniem: listy zostaje/zmienia się, kierunki, test, banały |
| `references/workflow.md` | kolejność kroków, czasy, budżet, seria edycji |
| `references/editing-commands.md` | formułowanie i poprawianie polecenia, słownik, guidance |
| `references/quality-criteria.md` | oglądanie wyniku, miary i progi, lista przed oddaniem |
| `references/example-time-of-day-change.md` | rozpracowany przypadek z planszami i pomiarami |
| `references/common-agent-mistakes.md` | przed oddaniem; 15 błędów złe → dobre |
| `references/diagnosis.md` | wynik zły lub proces nie kończy się poprawnie |
| `references/integrations.md` | potok z maską, powiększeniem, napisem, kontrolą koloru |
| `references/parameters-and-timings.md` | parametry nakładki, czasy i pamięć, ComfyUI |
| `scripts/warianty.sh` | seria ziaren jednej edycji z planszą |
| `scripts/ocena-edycji.sh` | udział zmian, stałość obszaru, ImageReward i CLIP wariantów |
| `scripts/porownanie.sh` | zestawienie oryginału z wynikiem |
| `assets/karta-zmiany.yaml` | karta koncepcji zmiany do wypełnienia |
| `scripts/zgodnosc.py` | liczy ImageReward, HPS i CLIP; wołany przez `ocena-edycji.sh` |
| `assets/przyklady/plansza-szkicow-ogolnych.jpg` | zobaczyć, jak wygląda polecenie ogólne, które przemalowuje kadr (oryginał i 3 ziarna) |
| `assets/przyklady/plansza-poprawka-ziarno-2.png` | porównać oryginał z poprawionym poleceniem (384×224, guidance 2) |
| `assets/przyklady/poprawka-ziarno-2-384.png` | sam wynik poprawki w pełnym rozmiarze do oglądania szczegółów |
| `assets/przyklady/zrodlo-256.png`, `szkic-ogolny-ziarno-2.png` | wejście przepisu oceny wariantów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `SKILL.md`
