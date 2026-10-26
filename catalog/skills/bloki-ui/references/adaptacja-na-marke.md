---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/adaptacja-na-marke.md
temat: "Przerabianie gotowca na markę: dźwignie charakteru, kolejność operacji, tokeny, polska treść, motyw przewodni i przepisanie React na HTML"
---

# Przeróbka gotowca na markę

Kiedy czytać ten plik: po wyborze bloku, zanim zmienisz pierwszy tekst. Gotowiec skopiowany bez przeróbki wygląda jak
każda strona, która go użyła; przerobiony tylko kolorami wygląda jak ten sam blok w innym kolorze. Cel: **ta sama
struktura, inny charakter**. Strukturę (siatkę, rytm odstępów, stany) bierzesz z bloku, bo jest dopracowana; charakter
(kolor, krój, skala, kształt, treść, jeden motyw) bierzesz z karty koncepcji.

## Pięć dźwigni charakteru

Kolejność od najtańszej i najmocniejszej. Zmień co najmniej trzy; sama zmiana koloru (jedna dźwignia) nie wystarcza.

| # | Dźwignia | Co zmieniasz | Skutek | Koszt |
|---|---|---|---|---|
| 1 | krój nagłówków | `--font-display` w tokenach | zmienia ton: szeryf = zaufanie i tradycja, grotesk = nowoczesność, ciężki grotesk = energia | zmiana jednej linii |
| 2 | kolor i tło | papier, atrament, akcent | zmienia temperaturę; ciepłe tło + zimny atrament dają kontrast „papier i tusz” | zmiana 6 wartości |
| 3 | skala | rozmiar największego elementu | ≥ 8 × treść daje stanowczość marki, 2,5 × spokój usługi | jedna klasa na nagłówek |
| 4 | kształt | promień przycisku, grubość linii (1 px lub 2 px), karta czy linia | zaokrąglone = przystępność, ostre i z linią = precyzja | kilka klas |
| 5 | gęstość | odstępy sekcji (`py-`), szerokość kolumny | luźno = luksus, gęsto = narzędzie | kilka klas |

Do tego **jeden motyw przewodni**: element graficzny lub tekstowy, który wynika z rdzenia marki i powtarza się 3–5 razy na
stronie (przykład niżej: temperatura wypału przy każdym pakiecie pracowni ceramicznej). Motyw robi z bloku sekcję marki.

## Kolejność operacji

| # | Operacja | Polecenie albo reguła |
|---|---|---|
| 1 | kopia bloku do projektu | `bloki-ui kopiuj <id> ./sekcje` |
| 2 | kontrola wejściowa: co w bloku jest do poprawy | `kontrola-gotowca.py sekcje/blok.html` |
| 3 | tokeny marki | skopiuj `assets/tokeny.css`, zmień kolory i kroje; blok czyta tylko role |
| 4 | klasy z palety Tailwind na role | `zamien-na-tokeny.py blok.html --zapisz`, potem obejrzyj zrzut |
| 5 | treść po polsku, konkretna, z liczbami klienta | zasady niżej |
| 6 | obce zasoby: obrazy, krój, skrypty z CDN | zastąp lokalnymi; brak zdjęcia zastąp rysunkiem SVG albo usuń kolumnę |
| 7 | motyw przewodni | jeden element, 3–5 powtórzeń |
| 8 | stany i dostępność | `focus-visible`, hover, etykiety pól, nazwy przycisków z ikoną |
| 9 | pętla wzroku | `petla-wzroku.md`: zrzuty, pomiar, poprawa |
| 10 | kontrola wyjściowa | `kontrola-gotowca.py`: 0 błędów; pomiar: 0 błędów |

Krok 4 jest mechaniczny i ma granicę: ta sama szarość pełni rolę tła w jednym miejscu, a tekstu w innym. Skrypt rozróżnia
właściwość klasy (`bg-`, `text-`, `border-`), ale nie wie, że `bg-gray-900` to tu stopka. Po zamianie obejrzyj blok.

## Tokeny: role, nie kolory

| Rola | Znaczenie | Wymóg |
|---|---|---|
| `paper`, `paper-2` | tło strony i tło wyróżnione | `paper-2` odróżnia się od `paper` o ≥ 3 punkty jasności OKLCH |
| `ink`, `ink-2` | tekst główny i pomocniczy | `ink` Lc ≥ 90, `ink-2` Lc ≥ 75 na obu tłach |
| `line` | linie 1 px | widoczne, ale cichsze niż tekst pomocniczy |
| `accent`, `accent-2`, `on-accent` | wypełnienie przycisku, jego hover i tekst na nim | `on-accent` na `accent` ≥ 4,5:1 |
| `night`, `night-2`, `night-text`, `night-line` | ciemne sekcje | `night-text` Lc ≥ 75 na `night` i `night-2` |
| `ok`, `ok-night` | potwierdzenia (ptaszek) na jasnym i ciemnym | ≥ 4,5:1 |
| `accent-night` | akcent jako tekst na ciemnym tle | ≥ 4,5:1 na `night` |

Akcent pełni dwie role (wypełnienie pod biały tekst i tekst na tle), a jeden kolor rzadko spełnia obie: jasne wypełnienie
nie wystarcza jako tekst na papierze, ciemny tekst nie pasuje jako tło przycisku. Dlatego `accent-2` (ciemniejszy) i
`accent-night` (jaśniejszy) są osobnymi rolami. Po zmianie koloru marki sprawdź każdą parę pomiarem, nie okiem.

