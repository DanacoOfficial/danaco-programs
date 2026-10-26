---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/bledy-typowe-agenta.md
temat: "Czego model zwykle nie robi albo robi źle w Tailwind: błędy wyglądu stron generowanych przez AI i błędy składni v4, z naprawami"
---

# Błędy typowe agenta

Kiedy czytać ten plik: przed pierwszą linijką HTML (żeby ich nie popełnić) i po pierwszym zrzucie
(żeby je znaleźć). Każdy wiersz ma objaw w wyglądzie, przyczynę i naprawę. Dwa działy: wygląd
(estetyka generatorów AI) i składnia (Tailwind 4.3, w którym wiele nawyków z wersji 3 działa inaczej).

## Błąd nadrzędny: poprawne technicznie, płaskie bez idei

Strona z zerem błędów pomiaru, ładnymi odstępami i zmierzonym kontrastem może nie mówić nic: podstaw
nazwę konkurenta i nic się nie zmienia. Przyczyna: kroki wykonania bez etapu koncepcji. Naprawa:
karta koncepcji i test zamiany nazwy (`koncepcja.md`), potem przeniesienie idei na tokeny. Pozostałe błędy
poniżej są jego objawami: gradient, emoji, trzy karty i wyśrodkowanie to „idea domyślna”.

## Wygląd: dziesięć znaków rozpoznawczych szablonu AI

### 1. Gradient fioletowo-niebieski i świecące plamy

Słabo:
```html
<section class="bg-gradient-to-br from-indigo-600 via-purple-600 to-pink-500 text-white">
```
Dlaczego słabo: ten gradient stał się znakiem rozpoznawczym stron generowanych maszynowo; użytkownik
rozpoznaje szablon w ułamku sekundy i traci zaufanie. Do tego kontrast tekstu zmienia się po całej
powierzchni, więc pomiar jest niejednoznaczny.
Dobrze: płaskie tło z tokenu marki, jeden mocny kolor akcentu lub jasne tło z ciemnym tekstem.
Gradient dopuszczalny, gdy wynika z koncepcji (np. niebo na zdjęciu) i ma wartości z palety marki
w jednym odcieniu (różnica jasności ≤ 15%).

### 2. Emoji i ikony w kółkach zamiast projektu

Słabo: kod emoji rakiety w `<div class="text-4xl">` nad tytułem karty. Emoji mają inny wygląd na każdym systemie,
nie dają się dopasować do marki i zdradzają szablon.
Dobrze: jeden zestaw ikon liniowych (SVG, `stroke="currentColor"`, grubość 1,5–2 px) o rozmiarze
20 lub 24 px albo brak ikon, gdy tytuł niesie treść. Wzorce: `assets/wzorce/*/index.html` (sprite
`<symbol>`).

### 3. Trzy równe karty „funkcje”

Słabo: `grid md:grid-cols-3 gap-6` z trzema kartami o tym samym rozmiarze, ikoną, tytułem i dwoma
zdaniami. Brak hierarchii: nic nie jest ważniejsze, oko nie ma dokąd iść.
Dobrze: lista numerowana z liniami (`divide-y`), układ 4/8 (tytuł sekcji obok listy), jedna duża
pozycja i dwie małe, tabela, oś procesu. Wzorzec: sekcja „Oferta” w `assets/wzorce/stolarnia`.
Karty równe są uzasadnione, gdy porównujesz równorzędne obiekty (plany cenowe) — i wtedy jeden wyróżnij.

### 4. Wszystko wyśrodkowane

Słabo: `text-center` na każdej sekcji, nagłówek, akapit i przycisk w osi. Wyśrodkowany tekst
w kilku wierszach rwie lewą krawędź i utrudnia czytanie.
Dobrze: układ asymetryczny, tekst do lewej, krótkie nagłówki (≤ 2 wiersze) mogą być w osi, a akapity
nigdy. Siatka 12 kolumn dzielona 5/7, 4/8, 3/9.

### 5. Szary tekst o zbyt niskim kontraście

Słabo: `text-gray-400` (Lc 49,8 i 2,54:1 na bieli) dla akapitów; `text-gray-500` (4,83:1 — przechodzi
WCAG 2, ale Lc 73,6 jest poniżej progu 75 dla tekstu treści); placeholder jako jedyna etykieta.
Dobrze: tekst główny Lc ≥ 90, pomocniczy ≥ 75 (tokeny `przygaszony` dobrane skryptem, nie z palety
domyślnej). Obok siebie na bieli: `#9ca3af` 2,54:1 (błąd), `#6b7280` 4,83:1 (Lc 73,6), `#4b5563` 7,56:1 (Lc 86,3).

### 6. Domyślny krój bez decyzji

Słabo: Inter lub systemowy bez uzasadnienia, wszystko w `font-semibold`.
Dobrze: para krojów dobrana do wrażenia (nagłówek szeryfowy z kontrastem + neutralny tekstowy;
albo jeden krój o szerokiej rodzinie), sprawdzona pod kątem polskich znaków (`fc-list :lang=pl
family`), przycięta do WOFF2 (`scripts/fonty-na-strone.sh`). Inter jest dobrym wyborem dla panelu
(wąskie cyfry tabelaryczne), ale ma to być wybór, nie odruch.

### 7. Jednakowy promień i cień wszędzie

Słabo: `rounded-2xl shadow-lg` na kartach, przyciskach, polach, obrazach.
Dobrze: logika kształtu: pole 8 px, przycisk 8 px, karta 12–20 px, okno 16–24 px, pigułka tylko dla
statusu i przełączników. Cień wyłącznie dla warstw unoszących się. Zagnieżdżenie: promień
zewnętrzny = promień wewnętrzny + padding (karta 20 px z paddingiem 12 → element w środku 8 px).

