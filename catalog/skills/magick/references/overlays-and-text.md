---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/overlays-and-text.md
temat: "Tekst, znak wodny i ramka na obrazie: czytelność, polskie znaki, krój, kontrast"
---
# Nakładki: tekst, znak wodny, ramka

Kiedy czytać ten plik: kładziesz napis, logo, znak wodny albo ramkę na zdjęciu. Pełny komplet grafik social z kontrolą kontrastu robi `scripts/social-grafiki.sh`; pojedyncze nakładki robi `scripts/nakladki.sh`.

```bash
bash $SKILL_DIR/scripts/nakladki.sh napis zdjecie.jpg wy.jpg "Zażółć gęślą jaźń" dol 5     # napis, 5% szerokości
bash $SKILL_DIR/scripts/nakladki.sh znak  zdjecie.jpg wy.jpg "© Nazwa firmy" kafelki 25  # znak wodny po przekątnej, krycie 25%
bash $SKILL_DIR/scripts/nakladki.sh znak  zdjecie.jpg wy.jpg logo.png rog 60              # logo w rogu
bash $SKILL_DIR/scripts/nakladki.sh ramka zdjecie.jpg wy.jpg 5 '#f4f1ea'                  # passe-partout 5% z cienką linią
```

## Tekst: cztery zasady

1. **Rozmiar od szerokości obrazu, nie od liczby punktów z pamięci.** Nagłówek ma 4–6% szerokości obrazu, tekst pomocniczy 2,2–3%. Obraz 900 px z napisem 12 pt to napis nieczytelny po zmniejszeniu do podglądu 400 px.
2. **Kontrast w najgorszym miejscu pod tekstem, nie średnio.** Próg WCAG: 4,5:1 dla zwykłego tekstu, 3:1 dla dużego (od ok. 24 px albo 19 px pogrubionego). Zdjęcie z jasną chmurą pod jedną literą ma średnio dobry kontrast i nieczytelny napis. Pod tekst kładź miękki gradient przyciemniający zakończony nad tekstem (`nakladki.sh napis` to robi), nie prostokąt na całą szerokość i nie obrys, który zabrudza zdjęcie.
3. **Cień drugim zabezpieczeniem.** Rozmyty cień (`-shadow 70x3+0+3`) odcina litery od tła bez widocznej obwódki. Twardy obrys i cień o promieniu większym niż 3 px wyglądają jak szablon z lat 2000.
4. **Wyrównanie do lewej i do jednej linii** z logo i marginesem 4–8% szerokości. Tekst na środku sprawdza się tylko przy jednym krótkim haśle.

## Polskie znaki

- Krój musi mieć ogonki. `DejaVu-Sans` i `DejaVu-Sans-Bold` mają, więc są bezpiecznym ustawieniem domyślnym; sprawdź inny: `magick -list font | grep -i NAZWA`, potem napisz próbkę `Zażółć gęślą jaźń ĄĆĘŁŃÓŚŹŻ` i obejrzyj (`Read`). Krój bez ogonków podmienia znaki z innego kroju albo rysuje kwadraty.
- Tekst przekazuj w UTF-8 w apostrofach. W skryptach ustaw `LC_ALL=C` tylko dla liczb; ogonki w argumentach zostają bez zmian.
- Zawijanie: `caption:` łamie tekst w polu o zadanej szerokości (`-size 800x`); `label:` robi jeden wiersz. Polskie wyrazy jednoliterowe (i, o, u, w, z, a) nie powinny zostać na końcu wiersza; wstaw twardą spację (U+00A0) po nich w treści.
- Dla marki użyj kroju marki z pliku: `-font /ścieżka/Krój.ttf`, a ścieżkę sprawdź przed użyciem.

## Znak wodny

| Cel | Wariant | Krycie |
|---|---|---|
| podpis autora, zdjęcia na stronie | róg (prawy dolny), 12–18% szerokości | 40–60% |
| ochrona przed użyciem bez zgody | kafelki po przekątnej (−28°) przez całe zdjęcie | 20–30% |
| podgląd wersji do akceptacji | kafelki, krycie 25%, krój pogrubiony | 25% |

Znak w rogu można odciąć kadrem; kafelki przez cały obraz tylko utrudniają użycie i psują wygląd, więc stosuj je do podglądów, nie do opublikowanych zdjęć. Znak w rogu umieszczaj tam, gdzie tło jest spokojne, i sprawdź kontrast logo ≥ 3:1 (inaczej podkładka albo wariant negatywowy). Nigdy nie wstawiaj znaku w środek ważnego obiektu.

## Ramka

Passe-partout o grubości 3–6% krótszego boku, w kolorze ciepłej bieli (`#f4f1ea`) zamiast czystej bieli (`#fff` wygląda na ekranie jak dziura w stronie), z cienką linią w odstępie około 1/3 grubości, daje wrażenie oprawy bez ozdobników. Cienie pod ramką i podwójne obwódki w kolorach marki zwykle szkodzą.

## Kontrola po nałożeniu

1. Zmniejsz wynik do 400 px (`magick wy.jpg -resize 400x test.png`) i obejrzyj: czy napis nadal się czyta?
2. Obejrzyj wycinek w 100% (`arkusz-porownawczy.sh` ze zmienną `WYCINEK`): cień i gradient nie mogą mieć widocznych pasów (banding); przy pasach dodaj `-dither FloydSteinberg` albo szum 1–2% przed zapisem JPEG.
3. Zmierz kontrast najjaśniejszego bloku pod tekstem: `social-grafiki.sh` robi to dla bloków 24×8; dla pojedynczego pola `python-ocena` (`kontrast-napisu.py`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/overlays-and-text.md`
