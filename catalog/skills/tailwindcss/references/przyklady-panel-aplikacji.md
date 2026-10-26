---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/przyklady-panel-aplikacji.md
temat: "Rozpracowany przykład: panel aplikacji magazynowej z trybem ciemnym i pełną macierzą stanów"
---

# Przykład: panel aplikacji (Magazyn Brzoza)

Kiedy czytać ten plik: przy panelach, tabelach, listach roboczych i ekranach używanych godzinami.
Pliki: `assets/wzorce/panel/index.html` i `wejscie.css`. Odtworzenie:
`buduj-wzorzec.sh $SKILL_DIR/assets/wzorce/panel wyniki --nazwa panel` i drugi przebieg z
`--ciemny --klasa-ciemna dark`.

## Karta koncepcji

```
Rdzeń:      Ktoś klika w to osiem godzin dziennie; nic nie może go zaskakiwać, a problem ma być
            widoczny natychmiast.
Złoża:      manifest przewozowy i etykieta paczki; regał magazynowy (siatka, ciemna rama);
            tablica dyspozytora; zmiana (kierownik zmiany, aktualizacja przed chwilą).
Idea:       Tablica dyspozytora — chłodna, gęsta, bez ozdób; kolor tylko tam, gdzie coś wymaga
            działania; numery zamówień w monospace jak naklejki.
Paleta:     neutralne z odcieniem niebieskim (tło #f4f6fa, powierzchnie #fff), jeden akcent #3042c2,
            cztery pary stanów (ostrzeżenie, błąd, sukces, informacja) w tle i tekście; menu ciemne
            jak rama regału (#121828).
Typografia: Inter (cyfry tabelaryczne, gęstość) + JetBrains Mono tylko dla identyfikatorów;
            treść 14 px, tytuł 24 px, wskaźnik 28 px; interlinia 1,375.
Rytm:       wiersz tabeli ok. 67 px (dwa wiersze tekstu, `py-3`), cele dotyku 44 px na telefonie; karty z obrysem, nie cieniem;
            gęstość stała, bez sezonowych ozdób.
Czego nie:  gradienty, kolorowe karty KPI, ikony w kółkach, duże ilustracje, cienie poza aktywnymi warstwami.
```

## Decyzje

| Element | Decyzja | Dlaczego |
|---|---|---|
| wskaźniki | jeden panel z podziałami (`divide-x`), cztery liczby | nie cztery osobne karty; porównanie wzrokiem w jednym rzędzie |
| status | plakietka: ikona o odrębnym kształcie + słowo + kolor | „Do wysłania” zegar, „W drodze” ciężarówka, „Problem z adresem” trójkąt, „Dostarczone” ptaszek |
| filtr | segmenty z licznikami (`role="tablist"`) | liczba obok etykiety jest informacją |
| tabela | `caption` dla czytników, kolumny poboczne `hidden sm:table-cell` | telefon: numer, klient, wartość i status w dwóch kolumnach |
| tokeny | role (`tlo`, `powierzchnia`, `tekst`, `przygaszony`, `akcent`…) w `:root` i `.dark`, `@theme inline` | tryb ciemny bez `dark:` na klasach |
| stany widoków | trzy panele: **pusty** („Żadna pozycja nie jest na wyczerpaniu”), **ładowanie** (szkielet), **błąd** (alert z ponowieniem) | pełna macierz stanów w jednym ekranie |

## Pomiar i poprawki (jasny i ciemny)

| Znalezisko | Wartość | Poprawka |
|---|---|---|
| linki `ZM-48213` | cel 62 × 17 px (< 24 px) | `inline-flex min-h-6 items-center` |
| przyciski i zakładki na telefonie | 32–36 px (< 40) | `h-11 sm:h-9`, `h-10 sm:h-8` |
| pole wyszukiwania na telefonie | font 14 px (iOS przybliża) | `text-base sm:text-tresc` |
| tekst na błędzie, motyw jasny | Lc 73,9 | `#9b1c10` → `#8a160b` |
| tekst przygaszony, motyw ciemny | `#a9b3c8` Lc 59,7 (WCAG 8,3:1) | `#cdd4e3`: Lc 79,0 (11,8:1) |
| sukces, informacja, błąd, ostrzeżenie (ciemny) | Lc 57–72 | jaśniejsze: `#bfe6cc`, `#bcd8fb`, `#ffc2ba`, `#f8d98f` |
| przycisk główny, motyw ciemny | ciemny tekst na `#6a7df0`: Lc 40 | tło `#4457d6` z białym tekstem: Lc 84,1 |
| akcent jako tekst na `#e6e9fb` | Lc 73,8 | `#3042c2` → `#28389f`: Lc 83,5 |
| etykieta sekcji menu | 11 px | `text-mikro` 12 px |
| tabela w 375 px | kolumna „Status” poza ekranem (przycięta przez `overflow-hidden`) | kolumna „Wartość” przeniesiona pod klienta (`sm:hidden`); plakietki `whitespace-nowrap` |

Przycięcie tabeli wykrył dopiero dodany do skryptu pomiar `treść przycięta przez overflow` — zrzut 375 px
wyglądał „prawie dobrze”, a ostatnia kolumna była ucięta. To przykład, że sam zrzut nie wystarcza.

Wynik końcowy: **0 błędów** w 375, 768 i 1280 px, jasny i ciemny; pozostałe ostrzeżenia: licznik „128”
w aktywnej pozycji menu (13 px/500, Lc 72,9) — decyzja: akceptowany, informacja pomocnicza obok nazwy,
jasna wersja bez zastrzeżeń. Wysokość strony 2091 px (375), 1819 px (768), 1120 px (1280).

## Co obejrzano na zrzutach

1280 px jasny i ciemny: menu boczne, nagłówek z dwoma przyciskami (drugorzędny w obrysie, główny
w akcencie), pasek liczb, filtr i pole szukania, tabela z zaznaczonym wierszem (`bg-akcent-tlo/60`),
trzy panele stanów. 375 px: pasek górny z menu, wskaźniki w siatce 2 × 2, tabela z numerem,
klientem i wartością w pierwszej kolumnie, plakietki statusu w drugiej.

## Ocena

Hierarchia 2, rytm 2 (stałe odstępy 24–32 px między blokami), koncepcja 2, detal 2 (stany),
czytelność 375 px 2, odrębność 1 (typowy panel, ale spójny; koncepcja „tablica” nie zdradza marki
poza numerami w monospace). Suma 11/12.

## Wnioski dla paneli

1. Tokeny ról i `.dark` rozwiązują tryb ciemny raz; sprawdź pomiar w obu motywach.
2. Status zawsze ikona + słowo; sam kolor nie wystarcza.
3. Wszystkie stany (pusty, ładowanie, błąd) pokaż projektowo na jednym ekranie wzorcowym.
4. Telefon: ukrywaj kolumny poboczne i przenoś najważniejszą wartość do pierwszej komórki.
5. Pomiar wykrywa to, czego nie widać na zrzucie (przycięcia, cele 17 px, kontrast Lc w ciemnym).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/przyklady-panel-aplikacji.md`
