---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/bledy-typowe-agenta.md
temat: "Czego model zwykle nie robi albo robi źle przy gotowych blokach: kopiowanie bez oglądania, patchwork, angielska treść, zależności, Tailwind 3 w 4; z naprawą"
---

# Błędy typowe agenta przy gotowcach

Kiedy czytać ten plik: przed wyborem bloku (żeby ich uniknąć) i po pierwszym zrzucie (żeby je znaleźć). Każdy błąd ma objaw,
przyczynę i naprawę z poleceniem paczki. Błąd nadrzędny: **gotowiec traktowany jak gotowy wynik**. Blok jest półproduktem:
daje rytm i stany, a koncepcję, treść i tokeny dokłada agent.

## 1. Kopia pierwszego trafienia bez oglądania

Objaw: `bloki-ui szukaj cennik` → `kopiuj` pierwszy wynik; strona wygląda jak kit z 2021 albo ma pusty panel w miejscu obrazu.
Przyczyna: lista tekstowa nie mówi nic o wyglądzie. Naprawa: `bloki-ui arkusz cennik --limit 12`, obejrzenie, wybór 3 kandydatów
(`przeplyw-pracy.md`, krok 3). Bloki bez miniatury obejrzyj po zbudowaniu podglądu.

## 2. Blok „ładny w ogóle”, niezwiązany z marką

Objaw: trzy świetne sekcje z różnych światów. Przyczyna: wybór wzrokiem bez karty. Naprawa: karta koncepcji i rubryka 0–2
(`dobor-blokow.md`); pole „Dowód” wskazuje archetyp hero.

## 3. Patchwork z kilku bibliotek

Objaw: pięć promieni (`rounded-md`, `-lg`, `-xl`, `-2xl`, `-[12px]`), trzy cienie, cztery odcienie niebieskiego.
Przyczyna: każdy blok niesie własny język. Naprawa: wszystkie sekcje przez te same tokeny (`zamien-na-tokeny.py`, potem
usunięcie rozjazdu promieni); `kontrola-gotowca.py` liczy promienie i cienie (próg: 3 i 2).

## 4. Treść zostaje angielska albo zastępcza

Objaw: „Get Started”, łaciński tekst zastępczy, „Acme Inc.”, ceny w dolarach, `lang="en"`. Przyczyna: skupienie na układzie.
Naprawa: `kontrola-gotowca.py` zgłasza lorem i angielskie wyrazy funkcyjne jako błąd; zasady treści w `adaptacja-na-marke.md`.
Wynik z tekstem zastępczym nie jest oddawany.

## 5. Składnia Tailwind 3 w projekcie Tailwind 4

Objaw: gradient z `bg-gradient-to-r` bez stylu, `flex-shrink-0` bez efektu, `bg-opacity-50` ignorowane, `outline-none` zabiera
fokus. Przyczyna: starsze bloki pisane pod wersję 3. Naprawa: skrypt wskazuje je jako błędy z zamiennikami (`bg-linear-to-*`,
`shrink-0`, `bg-black/50`, `outline-hidden` z własnym `focus-visible`). Skala cieni i zaokrągleń jest w wersji 4 przesunięta o stopień:
`shadow-sm` z wersji 3 to `shadow-xs`; po zrzucie obejrzyj, czy karta nie zrobiła się płaska.

## 6. Zależności zostają w kodzie, którego nie ma w projekcie

Objaw: blok React nie buduje się albo działa bez stylu: brakuje komponentu `@/components/ui/button`, pakietu `motion`,
funkcji `@/lib/utils`. Przyczyna: import z cudzego projektu. Naprawa: `zaleznosci-bloku.py blok.tsx` wypisuje komponenty
(`shadcn add …`), pakiety (`npm install …`) i pliki projektu; policz koszt przed wyborem (kryterium 4 rubryki).

## 7. Obrazy i kroje z cudzych hostów

Objaw: zdjęcie ładuje się z `images.unsplash.com`, krój z `fonts.googleapis.com`; po wdrożeniu bez sieci puste miejsca i krój
systemowy. Naprawa: lokalne pliki; brak zdjęcia klienta → rysunek SVG albo hero typograficzny. `kontrola-gotowca.py` zgłasza
zasoby i obrazy zewnętrzne.

## 8. Ikony w kółkach i emoji w kartach

Objaw: trzy karty z ikoną w kolorowym kółku. Przyczyna: wzorzec z wielu bloków. Naprawa: lista z liniami, układ 4/8, jedna duża
pozycja i dwie małe, tabela; ikona tylko, gdy niesie informację. Emoji zastąp SVG albo usuń.

## 9. Oceniony tylko szeroki ekran

Objaw: na 1280 px dobrze, na 375 px tabela przycięta, cena łamie się w trzech wierszach, przycisk poza ekranem. Naprawa: pętla
wzroku zaczyna się od 375 px (`petla-wzroku.md`), a pomiar ma 0 błędów we wszystkich trzech szerokościach.

## 10. Blok sprawdzony z krótką treścią

Objaw: wygląda dobrze z „Basic / $9”, pęka z „Zakładam konto firmowe razem z konta bankowego, 1 299,00 zł”. Naprawa: wstaw treść
klienta jeszcze przed oceną; kryterium 5 rubryki (odporność na treść).

## 11. Kolor akcentu na wszystkim

Objaw: przycisk, ikony, linki, obwódki kart i plakietki w kolorze marki. Naprawa: akcent do 3 elementów na ekran; przycisk
główny może być atramentowy z akcentem w hoverze (wzorzec: hero typograficzny i okno aplikacji).

## 12. Zmiana koloru jako cała adaptacja

Objaw: ten sam układ, inny kolor; podstaw nazwę konkurenta i nic się nie zmienia. Naprawa: trzy dźwignie z pięciu (krój, kolor,
skala, kształt, gęstość) i motyw przewodni (`adaptacja-na-marke.md`).

## 13. Interakcje na bibliotece, której nie ma

Objaw: akordeon, przełącznik okresu, zakładki zależą od Alpine, Preline albo Radix; w projekcie statycznym nie działają.
Naprawa: `<details name>`, radio z `has-checked:`, kotwice; przykłady w `bloki-html-tailwind-4` (`pricing-trzy-plany`) i
`adaptacja-na-marke.md`.

## 14. Brak etykiet i nazw dostępnych

Objaw: pole e-mail z samym placeholderem, przycisk z samą ikoną, obraz bez `alt`. Naprawa: `label for` albo `aria-label`;
`kontrola-gotowca.py` zgłasza je jako błąd lub ostrzeżenie.

## 15. Ogłoszenie gotowości po pierwszym zrzucie

Objaw: „gotowe” bez oglądania, bez pomiaru, bez trzech szerokości. Naprawa: kryteria z `kryteria-jakosci.md`; oddanie zawiera
liczby z uruchomień i listę rzeczy nienaprawionych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/bledy-typowe-agenta.md`
