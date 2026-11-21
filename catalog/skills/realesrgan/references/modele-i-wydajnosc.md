---
skill: realesrgan
danaco-id: danaco-id-0990
program: realesrgan
plik: references/modele-i-wydajnosc.md
temat: "realesrgan: modele, czasy i duże obrazy"
---

# realesrgan: modele, czasy i duże obrazy

Kiedy czytać ten plik: dobierasz model do treści (zdjęcie, ilustracja, klatki wideo), planujesz wsad
albo duży obraz, ograniczasz zużycie procesora na współdzielonym serwerze.

## Modele (`/danaco-nexus/danaco-programs/images/realesrgan/program/models`)

| Model | Skale | Do czego | Wygląd |
|---|---|---|---|
| `realesrgan-x4plus` (domyślny nakładki) | tylko ×4 (przy `-s 2` liczy pełne ×4) | zdjęcia | najbardziej naturalna faktura, wyraźny kontrast |
| `realesr-animevideov3` (domyślny surowego programu) | ×2, ×3, ×4 osobnymi modelami | klatki wideo, grafika, szybkie podglądy | gładko, faktury zdjęć upraszcza do wyglądu rysunku |
| `realesrgan-x4plus-anime` | ×4 | ilustracje, komiksy, ikony, zrzuty interfejsu | płaskie plamy koloru, mocne kontury |

`realesrnet-x4plus` wymienia pomoc programu, ale plików nie ma. Wagi `.pth` z
`/danaco-nexus/danaco-programs/models/esrgan` to PyTorch — nie działają z tym programem. Plik
`realesr-general-x4v3.onnx` z tego samego katalogu (4 866 420 B) to mały model ogólny ×4 w formacie ONNX, czytany
przez ONNX Runtime w Pythonie i w Bun; nie jest modelem ncnn, więc polecenie `realesrgan` go nie używa. Na
wejściu `[1, 3, 16, 16]` daje wyjście `[1, 3, 64, 64]` (sprawdzone w `onnxruntime` 1.30 i `onnxruntime-node` 1.23.2).

Porównanie na krajobrazie 256×256 → ×4 (29.09.2026): `animevideov3` 1,74 s (miękko), `x4plus-anime`
8,58 s („kreskówkowo”, nienaturalnie na zdjęciu), `x4plus` 29,51 s (naturalna faktura skał).

## Czasy

Program liczy na CPU przez programowy Vulkan (Mesa llvmpipe), więc czas silnie zależy od obciążenia
serwera. Przy średnim obciążeniu 90 (10.10.2026) `realesrgan-x4plus` na obrazie 48×36 trwał 199 s,
a na 128×96 — 214 s i 1,5 GB RAM: większość czasu to przygotowanie sieci, nie liczba pikseli.
`realesr-animevideov3 -s 2` na 128×96 — 6 s. Na wolnym serwerze (29.09.2026):

| Zadanie | Czas | Pamięć |
|---|---|---|
| 256×171 → ×4, `animevideov3` | 1,3 s | — |
| 256×171 → ×4, `x4plus` | 14,7 s | 2,07 GB |
| 1024×640 → ×2, `animevideov3` | 5,4 s | 242 MB |
| 5 zdjęć 320 px w katalogu, ×2 | 3,6 s | — |
| 24 klatki 640×480, ×2 | 58,7 s | — |
| 256×171 → ×4 z TTA (`-x`), `animevideov3` | 3,5 s | — |

## Duże obrazy i wątki

- `-t 128` (kafel) obniża szczytową pamięć kosztem czasu: 1024×640 ×2 — 242 MB przy `-t 0`, 216 MB
  przy `-t 128`. Przy `x4plus` i obrazach powyżej 1000 px zacznij od `-t 128`–`256`.
- `LP_NUM_THREADS=N` ogranicza wątki llvmpipe (8 wątków: 8,4 s; 4 wątki: 14,6 s), `-j load:proc:save`
  — wątki etapów programu. Przy wsadach `LP_NUM_THREADS=4` i `nice -n 10`.
- Katalog jako wejście wczytuje model raz — szybciej niż pętla po plikach.
- Do połowy rozmiaru zdjęcia: `x4plus` ×4, potem `vips resize … 0.5` (szybsze niż `-s 2`, które i tak
  liczy ×4).

## Wideo

```bash
ffmpeg -v error -i film.mp4 -t 1 klatki/%04d.png
nice -n 10 realesrgan -i klatki -o klatki-x2 -n realesr-animevideov3 -s 2 -j 1:4:2
ffmpeg -v error -framerate 23.98 -i klatki-x2/%04d.png -i film.mp4 -map 0:v -map 1:a? \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -shortest wideo-x2.mp4
```

Około 2,4 s na klatkę przy obciążonym serwerze — minuta filmu 24 kl/s to około godziny. Liczbę
klatek na sekundę odczytaj `ffprobe -v error -show_entries stream=r_frame_rate` i podaj tę samą
w `-framerate`, inaczej obraz rozjedzie się z dźwiękiem.

## Druk

AI stosuj do ×4, resztę dociągnij klasyczną interpolacją (`vips resize … --kernel lanczos3`); drugi
przebieg AI na już powiększonym obrazie tylko dokłada wymyślonego detalu. Szerokość A4 w 300 dpi to
2480 px — ze źródła 256 px potrzeba około ×9,7, co jest kompromisem; poproś klienta o większy oryginał.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `realesrgan` · danaco-id-0990 · plik `references/modele-i-wydajnosc.md`
