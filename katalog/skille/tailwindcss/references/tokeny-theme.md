---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/tokeny-theme.md
temat: "Tokeny projektu w Tailwind 4: @theme, przestrzenie nazw, warstwa semantyczna, @theme inline, @utility, @custom-variant, migracja i gotowce"
---

# Tokeny projektu: @theme w Tailwind 4

Kiedy czytać ten plik: przy zakładaniu `wejscie.css`, dodawaniu koloru, kroju lub skali do projektu,
przy przenoszeniu konfiguracji z Tailwinda 3, przy wpinaniu motywu z `motyw-shadcn`, `dembrandt` albo
`designlang` i przy każdej rozmowie o tym, „gdzie jest zdefiniowany ten kolor”. Wartości sprawdzone
na serwerze (Tailwind 4.3.3, samodzielna binarka).

## Zasada

Cały wygląd to tokeny w CSS; HTML zawiera **nazwy ról**, nie wartości. `bg-tlo text-tekst` zamiast
`bg-[#f4f6fa] text-[#121828]`. Zmiana marki to zmiana kilkudziesięciu linii w jednym pliku, a nie
przegląd wszystkich ekranów. Wzorzec: `assets/tokeny-startowe.css` i wzorce w `assets/wzorce/*/wejscie.css`.

## Przestrzenie nazw w `@theme`

Zmienna w `@theme` o określonym przedrostku tworzy klasy narzędziowe i zmienną CSS w `:root`.

| Przedrostek | Tworzy klasy | Przykład |
|---|---|---|
| `--color-*` | `bg-*`, `text-*`, `border-*`, `fill-*`, `ring-*`, `outline-*`, `from-*`… | `--color-papier: #f5efe4` → `bg-papier`, `text-papier`, `bg-papier/60` |
| `--font-*` | `font-*` (rodzina) | `--font-display: "Newsreader", serif` → `font-display` |
| `--text-*` | `text-*` (rozmiar); `--text-X--line-height`, `--text-X--letter-spacing`, `--text-X--font-weight` | `--text-tytul: clamp(…)` → `text-tytul` niesie też interlinię |
| `--font-weight-*` | `font-*` (grubość) | `--font-weight-ciezki: 800` |
| `--tracking-*` | `tracking-*` | `--tracking-ciasny: -0.04em` |
| `--leading-*` | `leading-*` | `--leading-nagłówek: 1.08` |
| `--spacing` | skala odstępów (mnożnik, domyślnie 0,25 rem) | `--spacing: 0.25rem` |
| `--spacing-*` | nazwany odstęp: `p-*`, `m-*`, `gap-*`, `size-*`… | `--spacing-sekcja: clamp(…)` → `py-sekcja` |
| `--breakpoint-*` | warianty `sm:`, `md:` itd. | `--breakpoint-3xl: 120rem` → `3xl:` |
| `--container-*` | `max-w-*` i warianty kontenerowe `@md:` | `--container-strona: 75rem` → `max-w-strona` |
| `--radius-*` | `rounded-*` | `--radius-winieta: 1.75rem` |
| `--shadow-*`, `--inset-shadow-*`, `--drop-shadow-*`, `--text-shadow-*` | cienie | `--shadow-winieta: 0 40px 80px -48px rgb(…)` |
| `--ease-*` | `ease-*` | `--ease-wyjscie: cubic-bezier(0.22, 1, 0.36, 1)` |
| `--animate-*` | `animate-*` (z `@keyframes` w `@theme`) | `--animate-wejscie: wejscie 0.4s var(--ease-wyjscie) both` |
| `--blur-*`, `--perspective-*`, `--aspect-*` | odpowiednie klasy | `--aspect-karta: 4 / 3` |

Domyślny motyw (sprawdzony wypisem): spacing 0,25 rem; punkty przełamania 40/48/64/80/96 rem
(`sm`…`2xl`); kontenery od 16 rem (`3xs`) do 80 rem (`7xl`); rozmiary `text-xs`…`text-9xl`
(`text-5xl` i wyższe z interlinią 1); promienie `xs`…`4xl`; cienie `2xs`…`2xl`; czasy
przejścia 150 ms z krzywą `cubic-bezier(0.4, 0, 0.2, 1)`.

### Wymiana domyślnej palety na własną

```css
@theme {
  --color-*: initial;              /* usuwa całą paletę domyślną (red-500, blue-600…) */
  --color-papier: #f5efe4;
  --color-atrament: #231c14;
}
```

Sprawdzone: po `--color-*: initial;` klasy `bg-red-500` nie istnieją, a `bg-papier` działa. Zrób to w
projektach z własną marką: model nie sięgnie odruchowo po `indigo-600`, bo takiej klasy nie ma.
Podobnie `--text-*: initial;` zastępuje domyślną skalę pisma.

## Dwie warstwy: prymitywy i role

Prymitywy to wartości (`--color-neutralny-900`), role to znaczenia (`--color-tekst`). Komponenty
używają ról, tryb ciemny przełącza role, prymitywy zostają.

```css
:root  { --tlo: var(--color-neutralny-50);  --tekst: var(--color-neutralny-900); --akcent: var(--color-marka-700); }
.dark  { --tlo: var(--color-neutralny-950); --tekst: var(--color-neutralny-50);  --akcent: var(--color-marka-600); color-scheme: dark; }

@theme inline {
  --color-tlo: var(--tlo);
  --color-tekst: var(--tekst);
  --color-akcent: var(--akcent);
}
```

