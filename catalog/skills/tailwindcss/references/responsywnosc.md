---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/responsywnosc.md
temat: "Responsywność w Tailwind 4: punkty przełamania, kontenery, wzorce przekształceń układu, tabele, przepełnienia, kontrola w trzech szerokościach"
---

# Responsywność

Kiedy czytać ten plik: przy projektowaniu układu, gdy zrzut w 375 lub 768 px wygląda gorzej niż w
1280, i gdy pomiar zgłasza przepełnienie, ucięcie albo za małe cele dotyku. Responsywność to nie
„zmniejsz i zawiń”, tylko osobne decyzje o tym, co zostaje, co się przekształca i co znika.

## Szerokości kontrolne

Każdy wynik wizualny sprawdzasz w **375, 768 i 1280 px** (skrypt paczki robi to domyślnie).
Dodatkowo, gdy strona jest ciężka układowo: 320 px (najwęższy telefon) i 1920 px (szeroki ekran).

| Szerokość | Co reprezentuje | Najczęstsze usterki |
|---|---|---|
| 375 | telefon pionowo | przepełnienie poziome, zawijanie plakietek, za małe cele dotyku, nagłówek przestaje się mieścić |
| 768 | tablet, telefon poziomo | układ „pośredni”: za duże obrazy, nawigacja w dwóch wierszach, kolumny za wąskie |
| 1280 | laptop | za szerokie wiersze tekstu, za puste przestrzenie, zbyt luźna siatka |
| 1920 | szeroki ekran | treść rozciągnięta bez `max-w`, obrazy rozpikselowane |

## Punkty przełamania Tailwinda (domyślne, sprawdzone)

| Wariant | Od szerokości | Typowe użycie |
|---|---|---|
| (brak) | 0 | telefon: jedna kolumna, wszystko w pionie |
| `sm:` | 40 rem (640 px) | duży telefon: 2 kolumny drobnych elementów, ukryte kolumny tabeli wracają |
| `md:` | 48 rem (768 px) | tablet: nawigacja pozioma (lub od `lg`), siatka 2 kolumn |
| `lg:` | 64 rem (1024 px) | komputer: siatka 12 kolumn, panel boczny |
| `xl:` | 80 rem (1280 px) | szeroki układ, większe odstępy |
| `2xl:` | 96 rem (1536 px) | rzadko; zwykle wystarcza `max-w` |

Zasada **mobile-first**: klasy bez wariantu opisują telefon, warianty dodają; `max-md:` używaj
wyjątkowo. Nie dopasowuj do urządzeń — dopasuj do miejsca, w którym treść się psuje: jeśli nawigacja
łamie się w 768 px, przełącz ją przy `lg:`, nie przy `md:` (przypadek wzorca stolarni).

## Kontenery zamiast okna

Komponent powinien reagować na szerokość **własnego** miejsca, nie okna (karta w wąskiej kolumnie
vs. na całą szerokość). Tailwind 4 ma to wbudowane:

```html
<div class="@container">
  <article class="grid gap-4 @md:grid-cols-[8rem_1fr] @lg:gap-6">…</article>
</div>
```

Warianty `@sm:`…`@7xl:` (progi z `--container-*`), `@max-md:`, `@min-md:` (sprawdzone). Używaj w
komponentach wielokrotnego użytku (karta, wiersz, widżet), a wariantów okna w układzie strony.

## Wzorce przekształceń

| Element | Telefon | Komputer |
|---|---|---|
| nawigacja | przycisk menu 44 × 44 px, lista w rozwijanym panelu | linki poziomo (`lg:flex`), `whitespace-nowrap` |
| panel boczny | pasek górny z menu | `lg:grid-cols-[15rem_minmax(0,1fr)]`, panel `lg:sticky lg:h-dvh` |
| siatka kart | 1 kolumna | `sm:grid-cols-2 lg:grid-cols-3`; karty równe tylko gdy równorzędne |
| układ 5/7 | tekst nad obrazem (`order`) | `lg:grid-cols-12` z `lg:col-span-5/7` |
| tabela | ukryj kolumny poboczne (`hidden sm:table-cell`), dane pomocnicze w pierwszej komórce | pełna |
| tabela porównawcza | `overflow-x-auto relative` + `min-w-[30rem]` albo lista z etykietami `data-*` | pełna |
| przyciski | pełna szerokość (`w-full sm:w-auto`), 44–48 px | zwykła szerokość |
| nagłówek h1 | `clamp()` płynny | większy w tym samym tokenie |
| formularz | jedna kolumna, pola 48 px, 16 px tekstu | dwie kolumny dla pól krótkich, podsumowanie obok |
| odstępy sekcji | `py-sekcja` płynny | ten sam token |

## Przepełnienie i ucięcia: trzy źródła

