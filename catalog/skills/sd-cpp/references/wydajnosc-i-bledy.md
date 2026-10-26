---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/wydajnosc-i-bledy.md
temat: "Wydajność na CPU, typowe błędy, lista kontrolna i ścieżka nauki"
---

# Wydajność i błędy

## Kiedy czytać ten plik

Czytaj, gdy generowanie trwa za długo, kończy się błędem albo zabiera pamięć, oraz przed oddaniem wyników (lista kontrolna).

## Wydajność

| Przebieg (Z-Image, 4 kroki, CFG 1, chyba że podano inaczej) | Czas | RAM |
|---|---|---|
| 256 px | 24,4 s | 11,3 GB |
| 256 px + `--diffusion-fa` | 22,6 s | 11,3 GB |
| 512 px + `--diffusion-fa` | 84,2 s | 12,6 GB |
| 3 × 256 px (`-b 3`) | 64,5 s | 11,3 GB |
| img2img 256 px, `--strength 0.6` | 19,6 s | 11,4 GB |
| FLUX.2 klein 512 px | 75,9 s | 9,6 GB |
| ESRGAN x4, 256 → 1024 px | 32,1 s | 0,5 GB |
| Wan 2.2, 320x192, 9 klatek, 20 kroków | 169,2 s | 15,4 GB |
| Wan 2.2, 640x352, 9 klatek, 20 kroków | 531,7 s | 23,4 GB |
| 256 px z `-t 32` / `-t 8` (domyślnie 16: 24,1 s) | 56,7 s / 35,6 s | 11,3 GB |

- **Serwer współdzielony:** przy obciążeniu 100–240 (wielu agentów naraz) ten sam obraz trwa kilka razy dłużej niż na pustym serwerze: Z-Image 512 × 288 po 61–176 s,
  FLUX.2 klein 269–663 s, Qwen-Image 2512 z Lightning 1316 s, ESRGAN 512 → 2048 px przy `-t 4` 259 s. Planuj budżet z pomiarem własnego obciążenia (`uptime`), nie z tabeli.
- **Rozdzielczość:** podwojenie boku wydłużyło próbkowanie z około 19 s do 74 s, czyli prawie
  czterokrotnie. Przed pracą w 1024 px licz się z kilkoma minutami na obraz przy 4 krokach. Planuj od
  256 px, a finalną wersję wygeneruj z tym samym ziarnem albo powiększ.
- **Kroki i CFG:** czas jest proporcjonalny do liczby kroków. CFG > 1 podwaja pracę na krok.
- **`--diffusion-fa`:** na tym CPU był szybszy. `docs/performance.md` ostrzega, że na większości
  backendów spowalnia, więc sprawdzaj go na własnym przypadku.
- **Wątki:** zostaw domyślne 16, czyli rdzenie fizyczne. `-t 32` z wątkami SMT był ponad dwa razy
  wolniejszy (56,7 s zamiast 24,1 s przy 256 px), a `-t 8` trwał 35,6 s. Obraz jest bajtowo identyczny
  przy każdym `-t`. `-t 8` stosuj tylko wtedy, gdy trzeba zostawić rdzenie innym procesom.
- **Obciążenie serwera:** zawsze `nice -n 19 ionice -c3 timeout N`, jeden proces naraz. Czasy rosną
  wyraźnie z obciążeniem (README katalogu: 182 s wobec 76 s tutaj dla FLUX.2 klein).
- **`--cache-mode easycache`** (modele DiT) i **`ucache`** (UNet) pomijają podobne kroki. Mają sens przy
  20–50 krokach, a nie przy 4 krokach modeli turbo.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `the following arguments are required: model_path/diffusion_model` (kod 1) | brak `-m` albo `--diffusion-model` | podaj model z tabeli |
