---
skill: ladle
danaco-id: danaco-id-1088
program: ladle
plik: references/koncepcja-katalogu.md
temat: "Decyzja przed katalogiem komponentów React: trzy kierunki, test koncepcji i banały dziedziny"
---

# Koncepcja katalogu

Kiedy czytać ten plik: zaczynasz katalog dla projektu albo klienta i zanim napiszesz pierwszą historię chcesz ustalić, po co on jest i co ma pokazać.

## Pytanie otwierające

Co ma się zmienić po tym, jak ktoś obejrzy katalog: klient zatwierdzi wygląd, tester dostanie bazę zrzutów, czy programista zobaczy zakres API? Ladle jest szybki (build w kilka sekund), więc pokusa jest odwrotna niż w ciężkich katalogach: powstaje dużo historii bez celu. Cel określ przed pierwszym plikiem.

## Trzy kierunki, które różnią się ideą

| Kierunek | Idea | Dla kogo | Jak wygląda katalog |
|---|---|---|---|
| paleta decyzji | każda historia to jedna decyzja wyglądu do zatwierdzenia | klient, właściciel produktu | nazwy po polsku (`storyName`), tło i tokeny marki w `Provider`, argumenty bez kontrolek, jedna zmiana na historię |
| macierz motywów i szerokości | katalog to baza zrzutów: te same historie w trzech szerokościach i dwóch motywach | zespół, regresja wizualna | dodatek `width` z presetami, `theme` w adresie, `scripts/zrzuty-historii.py` w pętli; obserwuje się zrzuty, nie menu |
| żywy dokument zasad | katalog uczy użycia: opis reguły i działający przykład obok | projektanci i nowi programiści | pliki MDX z `<Meta>` i `<Story>`, krótkie zasady („jeden przycisk główny na ekran”), historie jako dowód |

Wybierz jeden kierunek jako główny i napisz go w pierwszym zdaniu dokumentu zasad lub opisu projektu.

## Test koncepcji

1. Czy nazwa każdej historii mówi, co się w niej różni, bez czytania kodu? Jeśli trzeba zajrzeć do pliku, nazwa jest techniczna.
2. Czy usunięcie historii zmieniłoby decyzję klienta albo wynik regresji? Historia bez takiego skutku jest wypełniaczem.
3. Czy zrzuty w obu motywach i na wąskim ekranie się różnią tam, gdzie powinny, i nie różnią tam, gdzie nie powinny?
4. Czy katalog otwiera się w pierwszej historii, która ma sens dla odbiorcy (`defaultStory` w konfiguracji)?

## Banały do ominięcia

- Historia `Default` z jednym przypadkiem. Pokaż sytuacje: pusty stan, błąd, długi tekst, wyłączenie.
- Kontrolki do wszystkich właściwości zamiast nazwanych historii: odbiorca nie wie, które kombinacje mają sens.
- Nazwy `Primary`, `Secondary`, `Story 1`: nic nie mówią klientowi.
- Domyślne tło i czcionki zamiast tokenów marki: komponent w katalogu wygląda inaczej niż w aplikacji. Importuj tokeny w `.ladle/components.tsx`.
- Brak trybu ciemnego w katalogu, gdy aplikacja go ma: najczęstsze błędy kontrastu wychodzą dopiero tam.

## Rozpracowany przykład: komunikat formularza

Domyślny katalog dałby `Info`, `Error`, `Success`. Z pytania „co wolno użytkownikowi zrobić, gdy to zobaczy” wynika inny zestaw, w którym każda historia to sytuacja użytkownika formularza:

- „Pole poprawne”, „Pole puste, ale wymagane” (komunikat mówi, co wpisać),
- „Błąd serwera, można spróbować ponownie” (przycisk ponów),
- „Błąd, który wymaga kontaktu” (telefon i godziny),
- „Bardzo długi komunikat” w kontenerze 220 px (dekorator z szerokością) i w ciemnym motywie.

Efekt: katalog służy jednocześnie jako lista decyzji treści (co mówi komunikat) i jako stół skrajności. Idea „historia to sytuacja użytkownika” dała cztery historie o różnej funkcji zamiast trzech o różnych kolorach.

## Po koncepcji

Zapisz kierunek i odbiorcę, wybierz nazwy historii, napisz je (`assets/Przycisk.stories.tsx` pokazuje `args`, `argTypes`, `storyName` i dekorator), zbuduj, zrób zrzuty w obu motywach i obejrzyj je przed pokazaniem katalogu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ladle` · danaco-id-1088 · plik `references/koncepcja-katalogu.md`
