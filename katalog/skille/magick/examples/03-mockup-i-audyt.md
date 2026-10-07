# Przykład 3: logo na ścianie ze zdjęcia (mockup) i audyt plików przed publikacją

**Mockup.**
```bash
resvg -w 1600 war/logo-mono-czarne.svg mural.png
bash scripts/wstaw-w-perspektywe.sh zdjecie.jpg mural.png "120,300 600,400 600,600 120,630" mural.jpg nadruk 0.85
```
Wynik: `czworokąt ~486×265 px; grafika po dopasowaniu 1728×942 (margines 8%)`, `średnie światło
podłoża ×0.54`. Bez dopasowania logo 3,9:1 zostałoby rozciągnięte w polu 1,8:1 (pierwsza wersja
skryptu tylko ostrzegała: „proporcje 0,47”). Detal: `mural-perspektywa.jpg` – faktura trawertynu
i spoiny przebijają przez farbę (tryb `nadruk`), logo leży w płaszczyźnie ściany.

**Audyt.**
```bash
bash scripts/kontrola-obrazu.sh zgps.jpg cmyk.jpg social/og.jpg
```
Wykrył (pliki przygotowane celowo): EXIF Orientation=6, współrzędne GPS (52°13′N 21°0′E), autora
w metadanych, CMYK w JPEG na WWW, jakość JPEG 95 (za wysoka), 3,1% przepalonego nieba w OG.
