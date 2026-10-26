---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/dobor-blokow.md
temat: "Dobór bloku do koncepcji strony: karta, archetypy układu dla hero, cennika i stopki, macierz decyzyjna i ocena kandydatów"
---

# Dobór bloku do koncepcji

Kiedy czytać ten plik: po ustaleniu, co sekcja ma zrobić, a przed wyborem bloku z arkusza. Błąd typowy agenta to wybór
„najładniejszego” bloku bez związku z marką: strona składa się z trzech pięknych sekcji, które nie mówią jednej rzeczy.
Dobór zaczyna się od koncepcji, a blok jest dopiero jej układem.

## Karta koncepcji w pięciu polach

Zapisz przed pierwszym `bloki-ui` (dłuższa metoda: skill `myslenie-koncepcyjne`; tu wersja robocza, która wystarcza do doboru):

```
Rdzeń:    co jest w tej marce prawdziwe i sprawdzalne (fakt, nie hasło)
Kierunki: 3 idee, każda jednym zdaniem: nazwa — forma + kolor + typografia znaczą [rdzeń], bo [podłoże]
Wybór:    kierunek i dlaczego (test zamiany nazwy konkurenta: strona przestaje pasować)
Ton:      spokojny / ekspercki / energetyczny / luksusowy / rzemieślniczy / instytucjonalny
Dowód:    czym marka dowodzi: liczby, klienci, zdjęcia, proces, dokument
```

Pole „Dowód” decyduje o hero i dowodzie społecznym: marka, która ma liczby, dostaje hero z liczbami; marka, która ma
produkt na ekranie, dostaje okno produktu; marka, która ma proces rzemieślniczy, dostaje rysunek albo zdjęcie warsztatu.

## Archetypy układu: hero

| Archetyp | Przekaz układu | Pasuje, gdy dowodem jest | Blok w kolekcji (HTML) | Cechy mierzalne |
|---|---|---|---|---|
| typograficzny | pewność słowa, zaufanie eksperta | doświadczenie i sposób pracy | `hero-typograficzny` | nagłówek ≥ 6 × treść, bez obrazu, jeden akcent kolorem w nagłówku |
| okno produktu | „zobacz, jak to działa” | produkt na ekranie | `hero-okno-aplikacji` | okno z prawdziwymi danymi, przycięte krawędzią sekcji, ciemne tło |
| rysunek techniczny | precyzja, rzemiosło | proces i miary | `hero-rysunek-techniczny` | rysunek SVG z wymiarami i podpisem, trzy liczby pod nagłówkiem |
| liczby | autorytet danych | raporty, statystyki, wyniki | `hero-liczby` | trzy liczby ≥ 72 px, jedna z akcentem, nagłówek ≤ 2 wiersze |
| formularz | jedno działanie od razu | pozyskanie kontaktu, zapis | `hero-formularz` | pole e-mail 56 px + przycisk, trzy obietnice pod spodem |
| fotografia pełnoekranowa | atmosfera, miejsce, produkt zmysłowy | zdjęcie klienta | `shadcn-space/hero/hero-02`, `hero-03` | zdjęcie ≥ 60% pola, tekst na wyciszonym obszarze, kontrast po nakładce |
| siatka obrazów, mesh | „nowoczesne SaaS” | brak własnego dowodu | `shadcn-ui-blocks/hero/hero-01` | rozmyta plama kolorów bez znaczenia: banał, używaj tylko przy kolorach marki |

## Archetypy układu: cennik

| Archetyp | Kiedy | Blok | Próg wyboru |
|---|---|---|---|
| trzy plany z wyróżnionym | produkt cyfrowy z planami | `pricing-trzy-plany` | 3 plany, jeden odwrócony kolorystycznie, cena ≥ 48 px |
| tabela porównawcza | plany różnią się ≥ 5 funkcjami | `pricing-tabela-porownawcza` | wiersz = funkcja, kolumna wyróżnionego planu w innym tle |
| jedna cena | usługa abonamentowa o stałej opłacie | `pricing-jedna-cena` | cena ≥ 96 px, lista 4 pozycji, jedno działanie |
| progi | cena zależy od wolumenu | `pricing-progi` | pasek proporcjonalny do progu, cena za sztukę i za próg |
| lista pakietów | usługi, rzemiosło, kursy | `pricing-lista-pakietow` | wiersze z nazwą, zakresem i ceną po prawej, jeden wiersz wyróżniony tłem |

