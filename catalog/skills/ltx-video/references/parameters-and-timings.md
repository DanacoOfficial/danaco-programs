---
skill: ltx-video
danaco-id: danaco-id-1271
program: ltx-video
plik: references/parameters-and-timings.md
temat: "Parametry ltx-video, zmierzone czasy i pamięć na CPU, rozmiary klatek, długość klipu, tryb obraz na wideo i porównanie z FastWan"
---
# Parametry i czasy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy planujesz budżet czasu klipu, dobierasz rozdzielczość i liczbę klatek albo wybierasz między `ltx-video` a `fastwan`.

## Parametry polecenia

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `-p TEKST` | wymagane | opis ujęcia po angielsku (`references/video-prompts.md`) |
| `-o PLIK` | wymagane | wynik MP4 (H.264, yuv420p, CRF 16) |
| `-i OBRAZ` | brak | zdjęcie startowe: pierwsza klatka klipu (tryb obraz na wideo) |
| `-W`, `-H` | 512, 320 | rozmiar klatki; wielokrotność 32 |
| `--klatki N` | 49 | liczba klatek w postaci 8n+1 (9, 17, 25, 33, 41, 49, 97) |
| `--fps` | 25 | szybkość odtwarzania; wpływa na czas klipu, nie na czas liczenia |
| `--kroki N` | 8 | kroki próbnika (model destylowany; więcej nie poprawia) |
| `--seed N` | 42 | ziarno |
| `--watki N` | 16 albo `LTX_WATKI` | wątki obliczeń |
| `--zachowaj` | wyłączone | zostawia katalog roboczy z klatkami PNG i dziennikiem serwera |
| `-n TEKST` | lista wad | ujemny opis (przy CFG 1 słaby wpływ) |

Polecenie uruchamia własny serwer ComfyUI na wolnym porcie, wysyła graf (`grafy/tekst-na-wideo.json` albo `obraz-na-wideo.json`), zbiera klatki, koduje MP4 i zatrzymuje serwer.
Wartość `--klatki` dzieli się przez 8 z resztą 1, a boki przez 32: inne wartości polecenie odrzuca przed startem serwera.

## Zmierzone (10.10.2026, 16 wątków, model LTX-Video 2B 0.9.8 distilled bf16, ComfyUI 0.37, serwer obciążony innymi zadaniami)

| Klip | Ustawienia | Czas całości | Szczegóły |
|---|---|---|---|
| 2 s | 512 × 320, 49 klatek, 8 kroków | 142 s | krok 9,2–9,5 s (ostatnie kroki 13,8 s), pamięć serwera 18,5 GB |
| 3,9 s | 768 × 512, 97 klatek, 8 kroków | 831 s | krok 83–117 s; dekodowanie obrazu ok. 70 s |
| 2 s | 512 × 320, 49 klatek, poleceniem `ltx-video` (z kodowaniem MP4) | 1455 s | obciążenie serwera 100–300 (procesor współdzielony z kilkunastoma zadaniami), kroki 203, 146, 99, 73, 64 s; pamięć 18,7 GB; wynik: 49 klatek 512 × 320, MP4 1,96 s, kontrola klipu OK |

Rozrzut czasu pochodzi z obciążenia serwera, nie z klipu: ten sam klip 512 × 320 liczył się 142 s i 1455 s. Planuj budżet z górnej wartości, gdy serwer jest zajęty.

Liczba tokenów obrazu to (szerokość/32) × (wysokość/32) × ((klatki − 1)/8 + 1): 1120 dla pierwszego wiersza i 4992 dla drugiego. Czas kroku rośnie szybciej niż liczba tokenów (4,5 razy
więcej tokenów, 9–12 razy dłuższy krok), więc dużych rozmiarów nie skaluj liniowo.

Pamięć: ok. 18,5 GB szczytu (model 7,3 GB, enkoder T5 5,1 GB, dekoder obrazu 4,8 GB). Jeden klip naraz na serwerze.

## Porównanie z `fastwan` (Wan 2.2 TI2V 5B, destylacja)

| | `ltx-video` | `fastwan` |
|---|---|---|
| zmierzony przykład | 512 × 320, 2 s w 142 s | 352 × 640, 17 klatek (1 s) w 185 s |
| proporcje | poziomo (domyślnie), dowolne wielokrotności 32 | pion 352 × 640 domyślnie |
| czas klipu | 2–3,9 s sprawdzone | do ok. 1–2 s |
| dźwięk | brak | brak |

LTX daje dłuższy klip w krótszym czasie i w układzie poziomym; `fastwan` wybierz, gdy potrzebny pion albo ruch ze zdjęcia z mówiącą osobą.

## Tryb obraz na wideo (`-i`)

Graf `obraz-na-wideo.json` (węzły `LTXVPreprocess` i `LTXVImgToVideo`, siła 1,0) wstawia zdjęcie jako pierwszą klatkę. Stan weryfikacji w chwili zapisu: graf zbudowany z węzłów ComfyUI 0.37, przebieg na serwerze
nie został zmierzony (przerwany z braku okna czasowego). Do pierwszego użycia przewidź próbę 512 × 320 i 9 klatek.

## Dobór ustawień

| Zadanie | Ustawienia |
|---|---|
| szkic kierunku | 512 × 320, 25 klatek (ok. 1,5 min) |
| pętla pod nagłówkiem | 512 × 320, 49 klatek, potem `ffmpeg` do skali docelowej |
| klip finalny z detalem | 768 × 512, 97 klatek (ok. 14 min) |
| dłuższa scena | kilka klipów 2–4 s i sklejenie w `ffmpeg` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ltx-video` · danaco-id-1271 · plik `references/parameters-and-timings.md`
