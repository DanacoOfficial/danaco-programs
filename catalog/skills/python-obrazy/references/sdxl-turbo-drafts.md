---
skill: python-obrazy
danaco-id: danaco-id-0045
program: python-obrazy
plik: references/sdxl-turbo-drafts.md
temat: "SDXL-Turbo: szybkie szkice i przeróbki obrazu w 1–4 krokach na CPU"
---

# SDXL-Turbo — szkice w kilka sekund

## Kiedy czytać ten plik

Czytaj, gdy trzeba szybko pokazać kilka kierunków obrazu (kompozycja, światło, kolor) przed
drogim finałem, przerobić istniejący obraz w stronę opisu w kilka sekund albo dobrać liczbę
kroków i siłę przeróbki dla SDXL-Turbo.

## Model na dysku

`/danaco-nexus/danaco-programs/models/obraz/sdxl-turbo` — potok diffusers w wariancie fp16
(UNet 5,1 GB, dwa enkodery tekstu, VAE, tokenizery; razem 6,5 GB), pobrany ponownie 10.10.2026.
Ten sam katalog służy jako lokalna konfiguracja potoku SDXL dla RealVisXL (`references/sdxl-realvis-photorealism.md`).

## Pomiary (10.10.2026, 8 wątków, serwer współdzielony)

| Ustawienie | Czas | Wynik |
|---|---|---|
| wczytanie potoku | 21 s przy pierwszym uruchomieniu, kilka sekund przy kolejnych | szczyt RAM ok. 15 GB |
| tekst → obraz, 512×512, 1 krok | 10 s | kubek na stole, poprawne ucho, naturalne światło |
| 512×512, 2 kroki | 19–29 s na wariant | więcej detalu faktury |
| img2img 512×512, 2 kroki, siła 0,5 | 6 s | zmienione tło (stół w marmur), obiekt bez zmian |

## Zasady

- `guidance_scale=0.0` — model jest destylowany do pracy bez CFG, więc negatywny prompt nie działa;
  niechciane elementy usuwaj zmianą opisu.
- Kroki 1–4 (do tylu kroków model był destylowany); czas rośnie liniowo z krokami.
- Rozmiar 512×512 — model uczony w tej rozdzielczości; większe rozmiary nie były mierzone na serwerze,
  finał w wyższej rozdzielczości rób RealVisXL albo `sd-cpp`.
- img2img: liczba wykonanych kroków = kroki × siła i musi wynosić co najmniej 1 (przy 1 kroku
  siła 0,5 nie wykona żadnego kroku — podaj `--kroki 2`).
- Siła 0,3–0,5 zmienia tło, światło i fakturę, zostawia obiekt; zmiana koloru obiektu wymaga siły
  0,75 i więcej albo maski (`iopaint`, `comfyui`).
- Ziarno (`szkic_<N>.png` = ziarno N) daje powtarzalny obraz — zapisz je przy wybranym szkicu.

## Od szkicu do finału

1. 4–8 szkiców Turbo z jednym opisem i różnymi ziarnami albo kilkoma wariantami opisu.
2. Ocena `scripts/clipscore.py` i oglądanie każdego pliku.
3. Finał: ten sam opis w RealVisXL 768–1024 px (fotorealizm) albo w `sd-cpp` (Z-Image, Qwen-Image
   dla napisów).
4. Powiększenie `realesrgan`, tło `rembg`, napisy `magick` lub `inkscape`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-obrazy` · danaco-id-0045 · plik `references/sdxl-turbo-drafts.md`
