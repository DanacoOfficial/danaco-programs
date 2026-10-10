---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/biblioteki-i-dostosowanie.md
temat: "Kategorie i biblioteki indeksu bloków, zależności frameworków, dostosowanie bloków do polskiego klienta"
---

# Biblioteki i dostosowanie bloków

Kiedy czytać ten plik: gdy wybierasz bibliotekę i framework bloku albo dostosowujesz sekcję (cennik, formularz, stopkę) do polskich wymogów.

## Kategorie

`hero, cennik, faq, stopka, nawigacja, formularz, logowanie, dashboard, karta-produktu, koszyk, blog,
kontakt, opinie, cta, funkcje, zespol, galeria, 404, statystyki, newsletter, logotypy, o-firmie,
wykres, tabela, kalendarz, okno-modalne, powiadomienie, baner, pusty-stan, tlo-efekty,
tekst-animowany, przycisk, karta, zakladki, akordeon, awatar, odznaka, postep-ladowanie,
kroki-os-czasu, karuzela, menu-rozwijane, mockup, typografia, czat-ai, uklad-strony, inne`.
Najliczniejsze (stan po wycofaniu pięciu bibliotek, 10.10.2026): formularz, przycisk, karta, nawigacja, efekty tła;
bloków HTML z Tailwindem jest mało (cennik 5, hero 5, stopka 5), a w React kilkadziesiąt.
Nazwy angielskie (pricing, footer, navbar, login, testimonials, features, team, gallery, product,
cart, contact) są mapowane na polskie.

## Frameworki i zależności

| Framework | Biblioteki | Czego wymaga blok |
|---|---|---|
| HTML z Tailwind | Mamba UI, Preline, Pines, Tailgrids | Tailwind, Preline — `preline.js`, Pines — Alpine.js |
| React | shadcn v4, Tailark, Launch UI, Magic UI, Origin UI, Mantine UI, Chakra, Park UI | komponenty shadcn i Radix, `@mantine/core`, `@chakra-ui/react`, Ark UI z Panda CSS |
| Vue | Nuxt UI, shadcn-vue, Inspira UI, UI Thing | Vue 3, Nuxt UI — Nuxt |
| Svelte, Astro, Solid, Qwik | biblioteki z tymi frameworkami | odpowiedni projekt |

Najmniej zależności mają bloki HTML z Tailwindem (Mamba UI): wystarczy arkusz Tailwinda.
Biblioteki daisyUI, Flowbite, HyperUI, Meraki UI i Tailblocks są wycofane (przestarzały język wizualny) i nie
występują w wynikach; `--wycofane` odsłania je wyłącznie do porównań.
Blok React z biblioteki, której pakietów nie ma w projekcie, wymaga ich doinstalowania przed budową —
sprawdź importy na początku pliku, zanim wybierzesz blok.

## Dostosowanie do polskiego klienta

- Teksty po polsku, `lang="pl"`, endonimy w przełączniku języka.
- Ceny: `1 290 zł`, `49,99 zł`; w JS `new Intl.NumberFormat('pl-PL', { style: 'currency', currency: 'PLN' })`.
  B2C pokazuje ceny brutto, B2B netto z dopiskiem „+ 23% VAT”.
- Promocja z przekreśloną ceną wymaga podania najniższej ceny z 30 dni przed obniżką (dyrektywa Omnibus).
- Jeden wyróżniony plan cennika, te same wiersze cech we wszystkich planach, przycisk z czasownikiem.
- Formularze: etykiety widoczne (nie tylko placeholder), komunikaty błędów po polsku, klauzula RODO
  przy zgodach, pole telefonu z formatem `+48`.
- Kolory bibliotek (`bg-indigo-600`) zamień na tokeny marki (`bg-primary`), sprawdź kontrast 4,5:1.
- Typografię popraw programem `typografia-pl` (twarde spacje, cudzysłowy), zanim tekst trafi do bloku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/biblioteki-i-dostosowanie.md`