### 8. Odstępy „na wyczucie”

Słabo: `p-6` w każdej karcie, `mb-4` pod każdym nagłówkiem, `py-16` na każdej sekcji. Wszystko
wygląda równo, więc nic się nie grupuje.
Dobrze: odstęp wewnątrz grupy ≤ połowy odstępu między grupami; nagłówek bliżej własnej treści
niż poprzedniej (nad nagłówkiem 2–3 × więcej niż pod nim); sekcje zmienne: gęste i luźne na przemian.

### 9. Pusty slogan zamiast treści

Słabo: „Odkryj nową jakość”, „Rewolucja w Twojej firmie”, „Twoja droga do sukcesu”.
Dobrze: konkret, który da się sprawdzić: „6–8 tygodni od projektu do montażu”, „Księgowa
odpowiada w ciągu 1 dnia roboczego”, „od 18 000 zł”.

### 10. Dekoracje zamiast struktury

Słabo: rozmyte plamy kolorów w tle, pływające karty z cieniem, siatka kropek, „glassmorphism” na
białym tle (rozmycie bez niczego pod spodem).
Dobrze: struktura niesie wygląd: linie, rytm odstępów, kontrast skali pisma, jeden dobry obraz
lub rysunek. Dekoracja ma uzasadnienie w koncepcji albo jej nie ma.

## Wygląd: błędy częste poza „znakami szablonu”

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nagłówek h1 wygląda jak h2 | `text-3xl` na komputerze | h1 ≥ 2,5 × treść: `text-tytul` z `clamp()` |
| nagłówek 5xl+ ma „sklejone” wiersze | domyślna interlinia `text-5xl`…`9xl` to 1 | `--text-tytul--line-height: 1.02–1.1` w `@theme` i test przy 2–3 wierszach |
| długi akapit na pełną szerokość | brak `max-w` | `max-w-[65ch]` albo `max-w-prose` |
| przycisk niewyróżniony | trzy przyciski o tej samej wadze | 1 główny (wypełniony), 1 drugorzędny (obrys), reszta tekstowe |
| tabela nie mieści się na telefonie | brak planu dla wąskiego ekranu | ukryj kolumny poboczne `hidden sm:table-cell`, albo przewijany kontener |
| hero na `h-screen` z ucięciem | `100vh` na telefonach z paskiem adresu | `min-h-dvh` albo wysokość z treści |
| strona „skacze” po załadowaniu | obraz bez `width`/`height`, czcionka bez `font-display: swap` | atrybuty wymiarów, `aspect-*` |
| ciemny tryb = odwrócone kolory | `dark:` na pojedynczych klasach | tokeny semantyczne (`tryb-ciemny.md`) |
| tekst na zdjęciu nieczytelny | brak zmierzonego kontrastu | ciemna nakładka 50–70% i pomiar najgorszego miejsca |
| spinner kręci się w nieskończoność mimo „reduce motion” | `animate-spin` bez wariantu | `motion-safe:animate-spin` i tekst „Wysyłanie…” |

## Składnia: Tailwind 4.3 inaczej niż 3 (sprawdzone na serwerze, v4.3.3)

| Nawyk z v3 | Co robi w v4.3 | Zamiast tego |
|---|---|---|
| `tailwind.config.js` z `theme.extend` | ignorowany bez `@config`; kolory znikają po cichu | `@theme { --color-marka: … }` |
| `@tailwind base; @tailwind utilities;` | nie działa | `@import "tailwindcss";` |
| `shadow-sm`, `rounded-sm`, `shadow` | skala przesunięta: `shadow-sm` = dawne `shadow`, `shadow-xs` = dawne `shadow-sm` | po migracji porównaj zrzuty przed i po |
| `ring` | obrys 1 px (w v3: 3 px) | `ring-3` dla starego wyglądu |
| `outline-none` | `outline-style: none` — fokus znika także w trybie wysokiego kontrastu | `outline-hidden` (zostawia obrys przy wymuszonych kolorach) i własny `focus-visible:` |
| `border` bez koloru | kolor `currentcolor` (w v3: szary) | zawsze `border-obrys` |
| `bg-gradient-to-r` | działa jako alias | `bg-linear-to-r`; `bg-linear-65`, `bg-radial`, `bg-conic` |
| `!font-bold` | zapis przestarzały | `font-bold!` (`tailwindcss canonicalize`) |
| `"bg-" + kolor` w kodzie | skaner nie widzi klasy | pełne nazwy w źródle albo `@source inline("bg-red-500")` |
| `cursor-pointer` „z preflightu” | preflight v4 nie ustawia kursora przycisków | `podstawy.css` ustawia `cursor: pointer` dla przycisków i `label` z polami |
| placeholder szary z góry | v4: `currentcolor` w 50% — kontrast zależy od koloru tekstu | `placeholder:text-przygaszony` z zmierzonym kontrastem |
| `hover:` na ekranach dotykowych | v4 opakowuje `hover:` w `@media (hover: hover)` | nic; nie polegaj na hover jako jedynym sposobie ujawnienia akcji |
| `dark:` z mediów | domyślnie `prefers-color-scheme` | `@custom-variant dark (&:where(.dark, .dark *));` dla przełącznika |
| `w-[13px]`, `text-[#ff0033]` rozsiane | wartości poza systemem | token w `@theme` |
| `@apply` na wszystko | utrudnia utrzymanie | klasy w HTML; `@apply` tylko w `@layer components` dla powtarzalnego wzorca poza szablonami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/bledy-typowe-agenta.md`
