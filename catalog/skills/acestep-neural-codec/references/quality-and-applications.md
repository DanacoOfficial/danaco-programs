---
skill: acestep-neural-codec
danaco-id: danaco-id-0480
program: acestep-neural-codec
plik: references/quality-and-applications.md
temat: "Jakości latentu (vae, q8, q4), zmierzona przepływność i czas, zmiana poziomu i barwy, opcje pamięci, zastosowania i kontrola wyniku"
---

# Jakość i zastosowania kodeka neuronowego

Kiedy czytać ten plik: gdy wybierasz jakość latentu, oceniasz, czy kodek nadaje się do zadania,
albo kodujesz długie nagranie i potrzebujesz opcji pamięci.

## Jakości latentu (pomiar 10.10.2026, 3 s szumu różowego stereo 48 kHz)

| Jakość | Opcja | Plik | Rozmiar | Przepływność |
|---|---|---|---|---|
| bez kwantyzacji | brak | `.vae` (f32, bez nagłówka) | 19 200 B | 51,2 kb/s |
| 8 bitów | `--q8` | `.nac8` | 4 958 B | 13,2 kb/s |
| 4 bity | `--q4` | `.nac4` | 2 558 B | 6,8 kb/s |

Trzy pełne obiegi (kodowanie i dekodowanie każdej jakości) trwały razem 36 s przy 8 wątkach na
obciążonym serwerze — większość to wczytanie VAE (337 MB) w każdym wywołaniu.

## Co się zmienia w dźwięku

- Kodek odtwarza dźwięk „podobny”, nie ten sam: na szumie różowym poziom RMS wzrósł z 0,069 do
  ok. 0,23, a różnica próbka po próbce była większa od samego sygnału — kształtu fali nie zachowuje.
- Różnice między `vae`, `q8` i `q4` na tym materiale były niewielkie w porównaniu ze zmianą wnoszoną
  przez sam VAE; o wyborze decyduje rozmiar, jakość oceń odsłuchem na muzyce, nie na szumie.
- Wynik zawsze 48 kHz, głębia według `--format` (`wav16` domyślnie, `wav24`, `wav32`).

Wniosek: kodek nadaje się do podglądu muzyki przy bardzo małej przepływności i do pracy z latentami
ACE-Step, a nie do archiwum, materiału klienta ani pomiarów. Po dekodowaniu wyrównaj głośność
(`ffmpeg loudnorm`) i porównaj odsłuchem z oryginałem.

## Opcje pamięci

`--vae-chunk N` (domyślnie 1024 ramki latentu na kafel) i `--vae-overlap N` (64 ramki zakładki z każdej
strony) dzielą długie nagranie na kafle przy dekodowaniu — mniejszy kafel to mniej pamięci, ale więcej
szwów; zakładka je wygładza.

## Zastosowania

| Zadanie | Wybór |
|---|---|
| podgląd utworu do wysłania przy kilku kb/s | `--q8` albo `--q4` i dekodowanie u odbiorcy tym samym programem |
| latent utworu do eksperymentów (ACE-Step, analiza) | `.vae` (płaska tablica f32 `[T, 64]`) |
| kompresja nagrań do sieci | `opusenc` (mowa i muzyka przy 24–96 kb/s) |
| archiwum | `flac` |

## Kontrola wyniku

1. Dekodowany plik ma długość źródła (`soxi -D`) i 48 kHz.
2. Źródło nienaruszone — dekodowanie zawsze z `-o` (skrypt paczki dopisuje `-dekod`).
3. Poziom wyrównany i wynik odsłuchany przed oddaniem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-neural-codec` · danaco-id-0480 · plik `references/quality-and-applications.md`
