---
name: astro-nowy
description: "Zakłada nową witrynę treściową na Astro 7 z gotowego szablonu z kompletem zależności (bez sieci i bez npm install): kolekcja wpisów Markdown i MDX ze schematem, układ po polsku, mapa witryny, optymalizacja obrazów sharp, budowa do dist/ i podgląd w tle. Używaj zawsze, gdy zadanie brzmi: postaw stronę firmową, landing, blog albo serwis treści w Astro, strona z komponentami i Markdown, szybka strona statyczna z wyspami interaktywnymi, migracja bloga do Astro, także gdy użytkownik mówi tylko o nowoczesnej stronie statycznej z komponentami."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1244
  program: astro-nowy
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "astro 7.3.8"
---

# astro-nowy — nowa witryna Astro z szablonu

`astro-nowy <katalog>` kopiuje szablon `/danaco-nexus/danaco-programs/web/astro/szablon` (Astro 7.3.8,
`@astrojs/mdx`, `@astrojs/sitemap`, `sharp`, około 148 MB z `node_modules`) do nowego katalogu.
Projekt od razu się buduje, bez `npm install` i bez sieci. Dalsza praca to zwykłe polecenia Astro
uruchamiane w katalogu projektu: `npx astro build`, `npx astro dev`.

Szkielet projektu:

| Ścieżka | Rola |
|---|---|
| `src/content.config.ts` | kolekcja `wpisy`: pola `tytul`, `opis`, `data`, `szkic` (schemat Zod) |
| `src/content/wpisy/*.md`, `*.mdx` | treść wpisów |
| `src/pages/index.astro`, `src/pages/wpisy/` | strona główna, lista wpisów, strona wpisu (szkice pominięte) |
| `src/layouts/Uklad.astro`, `src/styles/global.css` | układ z `lang="pl"` i style |
| `astro.config.mjs` | `site` (adres witryny) i integracje |

## Kiedy astro-nowy, a kiedy inny program

- **astro-nowy** — strona firmowa, landing, blog z komponentami, wyspami interaktywnymi (React, Svelte)
  i optymalizacją obrazów; zespół zna JavaScript.
- **zola** — prosta wizytówka albo blog bez Node i bez `node_modules`.
- **hugo** — bardzo duża witryna, wielojęzyczność i szybkość budowy tysięcy stron.
- **starlight-nowy** — portal dokumentacji (nawigacja, wyszukiwarka, tryb ciemny) też na Astro.
- **wagtail**, **ghost** — treść edytowana w panelu z bazą danych; Astro to strona statyczna.

## Zasady pracy

1. **Ustaw `site` w `astro.config.mjs` od razu.** Mapa witryny i adresy kanoniczne biorą z niego
   domenę; przykład `https://example.com` trafi inaczej do `sitemap-index.xml`.
2. **Kontrolą jest `npx astro build` z kodem 0.** Wpis niezgodny ze schematem kolekcji przerywa budowę
   błędem `InvalidContentEntryDataError` z nazwą pola, więc schemat pilnuje treści za ciebie.
3. **Podgląd tylko w tle z zatrzymaniem:** `npx astro dev --background --port N`, potem
   `npx astro dev stop`. Zwykłe `astro dev` blokuje sesję.
4. **Nie uruchamiaj `astro check` ani `astro add` bez potrzeby.** Oba wymagają pakietów spoza
   szablonu i pytają interaktywnie o instalację (`Continue?`); integrację dodawaj świadomie
   `npm install` w projekcie.
5. **Telemetria:** Astro wysyła anonimowe statystyki; w automatyzacji ustaw
   `ASTRO_TELEMETRY_DISABLED=1`.

## Przepisy

Nowa witryna i budowa: trzy strony, mapa witryny, wynik w `dist/`:

```bash przepis
# limit: 300
astro-nowy strona
cd strona && ASTRO_TELEMETRY_DISABLED=1 npx astro build > budowa.log 2>&1
grep -o '3 page(s) built' budowa.log
ls dist dist/wpisy
# oczekiwane: 3 page(s) built
# oczekiwane: sitemap-index.xml
# oczekiwane: pierwszy-wpis
```

