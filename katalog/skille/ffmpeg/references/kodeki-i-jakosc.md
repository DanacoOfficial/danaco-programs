---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/kodeki-i-jakosc.md
temat: "Wybór kodeka, CRF i presetu na podstawie VMAF; ciąg codecs do HTML; kodowanie w tle z postępem"
---

# Kodeki i jakość

## Kiedy czytać ten plik

Sięgnij tu, gdy trzeba zdecydować, czym i jak mocno skompresować film: H.264 czy AV1, jaki CRF,
jaki preset, jaki próg VMAF uznać za wystarczający, jak opisać plik AV1 w `<video>` i jak
prowadzić długie kodowanie w tle. Podstawowe polecenia są w przepisach 1–3 pliku `SKILL.md`.

## Pomiar na prawdziwym materiale (02.10.2026)

10 s zwiastuna „Big Buck Bunny” 1080p25 (Blender Foundation), wzorzec bezstratny FFV1:

| Ustawienia | Czas | Przepływność | VMAF średnio | VMAF najgorsza klatka |
|---|---:|---:|---:|---:|
| x264 medium CRF 18 | 3,3 s | 2872 kb/s | 96,7 | 94,0 |
| x264 medium CRF 23 | 2,9 s | 1695 kb/s | 95,1 | 89,6 |
| x264 slow CRF 23 | 3,9 s | 1641 kb/s | 95,2 | — |
| x264 medium CRF 28 | 2,8 s | 1006 kb/s | 92,0 | 81,6 |
| x265 medium CRF 26 | 4,7 s | 946 kb/s | 93,7 | — |
| SVT-AV1 preset 6 CRF 30, 10 bit | 3,6 s | 1080 kb/s | 95,7 | 82,8 |
| SVT-AV1 preset 8 CRF 35, 10 bit | 3,9 s | 865 kb/s | 94,3 | 77,7 |

Wnioski:

- H.264 CRF 23 to bezpieczne ustawienie dla MP4 uniwersalnego: odtworzy go każdy odtwarzacz.
- AV1 daje tę samą średnią jakość przy ok. 35% mniejszym pliku. Używaj go, gdy odbiorca jest znany
  i nowoczesny (strona z `<video>` i zapasowym H.264).
- Średnia ukrywa problemy: AV1 oszczędza bity na ciemnych scenach (najgorsze klatki to końcowe
  wyciemnienie). Decyzję opieraj na 5% najgorszych klatek (`ffmpeg-quality-metrics`).
- `preset slow` w x264 daje 3% mniej bitów za 35% więcej czasu — opłaca się tylko przy dużym ruchu.

## Jak czytać VMAF

| VMAF | Znaczenie |
|---|---|
| ≥ 95 | praktycznie nieodróżnialne od wzorca — dostawa dla klienta, reklama |
| 93–95 | dobre do sieci i mediów społecznościowych |
| 90–93 | różnice widoczne przy uważnym oglądaniu |
| < 90 | artefakty: pasma w gradientach, klocki w ruchu |

Różnica 1 punktu jest na granicy zauważalności. Domyślny model VMAF zakłada ekran HD oglądany
z odległości ok. trzech wysokości obrazu.

## Punkty startowe CRF dla AV1 (10 bit, preset 8)

| Treść | CRF |
|---|---|
| tło wideo strony, bez dźwięku | 38–45 |
| film produktowy, reklama | 30–34 |
| wywiad, webinar | 32–36 |
| nagranie ekranu, prezentacja z tekstem | 26–30, preset ≤ 8 |
| animacja 2D | 28–32 |
| sport, woda, liście | 28–32 |
| archiwum oryginałów | 22–26, preset 4–6 |

Narzędzia treści ekranowej SVT-AV1 są wyłączone dla presetów ≥ 9 w trybie random access
(komunikat `Screen-content detection and tools are disabled for RA mode coding at M9 and above`).

## Ciąg `codecs` dla HTML

```bash
ffprobe -v error -select_streams v -show_entries stream=profile,level,pix_fmt -of csv=p=0 film-av1.mp4
```

Wynik `Main,yuv420p10le,5` oznacza `av01.0.05M.10`: profil 0 (Main), indeks poziomu 05 z rzędem M,
głębia 10 bitów. 1080p zwykle daje `08M`, 4K — `12M`. Ciąg wpisz w
`<source src="film-av1.mp4" type='video/mp4; codecs="av01.0.05M.10"'>`, a pod nim zapasowy H.264;
przeglądarka bez dekodera AV1 od razu wybierze zapas.

## Klatki kluczowe pod strumieniowanie

- `-g` w klatkach: 25 kl./s × 2 s = 50.
- HLS/DASH: GOP stały i równy we wszystkich jakościach (`-g 50 -keyint_min 50 -sc_threshold 0`
  w x264, `-svtav1-params scd=0` w SVT-AV1), długość segmentu podzielna przez GOP.
- Kontrola: `ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 plik.mp4`.

## Długie kodowanie w tle z postępem

```bash
nohup nice -n 10 ffmpeg -nostdin -y -i duzy.mov -c:v libsvtav1 -preset 6 -crf 30 -pix_fmt yuv420p10le \
  -svtav1-params lp=8 -c:a libopus -b:a 128k duzy-av1.mkv -progress postep.txt > kodowanie.log 2>&1 &
grep -E 'out_time=|speed=' postep.txt | tail -2
```

`-progress` zapisuje co sekundę `out_time` i `speed`; pozostały czas ≈ (długość − out_time) / speed.
MKV przerwany w połowie da się odtworzyć, MP4 bez zakończenia nie — długie zadania koduj do MKV,
a na końcu `ffmpeg -i x.mkv -c copy -movflags +faststart x.mp4`.

## Capped CRF i VBR w SVT-AV1

- `-svtav1-params mbr=800` przy CRF ogranicza szczyty przepływności (CRF 25 na trudnym materiale:
  5,74 Mb/s bez limitu, 0,79 Mb/s z limitem).
- `-b:v 600k -svtav1-params rc=1` to VBR; na klipach kilkusekundowych kontrola przepływności nie
  zdąży się ustabilizować (cel 600 kb/s, wynik 1,06 Mb/s na 4 s).
- `film-grain=N` bez `film-grain-denoise=1` tylko dopisuje opis ziarna (plik rośnie); zysk daje
  dopiero odszumienie z odtworzeniem ziarna w dekoderze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/kodeki-i-jakosc.md`
