---
skill: lighthouse
danaco-id: danaco-id-1034
program: lighthouse
plik: references/przeplyw-pracy.md
temat: "pętla zmierz, popraw, zmierz: od zlecenia do udokumentowanej różnicy przed i po"
---

# Przepływ pracy: zmierz, popraw, zmierz

Kiedy czytać ten plik: przy każdym zleceniu „przyspiesz stronę”, „popraw wynik Lighthouse”, „sprawdź przed
oddaniem”. Agent bez tej metody poprawia z głowy (kompresja obrazów, minifikacja, „lazy loading
wszędzie”) i nie wie, czy cokolwiek się zmieniło. Z metodą każda poprawka ma hipotezę, liczbę przed
i liczbę po.

## Zasada: najpierw hipoteza, potem poprawka

Odpowiednik etapu koncepcji z prac wizualnych. Wynik Lighthouse to objaw; przyczynę wskazują
audyty. Poprawka bez wskazanego audytu to zgadywanie i zwykle pogarsza coś innego (typowo: `loading="lazy"`
na zdjęciu głównym psuje LCP, a poprawia nic).

## Kroki

1. **Cel i próg.** Zapisz budżet (wzór: `assets/budzet.json`): wydajność ≥ 90, LCP ≤ 2500 ms,
   CLS ≤ 0,1, TBT ≤ 200 ms, waga ≤ 500 KB. Bez progu nie wiadomo, kiedy skończyć. Profil: telefon
   (domyślny), chyba że klient podał inaczej; komputer dodatkowo, nigdy zamiast.
2. **Strona produkcyjna.** `vite build` i `vite preview`, nie serwer deweloperski (HMR i brak minifikacji
   zaniżają wynik o kilkadziesiąt punktów). Statyczne pliki: `scripts/serwer-stron.sh`.
3. **Pomiar bazowy.** `python3 scripts/mediana.py URL przed.json --przebiegi 5`. Pojedynczy przebieg
   na obciążonym serwerze waha się o 10–17 punktów (zmierzone: 31–48 dla tej samej strony), więc
   decyzje podejmuje się z mediany i rozrzutu, nigdy z jednej liczby.
4. **Ranking napraw.** Jeden pełny raport JSON (`lighthouse … --output=json`) i
   `python3 scripts/przyczyny.py raport.json`: lista metryk uszeregowana liczbą punktów do zdobycia
   (waga × brak wyniku) i konkretni sprawcy (selektor elementu LCP, elementy przesuwające układ,
   najdłuższe zadania, obrazy do odchudzenia). Zaczynasz od góry listy.
5. **Jedna poprawka naraz albo jedna rodzina.** Ta sama przyczyna, jedna zmiana (np. wszystkie obrazy
   bez wymiarów). Inaczej nie wiesz, co pomogło, a co zaszkodziło.
6. **Pomiar po.** Te same ustawienia, ta sama liczba przebiegów: `mediana.py URL po.json`.
7. **Różnica i budżet.** `python3 scripts/roznica.py przed.json po.json --budzet assets/budzet.json`.
   Kod 1 przy przekroczonym progu albo regresji metryki. Zmiana mniejsza niż 3 % jest szumem;
   gdy rozrzuty przed i po się pokrywają, różnica nie jest dowodem.
8. **Oczy.** Zrzut strony po zmianach (Playwright, skill `playwright`, `scripts/petla-wzroku.sh`) i
   obejrzenie go. Poprawka wydajności, która zniszczyła wygląd (obraz skurczony do rozmiaru
   miniatury, zniknięty pasek), jest regresją, której Lighthouse nie zobaczy.
9. **Powtórz od kroku 4**, aż budżet jest spełniony albo ranking nie ma pozycji powyżej 2 punktów.
10. **Oddanie.** Tabela przed i po z `roznica.py`, raport HTML telefonu i komputera, informacja, że
    wynik jest syntetyczny (patrz `pomiar-i-zaawansowane.md`, rozdz. 9).

## Obciążony serwer: jak mierzyć uczciwie

- Przebiegi po kolei, nigdy równolegle; `nice -n 10`. Cudze zadania ciężkie na tym samym serwerze
  zaburzają pomiar bardziej niż jakakolwiek poprawka. Przy rozrzucie większym niż 10 punktów dołóż
  przebiegi (7) albo zmierz ponownie później.
- Tryb `simulate` dławi procesor 4×, więc zadanie 20 ms w JS liczy się jak 80 ms. To najczęstsza
  zagadka: skrypt „krótki na laptopie” psuje TBT. Porcje pracy do 8–10 ms (po dławieniu poniżej progu
  50 ms długiego zadania).
- Wyniki z `lhci` (Lighthouse 12.6.1) i `lighthouse` (13.4.1) są różne. Przed i po mierz tym samym
  programem.
- Kategorie dostępności, SEO i dobrych praktyk są deterministyczne: jeden przebieg wystarczy.

## Co zrobić, gdy nic nie pomaga

Sprawdź, czy mierzysz to, co myślisz: czy `URL` nie przekierował na stronę logowania, czy adres
to wersja zbudowana, czy `--preset` jest ten sam. Zajrzyj do `diagnoza.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lighthouse` · danaco-id-1034 · plik `references/przeplyw-pracy.md`