Nowy wpis, szkic pominięty w wyniku, wpis bez wymaganego pola zatrzymuje budowę:

```bash przepis
# limit: 300
astro-nowy strona >/dev/null && cd strona
printf -- '---\ntytul: Cennik 2026\nopis: Ceny usług.\ndata: 2026-03-01\n---\nTreść cennika.\n' > src/content/wpisy/cennik-2026.md
printf -- '---\ntytul: Szkic\nopis: Roboczy.\ndata: 2026-03-02\nszkic: true\n---\nTajne.\n' > src/content/wpisy/szkic.md
ASTRO_TELEMETRY_DISABLED=1 npx astro build > budowa.log 2>&1
ls dist/wpisy
printf -- '---\ntytul: Bez opisu\ndata: 2026-03-03\n---\nx\n' > src/content/wpisy/zly.md
ASTRO_TELEMETRY_DISABLED=1 npx astro build > blad.log 2>&1 || echo "kod $?"
grep -o 'InvalidContentEntryDataError' blad.log | head -1
# oczekiwane: cennik-2026
# oczekiwane: kod 1
# oczekiwane: InvalidContentEntryDataError
```

Podgląd w tle, odczyt strony i zatrzymanie serwera; drugi `astro-nowy` do istniejącego katalogu
kończy się kodem 1:

```bash przepis
# limit: 300
astro-nowy strona >/dev/null && cd strona
ASTRO_TELEMETRY_DISABLED=1 npx astro dev --background --port 4399 > dev.log 2>&1
sleep 5
node -e 'fetch("http://127.0.0.1:4399/wpisy/").then(r => console.log("http", r.status))'
npx astro dev stop > stop.log 2>&1 && grep -o 'Stopped dev server' stop.log
cd .. && (astro-nowy strona 2>&1 || echo "kod $?")
# oczekiwane: http 200
# oczekiwane: Stopped dev server
# oczekiwane: istnieje: strona
# oczekiwane: kod 1
```

## Polecenia używane na co dzień

| Polecenie (w katalogu projektu) | Działanie |
|---|---|
| `npx astro build` | budowa do `dist/` |
| `npx astro dev --background --port N` | serwer podglądu w tle; `npx astro dev status`, `logs`, `stop` |
| `npx astro preview` | podgląd zbudowanego `dist/` |
| `npx astro sync` | typy kolekcji treści w `.astro/` po zmianie schematu |
| `npx astro build --site https://domena.pl` | budowa z inną domeną bez edycji konfiguracji |
| `astro-nowy --version` | wersja Astro w szablonie |

Kolekcje, MDX, obrazy, wyspy interaktywne, Tailwind i wdrożenie: `references/content-and-deployment.md`.

## Pułapki

- Każdy projekt to pełna kopia `node_modules` (około 148 MB); nie zakładaj projektów w `~` ani
  w katalogu programów, tylko w katalogu projektu.
- Adresy wpisów pochodzą z nazw plików (`cennik-2026.md` → `/wpisy/cennik-2026/`); polskie znaki
  i spacje w nazwach plików dają nieczytelne adresy — nazwę pliku zrób programem `slugify`.
- Po zmianie schematu w `content.config.ts` stary cache `.astro/` może podawać nieaktualne typy;
  `npx astro sync` albo `npx astro dev --force`.
- Serwer podglądu bez `stop` zostaje w tle (plik blokady w projekcie); następny start na tym samym
  porcie zgłosi działający serwer.

## Weryfikacja wyniku

`npx astro build` z kodem 0 → `vnu` albo `html-validate` na `dist/**/*.html` → `lychee dist` →
`pagefind --site dist`, jeśli potrzebna wyszukiwarka → zrzut `shot-scraper` z `npx astro preview`.

## Pliki paczki

- `references/content-and-deployment.md` — czytaj, gdy rozbudowujesz kolekcje i schemat, używasz MDX
  i komponentów, obrazów `astro:assets`, wysp interaktywnych, Tailwind albo wdrażasz `dist/`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `astro-nowy` · danaco-id-1244 · plik `SKILL.md`
