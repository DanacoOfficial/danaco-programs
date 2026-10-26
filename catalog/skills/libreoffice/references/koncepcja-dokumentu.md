---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/koncepcja-dokumentu.md
temat: "Etap koncepcji dokumentu przed wykonaniem: czytelnik, rdzeń, kilka różnych idei struktury i formy, test koncepcji, banały dokumentów do ominięcia"
---

# Koncepcja dokumentu: najpierw idea, potem plik

Kiedy czytać ten plik: gdy dokument powstaje od zera albo jest przebudowywany (raport, oferta, umowa, pismo,
prezentacja, arkusz dla odbiorcy), zanim wybierzesz układ, kolory i krój. Przy zmianie jednego słowa w cudzym
pliku koncepcji się nie robi.

Typowy błąd agenta: dokument poprawny technicznie (style, A4, spis treści), ale płaski: te same nagłówki
„Wprowadzenie”, „Wyniki”, „Podsumowanie”, tabela tam, gdzie wystarczyłoby zdanie, kolor z palety biurowej. Czytelnik
nie wie po pierwszej stronie, co ma zrobić. Koncepcja rozwiązuje to przed pracą w programie, nie po niej.

Ogólna metoda kreatywna (rdzeń, złoża znaczeń, kilka idei, test) jest w skillu `myslenie-koncepcyjne`; tu jest jej
wersja dla dokumentów.

## 1. Rdzeń: trzy zdania, zanim otworzysz edytor

| Pytanie | Przykład odpowiedzi (raport kwartalny) |
|---|---|
| Kto to przeczyta i w jakim stanie? | zarząd, 5 minut między spotkaniami, chce decyzji, nie opisu |
| Co ma zrobić po lekturze? | zatwierdzić dostawcę, ustalić okno zmian, przydzielić budżet |
| Jaki jest jeden wniosek? | sprzedaż rośnie, ale rośnie dzięki starym klientom i brakuje części |

Jeśli nie umiesz napisać jednego wniosku, dokument będzie opisem, a nie komunikatem. Wniosek trafia na stronę 1,
w pierwszych pięciu wierszach (w szablonie raportu: pole „Najważniejsze wnioski”).

## 2. Złoża znaczeń: forma niesie przekaz

Każdy rodzaj dokumentu ma własną „gramatykę”. Dobierz formę do funkcji, nie do przyzwyczajenia.

| Dokument | Funkcja | Forma, która ją niesie | Forma, która ją psuje |
|---|---|---|---|
| raport dla zarządu | decyzja | wniosek na górze, dowody pod spodem, rekomendacje z właścicielem i terminem | narracja chronologiczna, wniosek na stronie 9 |
| oferta | wybór dostawcy | cena, zakres i termin w pierwszej ćwiartce strony 1; warunki niżej | okładka z logo i trzy strony o firmie |
| umowa | jednoznaczność | numeracja § i ust., definicje, brak ozdób | akcent kolorystyczny, ramki, justowanie bez dzielenia wyrazów |
| pismo urzędowe | formalność i skuteczność | układ według konwencji: nadawca, data, adresat, „Dotyczy:”, treść, podpis | nowatorski układ |
| instrukcja | wykonanie kroków | kroki numerowane, jedno działanie na krok, miejsce na zrzut | akapity prozy |
| prezentacja | przekonanie sali | jedna myśl na slajd, tytuł-wniosek, duży wykres | akapity, 12 pt |
| arkusz dla odbiorcy | podjęcie decyzji z liczb | wynik na górze, dane niżej, kolor tylko tam, gdzie liczba odbiega | ozdobne ramki, tęcza |

## 3. Kilka różnych idei w jednym zdaniu każda

Wybierz z różnych kierunków, nie z odmian jednego. Dla raportu kwartalnego:

| Idea | Konsekwencja formy |
|---|---|
| A. „Decyzje na pierwszej stronie” | strona 1 to tytuł, pole wniosków i trzy rekomendacje; reszta to załącznik z dowodami |
| B. „Jedna liczba na rozdział” | każdy rozdział otwiera duża liczba i zdanie, co znaczy; tabele po niej |
| C. „Historia kwartału” | oś czasu, rozdziały miesięczne, wniosek na końcu |

