---
skill: tlo-svg
danaco-id: danaco-id-0617
program: tlo-svg
plik: references/osadzanie-na-stronie.md
temat: "Osadzanie teł tlo-svg na stronie: hero, przekładki, wydajność, dostępność"
---

# Osadzanie teł tlo-svg na stronie: hero, przekładki, wydajność, dostępność

## Kiedy czytać ten plik

Czytaj go, gdy wstawiasz wygenerowane tło do HTML i CSS: hero z blobem, fala między sekcjami, tło w regule CSS, PNG zamiast SVG z filtrem, a także gdy fala wygląda na rozciągniętą w pionie albo
strona zwalnia przy przewijaniu. Gotowe fragmenty: `assets/hero-sekcja.html`, `assets/przekladka-fali.html`.

## Spis treści

- Hero z tłem i blobem
- Przekładka falą
- Tło w CSS
- Wydajność i filtry
- Dostępność

## Hero z tłem i blobem

`assets/hero-sekcja.html` składa sekcję: tło SVG na całą szerokość (`object-fit: cover`), treść nad nim i blob z przezroczystym tłem za ilustracją. Ilustracje i tła dekoracyjne dostają `alt=""` i
`aria-hidden="true"`; obraz widoczny w pierwszym ekranie nie dostaje `loading="lazy"` (LCP) i ma `width` oraz `height` (bez przesunięć układu). Jeden styl ilustracji na witrynę; kolor akcentu ilustracji
równy kolorowi marki; mocne tła (siatka, rozmyte) tylko w hero i CTA, reszta sekcji spokojna.

## Przekładka falą

`tlo-svg fale --kolory "#kolor-poprzedniej-sekcji,#kolor-następnej" --wys 160 -o przekladka.svg`: pierwszy kolor to tło fali (poprzednia sekcja), drugi kolor to wypełnienie fali (następna sekcja). Fala ma domyślnie
`preserveAspectRatio="none"`, więc rozciąga się na szerokość sekcji przy stałej wysokości: osadzaj ją jako tło o stałej wysokości (`height: 5rem; background: url(…) center / 100% 100%`), nie jako
`object-fit: cover`, bo inaczej będzie wyglądać na rozciągniętą w pionie. Przy odwróconej kolejności sekcji użyj `--pozycja gora`.

## Tło w CSS

`tlo-svg siatka --kolory "…" --css > tlo.css` zapisuje regułę `.tlo-svg` z obrazem w data-URI; wygodne dla małych teł bez dodatkowego żądania HTTP. Duże tła trzymaj w pliku, bo data-URI nie jest
buforowane osobno.

## Wydajność i filtry

`--szum` i `--rozmycie` używają filtrów SVG, które obciążają GPU przy przewijaniu dużych powierzchni. Na pełny ekran wyrenderuj PNG (`-o tlo.png --png-szer 2560`), potem zamień na WebP lub AVIF
(`cwebp`, `avifenc`). Siatka 1200×630 z szumem 0,05 jako PNG to około 690 KB, więc do WWW przekoduj. Fale i blob bez filtrów to 400–1300 B SVG.

## Dostępność

Tło nie niesie informacji, więc tekst nad nim musi mieć kontrast co najmniej 4,5:1 na najjaśniejszym i najciemniejszym miejscu tła (APCA lub WCAG, program `apca-kontrast`). Przy `prefers-reduced-motion`
tła są statyczne i nic nie wymaga wyłączania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tlo-svg` · danaco-id-0617 · plik `references/osadzanie-na-stronie.md`