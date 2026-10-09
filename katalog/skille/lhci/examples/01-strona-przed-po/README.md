# Przykład 01: strona oferty – audyt, naprawa, porównanie (mobile i desktop)

**Zadanie.** Strona `przed/` ma typowe grzechy: obraz JPEG 2400×1600 (812 KB) bez wymiarów i `alt`,
skrypt blokujący w `<head>`, arkusz z niedostępnego hosta, brak `lang` i `viewport`, szary tekst o
słabym kontraście, przycisk bez nazwy, link-obrazek bez tekstu, po załadowaniu długie zadanie 500 ms
i baner wstawiany nad treścią. Ocenić, naprawić (`po/`) i udokumentować zysk liczbami.

**Polecenia (sprawdzone 02.10.2026; lhci 0.15.1 z Lighthouse 12.6.1).**
```bash
L=/danaco-nexus/danaco-programs/katalog/skille/lhci; E=$L/examples/01-strona-przed-po
$E/przygotuj.sh        # obrazy (losowa „plazma”, rozmiary różnią się o kilka %): przed/hero.jpg ~800 KB; po/ jpg+webp 600/1200
$L/scripts/bramka-lhci.sh --dist $E/przed --wyniki przed          # 3 przebiegi, mobile, ~40 s
$L/scripts/bramka-lhci.sh --dist $E/po --wyniki po
$L/scripts/bramka-lhci.sh --dist $E/przed --wyniki przed-desktop --profil desktop --przebiegi 1
python3 $L/scripts/porownaj-raporty.py przed po
node $L/scripts/cls-terenowy.mjs http://127.0.0.1:PORT/index.html 3000   # strona przed/ podana przez http.server
```

**Wynik `przed` (mobile, kod 1, 9 błędów asercji):**
```
kategorie: performance=44 accessibility=34 best-practices=89 seo=82
LCP 5256 ms | CLS 0.000 | TBT 1841 ms | FCP 3199 ms | SI 4789 ms | waga 796 KiB | żądania 5
okazja: Serve images in next-gen formats (~3120 ms)
okazja: Eliminate render-blocking resources (~2507 ms)
okazja: Properly size images (~1910 ms)
[error] image-alt, html-has-lang, viewport, color-contrast, largest-contentful-paint, total-blocking-time, kategorie…
```
**Wynik `po` (mobile, kod 0):** `performance=100 accessibility=100 best-practices=96 seo=100`,
`LCP 904 ms | CLS 0.000 | TBT 0 ms | FCP 676 ms | waga 34 KiB`.

**Porównanie (`porownaj-raporty.py przed po`):** performance +56, accessibility +66, seo +18,
LCP −83 %, TBT −100 %, FCP −79 %, Speed Index −86 %, waga −96 % → „bez regresji”, kod 0;
odwrotnie (`po przed`) → „REGRESJA”, kod 1.

**Lekcja o CLS.** Baner wstawiany 300 ms po `load` przesuwa treść, ale profil **mobile** (symulowane
dławienie) pokazał **CLS 0.000**. Ta sama strona w profilu **desktop**: **CLS 0.144** (performance 75,
TBT 412 ms), a pomiar w prawdziwej przeglądarce (`cls-terenowy.mjs`, PerformanceObserver): **0.186**.
Wniosek: przesunięcia późne i po interakcji sprawdzaj dodatkowo desktopem i pomiarem terenowym, nie
ufaj samemu „0” z laboratorium.

**Naprawy (`po/index.html`)**: `lang`, `viewport`, `<title>` i `description`; obraz w `<picture>`
(WebP + JPEG, 600/1200 w `srcset`, `width/height`, `alt`, `fetchpriority="high"`, `preload`);
skrypt `defer` i bez długich zadań; baner w zarezerwowanym miejscu (`min-height`); kontrast; przycisk
i link z tekstem; usunięty zewnętrzny arkusz.