Test wyboru: który kierunek pozwala odbiorcy zrobić to, co ma zrobić, w krótszym czasie? Zwykle A. Wybór B lub C
uzasadnij odbiorcą, nie smakiem. Kierunki różnią się strukturą i hierarchią, a nie kolorem akcentu.

## 4. Forma z podłożem: skąd bierze się kolor i krój

Wzór z serwerów Danaco: znak Nexusa łączy literę „n” i drzwi do przestrzeni użytkownika w jednym łuku; kolor
i forma mówią jedno. W dokumencie ten sam mechanizm wygląda tak:

1. **Jest identyfikacja klienta**: kolor akcentu i krój pochodzą z jego księgi znaku albo logo (zmierz kolor
   z pliku logo). W dokumencie edytowalnym użyj kroju zastępczego z metrycznym zamiennikiem (Calibri, Cambria,
   Arial, Times New Roman), jeśli firmowy krój nie jest zainstalowany u odbiorcy; w PDF dowolny.
2. **Nie ma identyfikacji**: charakter dokumentu wybiera akcent. Umowa i pismo mają mieć jeden kolor tekstu
   i co najwyżej cienką linię; oferta może mieć ciepły akcent; raport techniczny chłodny. Akcent jeden, nie dwa.
3. **Wzorzec w `assets/`** ma paletę wyprowadzoną z jednego ciemnego atramentu, przygaszonej szarości i jednego
   akcentu. Zmienisz jego wygląd zmiennymi `SZABLON_AKCENT`, `SZABLON_KROJ_TEKSTU` itd. w `buduj-szablony.py`
   (patrz `uklad-i-style.md`, rozdz. 8), zamiast malować akapity po kolei.

Zasada marki Nexus przeniesiona na dokument: wartości z jednego źródła (style), akcent na kilku procentach
powierzchni, kontrast zmierzony, polska typografia jako rzemiosło.

## 5. Test koncepcji przed wykonaniem

Zrób go na szkicu struktury (same nagłówki i jedno zdanie pod każdym):

| Test | Zdany, gdy |
|---|---|
| dziesięć sekund | ktoś widzący tylko stronę 1 wie, co się stało i co ma zrobić |
| same nagłówki | lista nagłówków czyta się jak streszczenie (nagłówki-wnioski, nie tematy) |
| zakrycie koloru | wydruk czarno-biały niesie to samo znaczenie |
| odbiorca | zdanie otwierające zawiera coś, czego odbiorca jeszcze nie wie |
| skreślenie | po usunięciu każdego rozdziału po kolei komunikat traci sens; jeśli nie traci, rozdział jest zbędny |

## 6. Banały dokumentów do ominięcia

- Okładka z kolorowym pasem, logo i tytułem w dokumencie krótszym niż 10 stron.
- „Spis treści” w dokumencie dwustronicowym; spis jest dla nawigacji, nie dla ozdoby.
- Nagłówki-tematy bez wniosku: „Wprowadzenie”, „Analiza”, „Podsumowanie”.
- Tabela w każdym rozdziale, także gdy wystarczy zdanie z dwiema liczbami.
- Wypunktowanie zamiast argumentu (lista 12 punktów bez hierarchii).
- Kolory z palety biurowej, cień pod tekstem, WordArt, clipart, ramki wokół każdego akapitu.
- Justowanie bez dzielenia wyrazów w wąskiej kolumnie (dziury w wierszach).
- Wszystko pogrubione albo podkreślone, żeby „było widać”; hierarchia ma wynikać z rozmiaru i wagi nagłówków.
- Trzy kroje i cztery kolory, bo „ładnie wygląda”.

## 7. Zapis decyzji

W raporcie końcowym podaj: rdzeń (trzy zdania), rozważone kierunki (jedno zdanie każdy), wybrany i dlaczego,
oraz co wynika z niego w formie. Dzięki temu człowiek może zmienić kierunek jedną decyzją, a ty wiesz, które style
wymienić.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/koncepcja-dokumentu.md`
