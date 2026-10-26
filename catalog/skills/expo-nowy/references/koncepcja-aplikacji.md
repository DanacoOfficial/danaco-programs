---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/koncepcja-aplikacji.md
temat: "Koncepcja aplikacji przed kodem: wzorce, rdzeń, kierunki, ekrany"
---

# Koncepcja aplikacji przed kodem

## Kiedy czytać ten plik

Przed pierwszym plikiem ekranu: po przeglądzie wzorców, gdy trzeba wybrać kierunek wizualny, rdzeń produktu i tabelę ekranów. Błąd typowy to koncepcja pisana po kodzie.

Model Claude pisze z głowy aplikację, która kompiluje się i nie ma charakteru: niebieski przycisk,
lista białych kart, ikona-emoji, „Witaj w aplikacji”. Różnica między takim wynikiem a aplikacją, którą
chce się otworzyć, powstaje przed pierwszym plikiem. Poświęć koncepcji 10 minut.

## 0. Przegląd wzorców

```bash
wzorce-przegladaj arkusz -k interfejsy-aplikacji --arkuszy 3
wzorce-przegladaj arkusz -k web --arkuszy 2          # hook wymaga obejrzenia arkuszy
```

Read na każdy PNG. Zapisz **trzy cechy wspólne najlepszych** i **trzy banały, których unikniesz**.
Z przeglądu 10.10.2026 (aplikacje finansowe, sklepy, edytory zdjęć, strony marek):

| Cecha dobrych wzorców | Jak ją przenieść do aplikacji |
|---|---|
| jeden dominujący kolor na tle spokojnej bazy (Wave: błękit, Wise: zieleń, ING: pomarańcz) | jeden kolor akcentu na całą aplikację, reszta to ciepłe lub chłodne neutralne |
| kontrast kroju: nagłówek z charakterem (szeryf, gruby grotesk), treść neutralna | dwa kroje, nagłówek ma własny `fontFamily`, treść systemowy |
| jedna rzecz na ekranie jest największa i to jest sedno ekranu | akcja główna lub liczba główna ma najwyższy kontrast i rozmiar |

| Banał | Dlaczego szkodzi |
|---|---|
| domyślny niebieski `#007AFF` i białe karty na szarym tle | wygląda jak każda aplikacja z kursu; nic nie mówi o produkcie |
| ikony-emoji w kartach i na przyciskach | niespójne między Androidem a iOS, bez kontroli nad kolorem i rozmiarem |
| tekst pomocniczy w szarości `#999` | kontrast 2,8:1 na białym, poniżej progu 4,5:1 |

## 1. Rdzeń produktu w jednym zdaniu

Wzorzec: „<kto> robi <co> w <jakim momencie>”. Przykład z szablonu: „Właściciel małej palarni zapisuje
zamówienia kawy od klientów, kiedy dzwonią w trakcie palenia”. Z rdzenia wynika wszystko: duże cele dotyku
(ręce brudne), jedno pole mniej w formularzu (czas), szybki powrót do listy.

## 2. Złoża znaczeń i trzy kierunki

Wypisz 6–8 skojarzeń z rdzeniem (materiał, miejsce, czynność, pora dnia). Z nich trzy kierunki wizualne,
każdy w jednym zdaniu i **różniący się ideą**, nie odcieniem:

- „Papier i atrament”: kremowe tło, brąz, szeryfowy nagłówek jak etykieta paczki kawy.
- „Palarnia w nocy”: ciemny motyw domyślnie, jedna żarząca się czerwień.
- „Laboratorium smaku”: biel, siatka, monospace dla gramatury.

Wybierz jeden i **uzasadnij nieoczywiście, ale z podłożem**: dlaczego kremowy papier i wiśniowy akcent?
Bo zamówienia w palarni leżą na papierowych etykietach, a czerwień to kolor wypalonej wiśni kawowej.
Test koncepcji: czy po zamknięciu oczu opiszesz ekran jednym zdaniem? Czy zmiana koloru akcentu na
niebieski psuje sens? Jeśli nie psuje, koncepcji nie ma.

## 3. Ekrany, nawigacja, stany

Narysuj w notatce tabelę, zanim powstanie plik w `src/app/`:

| Ekran | Trasa | Rola | Stany | Skąd i dokąd |
|---|---|---|---|---|
| Zamówienia | `(zakladki)/index` | lista, wejście do szczegółów | ładowanie, dane, pusty, błąd | start; do szczegółów i do „Dodaj” |
| Dodaj zamówienie | `(zakladki)/nowe` | formularz | wysyłanie, błędy pól, błąd zapisu | z zakładki; po zapisie do szczegółów |
| Szczegóły | `zamowienie/[id]` | odczyt | ładowanie, dane, nie znaleziono, błąd | z listy lub po zapisie |

Zasady wyboru nawigacji: **zakładki** dla 2–5 równorzędnych miejsc używanych na zmianę; **stos** dla
przejścia w głąb (lista → szczegóły); **modal** dla krótkiej czynności przerywającej. Więcej niż 5
zakładek oznacza, że aplikacja nie ma rdzenia.

## 4. Karta koncepcji (wklej do notatki sesji)

```
rdzeń: ...
akcja główna: ...
kierunek: nazwa + dlaczego (2 zdania)
akcent: #...  tło: #...  tekst: #...   (oba motywy)
kroje: nagłówek ..., treść systemowy
ekrany: tabela jak wyżej
trzy banały, których unikam: ...
```

Błąd typowy: koncepcja pisana po kodzie jako opis tego, co już jest. Wtedy usprawiedliwia przypadkowe
decyzje zamiast je podejmować.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/koncepcja-aplikacji.md`
