---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/uklad-i-style.md
temat: "Układ strony i style dokumentu: siatka, hierarchia, listy, tabele, obrazy, nagłówek i stopka, wzorce z assets i zmiana identyfikacji"
---

# Układ strony i style

Kiedy czytać ten plik: przy budowie albo poprawie wyglądu dokumentu: marginesy, nagłówki, listy, tabele,
obrazy, stopka; przy wyborze i modyfikacji wzorca z `assets/`.

## Spis treści

1. Styl zamiast formatowania
2. Strona i marginesy
3. Hierarchia nagłówków
4. Listy
5. Tabele
6. Obrazy i wykresy
7. Nagłówek, stopka, wyróżnienie
8. Wzorce i zmiana identyfikacji
9. Anatomia pierwszej strony raportu
10. Słabo i dobrze

## 1. Styl zamiast formatowania

Styl to nazwana rola akapitu (nagłówek, tekst, podpis tabeli). Formatowanie ręczne to krój, rozmiar lub kolor
wpisany w jednym akapicie. Różnica jest praktyczna: zmiana jednego stylu poprawia setki akapitów, formatowanie
ręczne trzeba poprawiać po kolei i zawsze któryś akapit zostanie.

- Każdy akapit ma styl o nazwie oznaczającej rolę. Kolor i rozmiar żyją w stylu, nie w przebiegu.
- W akapicie zostają tylko pogrubienie, kursywa i odsyłacze: wyróżnienia zdań, nie wygląd.
- Styl dodajesz tylko dla nowej roli (np. „Dane nadawcy” w piśmie), nigdy dla jednej zmiany wyglądu.
- Style wbudowane (Title, Heading 1–3, Caption, List Bullet, List Number, Header, Footer) zachowaj pod ich
  nazwami: edytory mapują je na nawigację, spis treści, listę i tagi dostępności PDF/UA.
- Identyfikator stylu zapisuj bez polskich znaków i spacji (`Wyroznienie`); nazwa widoczna może mieć polskie litery.

Wykaz stylów we wzorcach:

| Wzorzec | Style |
|---|---|
| raport | Title, Subtitle, Metadane, Nagłówek bez numeru, Heading 1–3 (numerowane 1., 1.1, 1.1.1), Normal, Wyróżnienie, List Bullet, List Bullet 2, List Number, Caption, Podpis tabeli, Tabela tekst, Tabela liczba, TOC 1, TOC 2, Header, Footer; styl tabeli „Tabela dane” |
| pismo | Dane nadawcy, Miejscowość i data, Adresat, Temat pisma, Treść pisma, Podpis, Nadawca, Footer |
| umowa | Title, Subtitle, Strony umowy, Paragraf umowy („§ 1.”), Ustęp umowy („1.”), Punkt umowy („1)”), Litera umowy („a)”), Footer |

## 2. Strona i marginesy

| Dokument | Format | Marginesy (lewy / prawy / góra / dół) | Uwagi |
|---|---|---|---|
| raport, oferta | A4 pionowo | 27 / 27 / 25 / 22 mm | blok tekstu 156 mm, ok. 88 znaków w wierszu przy 11 pt |
| pismo | A4 | 30 / 35 / 22 / 20 mm | szerszy lewy margines na dziurkowanie, węższy blok tekstu |
| umowa | A4 | 25 / 25 / 25 / 22 mm | wyrównanie obustronne z dzieleniem wyrazów |
| arkusz do druku | A4 | 15 / 15 / 23 / 23 mm (0,6 cala bok) | dopasowanie do szerokości strony, powtarzany nagłówek |
| prezentacja | 16:9, 13,33 × 7,5 cala | pole treści 0,9 cala od lewej i prawej | krawędzie bezpieczne ≥ 0,4 cala |

Odległość nagłówka i stopki od krawędzi 11–12 mm. Jedna sekcja w dokumencie, chyba że jest powód do zmiany
orientacji (szeroka tabela na stronie poziomej). Strona domyślna bibliotek to Letter; ustaw A4 jawnie
(`Mm(210)`, `Mm(297)`).

## 3. Hierarchia nagłówków

- Trzy poziomy wystarczają prawie zawsze. Czwarty poziom oznacza zwykle, że dokument trzeba podzielić.
- Nagłówki numerowane przez styl (definicja listy wielopoziomowej powiązana ze stylami Heading 1–3), nie wpisane
  w tekst. Numer wpisany ręcznie rozjeżdża się po pierwszym wstawionym rozdziale.
