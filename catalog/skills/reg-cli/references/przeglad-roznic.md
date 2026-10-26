---
skill: reg-cli
danaco-id: danaco-id-1052
program: reg-cli
plik: references/przeglad-roznic.md
temat: "Przegląd raportu różnic: ocena obrazu, zmiana celowa a błąd, zatwierdzanie wzorca"
---

# Przegląd różnic

## Kiedy czytać ten plik

Gdy dostałeś raport z `failedItems` i musisz zdecydować, co dalej.

## Kolejność

1. Przeczytaj podsumowanie z `reg.json`: ile zmienionych, nowych, usuniętych.
2. Obejrzyj każdy obraz z `diff/` narzędziem Read. Obraz różnic wskazuje obszar; porównaj go z parą `aktualne` i `oczekiwane` tego samego pliku.
3. Dla każdego pliku zdecyduj: zmiana celowa (zamierzona w zadaniu), błąd (regresja) albo szum (niestabilny zrzut).
4. Błąd popraw w kodzie i powtórz porównanie. Szum popraw w stabilizacji zrzutu, nie w progu.
5. Zmiany celowe zatwierdź jednym poleceniem `-U` w osobnym kroku z opisem, które pliki i dlaczego zmieniono.

## Zasady

- Narzędzie nie zna intencji; zna ją zadanie. Czerwony wynik to pytanie, nie wyrok.
- Zmiana celowa całego wyglądu (redesign): nie poprawiaj wzorców punktowo, przejrzyj cały raport i zatwierdź cały zestaw naraz.
- Zmiana tokenu projektowego (kolor, odstęp) powoduje oczekiwaną zmianę wielu plików naraz: sprawdź, czy lista zmienionych plików zgadza się z zakresem tokenu.
- Nowy plik oznacza stronę bez wzorca: po obejrzeniu dodaj go do wzorców (`-U` kopiuje także nowe).
- Usunięty plik oznacza stronę, której już nie renderujesz: potwierdź, że to zamierzone, i usuń wzorzec.
- Raport HTML (`-R`) dołącz do przeglądu zmian: ma osadzone podglądy, więc nie wymaga serwera.

## Wzorce w repozytorium

Katalog `oczekiwane/` jest częścią repozytorium (duże zestawy PNG: `git-lfs`). Aktualizacja wzorców idzie osobnym commitem z opisem zmiany wyglądu, żeby historia wzorców była czytelna.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `reg-cli` · danaco-id-1052 · plik `references/przeglad-roznic.md`
