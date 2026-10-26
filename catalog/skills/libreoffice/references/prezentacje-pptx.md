---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/prezentacje-pptx.md
temat: "Prezentacje PPTX i ODP: tytuł-wniosek, układy zamiast luźnych pól, rozmiary, wykres natywny, budowa z wzorca python-pptx, kontrola zrzutem slajdów"
---

# Prezentacje PPTX

Kiedy czytać ten plik: przy budowie nowej prezentacji, poprawie cudzej (zbyt gęste slajdy, rozsypane pola,
4:3 zamiast 16:9) i przy każdej zmianie, po której slajdy trzeba obejrzeć.

## Spis treści

1. Zasady slajdu
2. Wzorzec i układy
3. Budowa z wzorca: python-pptx
4. Wykres, tabela, obraz
5. Kontrola
6. Pułapki

## 1. Zasady slajdu

| Zasada | Próg | Dlaczego |
|---|---|---|
| tytuł to wniosek, zdanie z orzeczeniem | „Sprzedaż wzrosła o 12%, ale spadł udział nowych klientów” | slajd mówi, co widzimy; tytuł-temat („Wyniki”) każe zgadywać |
| jedna myśl na slajd | do 60 słów (twardy limit 90) | sala czyta albo słucha; oba naraz nie działają |
| treść | ≥ 18 pt (wzorzec 24 pt), nic poniżej 14 pt | czytelność z końca sali |
| punkty | 3–5 na slajd | więcej to tekst, nie slajd |
| wykres zamiast tabeli liczb, gdy liczy się trend lub proporcja | jeden wyróżniony kolor | wzrok ma jedno miejsce docelowe |
| wartość na słupku zamiast legendy i osi | podpis 13 pt pogrubiony | odczyt bez przenoszenia wzroku |
| obraz z tekstem alternatywnym | opis funkcji obrazu | dostępność |
| ostatni slajd to decyzja lub następny krok | „Zarząd powinien rozstrzygnąć trzy sprawy” | „Dziękuję za uwagę” nie niesie treści |
| notatki prelegenta w notatkach, nie na slajdzie | `notes_slide` | slajd zostaje lekki |

Kolejność argumentu: tytuł-wniosek, dowód (wykres lub trzy punkty), konsekwencja. Prezentacja dla decydentów
zaczyna się od wniosku, nie od agendy.

## 2. Wzorzec i układy

`assets/szablon-prezentacja.pptx`: 16:9 (13,33 × 7,5 cala), motyw z krojami Calibri i paletą atrament, akcent, przygaszony
(atrament, akcent, przygaszony), sześć układów:

| Układ | Zastosowanie | Pola |
|---|---|---|
| Title Slide | pierwszy slajd, tło atramentowe, tytuł 44 pt biały, pasek akcentu | tytuł, podtytuł |
| Title and Content | argument w punktach | tytuł 32 pt, treść 24 pt z punktorami w kolorze akcentu |
| Two Content | punkty i wykres albo obraz obok siebie | tytuł, lewa kolumna 5,9 cala, prawa 5,2 cala |
| Title Only | tytuł i własny element (tabela, wykres na całą szerokość) | tytuł |
| Section Header | zmiana części, tło atramentowe | tytuł 38 pt, krótki opis |
| Blank | rzadko: pełna ilustracja | brak |

Pola układu niosą krój, rozmiar i kolor (w `lstStyle` pola układu i w stylach wzorca slajdów); slajd ich nie
powtarza. Zmiana układu slajdu przenosi wtedy jego zawartość razem z wyglądem.

## 3. Budowa z wzorca: python-pptx

Najszybsza droga: plan w JSON i `scripts/prezentacja-z-wzorca.py`. Skrypt usuwa slajdy przykładowe wzorca, tworzy
slajdy z układów, wpisuje tekst w pola układu, buduje wykres natywny i tabelę, dodaje notatki, kopiuje numer slajdu
i usuwa puste pola zastępcze.

```
python-dokumenty-2 prezentacja-z-wzorca.py plan.json szablon-prezentacja.pptx wynik.pptx
```

```json
[{"uklad": "Title Slide", "tytul": "Koszty i energia", "podtytul": "Podsumowanie III kwartału 2026"},
 {"uklad": "Title and Content", "tytul": "Koszty spadły o 8%, ale rosną ceny energii",
  "punkty": ["Koszty stałe: 3,1 mln zł (-8%)", "Energia: +14% r/r"], "notatki": "Zacznij od liczby."},
 {"uklad": "Two Content", "tytul": "Energia jest jedyną pozycją, która rośnie", "punkty": ["Energia: 0,9 mln zł"],
  "wykres": {"kategorie": ["Energia", "Płace"], "wartosci": [0.9, 1.6], "wyroznij": 0}},
 {"uklad": "Title Only", "tytul": "Trzy pozycje stanowią 72% kosztów",
  "tabela": [["Pozycja", "Kwota (mln zł)"], ["Płace", "1,6"], ["Energia", "0,9"]]}]
```

Ręczna budowa (python-pptx), gdy plan JSON nie wystarcza:

