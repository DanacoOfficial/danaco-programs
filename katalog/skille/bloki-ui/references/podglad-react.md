---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/podglad-react.md
temat: "Jak obejrzeć i przenieść blok React: lista zależności, projekt Vite z shadcn, zrzut, podmiany modułów Next i typowe błędy budowy"
---

# Podgląd i przeniesienie bloku React

Kiedy czytać ten plik: gdy najlepszy kandydat jest w React i nie ma miniatury albo gdy blok ma trafić do projektu. Miniatury
w kolekcji (`bloki-ui arkusz`) pokrywają bloki z bibliotek nowych (shadcn-space, shadcn-ui-blocks, shadcn-studio, ephraimduncan-blocks,
Tailark, Launch UI w części); resztę zbudujesz w małym projekcie. Przeniesienie ma trzy koszty: komponenty UI, pakiety, moduły
frameworka. Policz je, zanim wybierzesz blok.

## Krok 1: zależności

`python3 $SKILL_DIR/scripts/zaleznosci-bloku.py blok.tsx` klasyfikuje importy:

| Rodzaj | Znaczenie | Działanie |
|---|---|---|
| `komponent-ui` | `@/components/ui/button` | `shadcn add button` w projekcie |
| `pakiet` | `lucide-react`, `motion`, `recharts` | `npm install` |
| `plik-projektu` | `@/lib/utils`, `@/hooks/...` | skopiuj z biblioteki albo napisz funkcję `cn` |
| `framework` | `next/image`, `next/link`, `next/font/google` | zastąp zwykłymi znacznikami albo własnym krojem |

Blok z dziesięcioma komponentami i trzema pakietami kosztuje więcej niż blok HTML o tym samym wyglądzie: uwzględnij to w
kryterium 4 rubryki (`dobor-blokow.md`).

## Krok 2: projekt do podglądu

1. Projekt Vite z Tailwind 4 i shadcn (program `shadcn`: `shadcn init -t vite`; baza `radix`, gdy blok importuje `radix-ui`, albo `base`
   dla bibliotek na `@base-ui/react`: `shadcn-space`, `ephraimduncan-blocks`).
2. `shadcn add` dla komponentów z kroku 1, `npm install` pakietów.
3. Blok do `src/sekcje/`, import w `App.tsx`, tokeny marki w `index.css` (role shadcn: `--background`, `--primary`; motyw: program `motyw-shadcn`).
4. `vite build`, `vite preview` na wolnym porcie, zrzut w 375, 768 i 1280 px (`shot-scraper` albo `pomiar-strony.mjs` na adresie
   podglądu); serwer zakończ po pracy.

## Podmiany modułów Next w projekcie Vite

| W bloku | Zamiennik |
|---|---|
| `import Image from "next/image"` | `<img src alt width height>` (dla `fill`: kontener `relative` i `absolute inset-0 size-full object-cover`) |
| `import Link from "next/link"` | `<a href>` |
| `usePathname`, `useRouter` | stała ścieżka albo `window.location` |
| `next/font/google` | własny WOFF2 z `@font-face` i zmienna CSS |
| `"use client"` | usuń |
| `next-themes` | klasa `.dark` na `html` z własnym przełącznikiem |

## Typowe błędy budowy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failed to resolve import "@/components/ui/..."` | brak komponentu | `shadcn add` |
| `does not provide an export named 'FacebookIcon'` | ikona marki usunięta z nowszego `lucide-react` | inline SVG albo `@icons-pack/react-simple-icons` |
| `Cannot find module 'react-is'` | brakująca zależność `recharts` | `npm install react-is` |
| blok bez stylu | Tailwind nie skanuje katalogu bloku | `@source "../sekcje"` w `index.css` |
| animacje `animate-in` nie działają | brak `tw-animate-css` | `npm install tw-animate-css`, `@import "tw-animate-css"` |
| stary `tailwindcss-animate` w bloku | pakiet z wersji 3 | zamień na `tw-animate-css` |

Podgląd bloku React ma sens tylko z treścią klienta: po pierwszym zrzucie wpisz prawdziwe teksty i cenę 5-cyfrową, dopiero potem oceniaj.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/podglad-react.md`
