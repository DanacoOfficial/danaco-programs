---
skill: designlang
danaco-id: danaco-id-1075
program: designlang
plik: references/from-audit-to-direction.md
temat: "Jak z ekstrakcji systemu projektowego zrobić nowy kierunek wizualny zamiast kopii"
---

# Od audytu do kierunku

## Kiedy czytać ten plik

Gdy wynik designlang ma posłużyć do nowego projektu: odświeżenia marki klienta, strony zbudowanej „w stylu” innej albo przeniesienia wyglądu do nowej technologii. Ekstrakcja daje tokeny; o tym, czy projekt będzie miał charakter, decyduje etap przed wykonaniem. Ogólną metodę opisuje skill `myslenie-koncepcyjne`.

## Etap koncepcji w czterech krokach

1. **Odczytaj charakter, nie wartości.** Z `visual-dna.json`, `voice.json` i `intent.json` oraz zrzutu wypisz trzy słowa opisujące, jak strona się zachowuje (na przykład „spokojna, gęsta, techniczna”). Liczby kolorów nic nie mówią, dopóki nie wiesz, co z nich wynika.
2. **Nazwij ideę w jednym zdaniu**, na przykład „drewno i światło warsztatu, nie katalog mebli”. Idea odpowiada na pytanie, po co klient jest inny niż sąsiedzi.
3. **Rozpisz trzy kierunki różniące się ideą**, nie wariantami koloru: zachowaj i wyostrz to, co działa; przenieś charakter w inną skalę (większy kontrast typografii, mniej kolorów); odwróć jedną cechę (ciasna strona staje się powietrzna). Do kierunku trzeciego `remix --as słownik` daje szybki szkic, który oceniasz okiem, nie kopiujesz.
4. **Sprawdź kierunek testem**: czy po zasłonięciu logo ktoś rozpozna markę po samej parze krój–kolor–odstęp? Jeśli nie, kierunek jest generyczny.

## Banały do ominięcia

- Skopiowanie palety i skali konkurenta jako własnej: wynik jest obcym systemem w cudzych barwach.
- Przyjęcie oceny literowej za cel. Strona z A 94 może być bezbarwna; strona z C może mieć silny charakter i zepsuty kontrast.
- Tokeny z `clone` wdrożone bez zmian: to szkic z cudzymi proporcjami, nie projekt.
- Jeden kolor akcentowy użyty wszędzie, bo ekstrakcja uznała go za „główny”.
- Domyślny krój systemowy bez decyzji, ponieważ ekstrakcja zwróciła `Arial`.

## Przykład: z chaosu do systemu (strona próbna `assets/strona-chaotyczna.html`)

| Co pokazują liczby | Decyzja |
|---|---|
| 11 kolorów, główny z pewnością 50% | wybierz jeden kolor marki ze sklepu (kolor głównego przycisku, tu `#ff7a00`), resztę sprowadź do neutralnych i stanów |
| 8 rozmiarów pisma | skala 16, 20, 25, 31,25 px (stosunek 1,25) |
| odstępy 3, 5, 7, 9, 13, 17, 21, 27 px | siatka 8 px: 8, 16, 24, 32 |
| 3 promienie | jeden promień 8 px |
| biały tekst na pomarańczowym 2,61:1 | ciemniejszy pomarańcz albo ciemny tekst na przycisku; sprawdź `scripts/kontrast.py` |

Wynik tej zamiany to właśnie strona `assets/strona-uporzadkowana.html`: ta sama liczba elementów, jeden promień, cztery rozmiary pisma, kontrast co najmniej 5:1.

## Przekazanie do wdrożenia

Zapisz decyzje jako tokeny dwuwarstwowe (prymitywy i semantyka), wybierz plik wynikowy z `references/output-files.md` i dopisz brakujące stany z `scripts/zmienne-css.sh`. Zrzuty przed i po dołącz do raportu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `designlang` · danaco-id-1075 · plik `references/from-audit-to-direction.md`