```python
prez = Presentation("szablon-prezentacja.pptx")
uklady = {u.name: u for u in prez.slide_layouts}
slajd = prez.slides.add_slide(uklady["Title and Content"])        # slajdy przykładowe usuń jak w skrypcie
slajd.shapes.title.text = "Koszty spadły o 8%, ale rosną ceny energii"
slajd.placeholders[1].text_frame.text = "Koszty stałe: 3,1 mln zł (-8%)"
slajd.notes_slide.notes_text_frame.text = "Zacznij od liczby, potem przyczyna."
prez.save("wynik.pptx")
```

Zasady:

- Slajd z układu (`add_slide`), tekst w polach układu. Luźne pola tekstowe tylko dla elementu, którego układ nie ma.
- Niewypełnione pola zastępcze usuń (`pole._element.getparent().remove(pole._element)`); puste pole to
  „Kliknij, aby dodać tekst” w edytorze. `kontrola-struktury.py` zgłasza je jako błąd.
- Nie ustawiaj kroju i koloru na poziomie przebiegu, jeśli rolę niesie pole układu.
- Własny układ (np. trzy kolumny z liczbami) dodaj do wzorca, a nie jako zestaw pól na slajdach: wtedy zmiana
  motywu zmienia wszystkie.
- Wymiary slajdu zmienione po utworzeniu nie przesuwają pól układów: geometrię poprawiasz w każdym układzie.
- Stylowanie tekstu pola układu zapisuj w `a:lstStyle/a:lvl1pPr/a:defRPr` pola układu; `paragraph.font` ustawione na
  polu układu trafia do `a:pPr/a:defRPr`, którego slajdy nie dziedziczą (zmierzone: tytuł slajdu tytułowego został
  ciemny na ciemnym tle, dopóki styl nie trafił do `lstStyle`).

Zmiana tekstu w istniejącej prezentacji: `zamien-tekst.py` (zachowuje formatowanie i pola). W pliku binarnym
ODP: LibreOffice, po stronie slajdu `slajd.createReplaceDescriptor()` i `slajd.replaceAll(opis)`.

## 4. Wykres, tabela, obraz

**Wykres natywny**: `shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, cx, cy, CategoryChartData)` w miejscu
pola układu (pole usuń). Format: bez tytułu i legendy przy jednej serii, szczelina słupków 60%, wartości nad słupkami
13 pt pogrubione w kolorze atramentu, oś wartości ukryta, jedna kategoria wyróżniona kolorem akcentu, reszta `#7A949E`.

**Tabela**: układ „Title Only”, szerokość 11,5 cala, wiersz 0,6 cala, tekst 18 pt; nagłówek na tle koloru tła
z pogrubieniem, tylko dolne linie wierszy (jasna szarość), liczby do prawej. Do 6 wierszy i 5 kolumn; więcej to
załącznik, nie slajd. Linie komórek ustawia się w XML (`a:lnB`, bez linii pozostałych stron).

**Obraz**: szerokość pola, proporcje zachowane, tekst alternatywny w `cNvPr` (`descr`), obraz zdjęciowy ≥ 150 ppi
przy rozmiarze na slajdzie. Wykres z innego narzędzia jako obraz tylko wtedy, gdy nie da się zbudować natywnego.

## 5. Kontrola

1. `kontrola-struktury.py PLIK.pptx`: tytuł każdego slajdu, puste pola, kształty poza slajdem, obrazy bez opisu,
   tekst poniżej 14 pt, gęstość (> 90 słów), luźne pola tekstowe.
2. `kontrola-wizualna.py PLIK.pptx`: slajdy jako PNG (80 ppi), `arkusz.png` w dwóch kolumnach; zgłasza tekst
   zbyt nisko (poniżej 93% wysokości), krój bez zamiennika, drobny druk poniżej 12 pt, gęstość.
3. Obejrzyj `arkusz.png` narzędziem Read: rytm (powtarzalne marginesy, ten sam punkt startu tytułu), pustki, kolor
   akcentu użyty oszczędnie. Slajd budzący wątpliwość obejrzyj osobno (`strona-N.png`).
4. Przepisz tytuły slajdów jedno pod drugim: czy tworzą streszczenie prezentacji? Jeśli nie, wróć do koncepcji.

## 6. Pułapki

| Pułapka | Skutek | Obrona |
|---|---|---|
| `paragraph.font` na polu układu | styl niedziedziczony na slajdy | `lstStyle` pola układu |
| zmiana rozmiaru slajdu bez poprawy układów | pola wystają lub są przesunięte | geometria w układach |
| numer slajdu | nie pojawia się na slajdach z `add_slide` | skopiuj pole numeru z układu |
| pole zastępcze zostawione puste | „Kliknij, aby dodać tekst” w edytorze | usuń puste pola |
| tekst dłuższy niż pole | wystaje poza slajd; python-pptx nie dopasowuje czcionki | skróć tekst (to właściwa naprawa), nie zmniejszaj czcionki |
| 4:3 w nowej prezentacji | czarne pasy na ekranach 16:9 | 13,33 × 7,5 cala |
| krój spoza Calibri i Arial w pliku wysyłanym | inny krój u odbiorcy | krój z zamiennikiem metrycznym |
| LibreOffice zapisujący PPTX | przepisany pakiet, zmiany we wzorcu | edytuj python-pptx, LibreOffice tylko do renderu |
| wiele luźnych pól tekstowych | zmiana układu ich nie przenosi | pola układu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/prezentacje-pptx.md`
