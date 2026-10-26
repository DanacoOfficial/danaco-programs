---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/kryteria-jakosci.md
temat: "Po czym poznać film dobry i słaby; progi liczbowe; lista kontrolna przed oddaniem"
---

# Kryteria jakości

## Kiedy czytać ten plik

Przed oddaniem każdego filmu i przy ocenie cudzego pliku. Progi są liczbowe, żeby ocena nie zależała od nastroju.

## Pomiary maszynowe

| Cecha | Narzędzie | Próg dobry | Próg do poprawy |
|---|---|---|---|
| wierność względem wzorca | VMAF średni (przepis 3) | ≥ 93 sieć/social, ≥ 95 dostawa dla klienta | < 90 |
| najgorsza klatka | VMAF minimalny (`dobierz-crf.sh`) | ≥ średni − 8 | różnica > 12 (bloki w ruchu, ciemne sceny) |
| struktura obrazu | SSIM | ≥ 0,985 | < 0,97 |
| głośność całkowita | `ebur128` | cel ± 0,5 LU | odchylenie > 1 LU |
| szczyt prawdziwy | `ebur128=peak=true` | ≤ −1,5 dBTP (sieć) | > −1 dBTP |
| czas | `ffprobe` | ± 0,1 s od oczekiwanego | rozjazd wideo/audio > 0,05 s |
| przepływność | `ffprobe` | w budżecie odbiorcy | > 2 razy więcej niż potrzeba |
| klatki kluczowe | `ffprobe -skip_frame nokey` | co 2 s (± klatka) | > 5 s przy strumieniowaniu |
| format | `ffprobe` | `yuv420p`, SAR 1:1, faststart | 4:2:2/4:4:4, SAR ≠ 1 |

Interpretacja VMAF: ≥ 95 praktycznie nieodróżnialny od wzorca, 93–95 dobry do sieci, 90–93 różnice widoczne przy uważnym
oglądaniu, < 90 artefakty (pasma w gradientach, klocki w ruchu). Różnica 1 punktu leży na granicy zauważalności.
VMAF bywa ślepy na pasma w ciemnych gradientach i na rozmycie tekstu — zawsze dołóż oględziny.

## Oględziny: arkusz klatek

`scripts/arkusz-klatek.sh film.mp4 arkusz.png 4 12 480` i Read na PNG. Szukasz:

| Co zobaczysz | Znaczy |
|---|---|
| czarna klatka na początku lub końcu | zły punkt cięcia, `-ss`/`-t` albo przejście zjadło klip |
| napis ucięty, zasłonięty, za duży | rozmiar w wysokości wirtualnej, brak `PlayRes`, pole bezpieczne |
| prostokąty zamiast liter | krój bez glifów |
| rozciągnięty obraz | SAR ≠ 1, złe proporcje po `scale` bez `force_original_aspect_ratio` |
| pasma w gradientach, klocki | CRF za wysoki albo 8 bit przy AV1 (użyj `yuv420p10le`) |
| przepalone światła, zatkane cienie | ekspozycja; `waveform`, popraw przed LUT |
| skok koloru między klipami | różne źródła bez wyrównania; wspólny LUT albo korekta |
| podwójne klatki, szarpanie | zmienne kl./s w źródle; `fps=25` przed montażem |
| czarne pasy | złe proporcje wejścia; `crop`, nie `pad` |

Ciemne sceny i końcowe wyciemnienie obejrzyj rozjaśnione (`eq=brightness=0.2:gamma=1.6`): artefakty w czerni widać
na zwykłym monitorze dopiero po rozjaśnieniu; AV1 oszczędza na nich bity najchętniej.

## Najgorsza klatka obok wzorca

```bash
N=250
ffmpeg -nostdin -v error -y -i zakodowany.mp4 -i wzorzec.mkv -filter_complex \
 "[0:v]select=eq(n\,$((N-1))),crop=640:360:640:360[a];[1:v]select=eq(n\,$((N-1))),crop=640:360:640:360[b];[b][a]hstack" \
 -frames:v 1 -update 1 porownanie.png
```

Numer najgorszej klatki podaje `ffmpeg-quality-metrics` albo log JSON z `libvmaf` (`log_fmt=json:log_path=…`).

## Lista kontrolna przed oddaniem

1. Parametry `ffprobe` zgodne ze zleceniem (kodek, wymiary, czas, ścieżki, `yuv420p`).
2. Arkusz klatek obejrzany; polskie znaki obejrzane na klatce z napisem.
3. VMAF/SSIM zmierzone na próbce w progu odbiorcy; rozmiar zapisany w raporcie obok VMAF.
4. Dźwięk w celu LUFS i szczytu; brak przesterowania.
5. Pierwsze 2 s i ostatnie 2 s obejrzane osobno (tam najczęściej pękają cięcia i przejścia).
6. Raport: polecenie, rozmiar, czas kodowania, VMAF, co sprawdzono wzrokiem, czego nie sprawdzono.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/kryteria-jakosci.md`
