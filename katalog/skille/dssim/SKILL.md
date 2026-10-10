---
name: dssim
description: "dssim 3.4.0 mierzy percepcyjną różnicę dwóch obrazów (SSIM w przestrzeni Lab, wieloskalowo): 0 oznacza identyczne, większa liczba gorszą zgodność, a opcja -o zapisuje mapy miejsc różnic. Używaj zawsze, gdy trzeba ocenić, czy kompresja JPEG, WebP lub AVIF albo skalowanie nie zepsuły obrazu, dobrać najniższą jakość bez widocznej straty, porównać wiele wariantów z oryginałem naraz lub zlokalizować, gdzie obrazy się różnią. Wymaga tych samych wymiarów obrazów. Skala 0–100 do progów to ssimulacra2, a zrzuty stron z kodem wyjścia dla CI to odiff."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0961
  program: dssim
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "3.4.0"
---

# dssim

dssim odpowiada na pytanie „czy obraz B wygląda jak obraz A”. Liczy podobieństwo strukturalne (SSIM) w przestrzeni
Lab na kilku skalach naraz i drukuje jedną liczbę: 0 to obrazy identyczne, a im więcej, tym gorzej. Liczba nie jest procentem
pikseli, więc ma sens dopiero po kalibracji progu na materiale, który oceniasz. Ten plik podaje takie progi, zmierzone na
prawdziwym zdjęciu, i narzędzia do powtarzalnej oceny.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `dssim` 3.4.0 → `/danaco-nexus/danaco-programs/bin/dssim` |
| wejście | PNG i JPEG; WebP i AVIF najpierw na PNG (`magick plik.webp plik.png`) |
| wymiary | obrazy muszą mieć identyczne wymiary; inaczej `error: Image … has a different size`, kod 1 |
| kod wyjścia | 0 także przy bardzo różnych obrazach; decyzję podejmuje skrypt na podstawie liczby |
| czas | zdjęcie 600 × 750: 40 ms; 3840 × 2160 ok. 0,9 s |
| mapy `-o` | pięć plików `NAZWA-0.png` … `NAZWA-4.png`, po jednym na skalę (połowa rozmiaru na każdej kolejnej) |

## Składnia

```bash
dssim oryginal.png wariant1.jpg wariant2.png      # pierwszy argument to wzorzec; wynik na wiersz wariantu
dssim -o mapa.png oryginal.png wariant.png         # mapy różnic mapa.png-0.png … mapa.png-4.png
```

Wynik: `0.00232078<TAB>wariant1.jpg`. Pierwszy plik jest wzorcem, każdy następny dostaje osobny wiersz w tej samej kolejności.

## Skala (zdjęcie 600 × 750 z zasobów, zmierzone)

| Zmiana | dssim |
|---|---|
| ten sam obraz | 0 |
| zmiana odcienia o 1 stopień | 0,00016 |
| jasność +2% | 0,00052 |
| JPEG jakość 70 | 0,0023 |
| JPEG jakość 30 | 0,0075 |
| rozmycie 1,2 px | 0,0108 |
| znak wodny w rogu | 0,0112 |
| przesunięcie obrazu o 1 px | 0,0130 |
| czerwony kwadrat 40 × 40 px (0,4% powierzchni) | 0,0132 |

Reguła użytkowa: do 0,0010 — praktycznie nierozróżnialne; do 0,0025 — poprawne zdjęcie w treści strony; powyżej 0,005 — strata
widoczna po powiększeniu; powyżej 0,010 — zmiana treści lub układu. Szczegóły i ograniczenia: `references/kalibracja-progow.md`.

## Droga pracy

1. Zachowaj oryginał bez strat (PNG lub oryginalny JPEG) i wygeneruj warianty o tych samych wymiarach.
2. `scripts/porownaj-obrazy.sh oryginal.png wariant1.jpg wariant2.webp` — tabela z werdyktem i kodem wyjścia (WebP i AVIF są dekodowane przez skrypt).
3. Dla wariantów poza progiem: `scripts/mapa-roznic.sh oryginal.png wariant.png podglad.png` i obejrzyj zestawienie (oryginał, wariant, mapa).
4. Obejrzyj wariant w powiększeniu 100% — metryka nie zastępuje oka przy twarzach, tekście i krawędziach.
5. Doboru najniższej jakości kodera szukaj skryptem `dobierz-jakosc.sh` programu rimage albo pętlą nad jakością.

