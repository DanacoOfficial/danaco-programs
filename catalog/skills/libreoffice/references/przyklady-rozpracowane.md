---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/przyklady-rozpracowane.md
temat: "Rozpracowane zlecenia na plikach Office: zły dokument klienta do wzorca, oferta od zera z koncepcji, seria pism z danych, poprawki klienta, arkusz z kodu, zmiana identyfikacji wzorca"
---

# Rozpracowane przykłady

Kiedy czytać ten plik: gdy chcesz zobaczyć całą drogę od zlecenia do wyniku z poleceniami, pomiarami i oceną;
przed pierwszą pracą z nowym rodzajem pliku, żeby skopiować kolejność kroków.

Wszystkie liczby i zrzuty pochodzą z uruchomień na tym serwerze. Zrzuty obejrzano narzędziem Read.

## Spis treści

1. Zły dokument klienta do wzorca
2. Oferta od zera: koncepcja, Markdown, wzorzec
3. Seria pism z danych
4. Poprawki klienta: co się zmieniło
5. Arkusz z kodu: `###`, wartości i format
6. Zmiana identyfikacji wzorca

## 1. Zły dokument klienta do wzorca

**Zlecenie:** „Klient przysłał raport w Wordzie, wygląda tragicznie. Doprowadź do porządku, ma wyglądać jak nasze
dokumenty.”

**Wejście:** `przyklad-zly-dokument.py` buduje plik z wadami typowymi (22 akapity).

```
python-dokumenty-2 przyklad-zly-dokument.py zly.docx
python-dokumenty-2 kontrola-struktury.py zly.docx
python-dokumenty-2 kontrola-wizualna.py zly.docx --katalog kw-zly
```

**Diagnoza (liczby):** 2 błędy i 10 uwag: cały tekst w stylu Normal, 6 „nagłówków” pogrubionym akapitem, 4 puste
akapity, 100% przebiegów z krojem i kolorem wpisanym wprost, 10 akapitów z numerem lub punktorem wpisanym ręcznie,
2 proste cudzysłowy, dywiz zamiast myślnika, 2 podwójne spacje, 7 spójników na końcu wierszy, obraz bez opisu, tabela
bez wiersza nagłówka. Zrzut: tytuł czerwony wersalikami, krój Aptos wrócił jako Noto Serif (Aptos nie ma tu
zamiennika), tabela z pełną siatką, dwie strony.

**Plan (bez zapisu):** `przelej-do-szablonu.py zly.docx szablon-raport.docx wynik.docx --plan` wypisuje klasyfikację:
tytuł 1, podtytuł 1, nagłówek 1 ×4, nagłówek 2 ×1, punkty 3, numerowane 3, obraz 1, podpis rysunku 1, podpis tabeli 1,
tabela 1, puste 4, zwykłe 2. Największy rozmiar nagłówków (16 pt) stał się poziomem 1, 13 pt poziomem 2; numery „1.”,
„2.” przed nagłówkami zdjęto, bo numerację nadaje styl.

**Wykonanie:**

```
python-dokumenty-2 przelej-do-szablonu.py zly.docx szablon-raport.docx nap.docx
python-dokumenty-2 typografia-dokumentu.py nap.docx nap.docx          # 5 akapitów poprawionych
```

Obraz nadal nie ma opisu (błąd), więc dopisz go razem z tytułem właściwości (python-docx):

```python
d = Document("nap.docx")
d.inline_shapes[0]._inline.docPr.set("descr", "Wykres słupkowy: sprzedaż rośnie w czterech kolejnych kwartałach.")
d.core_properties.title = "Raport kwartalny: sprzedaż w III kwartale 2026"
```

**Kontrola i druga iteracja:** `kontrola-struktury.py`: 0 błędów, 0 uwag, style: Heading 1 ×4, Heading 2 ×1, List
Bullet ×3, List Number ×3, Caption, Podpis tabeli. `kontrola-wizualna.py`: `krotka-ostatnia-strona`: ostatnia strona
ma 3 wiersze (zrzut: lista numerowana rozdarta między strony). Poprawka: `keep_with_next` na pozycjach listy numerowanej
oprócz ostatniej; po niej strona 2 zaczyna się od nagłówka „Rekomendacje” z całą listą, 0 uwag. PDF/UA po poprawce opisu
obrazu: PASS (przed dopisaniem opisu: niezgodność klauzuli 7.3-1).