1. **Element szerszy niż okno**: zbyt długi nieprzerywalny tekst, `min-w-*` większy niż ekran,
   obraz bez `max-w-full`, tabela. Naprawa: `min-w-0` na elementach flex/grid, `break-words`/
   `wrap-anywhere`, `overflow-x-auto` w kontenerze.
2. **Element `absolute` poza kontenerem przewijanym**: `sr-only` i inne pozycjonowane absolutnie
   elementy w `overflow-x-auto` bez `relative` poszerzają stronę (pomiar: +75 px, wzorzec cennika).
   Naprawa: `relative` na kontenerze przewijanym.
3. **Ucięcie przez `overflow-hidden`**: tabela lub etykieta po cichu obcięta (przypadek wzorca panelu
   w 375 px: kolumna „Status” poza ekranem). Skrypt zgłasza `treść przycięta przez overflow` — wyjątek:
   `text-overflow: ellipsis` użyte celowo.

Wspólny wniosek: **nie ukrywaj problemu `overflow-x-hidden` na `body`**; znajdź winny element
(skrypt wypisuje go) i napraw przyczynę.

## Cele dotyku i pole formularza

| Element | Próg | Technika |
|---|---|---|
| przycisk główny | 44–48 px wysokości | `h-11 sm:h-9` (aplikacja), `h-12` (strona) |
| link w nawigacji | 44 px | `inline-flex min-h-11 items-center` |
| link w tabeli (samodzielny) | ≥ 24 px (WCAG 2.2), zalecane 40+ | `inline-flex min-h-6 items-center` |
| ikona-przycisk | 44 × 44 px | `size-11` |
| pole tekstowe na telefonie | font ≥ 16 px | `text-base sm:text-tresc` |
| odstęp między celami | ≥ 8 px | `gap-2` |

## Wysokość: `dvh`, nie `vh`

`min-h-dvh` (dynamiczna wysokość okna) zamiast `min-h-screen`/`100vh`, które na telefonach z paskiem
adresu obcinają dolną część. Hero „na cały ekran” rzadko jest potrzebny: wysokość z treści +
`pt-14 pb-16` wygląda pewniej. Panel boczny: `lg:sticky lg:top-0 lg:h-dvh`.

Uwaga do zrzutów pełnej strony: element `sticky` z `h-dvh` w zrzucie całej strony wydłuża się lub
przesuwa; skrypt paczki przewija stronę na górę przed zrzutem, a mimo to menu boczne może kończyć się
w połowie obrazu — to artefakt zrzutu, nie błąd układu.

## Obrazy i media

- Atrybuty `width` i `height` (przeskok układu), `class="h-auto w-full"`, `aspect-[4/3]` + `object-cover`.
- `srcset` i `sizes` dla zdjęć; format AVIF/WebP (programy z dziedziny `obraz`).
- Rysunek SVG skaluje się z `viewBox`; ogranicz jego szerokość na tabletach (`max-w-md lg:max-w-none`),
  inaczej „wypełnia” całą szerokość i zjada pierwszy ekran (przypadek wzorca stolarni w 768 px).
- Wideo i iframe: `aspect-video w-full`.

## Typografia i odstępy płynne

`clamp()` dla nagłówków i odstępów sekcji (`scripts/plynny-rozmiar.py`), treść stała. Liczba
rozmiarów nie rośnie, bo `clamp()` jest jednym tokenem. Sprawdź zrzuty w trzech szerokościach, zwłaszcza
łamanie nagłówka (`text-balance`) w 375 i 768 px.

## Kontrola

```bash
node $SKILL_DIR/scripts/zrzuty-i-pomiar.mjs file://$PWD/index.html --katalog zrzuty --nazwa strona --szerokosci 320,375,768,1280,1920
```

Po pomiarze obejrzyj zrzuty: automat nie widzi nieproporcjonalnych obrazów, dziwnych zawinięć
ani „dziur” w układzie. Zrzut 375 px przeglądaj w odcinkach po 1500–1800 px.

## Najczęstsze usterki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nawigacja w dwóch wierszach w 768 px | linki + przycisk > szerokość | `lg:flex`, `whitespace-nowrap`, menu do `lg` |
| sztywna siatka 3 kolumn na telefonie | brak wariantów | `grid-cols-1 sm:grid-cols-2 lg:grid-cols-3` |
| pole `flex` nie kurczy się | brak `min-w-0` | `min-w-0` na dziecku |
| tabela ucięta | `overflow-hidden` na wrapperze | `overflow-x-auto relative` |
| `h1` łamie się po jednym słowie | za wąska kolumna | `text-balance`, `max-w-[Nch]`, mniejszy token |
| hover-only akcje | brak odpowiednika dotykowego | widoczne przyciski, menu kontekstowe |
| poziomy pasek tylko w Safari | `100vw` w układzie | `w-full` zamiast `w-screen` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/responsywnosc.md`
