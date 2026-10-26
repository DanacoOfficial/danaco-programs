---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/kodowanie-do-sieci.md
temat: "Wybór kodeka i CRF pomiarem VMAF i SSIM: zmierzone tabele, progi jakości, ciąg codecs, klatki kluczowe pod strumieniowanie"
---

# Kodowanie do sieci

## Kiedy czytać ten plik

Gdy trzeba zdecydować, czym i jak mocno skompresować film: H.264, H.265 czy AV1, jaki CRF i preset, jaki próg
jakości uznać za wystarczający i ile to kosztuje w rozmiarze i czasie. Zasada: **cel jakości przy najmniejszym pliku,
wyznaczony pomiarem na próbce, a nie przyzwyczajeniem.**

## Pętla doboru

1. Ustal próg z odbiorcy: VMAF ≥ 95 dostawa dla klienta i reklama, ≥ 93 strona i social, ≥ 90 tło wideo bez znaczenia treści.
2. Wybierz kodek z odbiorcy (tabela niżej).
3. `scripts/dobierz-crf.sh film.mp4 x264|x265|av1 CEL [sekundy] [wątki]` — próbka ze środka filmu, wyszukiwanie połówkowe
   CRF, wiersz `WYBRANE`. Próbka 6–10 s, bo środek filmu jest zwykle reprezentatywny; przy filmie z różnymi scenami
   (wywiad i animacja) zmierz osobno każdą.
4. Sprawdź kolumnę `vmaf_min`: gdy odstaje od średniej o więcej niż 8–10 punktów, obejrzyj tę klatkę (`kryteria-jakosci.md`)
   i obniż CRF o 2–3, jeśli artefakt jest widoczny.
5. Zakoduj całość tym CRF z dalszym potokiem i zapisz w raporcie CRF, rozmiar, VMAF.

## Wybór kodeka

| Odbiorca | Kodek | Uwagi |
|---|---|---|
| każdy odtwarzacz, mail, nieznany klient | H.264 (`libx264`, `yuv420p`, profil high) | działa wszędzie; CRF 20–23 |
| strona z `<video>`, znane nowoczesne przeglądarki | AV1 + zapasowy H.264 | oszczędność największa przy czystym obrazie |
| Apple, 4K, HDR | H.265 (`libx265`, tag `-tag:v hvc1`) | bez `hvc1` Safari go nie zagra |
| archiwum oryginałów | FFV1 albo H.264 `-crf 12`, AV1 CRF 22–26 preset 4–6 | stratność tylko tam, gdzie wolno |
| tło wideo strony bez dźwięku | AV1 CRF 38–50 albo H.264 CRF 28–30, `-an` | próg VMAF ≥ 90 |
| film o długości godzin | `av1an` albo `ab-av1` | ten skrypt mierzy próbkę, nie scenę po scenie |

## Pomiar (10.10.2026, nexus, próbka 6 s ze środka 720p25, cel VMAF ≈ 95, preset medium dla x264/x265, preset 8 10 bit dla AV1)

**Film spokojny** (gradienty, ruchomy napis, bez szumu — typowy dla grafiki, ekranu, prezentacji):

| Kodek | CRF | Przepływność | Czas próbki | VMAF średni | VMAF min | SSIM |
|---|---:|---:|---:|---:|---:|---:|
| x264 | 28 | 271 kb/s | ok. 5 s | 95,5 | 88,9 | 0,9988 |
| x265, 10 bit | 31 | 116 kb/s | ok. 6 s | 95,1 | 87,1 | 0,9979 |
| SVT-AV1, 10 bit | 52 | 64 kb/s | ok. 3 s | 95,2 | 89,2 | 0,9988 |

AV1 daje tu plik 4,2 razy mniejszy niż H.264 i 1,8 raza mniejszy niż H.265, przy czasie nie dłuższym. Cena: przy CRF 53+
`vmaf_min` spada do 83 (pojedyncze klatki gorsze o 11 punktów) — przy skrajnym CRF obejrzyj najgorszą klatkę.

**Film wymagający** (zoom fraktala z ziarnem czasowym, 9–10 Mb/s — odpowiednik filmu z kamery z szumem):

| Kodek | CRF | Przepływność | Czas próbki | VMAF średni | VMAF min | SSIM |
|---|---:|---:|---:|---:|---:|---:|
| x264 | 18 | 9758 kb/s | ok. 4,5 s | 95,6 | 94,2 | 0,9976 |
| x265, 10 bit | 18 | 9469 kb/s | ok. 10 s | 95,6 | 94,1 | 0,9979 |
| SVT-AV1, 10 bit | 27 | 10722 kb/s | ok. 6 s | 95,1 | 92,8 | 0,9975 |