- Nagłówek jest „razem z następnym” (keep with next), bo inaczej zostaje sam na dole strony.
- Poziom nagłówka niesie struktura, nie wygląd: nie bierz Heading 3, bo jest mniejszy.
- Nagłówek-wniosek („Sprzedaż rośnie, ale spada udział nowych klientów”) niesie więcej niż nagłówek-temat
  („Wyniki sprzedaży”); w dokumentach decyzyjnych i prezentacjach stosuj pierwszy.

## 4. Listy

- Lista ze stylu (List Bullet, List Number) z definicją w numeracji, nie z ręcznie wpisanych znaków.
- Punktor w kolorze akcentu, tekst w kolorze tekstu; wcięcie 7 mm, wiszące 5 mm.
- 3–7 pozycji, jednakowa budowa gramatyczna, bez kropki przy fragmentach i z kropką przy pełnych zdaniach
  (jedno albo drugie w całej liście).
- Numerowana, gdy kolejność lub odwołanie ma znaczenie („zob. pkt 3”), punktowana w pozostałych przypadkach.
- Drugi poziom używany oszczędnie; trzeci oznacza, że lista jest tekstem, który warto przepisać.

## 5. Tabele

Wzorzec stylu „Tabela dane”: linia górna i dolna w kolorze akcentu (1 pt), poziome linie wewnętrzne w jasnej
szarości (0,5 pt), wiersz nagłówka pogrubiony na tle koloru tła, brak linii pionowych.

| Zasada | Dlaczego |
|---|---|
| tylko linie poziome, bez siatki | siatka dodaje szum; oko prowadzi wiersz |
| nagłówek wyróżniony wagą i tłem, powtarzany na kolejnych stronach | tabela dzieląca się na strony nadal jest czytelna |
| liczby wyrównane do prawej, jednakowa liczba miejsc po przecinku | porównanie cyfr w pionie |
| tekst do lewej, nagłówek kolumny tak samo jak jej zawartość | oś kolumny jest widoczna |
| jednostka w nagłówku („Przychód (mln zł)”), nie w każdej komórce | mniej szumu |
| wiersz sumy z linią nad nim i pogrubieniem | wynik odróżnia się od danych |
| szerokości kolumn zadane (mm), suma równa szerokości bloku tekstu | tabela nie wystaje i nie „pływa” |
| wiersze nie dzielą się między strony (`cantSplit`) | pojedynczy wiersz nie rozdarty na dwie strony |
| odstęp w komórce 3,5 pt góra i dół, 5 pt po bokach | oddech bez wysokich wierszy |
| do 7 kolumn w pionie | więcej wymaga strony poziomej albo podziału tabeli |

Podpis tabeli nad tabelą (styl „Podpis tabeli”, razem z następnym), podpis rysunku pod rysunkiem (styl Caption).
Numery podpisów jako pola `SEQ`, nie wpisane ręcznie.

## 6. Obrazy i wykresy

- Szerokość obrazu: pełny blok tekstu albo 2/3; wysokość nie przekracza 40% strony.
- Rozdzielczość efektywna ≥ 150 ppi przy rozmiarze w dokumencie (200 ppi do druku). Wykres jako obraz generuj
  przy 3× skali i zmniejszaj; napisy na wykresie nie mniejsze niż 8 pt po zmniejszeniu do rozmiaru w dokumencie.
- Tekst alternatywny opisuje funkcję obrazu, nie wygląd („Wykres słupkowy: sprzedaż rośnie z 31,4 do 48,2 mln zł”),
  obrazy czysto ozdobne mają pusty opis. W DOCX: atrybuty `descr` i `title` elementu `wp:docPr`.
- Wykres: jeden wyróżniony kolor (ostatni okres, wynik), reszta w przygaszonym; wartości podpisane na słupkach,
  siatka lekka, bez 3D i cieni, bez legendy, gdy jest jedna seria.
- Obraz i jego podpis są nierozdzielne (akapit obrazu „razem z następnym”).

## 7. Nagłówek, stopka, wyróżnienie

