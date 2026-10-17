---
name: ffmpeg-quality-metrics
description: "Mierzy obiektywną jakość nagrania wideo względem wzorca (ffmpeg-quality-metrics 3.12.2 na FFmpeg 9 z libvmaf): VMAF, PSNR, SSIM, VIF i MSAD klatka po klatce i zbiorczo (średnia, mediana, minimum), wynik JSON albo CSV, przyspieszenie VMAF przez próbkowanie klatek. Używaj zawsze, gdy trzeba dobrać CRF albo przepływność bez widocznej utraty jakości, porównać kodery liczbowo (x264, x265, AV1), wyznaczyć najgorsze klatki zamiast patrzeć na średnią, ustawić kontrolę jakości przed publikacją filmu. Samo kodowanie robi ffmpeg, automatyczne szukanie CRF do progu VMAF ab-av1, ocenę obrazu bez wzorca programy dziedziny obraz."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1131
  program: ffmpeg-quality-metrics
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "3.12.2"
---

# ffmpeg-quality-metrics — VMAF, PSNR, SSIM względem wzorca

`ffmpeg-quality-metrics` (`/danaco-nexus/danaco-programs/bin/ffmpeg-quality-metrics`, 3.12.2, Python)
uruchamia `ffmpeg` z filtrami `libvmaf`, `psnr`, `ssim`, `vif`, `msad` i zbiera wyniki klatka po klatce
oraz statystyki zbiorcze. Wymaga dwóch plików: zniekształconego (badanego) i wzorca.

## Kiedy `ffmpeg-quality-metrics`, a kiedy inny program

| Zadanie | Program |
|---|---|
| jakość kilku wariantów kodowania względem wzorca | `ffmpeg-quality-metrics` |
| automatyczne szukanie CRF do progu VMAF | `ab-av1` |
| jedno szybkie VMAF w potoku | `ffmpeg -lavfi libvmaf` |
| kodowanie | `ffmpeg`, `SvtAv1EncApp` |
| ocena obrazu bez wzorca | programy dziedziny obraz |

## Opcje

```
ffmpeg-quality-metrics ZNIEKSZTALCONY WZORZEC -m vmaf psnr ssim -of json -o wynik.json
```

| Opcja | Działanie |
|---|---|
| `ZNIEKSZTALCONY WZORZEC` | kolejność ma znaczenie: najpierw badany plik, potem wzorzec |
| `-m vmaf psnr ssim vif msad` | metryki; `vif` i `msad` w jednym wywołaniu kończą się awarią (`KeyError: 'scale_0'`) |
| `-of json\|csv`, `-o PLIK` | format i plik wyniku (bez `-o` wynik na stdout) |
| `-t N` | wątki |
| `--vmaf-subsample N` | VMAF co N-tą klatkę |
| `-r N` | wymuszona liczba klatek na sekundę wejścia |
| `-n` | opisany jako podgląd poleceń, ale w 3.12.2 kończy się `ffmpeg output is empty!` — nie używaj |

## Jak czytać wyniki (10 s 1080p, wzorzec FFV1, 02.10.2026)

| Wariant | VMAF średnio | VMAF p5 | VMAF min | PSNR-Y | SSIM |
|---|---|---|---|---|---|
| x264 CRF 18 | 96,7 | 95,2 | 94,0 | 53,4 | 0,997 |
| x264 CRF 23 | 95,1 | 92,1 | 89,6 | 50,6 | 0,995 |
| x264 CRF 28 | 92,0 | 85,7 | 81,6 | 47,8 | 0,992 |
| SVT-AV1 p6 CRF 30 | 95,7 | 92,8 | 82,8 | 51,0 | 0,995 |
| SVT-AV1 p8 CRF 35 | 94,3 | 89,7 | 77,7 | 49,8 | 0,994 |

- Średnia ukrywa problemy: AV1 p6 ma lepszą średnią niż x264 CRF 23, ale najgorszą klatkę 82,8
  (ciemne wyciemnienie). Decyzję podejmuj na 5% najgorszych klatek: p5 ≥ 93 dostawa dla klienta,
  ≥ 90 sieć, poniżej 85 widoczne artefakty.
- PSNR i SSIM są mało czułe — dla wszystkich wariantów „brzmią doskonale”. Do decyzji o kompresji VMAF.
- Wynik VMAF to `global.vmaf.vmaf.average` w JSON (pozostałe pola `integer_adm2`, `integer_vif_scale*`
  to składowe diagnostyczne). Czas: 8–9 s na wariant 10 s 1080p przy `-t 8`.

## Przepisy