**Ocena:** liczby spadły z 2 błędów i 10 uwag do 0 i 0 w dwóch iteracjach; nagłówki są numerowane przez styl, tabela
ma poziome linie i nagłówek, kolor czerwony zniknął, krój ma zamiennik. Czego narzędzie nie zrobiło: nie zmieniło
treści, wersaliki w tytule („RAPORT KWARTALNY”) zostały, bo to treść klienta. Do raportu trafia lista tego, czego
nie przeniesiono (tu: nic), i decyzja o wersalikach do akceptacji.

## 2. Oferta od zera: koncepcja, Markdown, wzorzec

**Zlecenie:** „Przygotuj ofertę nr 118/2026 na dostawę i montaż systemu rejestracji w trzech lokalizacjach.”

**Koncepcja** (`koncepcja-dokumentu.md`):

| Pytanie | Odpowiedź |
|---|---|
| czytelnik i stan | dyrektor zakupów, porównuje cztery oferty, ma 3 minuty na ofertę |
| co ma zrobić | wybrać dostawcę i podpisać do 30 października |
| wniosek | cena, termin i zakres w pierwszych pięciu wierszach, reszta jako uzasadnienie |

Kierunki: A „cena i termin na górze, warunki niżej”; B „historia dostawcy, potem cena”; C „porównanie wariantów”.
Wybrano A (oferta służy do wyboru, pierwszy ekran decyduje). Forma wynikająca z wyboru: pole wyróżnienia na górze
z ceną, terminem i ważnością; tabela ceny jako pierwszy rozdział; harmonogram jako lista numerowana; warunki na końcu.

**Wykonanie:** treść w Markdown (YAML z tytułem, podtytułem, autorem i datą; cytat blokowy jako pole wyróżnienia;
tabela z `Table:` jako podpis; lista numerowana), potem:

```
python-dokumenty-2 md-do-szablonu.py oferta.md szablon-raport.docx oferta.docx
python-dokumenty-2 typografia-dokumentu.py oferta.docx oferta.docx
python-dokumenty-2 kontrola-struktury.py oferta.docx
python-dokumenty-2 kontrola-wizualna.py oferta.docx --katalog kw-oferta
```

**Co pokazał zrzut (dwa błędy wychwycone wzrokiem, nie maszyną):**

1. Stopka niosła tekst wzorca („Raport kwartalny · III kwartał 2026”). Poprawka w narzędziu: stopka dostaje
   tytuł dokumentu (`--stopka` zmienia tekst), numer strony zostaje. Po przelaniu zawsze czytaj stopkę i nagłówek.
2. W akapicie „… techniczne w specyfikacji” po poprawce typograficznej zniknęła spacja przed odsyłaczem (skrypt
   przetwarzał tylko przebiegi bez odsyłaczy, więc końcowa spacja wyglądała na koniec akapitu i została obcięta).
   Poprawka: skrypt czyta cały tekst akapitu razem z odsyłaczami i chroni spacje na brzegach. Po zmianie narzędzia
   zrzut potwierdził odstęp.

**Wynik:** 1 strona, 0 błędów i 0 uwag struktury, 0 uwag wizualnych; nagłówki numerowane 1–3, tabela z liczbami do
prawej, lista numerowana, pole wyróżnienia na górze.

**Ocena:** poprawny technicznie dokument nie wystarczy, jeśli odbiorca nie widzi decyzji w pierwszym ekranie; tu
widzi cenę, termin i ważność w polu wyróżnienia. Idea (kierunek A) wynika z funkcji oferty, nie z gustu.

## 3. Seria pism z danych

**Zlecenie:** „Wyślij tę ofertę do 20 odbiorców z listy w CSV, każdy dostaje własny plik PDF z imieniem i numerem.”

**Rozumowanie:** płaskie pola, bez pętli po tabeli: wystarcza `zamien-tekst.py`; nie ma powodu uruchamiać
LibreOffice 20 razy. Konwersja do PDF jedna, wsadowa.

```
python-dokumenty-2 zamien-tekst.py wzor.docx szablon.docx --mapa pola.json            # wzorzec -> pola {{…}}
tail -n +2 dane.csv | while IFS=';' read -r adresat numer; do …; done                 # jedno wywołanie na rekord
bash konwertuj.sh pdf pdf docx/*.docx
```

**Pomiary:** 20 plików DOCX z jednego szablonu: 1,6 s łącznie (80 ms na plik); konwersja wszystkich 20 do PDF jednym
wywołaniem: 3,9 s; ta sama konwersja plik po pliku kosztowałaby około 26 s (1,3 s na start LibreOffice na plik).