- Stopka długiego dokumentu: po lewej tytuł, po prawej „Strona X z Y” (pola `PAGE` i `NUMPAGES`), cienka linia
  nad nią. Tabulator prawy ustawiony na szerokość bloku tekstu.
- Pierwsza strona pisma bez nagłówka; dane firmy w stopce małym krojem (8 pt).
- Wyróżnienie (styl „Wyróżnienie”: pionowa linia akcentu po lewej, tło, wcięcie) służy jednemu wnioskowi na
  stronie. Wyróżnienie na wszystko przestaje wyróżniać.

## 8. Wzorce i zmiana identyfikacji

| Plik w `assets/` | Kiedy użyć |
|---|---|
| `szablon-raport.docx` | raport, oferta, notatka, instrukcja: tytuł, pole wniosków, nagłówki numerowane, wykres, tabela, listy |
| `szablon-pismo.docx` | pismo urzędowe i firmowe w układzie polskim |
| `szablon-umowa.docx` | umowa, regulamin, porozumienie: numeracja §, ust., pkt, lit., podpisy |
| `szablon-zestawienie.xlsx` | zestawienie z formułami, formatami liczb, paskami danych, wykresem, ustawieniem druku |
| `szablon-prezentacja.pptx` | prezentacja 16:9: układy: tytułowy, treści, dwóch kolumn, sam tytuł (pod tabelę), sekcji |

Wypełnianie wzorca (python-docx): otwórz plik, usuń treść ciała bez ostatniego `sectPr`, dodawaj akapity ze
stylami. `przelej-do-szablonu.py` robi to z cudzym plikiem. Skrócony wzór:

```python
doc = Document("szablon-raport.docx")
cialo = doc.element.body
for element in list(cialo)[:-1]:
    cialo.remove(element)
doc.add_paragraph("Tytuł", style="Title")
doc.add_paragraph("Treść akapitu.")
```

Zmiana identyfikacji (kolory i kroje całego zestawu) bez malowania akapitów: zmienne środowiskowe
`SZABLON_AKCENT`, `SZABLON_ATRAMENT`, `SZABLON_TEKST`, `SZABLON_PRZYGASZONY`, `SZABLON_TLO`, `SZABLON_KRESKA`,
`SZABLON_SERIA_TLA`, `SZABLON_KROJ_TEKSTU`, `SZABLON_KROJ_NAGLOWKOW` i ponowne uruchomienie
`scripts/buduj-szablony.py`. Sprawdzone na zestawie z burgundowym akcentem i krojami Arial i Times New Roman:
raport przebudował się w całości. Po zmianie koloru zmierz kontrast pary (kryteria-jakosci.md, rozdz. 5).

## 9. Anatomia pierwszej strony raportu

Co robi każdy element strony 1 w `szablon-raport.docx` i dlaczego jest tam, gdzie jest:

| Element | Rozmiar i kolor | Funkcja |
|---|---|---|
| Tytuł | Calibri 30 pt pogrubiony, atrament | nazwa dokumentu, najsilniejszy element strony |
| Podtytuł z linią | 13 pt przygaszony, linia akcentu 1,5 pt | zakres; linia oddziela blok tytułowy od treści |
| Metadane | 9 pt przygaszone | dział, data, wersja: czytane tylko wtedy, gdy potrzebne |
| „Najważniejsze wnioski” i wyróżnienie | 13 pt, tło koloru tła, linia akcentu | wniosek w pierwszych pięciu wierszach |
| Nagłówek 1 | 17 pt, numerowany | początek treści właściwej |
| Tekst | Cambria 11 pt, interlinia 1,3 | treść, 88 znaków w wierszu |

## 10. Słabo i dobrze

| Słabo | Dobrze |
|---|---|
| tytuł 14 pt pogrubiony w Normal | styl Title 30 pt, podtytuł z linią akcentu |
| tabela z pełną siatką `Table Grid` | styl „Tabela dane”: poziome linie, nagłówek na tle |
| liczby wyśrodkowane, różne miejsca po przecinku | prawe wyrównanie, dwa miejsca |
| wykres wszystkie słupki w innym kolorze | jeden kolor wyróżnia wynik, reszta przygaszona |
| kolor czerwony nagłówków, niebieski linków, zielony pól | jeden akcent, reszta neutralna |
| numery stron wpisane ręcznie | pola `PAGE` i `NUMPAGES` w stopce |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/uklad-i-style.md`
