---
skill: uvq
danaco-id: danaco-id-1262
program: uvq
plik: references/metryki-z-wzorcem.md
temat: "UVQ a VMAF, SSIM i PSNR: kiedy ocena bez wzorca, kiedy z wzorcem, łączenie w jednym potoku"
---

# UVQ a metryki z wzorcem

Kiedy czytać ten plik: gdy trzeba wybrać między oceną bez wzorca (UVQ) a porównaniem z oryginałem
(VMAF, SSIM, PSNR, XPSNR) albo zbudować kontrolę jakości, która używa obu.

## Różnica

| Cecha | UVQ | VMAF, SSIM, PSNR |
|---|---|---|
| potrzebny oryginał | nie | tak, ta sama rozdzielczość i synchronizacja klatek |
| co mierzy | odczucie widza wobec samego materiału | utratę wierności względem oryginału |
| materiał od klienta, z telefonu, z sieci | tak | nie da się — brak oryginału |
| dobór parametrów kodowania | tak (porównanie wariantów) | tak, dokładniej przy dostępnym oryginale |
| wada już w oryginale (szum, nieostrość) | wykrywa (`distortion` w 1.0) | nie wykrywa — kopia wiernie powtarza wadę |

## Narzędzia z wzorcem na tym serwerze

- `ffmpeg-quality-metrics` — VMAF, SSIM, PSNR w jednym przebiegu, wynik JSON.
- `ffmpeg` z filtrami `libvmaf`, `ssim`, `psnr`, `xpsnr` (lista: `ffmpeg -filters`).
- `ab-av1` i `av1an --target-quality` — szukają parametrów AV1 pod docelowy VMAF.

## Potok łączony

1. Materiał wejściowy bez oryginału: UVQ 1.5 i `distortion` z 1.0 — czy materiał nadaje się do pracy.
2. Kodowanie wariantów: VMAF wobec materiału wejściowego (wierność) i UVQ 1.5 (odczucie) dla każdego wariantu.
3. Wybór: najmniejszy plik z VMAF ≥ 93 i UVQ 1.5 nie niższym o ponad 0,1 od najlepszego wariantu.

VMAF faworyzuje wyostrzanie, którego widz nie lubi; UVQ nie wie, czy treść zgadza się z oryginałem
(zamiana kadru dostanie dobrą ocenę). Dlatego decyzję opieraj na obu, gdy oryginał istnieje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvq` · danaco-id-1262 · plik `references/metryki-z-wzorcem.md`
