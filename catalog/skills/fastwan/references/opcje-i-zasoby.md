---
skill: fastwan
danaco-id: danaco-id-1129
program: fastwan
plik: references/opcje-i-zasoby.md
temat: "Opcje sd-cli ważne dla wideo, wątki, pamięć, rozmiary i zmierzone czasy FastWan na CPU"
---

# Opcje, zasoby i czasy

## Kiedy czytać ten plik

Czytaj, gdy domyślne ustawienia `fastwan` nie wystarczają, gdy proces kończy się brakiem pamięci albo gdy
trzeba oszacować czas ujęcia.

## Co ustawia polecenie `fastwan`

`fastwan` wywołuje `sd-cli -M vid_gen` z: modelem `FastWan2.2-TI2V-5B-q6_k.gguf`, VAE Wan 2.2, enkoderem UMT5-XXL
(Q8_0), `--cfg-scale 1.0 --sampling-method euler --sigmas "1.0,0.757,0.522,0.0" --diffusion-fa`, `-W 352 -H 640
--video-frames 17` i `-t ${FASTWAN_WATKI:-16}`. Każda opcja podana po poleceniu zastępuje domyślną. Sigmy ustalają
trzy kroki: nie dodawaj `--steps`, model jest destylowany tak, że więcej kroków nie poprawia obrazu.

## Opcje `sd-cli` przydatne w wideo

| Opcja | Znaczenie |
|---|---|
| `-p` | opis po angielsku |
| `-i PLIK` | zdjęcie startowe (obraz do wideo) |
| `-W`, `-H` | rozmiar, wielokrotność 32 |
| `--video-frames N` | liczba klatek, `4n+1` |
| `--seed N` | ziarno; ujemne losuje |
| `--vae-tiling`, `--temporal-tiling` | dekodowanie VAE kawałkami, mniej pamięci kosztem czasu |
| `--compression-quality N` | jakość kodowania pliku (domyślnie 90) |
| `-o PLIK.webm` | wynik; rozszerzenie wybiera kontener |
| `-t N` | wątki; więcej niż 16 spowalnia przez SMT |

`--end-img` wymaga modelu z końcową klatką (flf2v) i z FastWan nie działa; sekwencje buduj sklejaniem ujęć
(`opis-ujecia.md`).

## Wątki i pamięć

- Domyślnie 16 wątków wystarcza; na serwerze współdzielonym ustaw `FASTWAN_WATKI=8` i uruchamiaj z `nice -n 10`.
- Szczyt pamięci: ok. 11 GB same wagi, ok. 23,5 GB przy 352×640 i 17 klatkach. Jeden proces dyfuzyjny naraz.
- Czas wczytania wag z dysku to 1–2 s po pierwszym uruchomieniu (pamięć podręczna systemu plików).

## Pomiary (10.10.2026, serwer obciążony innymi zadaniami)

| Rozmiar, klatki | Wejście | Całość | Próbkowanie | Dekodowanie VAE |
|---|---|---:|---:|---:|
| 192×320, 5 | opis | 30 s | — | 14 s |
| 352×640, 5 | opis | 91 s | 14 s | 66 s |
| 384×384, 5 | zdjęcie | 78 s | 13 s | 51 s |
| 352×640, 17 (02.10.2026) | zdjęcie | 185 s | 26 s | 150 s |

Wniosek: koszt dominuje dekodowanie, rosnące z liczbą klatek i pikseli. Próbę koncepcji rób na 5 klatkach, a
docelowe 17 klatek odpal raz, po zatwierdzeniu opisu. Szacunek całości: 15 s + ok. 8–10 s na klatkę w 352×640.

## Rozdzielczość a jakość

Model był trenowany w 704×1280, a FastWan w pionie 352×640 daje spójną postać. W 192×320 postać jest
zniekształcona (na siatce klatek widać ciało bez twarzy), więc niższe rozmiary służą wyłącznie do sprawdzenia, że
przepływ działa. Do dostawy w większej rozdzielczości: ujęcie 352×640, potem powiększenie `realesrgan` albo
`ffmpeg` (`scale` z `lanczos`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastwan` · danaco-id-1129 · plik `references/opcje-i-zasoby.md`