## Przepisy

### Wersja i składnia

```bash przepis
dssim 2>&1 | head -1 || true
# oczekiwane: Usage:
```

### Identyczny obraz i kolejność jakości kompresji

```bash przepis
magick -size 800x600 plasma:fractal -blur 0x1 oryg.png
magick oryg.png -quality 85 q85.jpg
magick oryg.png -quality 30 q30.jpg
dssim oryg.png oryg.png q85.jpg q30.jpg | awk '{ printf "%s %s\n", $2, ($1 > 0 ? "wiecej-niz-zero" : "zero") }'
dssim oryg.png q85.jpg q30.jpg | awk 'NR == 1 { a = $1 } NR == 2 { print (a < $1 ? "q30 gorszy niz q85" : "nieoczekiwane") }'
# oczekiwane: oryg.png zero
# oczekiwane: q85.jpg wiecej-niz-zero
# oczekiwane: q30 gorszy niz q85
```

### Różne wymiary kończą się błędem

```bash przepis
magick -size 400x300 plasma:fractal a.png
magick a.png -resize 200x150 b.png
dssim a.png b.png 2>&1 | head -1 || true
dssim a.png b.png > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: has a different size
# oczekiwane: kod=1
```

### Mapy różnic w pięciu skalach

```bash przepis
magick -size 400x300 plasma:fractal a.png
magick a.png -fill red -draw 'rectangle 50,50 120,120' b.png
dssim -o mapa.png a.png b.png > /dev/null
ls mapa.png-*.png | wc -l
identify -format '%wx%h\n' mapa.png-0.png mapa.png-1.png | head -2
# oczekiwane: 5
# oczekiwane: 400x300
# oczekiwane: 200x150
```

### Skrypt z werdyktem i kodem wyjścia

```bash przepis
magick -size 800x600 plasma:fractal -blur 0x1 oryg.png
magick oryg.png -quality 90 dobry.jpg
magick oryg.png -quality 5 zly.jpg
bash "$SKILL_DIR/scripts/porownaj-obrazy.sh" oryg.png dobry.jpg zly.jpg --prog 0.0025 > raport.txt || echo "kod=$?"
grep -E 'dobry.jpg|zly.jpg' raport.txt | awk '{ print $1, $NF }'
# oczekiwane: dobry.jpg OK
# oczekiwane: zly.jpg POZA-PROGIEM
# oczekiwane: kod=1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `has a different size` | wymiary się różnią | skaluj wariant do wymiarów wzorca (`magick -resize WxH!`), ale oceniaj wariant bez skalowania, gdy skalowanie jest częścią testu |
| kod 0 mimo dużej różnicy | dssim nie zwraca kodu wyjścia od progu | `scripts/porownaj-obrazy.sh` lub własne porównanie liczby |
| jeden plik zamiast pięciu map | oczekiwano pojedynczego wyniku z `-o` | wzorzec `NAZWA-*.png`; skala 0 ma pełny rozmiar |
| WebP lub AVIF nie wczytują się | dssim czyta PNG i JPEG | `magick plik.webp plik.png` przed pomiarem |
| mały, ale ważny błąd daje niską liczbę | metryka uśrednia po obrazie | sprawdź mapę różnic; teksty i ceny weryfikuj asercją tekstową |
| przesunięcie o 1 px wygląda jak poważna zmiana | metryka strukturalna jest czuła na przesunięcie | porównuj obrazy tej samej geometrii; dla zrzutów stron użyj odiff |
| liczby z różnych materiałów nieporównywalne | skala zależy od treści obrazu | progi dobieraj na próbce tego samego rodzaju zdjęć |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/kalibracja-progow.md` | dobór progu do zastosowania, ograniczenia metryki, porównanie z ssimulacra2 i odiff |
| `references/mapy-roznic.md` | czytanie map `-o`, zestawienie oryginał, wariant, mapa, lokalizacja zmian |
| `scripts/porownaj-obrazy.sh` | tabela dssim z werdyktem i kodem wyjścia, dekodowanie WebP i AVIF |
| `scripts/mapa-roznic.sh` | zestawienie oryginał, wariant i mapa różnic w jednym pliku PNG |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dssim` · danaco-id-0961 · plik `SKILL.md`
