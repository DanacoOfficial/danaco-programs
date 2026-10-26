---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/powiekszanie.md
temat: "Powiększanie wybranego szkicu: ESRGAN, img2img, opcja --hires; czego każda droga nie naprawia"
---

# Powiększanie wybranego szkicu

## Kiedy czytać ten plik

Czytaj, gdy szkic ma ideę i kompozycję, a potrzebujesz większego pliku (baner 1920 px, druk). Zasada: nie generujesz sceny od nowa w większym rozmiarze, bo to samo
ziarno w innym rozmiarze daje inną scenę. Powiększasz wybrany obraz.

## Trzy drogi

| Droga | Polecenie | Co daje | Czego nie naprawia |
|---|---|---|---|
| ESRGAN | `sd-cpp -M upscale --upscale-model "$ESRGAN_X4" -i szkic.png -t 8 -o duzy.png` | 4× większy plik, ostre krawędzie, nowych szczegółów nie dodaje | błędów geometrii i kompozycji |
| img2img po powiększeniu | `magick szkic.png -resize 200% duzy.png`, potem `sd-cpp $Z_IMAGE -i duzy.png --strength 0.3 …` | ma dorysować fakturę przy tej samej kompozycji; zmierzony tylko w 256 px (przepis w `SKILL.md`), dla większych plików obejrzyj wynik | koloru (niskie `--strength`), geometrii |
| `--hires` | `--hires --hires-scale 2 --hires-steps 4 --hires-denoising-strength 0.5` | drugi przebieg w większym rozmiarze w jednym wywołaniu | zmierzone 11.10.2026 (Z-Image-Turbo, 512 → 1024, 8 wątków, load 16–40): 14 min 22 s, 17,7 GB RAM; bezpośrednie 1024 tym samym ziarnem 11 min 06 s, 17,7 GB; 512 bez `--hires` 2 min 08 s, 12,5 GB. Obraz ostry, kompozycja szkicu 512 zachowana, napis czytelny |

## Zmierzone: ESRGAN x4plus

Szkic `lato_w_sloiku` (Z-Image-Turbo, 512 × 288) powiększony do 2048 × 1152: 259 s przy `-t 4` i obciążeniu serwera powyżej 100 (na pustym serwerze 256 → 1024 px
trwało 32 s, `references/przepisy-obraz.md`, przepis 8). Porównanie wycinka 600 × 400 px z powiększeniem Lanczos (`magick -resize 400%`), lewa strona Lanczos, prawa ESRGAN (`assets/przyklady/esrgan-i-lanczos.jpg`):

- krawędzie nakrętki i zagięcia cienia są ostre, bez rozmycia Lanczosa;
- faktura tynku jest wygładzona („malarska”), a nie odtworzona: ESRGAN wyostrza to, co jest, nie dodaje szczegółu;
- jasne refleksy szkła nie zmieniły położenia.

Wniosek: ESRGAN nadaje się do banera z gładkim tłem i produktem, gdzie liczą się czyste krawędzie. Dla obrazu z bogatą fakturą (tynk, trawa) dodaj `img2img`
z niskim `--strength` po powiększeniu.

## Zasady

1. Powiększaj tylko obraz wybrany po pętli wzroku (`references/ocena-i-wybor.md`), nigdy całą serię.
2. Po powiększeniu obejrzyj wycinek 100% z miejsca z fakturą i z miejsca z krawędzią podmiotu.
3. Do samego powiększania wielu plików użyj `realesrgan` (szybszy od `-M upscale`).
4. Nie powiększaj obrazu z błędem geometrii: popraw ziarno na szkicu.
5. Napis dokładaj po powiększeniu, w pełnej rozdzielczości, w `magick`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/powiekszanie.md`
