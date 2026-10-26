---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do pliku: kolejność etapów montażu, formaty pośrednie, kodowanie w tle, decyzje na każdym etapie"
---

# Przepływ pracy

## Kiedy czytać ten plik

Na początku każdego zadania montażowego z więcej niż jednym krokiem (cięcie plus napisy, klipy plus
przejścia, film na stronę i na social). Pojedyncza konwersja nie potrzebuje tego pliku — wystarczy przepis 1 w `SKILL.md`.

## Etapy w stałej kolejności

| Etap | Co robisz | Decyzja, którą podejmujesz |
|---|---|---|
| 0. Zlecenie | odbiorca, platforma, czas, proporcje, limit rozmiaru, język napisów | próg jakości i kodek (`kodowanie-do-sieci.md`) |
| 1. Rozpoznanie | `ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels:format=duration` | czy klipy mają te same parametry; czy jest dźwięk; czy kl./s jest zmienne |
| 2. Cięcie | punkty wejścia i wyjścia | `-c copy` (szybko, na klatkach kluczowych) czy rekompresja (dokładnie), `ciecie-i-laczenie.md` |
| 3. Montaż | sklejenie, przejścia | `concat` bez zmian parametrów albo graf filtrów z wyrównaniem |
| 4. Kolor | ekspozycja, balans, LUT | oceniasz waveformem i klatką, nie „na oko” (`glosnosc-i-kolor.md`) |
| 5. Napisy i tekst | wypalone albo miękkie | wypalone na social, miękkie w odtwarzaczu/dostępności (`napisy.md`) |
| 6. Dźwięk | głośność, szczyt | LUFS wg odbiorcy; zawsze dwa przebiegi |
| 7. Kodowanie końcowe | jedno kodowanie z całego łańcucha | CRF z pomiaru, nie z przyzwyczajenia |
| 8. Kontrola | `ffprobe`, arkusz klatek, pomiar | lista z `kryteria-jakosci.md` |

## Zasada jednego kodowania stratnego

Każde kodowanie H.264/AV1 usuwa część informacji; dwa i trzy kodowania z rzędu odkładają artefakty na
artefakty. Dlatego etapy 2–6 łącz w jedno polecenie z grafem filtrów (`-filter_complex`), a gdy musisz
zapisać wynik pośredni (kontrola, praca w kilku poleceniach), użyj formatu bez strat albo prawie bez strat:

| Format pośredni | Polecenie | Rozmiar względem końcowego |
|---|---|---|
| bez strat | `-c:v ffv1 -level 3 -pix_fmt yuv420p wynik.mkv` | 5–15 razy większy |
| prawie bez strat | `-c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p` | 3–6 razy większy |
| dźwięk | `-c:a pcm_s16le` w `.mkv`/`.wav` | bez strat |

Wyjątek: cięcie `-c copy` i `concat` z `-c copy` nie kodują ponownie, więc nie są stratne.

## Kodowanie w tle z postępem

```bash
nohup nice -n 10 ffmpeg -nostdin -y -i duzy.mov -c:v libsvtav1 -preset 6 -crf 30 -pix_fmt yuv420p10le \
  -svtav1-params lp=8 -c:a libopus -b:a 128k duzy-av1.mkv -progress postep.txt > kodowanie.log 2>&1 &
grep -E 'out_time=|speed=' postep.txt | tail -2
```

`-progress` zapisuje co sekundę `out_time` i `speed`; pozostały czas ≈ (długość − `out_time`) / `speed`. Długie
zadania koduj do MKV (przerwany plik da się odtworzyć), na końcu `ffmpeg -i x.mkv -c copy -movflags +faststart x.mp4`.

## Wielowariantowa dostawa

Warianty (1080p i 720p, H.264 i AV1, 16:9 i 9:16) renderuj zawsze z materiału źródłowego albo z wyniku
pośredniego bez strat, nigdy jeden z drugiego. Jedno polecenie z kilkoma wyjściami dekoduje źródło raz:

```bash
ffmpeg -nostdin -y -i zrodlo.mkv \
  -map 0 -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a aac -movflags +faststart wersja-1080.mp4 \
  -map 0 -vf scale=-2:720 -c:v libx264 -crf 22 -pix_fmt yuv420p -c:a aac -movflags +faststart wersja-720.mp4
```

## Zanim oddasz

1. `ffprobe` wyniku: kodek, wymiary, czas (± 0,1 s od oczekiwanego), liczba ścieżek audio.
2. Arkusz klatek obejrzany (`scripts/arkusz-klatek.sh`).
3. Dla dźwięku: `ebur128` (`glosnosc-i-kolor.md`).
4. Rozmiar i, gdy to dostawa jakościowa, VMAF (`scripts/dobierz-crf.sh` na próbce).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/przeplyw-pracy.md`