### Przepis 1. VMAF, PSNR i SSIM dwóch poziomów kompresji

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -crf 18 wzorzec.mp4
ffmpeg -v error -i wzorzec.mp4 -c:v libx264 -crf 30 crf30.mp4
ffmpeg -v error -i wzorzec.mp4 -c:v libx264 -crf 40 crf40.mp4
for w in crf30 crf40; do ffmpeg-quality-metrics $w.mp4 wzorzec.mp4 -m vmaf psnr ssim -t 4 -of json -o $w.json 2>/dev/null; done
for w in crf30 crf40; do jq -r --arg w $w '"\($w) vmaf=\(.global.vmaf.vmaf.average|floor)"' $w.json; done
jq -s -r 'if .[0].global.vmaf.vmaf.average > .[1].global.vmaf.vmaf.average then "crf30 lepszy" else "blad" end' crf30.json crf40.json
# oczekiwane: crf30 vmaf=
# oczekiwane: crf30 lepszy
# limit: 300
```

Na tym materiale 01.10.2026: CRF 30 — VMAF 94,19, PSNR 43,03 dB, SSIM 0,995; CRF 40 — 85,21,
34,92 dB, 0,966.

### Przepis 2. Najgorsze klatki zamiast średniej

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -crf 18 wzorzec.mp4
ffmpeg -v error -i wzorzec.mp4 -c:v libx264 -crf 38 test.mp4
ffmpeg-quality-metrics test.mp4 wzorzec.mp4 -m vmaf -t 4 -of json -o w.json 2>/dev/null
jq -r '[.vmaf[].vmaf] | length' w.json
jq -r '.vmaf | sort_by(.vmaf) | .[0:3][] | "klatka \(.n) vmaf \(.vmaf|floor)"' w.json
# oczekiwane: 50
# oczekiwane: klatka
# limit: 300
```

Numer klatki `n` liczy od 1. Obejrzyj najgorszą klatkę obok wzorca:
`ffmpeg -i test.mp4 -i wzorzec.mp4 -filter_complex "[0:v]select=eq(n\,N-1)[a];[1:v]select=eq(n\,N-1)[b];[b][a]hstack" -frames:v 1 -update 1 porownanie.png`.
W ciemnych scenach rozjaśnij podgląd (`eq=brightness=0.2:gamma=1.6`).

### Przepis 3. CSV do arkusza i PSNR dla plików identycznych

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -crf 18 wzorzec.mp4
ffmpeg-quality-metrics wzorzec.mp4 wzorzec.mp4 -m psnr ssim -of csv -o same.csv 2>/dev/null
head -1 same.csv | cut -d, -f1-4
ffmpeg-quality-metrics wzorzec.mp4 wzorzec.mp4 -m psnr -of json 2>/dev/null | jq -r '"mse=\(.global.psnr.mse_avg.average) psnr=\(.global.psnr.psnr_avg.average)"'
# oczekiwane: n,
# oczekiwane: mse=0
# limit: 300
```

Dla plików identycznych biblioteka zwraca `psnr_avg` 0 zamiast nieskończoności — sprawdzaj najpierw
`mse_avg`: 0 oznacza „identyczne”, a nie „najgorsza jakość”.

### Przepis 4. Szybki VMAF na długim materiale

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -crf 18 wzorzec.mp4
ffmpeg -v error -i wzorzec.mp4 -c:v libx264 -crf 30 test.mp4
ffmpeg-quality-metrics test.mp4 wzorzec.mp4 -m vmaf --vmaf-subsample 5 -t 4 -of json -o w.json 2>/dev/null
jq -r '.vmaf | length' w.json
# oczekiwane: 10
# limit: 300
```

`--vmaf-subsample 5` ocenia co piątą klatkę (10 z 50); średnia praktycznie ta sama (94,190 wobec
94,191). Używaj do wyboru kandydata spośród wielu wariantów, a pełną analizę zostaw dla wybranego.

## Zasady pomiaru

- Wzorzec to oryginał albo jego kopia bezstratna (`ffmpeg -c:v ffv1`); porównanie dwóch plików
  stratnych mówi tylko, jak bardzo się różnią.
- Ta sama rozdzielczość i liczba klatek; inaczej przeskaluj badany plik do wzorca przed pomiarem.
- `vif` i `msad` licz osobnymi wywołaniami.
- Materiał z kamery (szum, ziarno) potrzebuje 1,5–2× więcej bitów niż animacja przy tym samym CRF —
  zmierz 10 s reprezentatywnego fragmentu każdego nowego typu materiału.

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg-quality-metrics` · danaco-id-1131 · plik `SKILL.md`
