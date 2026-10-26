---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/dyrektywy-i-integracje.md
temat: "Dyrektywy CSS Tailwind v4, wtyczki wbudowane w CLI, migracja z v3 i budowa CSS dla Zoli, Hugo i Django"
---

# Dyrektywy v4 i integracje

Kiedy czytać ten plik: gdy definiujesz motyw, własne klasy albo warianty, dołączasz wtyczkę,
przenosisz projekt z Tailwind v3 albo wpinasz budowę CSS w generator stron lub szablony Django.

## Dyrektywy w pliku wejściowym (sprawdzone 2026-10-10, v4.3.3)

```css
@import "tailwindcss";                                /* całość: preflight, motyw, klasy */
@import "tailwindcss" source(none);                   /* bez automatycznego skanowania */
@source "../templates";                               /* dodatkowy katalog do skanowania */
@source not "../templates/stare";                     /* wykluczenie */
@source inline("bg-red-500 bg-green-500");            /* klasy składane w kodzie */
@plugin "@tailwindcss/typography";                    /* klasa prose dla treści z Markdown */
@plugin "@tailwindcss/forms";                         /* ujednolicone pola formularzy */
@config "./tailwind.config.js";                       /* konfiguracja z v3, gdy trzeba ją zachować */
@custom-variant ciemny (&:where(.dark, .dark *));     /* własny wariant: ciemny:text-white */
@theme {
  --color-marka: #0b5fff;                             /* bg-marka, text-marka, border-marka */
  --font-display: "Inter", sans-serif;                /* font-display */
  --breakpoint-3xl: 120rem;                           /* 3xl: */
}
@utility btn-glowny {                                 /* własna klasa działająca z wariantami */
  padding: 1rem;
  border-radius: var(--radius-lg);
}
```

Wtyczki `@tailwindcss/typography` i `@tailwindcss/forms` są wbudowane w samodzielny CLI — działają
bez npm. Inne wtyczki wymagają projektu z `node_modules` (wtedy Vite albo `@tailwindcss/cli`).

Każda zmienna w `@theme` staje się jednocześnie klasą i zmienną CSS w `:root`, więc ten sam kolor
marki można użyć w klasie (`bg-marka`) i we własnej regule (`color: var(--color-marka)`). Ścieżki
w `@source` są liczone względem pliku CSS, a nie katalogu, z którego uruchamiasz program.

## Migracja z v3

| v3 | v4 |
|---|---|
| `@tailwind base; @tailwind components; @tailwind utilities;` | `@import "tailwindcss";` |
| `tailwind.config.js` → `theme.extend.colors` | `@theme { --color-…: … }` albo `@config` |
| `content: ["./templates/**/*.html"]` | wykrywanie automatyczne albo `@source` |
| `darkMode: "class"` | `@custom-variant dark (&:where(.dark, .dark *));` |
| `shadow-sm`, `shadow`, `rounded-sm`, `rounded` | `shadow-xs`, `shadow-sm`, `rounded-xs`, `rounded-sm` — skala przesunięta o stopień; stare nazwy nadal istnieją, ale dają inne wartości |
| `!font-bold` | `font-bold!` (`tailwindcss canonicalize` pokazuje nowy zapis) |

Po migracji porównaj zrzut strony przed i po (`shot-scraper` i `odiff`), bo przesunięcie skali cieni
i zaokrągleń zmienia wygląd bez żadnego błędu.

## Zola

```bash
tailwindcss -i css/wejscie.css -o static/css/style.css --minify
zola build
```

W `templates/base.html`: `<link rel="stylesheet" href="{{ get_url(path='css/style.css') }}">`.
Skanowanie od katalogu projektu obejmuje `templates/` i `content/` (klasy w Markdown też trafią do arkusza).

## Hugo

```bash
tailwindcss -i assets/css/wejscie.css -o static/css/style.css --minify
hugo --minify
```

Katalog `public/` i `resources/` dopisz do `.gitignore`, żeby skaner nie czytał wygenerowanego HTML.

## Django i Wagtail

Plik wejściowy w `static_src/wejscie.css`, wynik do `static/css/style.css`, skanowanie szablonów
`templates/` i aplikacji (`@source "../*/templates/*.html";` — sam katalog z gwiazdką `../*/templates` nie jest skanowany). W szablonie `{% static 'css/style.css' %}`,
potem `python-web manage.py collectstatic`. Klasy dodawane w widgetach formularzy w Pythonie
(`attrs={"class": "…"}`) są w plikach `.py` — automatyczne skanowanie je widzi; przy `source(none)` dodaj katalog aplikacji do `@source`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/dyrektywy-i-integracje.md`
