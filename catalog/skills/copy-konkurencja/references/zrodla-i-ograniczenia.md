---
skill: copy-konkurencja
danaco-id: danaco-id-1068
program: copy-konkurencja
plik: references/zrodla-i-ograniczenia.md
temat: "Strony dynamiczne, ochrona antybotowa, wielkość próby i powtarzalność badania konkurencji"
---

# Źródła i ograniczenia

Kiedy czytać ten plik: wynik jest ubogi (mało słów, brak nagłówków), strona zwraca błąd albo badanie ma być powtarzane co kwartał.

## Strony renderowane JavaScriptem

Program czyta HTML zwrócony przez serwer, bez wykonywania skryptów. Strona zbudowana w całości po stronie przeglądarki daje kilkadziesiąt słów i pusty zestaw H2. Zapisz ją po wyrenderowaniu programem `single-file` i przekaż plik przez `--html`. Taki plik nie zawiera tekstu ukrytego za ścianą zgód, którą trzeba kliknąć: zaakceptuj zgody w przeglądarce, zanim zapiszesz stronę.

## Błędy sieci i ochrona antybotowa

Kody 403 i 429 oraz strony z wyzwaniem w przeglądarce są sygnałem, że właściciel nie chce automatycznego pobierania. Nie obchodź zabezpieczeń: zapisz stronę ręcznie w przeglądarce i analizuj plik. Błąd jednego adresu nie przerywa analizy pozostałych.

## Wielkość próby

- Trzy do pięciu stron wystarcza do wskazania stołu kategorii; powyżej ośmiu rośnie szum, bo wspólne frazy zaczynają dotyczyć języka internetu, a nie kategorii.
- Zawsze analizuj strony tego samego typu (oferta z oferty, produkt z produktu); porównanie strony głównej z kartą produktu daje fałszywe różnice.
- Strony z pierwszych wyników dla frazy to konkurenci w wyszukiwarce, ale niekoniecznie w ofercie. Dodaj konkurentów, których klient wymienia z nazwy.

## Powtarzalność

Zapisz wynik JSON z datą w nazwie i adresy w pliku `--plik`. Po kwartale uruchom to samo i porównaj `claimy`, `ceny` i `h1`. Zmiana H1 u kilku konkurentów naraz oznacza przesunięcie stołu kategorii. Pliki robocze trzymaj w katalogu projektu klienta, nie w katalogu domowym.

## Czego program nie robi

Nie ocenia jakości argumentów, nie zna ruchu ani pozycji stron, nie czyta obrazów i filmów (hasło w grafice jest niewidoczne), nie przechodzi po podstronach. Dla pozycji i zapytań witryny służą dane z Search Console klienta, dla struktury całego serwisu `advertools`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-konkurencja` · danaco-id-1068 · plik `references/zrodla-i-ograniczenia.md`
