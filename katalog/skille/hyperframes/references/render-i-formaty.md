---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/render-i-formaty.md
temat: "Render HyperFrames: opcje, formaty (MP4, WebM i MOV z alfą, GIF, HLS, klatki PNG), jakość, wymiary, warianty z danych, zmierzone czasy"
---

# Render i formaty

## Kiedy czytać ten plik

Czytaj, gdy wybierasz format i jakość wyniku, renderujesz warianty z danych, zmieniasz rozdzielczość,
potrzebujesz przezroczystości albo szacujesz czas renderu na tym serwerze. Skrypt `scripts/render.sh`
stosuje ustawienia serwera (niski priorytet, 2 procesy, kontrola wyniku).

## 1. Podstawowe wywołanie

```bash
hyperframes render projekt -o renders/film.mp4 -q delivery -w 2 --quiet
```

Domyślny wynik: `renders/<nazwa>.mp4`. `-c compositions/scena.html` renderuje wskazaną scenę osobno
(plik z `<template>` musi być zamontowany w `index.html`).

| Opcja | Znaczenie |
|---|---|
| `-q`, `--quality` | `draft` (szybki podgląd), `looks` (domyślna, CRF 16), `delivery` (wysoka), `standard`/`high` |
| `-f`, `--fps` | liczba całkowita (24, 25, 30, 50, 60, 120, 240) albo ułamek `30000/1001`; domyślnie `data-fps` korzenia lub 30 |
| `--format` | `mp4`, `webm`, `mov`, `gif`, `png-sequence`, `hls` |
| `-w`, `--workers` | liczba procesów roboczych (każdy to osobny Chrome, ok. 256 MB RAM) |
| `--crf` albo `--video-bitrate` | ręczna jakość MP4 i WebM; wzajemnie wykluczające się |
| `--resolution` | `landscape` 1920x1080, `portrait` 1080x1920, `square` 1080x1080, `landscape-4k` 3840x2160, `portrait-4k`, `square-4k`; aliasy `1080p`, `4k` |
| `--variables`, `--variables-file`, `--strict-variables` | wartości zmiennych, zob. `references/kontrakt-kompozycji.md` |
| `--batch plik.json` | jeden wynik na wiersz tablicy zmiennych; `-o` musi zawierać `{index}` |
| `--docker` | render w kontenerze (powtarzalna wersja Chrome i czcionek) |
| `--strict`, `--strict-all` | błędy (albo także ostrzeżenia) lintu przerywają render |
| `--video-frame-format png` | dla nagrań ekranu i saturowanych kolorów wideo źródłowego |

`--gpu`, `--browser-gpu` nie mają znaczenia na tym serwerze: Chrome działa programowo (SwiftShader), a
skutek jest tylko jeden — wolniejszy zrzut klatek niż na maszynie z GPU.

## 2. Formaty

| Format | Zawartość | Uwagi sprawdzone na serwerze |
|---|---|---|
| MP4 | H.264, `yuv420p`, AAC gdy są media | wynik standardowy; plansza 4 s 30 kl./s `draft` ok. 0,1–0,5 MB |
| WebM z alfą | VP9, alfa w osobnym strumieniu | `pix_fmt` pozostaje `yuv420p`; alfę potwierdza znacznik `ALPHA_MODE=1`; render wolniejszy niż MP4 (tryb zrzutów ekranu) |
| MOV z alfą | ProRes 4444, `yuva444p12le` | do DaVinci i Premiere; plik rośnie bardzo (4 s planszy 1080p ok. 144 MB); opcje `--crf` i `--video-bitrate` nie działają |
| GIF | paleta, `--gif-loop` | najlepiej 15 kl./s; plansza 4 s `draft` ok. 0,85 MB |
| HLS | lista VOD, H.264 i AAC, SDR | `--hls-segment-seconds` 1–60; bez kodowania sprzętowego |
| `png-sequence` | klatki RGBA w katalogu | wejście dla After Effects, Nuke, Fusion |

Przezroczystość wymaga przezroczystego tła `html, body` w kompozycji (`background: transparent`).

## 3. Rozdzielczość

`--resolution` nie zmienia kompozycji: Chrome renderuje z wyższym DPR. Proporcje muszą być takie same jak
płótna (`data-width`/`data-height`), a skala całkowita; w przeciwnym razie błąd „does not match the aspect
ratio” i brak pliku. Pionowe 9:16 wymaga kompozycji zbudowanej w 1080x1920, nie przeskalowania poziomej.
Zmierzone: plansza 4 s `draft` w 4K 21 s (1080p ok. 13–15 s) przy obciążonym serwerze.

## 4. Warianty z danych

```bash
echo '[{"title":"Raz"},{"title":"Dwa"}]' > wiersze.json
hyperframes render projekt --batch wiersze.json -o 'renders/film-{index}.mp4' -q draft -w 2 --quiet
```

Wynik: `renders/film-0.mp4`, `renders/film-1.mp4` i `manifest.json`. Wiersze renderują się po kolei
(`--batch-concurrency` domyślnie 1, bo każdy render już dzieli się na procesy); `--batch-fail-fast` zatrzymuje
po pierwszym błędzie, `--json` daje jeden dokument wyniku do skryptu. Dwa wiersze to ok. 15 s.

## 5. Czasy na tym serwerze

Plansza 1920x1080, 4 s, 30 kl./s (obciążenie serwera zmienne, 10.10.2026):

| Operacja | Czas ścienny |
|---|---|
| `hyperframes check` | 4,8 s |
| `hyperframes snapshot` (5 klatek i arkusz) | 4,9 s |
| render MP4 `draft`, `-w 2` | 2,5 s |
| render MP4 `delivery`, 60 kl./s | 12,6 s |
| render WebM z alfą `draft` | 14,7 s |
| render MOV z alfą | 15,6 s |
| render GIF `draft` | 14,7 s |
| render MP4 4K `draft` | 21,2 s |

Pierwszy render po przerwie jest wolniejszy (rozgrzewka Chrome). Przy krótkich scenach dominuje start
przeglądarki, więc `-w 2` jest tak samo szybki jak `auto`, a zużywa mniej procesora; dłuższe kompozycje:
`-w 4`. Serwer jest współdzielony: `nice -n 10`, jeden render naraz. Linia `captureMode` w dzienniku
(`beginframe` albo `screenshot`) mówi, którą ścieżką poszedł zrzut klatek.

## 6. Diagnoza

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „No composition found” | brak `index.html` w katalogu | wskaż katalog projektu |
| `Invalid quality` | zła wartość `-q` | `draft`, `looks`, `delivery`, `standard`, `high` |
| „does not match the aspect ratio” | `--resolution` o innych proporcjach niż płótno | zbuduj płótno w docelowych proporcjach |
| `sub_timeline_script_failure` | skrypt z sieci (np. GSAP z CDN) bez dostępu do sieci | skrypt lokalnie w projekcie |
| film bez dźwięku | `<audio>` bez `id` | dodaj `id` (lint `media_missing_id`) |
| render zamarza na klatce 0 | klucz `window.__timelines` różny od `data-composition-id` | ujednolić klucz |
| plik MOV bardzo duży | ProRes 4444 | WebM z alfą albo `png-sequence` |
| dziennik pełen `[Render:trace]` mimo `--quiet` | ślad techniczny w JSON | wynik oceniaj kodem wyjścia i `ffprobe` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/render-i-formaty.md`