Tu AV1 jest o 10% większy od H.264 — szum i ziarno nie kompresują się, a koder wydaje bity na ich zachowanie.
**Wniosek: przewaga AV1 zależy od treści.** Dla obrazu czystego (grafika, animacja, ekran, spokojny wywiad) oszczędność
sięga czterokrotności; dla materiału szumiącego (kamera w słabym świetle, ziarno filmowe) nie ma żadnej i wygrywa szybszy,
powszechniejszy H.264. Dlatego mierz na własnej próbce. Czasy w tabelach to wartości przy obciążeniu serwera ok. 30
(4 wątki); na bezczynnej maszynie są 2–4 razy krótsze.

Szybkie reguły z pomiarów: w x264 zmiana CRF o 1 to ok. 8–10% przepływności i 0,6–0,8 punktu VMAF; w AV1 ok. 4–6%
i 0,2–0,4 punktu VMAF; `preset slow` w x264 daje kilka procent mniej bitów za ok. 35% więcej czasu (opłaca się przy dużym ruchu).

## Punkty startowe CRF dla AV1 (10 bit, preset 8) — do sprawdzenia pomiarem

| Treść | CRF |
|---|---|
| tło wideo strony, bez dźwięku | 38–52 |
| animacja 2D, grafika | 40–52 |
| film produktowy, reklama | 30–36 |
| wywiad, webinar | 32–38 |
| nagranie ekranu, prezentacja z tekstem | 26–32, preset ≤ 8 |
| sport, woda, liście, szum kamery | 26–30 |
| archiwum oryginałów | 22–26, preset 4–6 |

Narzędzia treści ekranowej SVT-AV1 są wyłączone dla presetów ≥ 9 w trybie random access.

## Komplet poleceń

```bash
# H.264 uniwersalny
ffmpeg -nostdin -y -i we.mov -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -profile:v high -g 50 -c:a aac -b:a 160k -ar 48000 -movflags +faststart wy.mp4
# H.265 (Safari wymaga hvc1)
ffmpeg -nostdin -y -i we.mov -c:v libx265 -preset medium -crf 24 -pix_fmt yuv420p10le -tag:v hvc1 -x265-params pools=8 -c:a aac -b:a 160k -movflags +faststart wy.mp4
# AV1 + Opus
SVT_LOG=1 ffmpeg -nostdin -y -i we.mov -c:v libsvtav1 -preset 8 -crf 34 -pix_fmt yuv420p10le -svtav1-params lp=8 -g 50 -c:a libopus -b:a 128k -movflags +faststart wy.mp4
```

Miarę wykonuje się zawsze na tych samych klatkach: próbkę zapisz w FFV1 i porównuj z nią (`dobierz-crf.sh` robi to samo).

## Ciąg `codecs` dla HTML

```bash
ffprobe -v error -select_streams v -show_entries stream=profile,level,pix_fmt -of csv=p=0 film-av1.mp4
```

`Main,yuv420p10le,5` oznacza `av01.0.05M.10`: profil 0 (Main), indeks poziomu 05, rząd M, głębia 10 bitów (1080p zwykle `08M`, 4K `12M`).

```html
<video controls playsinline poster="miniatura.jpg">
  <source src="film-av1.mp4" type='video/mp4; codecs="av01.0.05M.10"'>
  <source src="film-h264.mp4" type='video/mp4; codecs="avc1.640028"'>
</video>
```

Przeglądarka bez dekodera AV1 wybierze zapasowy H.264. Miniatura (`poster`): klatka PNG/JPEG z ujęcia ze statycznym kadrem (`-ss`).

## Klatki kluczowe pod strumieniowanie

- `-g` w klatkach: 25 kl./s × 2 s = 50; przewijanie i segmenty zależą od tego.
- HLS/DASH: GOP stały i równy we wszystkich jakościach (`-g 50 -keyint_min 50 -sc_threshold 0` w x264, `-svtav1-params scd=0`),
  długość segmentu podzielna przez GOP. Pakowanie: `shaka-packager`.
- Kontrola: `ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 plik.mp4`.

## Przepływność ograniczona

`-svtav1-params mbr=800` przy CRF ogranicza szczyty (capped CRF). `-b:v 600k -svtav1-params rc=1` to VBR; na klipach
kilkusekundowych kontrola przepływności nie zdąży się ustabilizować (cel 600 kb/s, wynik 1,06 Mb/s na 4 s). Dla x264/x265:
`-crf 21 -maxrate 4M -bufsize 8M`. `film-grain=N` w SVT-AV1 bez `film-grain-denoise=1` tylko dopisuje opis ziarna i powiększa plik.

## Miniatury

```bash
ffmpeg -nostdin -v error -y -ss 4 -i film.mp4 -frames:v 1 -update 1 -vf "scale=1280:-2" miniatura.png
ffmpeg -nostdin -v error -y -i film.mp4 -vf "thumbnail=300,scale=1280:-2" -frames:v 1 -update 1 miniatura.jpg
```

Filtr `thumbnail=N` wybiera z każdych N klatek najbardziej reprezentatywną (omija czarne i rozmyte). Wybór miniatury oceń
wzrokiem na arkuszu klatek (`scripts/arkusz-klatek.sh`); dla wersji z tekstem użyj `drawtext` (`napisy.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/kodowanie-do-sieci.md`
