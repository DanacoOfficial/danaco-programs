---
skill: danaco-web-catalog
danaco-id: danaco-id-0099
program: danaco-web-catalog
plik: references/collection-templates.md
temat: "Szablony stron z kolekcji: wybór po zrzutach, nowoczesne zestawy, uruchomienie i podgląd Next i Vite, pułapki kluczy, wykresów i zależności"
---

# Szablony z kolekcji zewnętrznej

Kiedy czytać ten plik: gdy klient wskazuje wygląd istniejącego szablonu, gdy potrzebny jest panel administracyjny albo
aplikacja (Kit ma strony marketingowe, nie panele), albo gdy Kit nie ma odpowiednika układu. Kolekcja ma 744 szablony i każdy ma
zrzuty: `podglad/glowna-1440.webp` i `glowna-390.webp` (komputer i telefon), a część także zrzuty podstron i `zrzuty/desktop@2x.webp`.
Szablon, którego nie dało się zbudować, usunięto z kolekcji (dowód w projekcie przebudowy katalogu, `szablony-porzadek.tsv`).

## Wybór

1. `danaco-web-catalog szukaj FRAZA --kolekcja --rodzaj szablon --json --limit 20`; pole `zrzuty` wskazuje pliki do obejrzenia,
   `stos` i `charakter` zawężają dobór (`panel`, `landing`, `portfolio`, `blog`, `saas`).
2. `scripts/arkusz-kandydatow.py` składa zrzuty w arkusz; oglądasz arkusz, nie nazwy.
3. Szablon bez zrzutu: zbuduj podgląd (`scripts/podglad-szablonu.sh`, niżej) przed decyzją, albo wybierz inny.
4. Pole `tier`: `nowoczesny` to jedyny poziom, który wolno polecać. Szablon z Tailwind 3, Bootstrapem albo z lat 2020–2023
   usunięto z kolekcji 10.10.2026; gdy znajdziesz taki wynik, to błąd katalogu do zgłoszenia, nie punkt startu.

Szablony panelowe i landingi z shadcn/ui, dodane 10.10.2026 (Next 16, Tailwind 4, tryb ciemny):

| Szablon | Charakter | Co ma | Uwaga przy uruchomieniu |
|---|---|---|---|
| `next-shadcn-admin-dashboard` | panel, 11 paneli (domyślny, CRM, finanse, analityka...) | wykresy, tabele, poczta, czat, kanban, motywy kolorystyczne | wymaga `react-is` (`npm install react-is`); wykresy tylko w wersji produkcyjnej |
| `next-shadcn-dashboard-starter` | szkielet panelu | tabele, wykresy, kanban, profil | bez kluczy Clerk kończy się błędem 500 (niżej) |
| `shadcn-dashboard-landing-template` | panel + landing | wersje `nextjs-version` i `vite-version`, pnpm | wymaga `react-is`; wersja Vite startuje najszybciej |
| `SaaS-Boilerplate` | landing SaaS + panel z logowaniem | Stripe, Drizzle, wielojęzyczność | strona główna rusza bez kluczy; panel wymaga Clerk i bazy |

## Wyniki prób na serwerze (10.10.2026)

| Szablon | Instalacja | Budowa produkcyjna | Zrzut |
|---|---|---|---|
| `SaaS-Boilerplate` | `npm install --legacy-peer-deps` | tryb deweloperski wystarcza dla strony głównej | `/` czytelna, 7236 px wysokości przy szerokości 2880 |
| `next-shadcn-admin-dashboard` | jw. + `react-is` | `next build` kod 0 | `/dashboard/default`, wykres „Customer Activity” bez serii w chwili zrzutu (animacja wejścia), reszta paneli poprawna |
| `next-shadcn-dashboard-starter` | jw. | `next build` kod 0 z atrapami kluczy | `/dashboard/overview` z wykresami i tabelami |
| `shadcn-dashboard-landing-template` (Vite) | jw. + `react-is` | `vite dev` | `/` z panelem, wykresem i tabelą |

## Uruchomienie i podgląd

`scripts/podglad-szablonu.sh KATALOG_ZRODEL KATALOG_ROBOCZY PORT TRASA [PAKIETY]` kopiuje szablon do katalogu roboczego,
instaluje zależności (`npm install --legacy-peer-deps`, także gdy szablon ma `pnpm-lock.yaml`, bo `pnpm install` kończy się kodem 1 przy zablokowanym skrypcie budowania esbuild), buduje wersję
produkcyjną, uruchamia ją, robi `desktop.png` (1440 px, skala 2) i `telefon.png` (390 px, skala 3). Ciężka próba: tylko
przez `ciezka-proba.sh`, z `nice` i limitem wątków. Kolekcja jest tylko do odczytu, więc nigdy nie uruchamiaj budowy w niej.

Pułapki szablonów Next (każda spotkana w praktyce):

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Module not found: Can't resolve 'react-is'` | recharts 3 deklaruje zależność, której npm z `--legacy-peer-deps` nie dociąga | `npm install react-is` |
| wykres to puste pole z osiami lub bez nich | tryb deweloperski Next: kontener recharts nie dostaje wymiarów w zrzucie | `next build` i `next start`, czekaj 9 s |
| `Clerk keys are missing` i kod 500 | szablon wymaga logowania | atrapy `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` i `CLERK_SECRET_KEY`, a w kopii: pusty `proxy.ts` i brak `auth.protect()` w układzie panelu |
| `ERESOLVE` przy `npm install` | konflikt wersji peer | `--legacy-peer-deps` |
| Vite: `Failed to resolve import "react-is"` w nakładce błędu | jw. | `npm install react-is`, restart serwera |
| zrzut pokazuje czarny ekran błędu na całej szerokości | nakładka błędu Vite albo Next | przeczytaj `serwer.log` i napraw przyczynę, nie robić zrzutu z nakładką |

Podgląd szablonu to nie jest przeróbka na markę. Do oddania klientowi wyciągnij z szablonu układ i komponenty, wymień tokeny
(paczka `shadcn`, `references/themes-and-tokens.md`; kolory przez program `motyw-shadcn`) i treść, a nazwę, logo i teksty
zastąp w całości.

## Szablon czy Kit

| Sytuacja | Wybór |
|---|---|
| strona firmowa, kilkadziesiąt do kilkuset podstron, SEO lokalne | Kit (preset) |
| panel z tabelami, wykresami, ustawieniami | szablon panelu z kolekcji (albo `kit/apps/next-dashboard`) |
| klient wskazał konkretny wygląd | szablon, który wygląda jak wskazany |
| jedna sekcja do istniejącej aplikacji | blok z `bloki-ui` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-catalog` · danaco-id-0099 · plik `references/collection-templates.md`