## Archetypy układu: stopka

| Archetyp | Kiedy | Blok | Próg wyboru |
|---|---|---|---|
| wielki znak | marka z mocną nazwą | `footer-wielki-znak` | znak ≥ 25% szerokości, linki poniżej 16 px nie są gubione |
| minimalna | strona-wizytówka, aplikacja marketingowa | `footer-minimalna` | jeden wiersz, nazwa, 4–5 linków, cele ≥ 44 px |
| mapa serwisu | serwis z dużą treścią | `footer-mapa-serwisu` | 4 kolumny po 3–5 linków, zapis do newslettera z informacją o wypisaniu |
| kontakt | firma lokalna | `footer-kontakt` | telefon ≥ 48 px, adres, godziny, NIP i REGON w ostatnim wierszu |
| stopka aplikacji | ekran aplikacji | `footer-aplikacji` | status systemu, wersja, ≤ 5 linków, wysokość ≤ 56 px |

## Macierz decyzyjna: ton i dowód do archetypu

| Ton \ Dowód | liczby | produkt na ekranie | proces, rzemiosło | klient, opinia | brak dowodu |
|---|---|---|---|---|---|
| spokojny, ekspercki | hero liczby | hero typograficzny | hero rysunek techniczny | hero typograficzny + opinie | hero typograficzny |
| energetyczny | hero liczby | hero okno aplikacji | fotografia pełnoekranowa | hero formularz | hero formularz |
| luksusowy | hero typograficzny | fotografia pełnoekranowa | fotografia pełnoekranowa | hero typograficzny | hero typograficzny |
| rzemieślniczy | hero liczby (skala małych liczb) | hero rysunek techniczny | hero rysunek techniczny | fotografia pełnoekranowa | hero rysunek techniczny |
| instytucjonalny | hero liczby | hero okno aplikacji | hero typograficzny | hero typograficzny | hero typograficzny |

Brak dowodu to sygnał, że najpierw trzeba go zdobyć (liczba, zdjęcie, cytat), a dopiero potem składać stronę; hero bez
dowodu jest obietnicą bez pokrycia, bez względu na układ.

## Ocena kandydatów: rubryka 0–2

Oceń każdy z trzech kandydatów w sześciu kryteriach i wybierz najwyższy wynik, minimum 9/12 bez zera w kryteriach 1 i 2.

| # | Kryterium | 0 | 1 | 2 |
|---|---|---|---|---|
| 1 | zgodność z kartą (przekaz układu) | układ mówi co innego | neutralny | układ wzmacnia przekaz |
| 2 | dowód: czy blok pomieści dowód marki | brak miejsca | wciśnięty | dowód jest bohaterem |
| 3 | hierarchia: jeden dominujący kształt przy mrużeniu | rozproszona | dwa kształty | jeden |
| 4 | koszt adaptacji (tokeny, treść, zależności) | > 2 h | do 1 h | do 15 minut |
| 5 | odporność na treść: dłuższy nagłówek i cena 5-cyfrowa | pęka | wymaga poprawek | wytrzymuje |
| 6 | stany i dostępność w bloku (fokus, hover, etykiety) | brak | częściowe | pełne |

Kryterium 5 sprawdzisz wprost: wstaw treść klienta (dłuższą niż w bloku) i zrób zrzut w 375 px. Blok, który wyglądał
dobrze tylko z krótkim, angielskim nagłówkiem, wychodzi z oceny z zerem.

## Spójność strony: jedna biblioteka, jeden system

- Sekcje z jednej biblioteki mają wspólne promienie, cienie i skalę, więc patchwork nie powstaje sam. Przy różnych bibliotekach
  przeprowadź je wszystkie przez te same tokeny (`adaptacja-na-marke.md`).
- Maksymalnie dwa archetypy ciemnych sekcji na stronie i nigdy dwie ciemne obok siebie bez jasnej przerwy.
- Naprzemienność tła: papier, papier-2, papier, ciemne; granice sekcji wyznacza zmiana tła albo linia 1 px, nie cień.

Wybrane id i ocenę 0–2 zapisz w notatce zadania; przy oddaniu wypisz id bloków źródłowych każdej sekcji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/dobor-blokow.md`