`inline` jest tu konieczne: zwykły `@theme` zapisałby `var(--tlo)` jako wartość zmiennej, a
`@theme inline` wstawia odwołanie bezpośrednio do klas (`bg-tlo` → `background-color: var(--tlo)`),
dzięki czemu klasa reaguje na przełączenie `.dark`. Bez `inline` klasy bywają zamrożone na wartości
z poziomu `:root`. Dwie rodziny tokenów można mieszać: surowe wartości w `@theme`, role w
`@theme inline` (wzorzec `panel`).

`@theme static` wymusza wypisanie wszystkich zmiennych motywu do wyniku nawet gdy nie są użyte
w klasach (przydatne, gdy własny CSS lub JavaScript czyta `var(--color-marka-500)`); domyślnie
CLI wypisuje tylko użyte.

## Semantyczne nazwy, które się sprawdzają

| Rola | Tokeny | Uwagi |
|---|---|---|
| tła | `tlo`, `powierzchnia`, `wglebiona`, `nakladka` | trzy poziomy głębi; w ciemnym motywie wyższe = jaśniejsze |
| tekst | `tekst`, `przygaszony` (`tekst-2`), `na-akcencie`, `akcent-tekst` | `akcent-tekst` ≠ `akcent` (wypełnienie): osobne wartości pod kontrast |
| obrys | `obrys` (dekoracyjny), `obrys-mocny` (kontrolki ≥ 3:1) | pole formularza używa mocnego |
| akcent | `akcent`, `akcent-najazd`, `akcent-tlo` | `akcent-tlo` pod plakietki i zaznaczenie |
| stany | `blad`, `blad-tlo`, `sukces`, `sukces-tlo`, `ostrzezenie`, `info` | pary tło + tekst |
| fokus | `pierscien` | używany przez `podstawy.css` |
| zaznaczenie | `zaznaczenie` | tło `::selection` |

Nazywaj rolą, nie wyglądem: `--color-blad`, nie `--color-czerwony`; `--text-sekcja`, nie `--text-3xl`.

## Dyscyplina: drabiny zamiast przypadkowych wartości

Wzorzec e-kancelarii (`wzorce-referencyjne.md`): drabina krycia bieli ograniczona do czterech
stopni, jedna drabina `z-index`, cztery promienie, cztery czasy. Zapisz je jako tokeny:

```css
@theme {
  --radius-pole: 0.5rem;     --radius-karta: 0.875rem;     --radius-okno: 1.5rem;
  --duration-szybko: 100ms;  --duration-zwykle: 200ms;     --duration-wolno: 400ms;
}
:root { --z-menu: 10; --z-przyklejony: 20; --z-okno: 40; --z-powiadomienie: 80; }
```

Każdy nowy token wymaga powodu; jeśli dwie wartości są nierozróżnialne okiem (krycie 0,03 i 0,05),
to jedna wartość.

## Własne klasy i warianty

```css
@utility liczby {                       /* działa z wariantami: md:liczby, hover:liczby */
  font-variant-numeric: tabular-nums lining-nums;
}
@custom-variant dark (&:where(.dark, .dark *));   /* przełącznik klasą zamiast prefers-color-scheme */
@variant dark { … }                               /* użycie wariantu w zwykłym CSS */
@plugin "@tailwindcss/typography";                /* klasa prose — wbudowana w CLI */
@plugin "@tailwindcss/forms";                     /* wbudowana w CLI */
```

`@apply` używaj oszczędnie: dla powtarzalnego wzorca poza szablonami (np. treść Markdown w CMS), nie
jako zamiennika klas w HTML.

## Źródła i skanowanie

`@import "tailwindcss" source(none); @source "./index.html";` — jawne źródła; ścieżki względem
pliku CSS. `@source inline("bg-red-500")` dla klas składanych w kodzie. Szczegóły i pułapki
(`.gitignore`, katalog roboczy): `dyrektywy-i-integracje.md`.

## Migracja i narzędzia

| Zadanie | Narzędzie |
|---|---|
| porządek zapisu klas (`mt-[0.5rem]` → `mt-2`, `!font-bold` → `font-bold!`) | `tailwindcss canonicalize 'klasy…'` |
| tokeny z istniejącej strony do `@theme` | `dembrandt URL --tailwind --no-sandbox` (szkic) albo `designlang URL -o katalog` (plik `*-tailwind-v4.css`) |
| motyw shadcn w kolorach marki | `motyw-shadcn PRESET --glowny '#…' -o plik.css` (`integracje.md`) |
| skala marki z jednego koloru | OKLCH: stała jasność kroków (`kolor-i-kontrast.md`), konwersje `python-kolor`, `pastel` |
| płynne `clamp()` | `scripts/plynny-rozmiar.py MIN MAX` |

## Częste błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `bg-marka` nie istnieje | token w `:root`, nie w `@theme` | przenieś do `@theme` albo dodaj odwołanie w `@theme inline` |
| klasa nie przełącza się w ciemnym motywie | `@theme` bez `inline` przy `var(--…)` | `@theme inline` |
| kolor z `tailwind.config.js` zniknął | konfiguracja v3 ignorowana | `@theme` albo `@config` |
| `text-tytul` nie ma interlinii | brak `--text-tytul--line-height` | dopisz obok rozmiaru |
| `py-sekcja` nie działa | token nazwany `--sekcja` | przedrostek `--spacing-sekcja` |
| w arkuszu brak zmiennej motywu używanej w JS | domyślnie wypisywane tylko użyte | `@theme static` |
| `bg-[var(--color-x)]` w wielu miejscach | token nie zarejestrowany w `@theme` | zarejestruj; użyj `bg-x` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/tokeny-theme.md`