**Pułapka znaleziona przy budowie szablonu:** pole `oferty nr {{numer}}` miało 0 trafień przy pierwszej próbie, bo po
poprawce typograficznej między „nr” a numerem stoi twarda spacja, a wzorzec miał zwykłą. Narzędzia traktują teraz
spację we wzorcu jako zwykłą lub twardą. Kontrola kompletności: lista pól z szablonu (`{{…}}`), liczba zamian na pole
(0 oznacza błąd), brak `{{` w tekście PDF (`pdftotext`), dwa wylosowane pisma obejrzane jako PNG.

**Ocena:** 20 plików, 0 pól nierozwiązanych, ten sam wygląd co wzorzec; metoda nie zależy od liczby rekordów.

## 4. Poprawki klienta: co się zmieniło

**Zlecenie:** „Klient odesłał umowę. Co zmienił? Zgłoś mi liczby i zmiany słowne.”

```
lo.py porownaj umowa-v1.docx umowa-v2.docx porownanie.docx      # zmian śledzonych: 9
lo.py lista-zmian porownanie.docx
diff-pdf -v v1.pdf v2.pdf                                       # wygląd
```

**Odczyt (zmierzony na parze testowej):** 9 zmian: „B” zamienione na „C”, dopisane „ dodatkowych”, dodany akapit
„Nowy akapit.”, usunięty akapit z wynagrodzeniem wraz z listą i tabelą. Zmiana nazwy kontrahenta („Firmą B” na „Firmą C”)
to dwie zmiany (usunięcie i wstawienie), więc raport podaje treść zmian, nie samą liczbę. Zmiana samego pogrubienia
jednego słowa nie dała żadnej zmiany śledzonej (0), a `diff-pdf` zgłosił „1 of 1 pages differ”: wygląd sprawdza się
osobno.

**Do raportu:** zmiany słowne, zmiany liczb i dat osobno (najczęstsze błędy), usunięte akapity z wartością umowną,
różnice wyglądu. Plik oddawany dalej: zmiany zaakceptowane (`lo.py zmiany … akceptuj`), bo do PDF trafia tekst
wstawiony i usunięty naraz.

## 5. Arkusz z kodu: `###`, wartości i format

**Zlecenie:** „Zrób zestawienie kosztów 2026 do 2025 do arkusza.”

Pierwsza wersja (openpyxl): trzy kolumny, kwoty `#,##0.00`, domyślne szerokości. `kontrola-wizualna.py` zgłosiła
błąd `kratki-w-komorce` (strona 1: `###` w komórce); `pdftotext` pokazał „Energia ### ###”. Poprawka: szerokości
kolumn 16, ponowna kontrola: 0 błędów, 0 uwag.

Kwoty z formułami: `kontrola-struktury.py` zgłasza `wzory-bez-wartosci`, więc po zapisie `lo.py przelicz`,
potem odczyt `data_only=True` (suma 142,48 w przepisie z `arkusze-xlsx.md`). Format liczby kwot po stronie pliku:
`#,##0.00`, u odbiorcy w Polsce „1 234 567,89”.

**Ocena:** dwa błędy, które nie dają wyjątku ani kodu błędu (puste wartości, `###` na wydruku), wykryto maszynowo;
bez kontroli arkusz wyglądałby poprawnie w kodzie i źle w użyciu.

## 6. Zmiana identyfikacji wzorca

**Zlecenie:** „Klient ma bordowy znak i krój Arial. Zrób nasz raport w jego barwach.”

```
SZABLON_AKCENT=8A2D3B SZABLON_ATRAMENT=2A1A1E SZABLON_TLO=F6EEEF SZABLON_KRESKA=D9C9CC \
SZABLON_PRZYGASZONY=6B5A5E SZABLON_SERIA_TLA=A58A90 \
SZABLON_KROJ_TEKSTU=Arial SZABLON_KROJ_NAGLOWKOW="Times New Roman" \
python-dokumenty-2 buduj-szablony.py nowy raport zestawienie
```

Zrzut: nagłówki w Times New Roman, tekst w Arial, linie, punktory i wyróżnienie w bordowym, wykres z jednym słupkiem
w kolorze akcentu. **Kontrast** (policzony): akcent `#8A2D3B` na białym 8,3:1, na tle `#F6EEEF` 7,3:1, przygaszony
`#6B5A5E` na białym 6,5:1, seria tła `#A58A90` na białym 3,2:1: wszystko powyżej progów 4,5:1 (tekst) i 3:1 (grafika).
Kolor trzeba zmierzyć, bo ładny odcień bywa poniżej progu.

**Ocena:** cały zestaw (raport, zestawienie) przebudowany jedną komendą, bez malowania akapitów; zmiana wygląda jak
decyzja projektowa, bo wszystkie elementy zmieniły się razem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/przyklady-rozpracowane.md`
