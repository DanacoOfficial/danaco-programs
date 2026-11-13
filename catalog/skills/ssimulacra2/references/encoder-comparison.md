---
skill: ssimulacra2
danaco-id: danaco-id-0994
program: ssimulacra2
plik: references/encoder-comparison.md
temat: "Rozmiar plików przy równej ocenie ssimulacra2 dla JPEG, WebP, AVIF i JPEG XL"
---

# Rozmiar pliku przy równej jakości — porównanie koderów

Kiedy czytać ten plik: gdy trzeba wybrać koder i format zdjęć (JPEG, WebP, AVIF, JPEG XL) według rozmiaru przy tej samej ocenie `ssimulacra2`, a nie według liczby `-q`.

## Pomiar (sprawdzone 02.10.2026)

Cztery zdjęcia 1920 px (1920×1440 do 1920×2688; źródła były JPEG-ami q≈80). Dla każdego kodera
`scripts/rozmiar-przy-rownej-jakosci.py` szuka bisekcją najniższego parametru jakości, przy którym
`ssimulacra2` względem oryginału osiąga próg (AVIF, WebP i JPEG XL są przed oceną dekodowane do PNG),
i sumuje rozmiary czterech plików:

| Koder (ustawienia) | ssimulacra2 ≥ 75 (strona WWW) | ssimulacra2 ≥ 85 (wysoka jakość) |
|---|---|---|
| `magick` JPEG (4:2:0) | 576 KB (q 65–68) | 1000 KB (q 80–82) |
| `mozjpeg-cjpeg` | 504 KB (q 68–71) | 920 KB (q 83–86) |
| `cjpegli` | 503 KB (q 53–63) | 832 KB (q 83–85) |
| `cwebp -m 6 -sharp_yuv` | 428 KB (q 78–82) | próg nieosiągnięty na 1 z 4 zdjęć nawet przy q 98 |
| `avifenc -s 6` | 299 KB (q 55–62) | 634 KB (q 79–87) |
| `cjxl -e 7` | 303 KB (q 45–65) | 620 KB (q 83–87) |

## Wnioski

- Przy tej samej jakości AVIF i JPEG XL są o ok. 40–48% mniejsze od JPEG z `magick`; `cjpegli` i
  `mozjpeg` (zwykły JPEG) dają 8–17% oszczędności bez zmiany formatu.
- WebP ma sufit jakości (próbkowanie chromy 4:2:0): do wysokiej jakości zdjęć wybierz AVIF, JPEG XL
  albo JPEG z `cjpegli`.
- Ten sam parametr `-q` daje różną jakość na różnych zdjęciach (rozrzuty w nawiasach) — jakość ustalaj
  pomiarem na próbce serii, nie stałą liczbą.
- Na skanach i plikach z RAW przewaga AVIF i JPEG XL bywa większa niż na źródłach już skompresowanych.

## Powtórzenie pomiaru

```bash
cd "$TMPDIR" && mkdir -p porownanie && cd porownanie
OMP_NUM_THREADS=4 nice -n 10 python3 "$SKILL_DIR/scripts/rozmiar-przy-rownej-jakosci.py" 85 zdjecie1.png zdjecie2.png
```

Czas zależy od liczby obrazów i rozmiaru: cztery zdjęcia 1920 px to ok. 10 minut na jeden próg.
Pliki wejściowe podawaj jako PNG 8-bitowe (`magick zdjecie.jpg -depth 8 zdjecie.png`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ssimulacra2` · danaco-id-0994 · plik `references/encoder-comparison.md`