## Treść po polsku

| Reguła | Słabo | Dobrze |
|---|---|---|
| waluta i kwota | `$199`, `199 zł` łamiące się | `199&nbsp;zł`, ceny netto albo brutto nazwane |
| liczby | `10000`, `2310` | `10&nbsp;000`, `2&nbsp;310` (twarda spacja tysięcy) |
| daty | `10/10/2026` | `10.10.2026` |
| cudzysłów | `"tekst"` | „tekst” |
| sierotki | „w” lub „i” na końcu wiersza | `&nbsp;` po jednoliterowych spójnikach i przyimkach |
| hasło | „Odkryj nowy wymiar księgowości” | czynność i fakt: „Księgi prowadzimy tak, żeby nikt nie musiał ich czytać” |
| przycisk | „Kliknij tutaj”, „Dowiedz się więcej” | czasownik z efektem: „Poproś o wycenę”, „Zapisuję się” |
| liczby klienta | „tysiące zadowolonych klientów” | „3&nbsp;100 klientów, 4,9 / 5 w opiniach” z prawdziwego źródła |
| `lang` | `en` | `pl` |

Długość: nagłówek ≤ 8 wyrazów i ≤ 3 wiersze przy 1280 px; opis ≤ 2 zdania; etykieta przycisku ≤ 4 wyrazy.
Nie wymyślaj liczb: jeśli klient ich nie podał, zostaw pole do uzupełnienia w notatce i zmień układ tak, żeby liczba nie była
konieczna (hero typograficzny zamiast hero z liczbami).

## Obce zasoby

- Obrazy z hostów zewnętrznych (`images.unsplash.com`, `placehold.co`) wymień na plik klienta; gdy go nie ma, narysuj SVG
  (rysunek techniczny z `hero-rysunek-techniczny` pokazuje, jak) albo usuń kolumnę i przeprojektuj hero na typograficzny.
- Ikony: jeden zestaw liniowy SVG (`stroke="currentColor"`, grubość 1,5–2 px, 20 lub 24 px) albo brak ikon. Emoji nigdy.
- Kroje: polski podzbiór WOFF2 z `@font-face`, bez `fonts.googleapis.com`; sprawdź polskie znaki (`fc-list :lang=pl family`).
- Skrypty z CDN (Alpine, Tailwind CDN): usuń; interakcje typu akordeon i przełącznik rób CSS-em (`details`, radio i `has-checked`).

## React do HTML

Gdy najlepszy blok jest w React, a projekt jest statyczny, przepisz układ; blok traci wyłącznie zależności, nie wygląd.

| W React | W HTML |
|---|---|
| `className="..."` | `class="..."` |
| `cn("a", war && "b")`, `cva(...)` | wynik wpisany jako stały ciąg klas dla używanego wariantu |
| `{items.map(...)}` | rozwiń do powtórzonych elementów z prawdziwą treścią |
| ikona z `lucide-react` | inline SVG `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75">…</svg>` |
| Radix `Accordion` | `<details name="grupa"><summary>…</summary>…</details>` (przykład niżej) |
| Radix `Dialog` | `<dialog>` z `showModal()` albo wzorzec `popover` |
| `Tabs` | radio + `has-checked:` albo kotwice |
| `motion`, `framer-motion` | `transition` i `starting:` w CSS, animacje tylko pod `motion-safe:` |
| `next/image`, `next/link` | `<img width height alt>`, `<a href>` |
| `"use client"`, importy | usuń |

Akordeon FAQ w czystym HTML, sprawdzony pomiarem (0 błędów, kontrola gotowca bez uwag), działa bez JavaScriptu i z klawiatury:

```html
<details class="group py-5" name="faq">
  <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-6 text-lg font-medium [&::-webkit-details-marker]:hidden">
    Czy mogę zmienić plan w trakcie miesiąca?
    <span aria-hidden="true" class="font-mono text-2xl leading-none transition-transform duration-200 group-open:rotate-45">+</span>
  </summary>
  <p class="mt-3 max-w-prose text-ink-2">Tak. Zmiana działa od następnego dnia.</p>
</details>
```

Atrybut `name` na wspólnej wartości zamyka pozostałe elementy grupy (zachowanie akordeonu bez skryptu).

## Przykład: biuro rachunkowe na pracownię ceramiczną

Rozpracowany w `przyklad-ceramika.md`: blok `pricing-lista-pakietow` bez zmiany struktury, trzy dźwignie (krój, kolor,
skala) plus motyw przewodni „temperatura wypału”. Pliki: `assets/przyklad-ceramika/` (przed, po, tokeny).

## Test spójności po przeróbce

1. Ile różnych promieni i cieni ma strona? Próg: 3 promienie, 2 cienie (`kontrola-gotowca.py` zgłosi rozjazd).
2. Czy pierwsze zdanie sekcji brzmi jak klient, czy jak szablon? Podstaw nazwę konkurenta: jeśli pasuje, napisz od nowa.
3. Czy akcent występuje w 1–3 miejscach na ekranie i zajmuje poniżej 5% powierzchni?
4. Czy wszystkie sekcje strony przechodzą przez te same tokeny? Jedno surowe `bg-blue-600` zdradza kopię.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/adaptacja-na-marke.md`
