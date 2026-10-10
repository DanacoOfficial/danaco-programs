---
skill: histoire
danaco-id: danaco-id-1083
program: histoire
plik: references/koncepcja-katalogu.md
temat: "Decyzja przed katalogiem komponentów: trzy kierunki, test koncepcji i banały dziedziny"
---

# Koncepcja katalogu

Kiedy czytać ten plik: zaczynasz katalog dla projektu albo klienta i zanim napiszesz pierwszą historię chcesz ustalić, po co on jest i co ma pokazać.

## Pytanie otwierające

Kto otworzy ten katalog i jaką decyzję na nim podejmie? Odpowiedź wyznacza wszystko: nazwy wariantów, dobór stanów, motyw i to, czy potrzebne są kontrolki. Katalog bez odpowiedzi na to pytanie staje się inwentarzem, którego nikt nie czyta.

## Trzy kierunki, które różnią się ideą

| Kierunek | Idea | Dla kogo | Jak wygląda historia |
|---|---|---|---|
| księga akceptacji | katalog jest umową wyglądu: klient mówi „tak” albo „popraw” przy każdym wariancie | klient i właściciel produktu | jeden komponent, wszystkie decyzje wyglądu jako nazwane warianty po polsku, tło i motyw marki, bez kontrolek |
| stół stanów skrajnych | katalog jest zestawem pułapek: sprawdza, co komponent zrobi, gdy dane są złe | zespół i testerzy, zrzuty do regresji | warianty: pusty, bardzo długi tekst, liczby z separatorem, polskie złożenia, błąd, ładowanie, ciemne tło, wąski ekran |
| plac z kontrolkami | katalog jest narzędziem odkrywania zakresu API | projektant i programista | jeden wariant `Z kontrolkami` z `HstText`, `HstSelect`, `HstCheckbox`; reszta tylko punkty odniesienia |

Wybierz jeden kierunek jako główny i nazwij go w pierwszym zdaniu opisu katalogu. Dwa pozostałe mogą być dodatkowymi wariantami, ale nie mieszaj ich w jednej historii.

## Test koncepcji

1. Czy osoba nietechniczna odpowie „zatwierdzam” albo „popraw” na każdy wariant, nie pytając, co znaczy jego nazwa?
2. Czy każdy wariant zmienia jedną rzecz względem poprzedniego? Wariant zmieniający trzy rzeczy nie mówi, która wpłynęła na wygląd.
3. Czy usunięcie dowolnego wariantu odebrałoby klientowi decyzję albo testerowi pułapkę? Jeśli nie, wariant jest wypełniaczem.
4. Czy po obejrzeniu zrzutów widać różnice? Warianty nierozróżnialne wzrokowo pomiń albo połącz.

## Banały do ominięcia

- Jedna historia `Default` z jedną sytuacją: nic nie pokazuje.
- Nazwy `Wariant 1`, `Primary`, `Secondary`, `Test`: klient nie wie, co zatwierdza. Nazwa to decyzja albo sytuacja: „Zamów (główny)”, „Anuluj (drugi)”, „Brak dostępności”.
- Tekst zastępczy z generatora: ukrywa błędy zawijania. Używaj prawdziwych polskich treści z oferty klienta, także skrajnie długich.
- Domyślny wygląd Histoire bez marki: zmień `theme.title`, kolory i tło, żeby katalog wyglądał jak materiał klienta.
- Kontrolki do wszystkiego zamiast nazwanych wariantów: klient musi sam zgadywać, co kliknąć.

## Rozpracowany przykład: komponent ceny

Domyślny katalog dałby warianty `Default`, `Sale`, `Disabled`. Z pytania „jaką decyzję podejmie właściciel sklepu” wynika inny zestaw, w którym każdy wariant to sytuacja klienta sklepu:

- „Cena zwykła” (1 299 zł),
- „Promocja z poprzednią ceną” (1 299 zł, przekreślone 1 599 zł, z informacją o najniższej cenie z ostatnich 30 dni),
- „Brak w magazynie” (cena wyszarzona, przycisk zastąpiony zapytaniem o dostępność),
- „Cena od–do” (dla produktu z wariantami),
- „Bardzo duża kwota” (1 299 999,99 zł, sprawdza zawijanie i wyrównanie).

Efekt: właściciel przegląda katalog jak sklep i zatwierdza sytuacje, a tester ma gotowe skrajności. Różnica wynika z idei „warianty to sytuacje klienta”, nie z liczby wariantów.

## Po koncepcji

Zapisz w pierwszym zdaniu historii kierunek i odbiorcę, wybierz nazwy wariantów, napisz historię (`assets/Przycisk.story.vue` pokazuje kształt), zbuduj katalog, zrób zrzuty i obejrzyj je, zanim pokażesz katalog klientowi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `histoire` · danaco-id-1083 · plik `references/koncepcja-katalogu.md`