| `cannot inspect model source '…': No such file or directory`, `new_sd_ctx_t failed` | literówka w ścieżce | `ls` ścieżki; zmienne `$M` i `$V` |
| `unknown argument: --…` i cała pomoc na ekranie | literówka w opcji (np. `--clip-l` zamiast `--clip_l`) | `sd-cpp --help \| grep -- --nazwa` |
| każde uruchomienie daje ten sam obraz | domyślne ziarno 42 | `-s -1` albo różne `-s` |
| wolno, a obraz przepalony albo dziwny przy modelu turbo | domyślne CFG 7 i 20 kroków | `--cfg-scale 1 --steps 4` (Z-Image, FLUX.2 klein) |
| endpoint `/v1/images/generations` dwa razy wolniejszy | brak CFG w API OpenAI, więc domyślne 7 | `sd_cpp_extra_args` z `"guidance":{"txt_cfg":1.0}` |
| `auto-fit: no GPU devices; using the default backend` | brak GPU | tylko informacja |
| `[ERROR] ggml - gguf_init_from_reader: tensor 'patch_embedding.weight' has invalid number of dimensions: 5 > 4` przy Wan | ggml nie czyta tensorów 5D; `src/model_io/gguf_io.cpp` przechodzi wtedy na własny `GGUFReader` | nieszkodliwe, generowanie idzie dalej |
| wideo to kolorowy szum | rozdzielczość daleko poniżej tej, na której trenowano model | przepis 13; do produkcji API wideo |
| nadpisany `output.png` albo `preview.png` w bieżącym katalogu | domyślne `-o` i `--preview-path` | zawsze podawaj obie ścieżki |
| proces zabity, `free` pokazuje brak pamięci | kilka procesów sd-cpp, ComfyUI albo serwer w tle | jeden proces; `ps -eo pid,rss,args \| grep '[s]d-'` |
| brak parametrów w pliku | JPEG z API albo `--disable-image-metadata` | zapisuj PNG |
| błąd przy ładowaniu enkodera albo zły obraz po zamianie plików | pomieszane architektury (np. `--t5xxl` z Z-Image) | zestaw z tabeli modeli; `docs/<model>.md` |

## Checklista

- [ ] Wybrany model i jego komplet plików pochodzą z tabeli.
- [ ] Polecenie ma `nice -n 19 ionice -c3 timeout N`, w tle nie działa inny proces sd-cpp ani ComfyUI,
  `free -g` pokazuje zapas.
- [ ] Przy modelu turbo: `--cfg-scale 1 --steps 4`. Ziarno jest ustawione świadomie.
- [ ] Najpierw próba w 256 px, potem rozdzielczość docelowa.
- [ ] `-o` wskazuje katalog projektu albo `$TMPDIR`, a przy serii w nazwie jest `%02d`.
- [ ] Wynik sprawdzono na podglądzie i przez `magick identify`, a parametry przez `sd-cpp -M metadata`.
- [ ] Serwer HTTP (`sd-cpp-serwer`) po pracy jest zatrzymany.

## Ścieżka nauki

1. **Podstawy:** przepis 1 (256 px), potem `--steps`, `--cfg-scale`, `-s` i ich wpływ na czas i obraz.
2. **Powtarzalność:** metadane, `-s -1`, odtworzenie wariantu i seria `-b` (przepisy 3–5).
3. **Praca z obrazem wejściowym:** img2img i `--strength` (przepis 6), powiększanie (przepis 8).
4. **Modele:** FLUX.2 klein zamiast Z-Image (przepis 7). Czytaj `docs/<model>.md`, zanim złożysz zestaw
   plików.
5. **Integracja:** serwer HTTP, API sdapi i OpenAI, `sd_cpp_extra_args` — skill `sd-cpp-serwer`.
6. **Zaawansowane:** LoRA (`--lora-model-dir`), `--hires`, `--vae-tiling`, `--cache-mode`, `-M convert`
   z `--type` (przepis 12), wideo (przepis 13, szybciej `fastwan`) i edycja poleceniem `-r` (przepis 14 —
   `flux-kontext`, 14b — Qwen-Image-Edit).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/wydajnosc-i-bledy.md`
