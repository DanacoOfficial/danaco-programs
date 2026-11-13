---
skill: astro-nowy
danaco-id: danaco-id-1244
program: astro-nowy
plik: references/content-and-deployment.md
temat: "Kolekcje treści, MDX, obrazy astro:assets, style, wyspy interaktywne i wdrożenie witryny Astro"
---

# Treść, obrazy i wdrożenie w projekcie Astro

Kiedy czytać ten plik: gdy projekt z `astro-nowy` dostaje nowe kolekcje albo pola, wpisy MDX
z komponentami, obrazy optymalizowane w czasie budowy, style Tailwind, komponenty interaktywne
albo trzeba go wdrożyć.

## Kolekcje i schemat

Kolekcja to katalog plików plus schemat Zod w `src/content.config.ts`. Nową kolekcję (np. `uslugi`)
dodaj obok `wpisy`:

```ts
const uslugi = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/uslugi' }),
  schema: ({ image }) => z.object({
    nazwa: z.string(),
    cena: z.number().nonnegative(),
    zdjecie: image().optional(),
  }),
});
export const collections = { wpisy, uslugi };
```

`image()` w schemacie sprawdza, czy plik obrazu istnieje, i pozwala go optymalizować. Wpis niezgodny
ze schematem przerywa `astro build` z nazwą kolekcji, pliku i pola. Strony list i szczegółów pisz jak
`src/pages/wpisy/` w szablonie: `getCollection('uslugi')` i `getStaticPaths()`.

## MDX

Pliki `.mdx` w kolekcji mogą importować komponenty i obrazy (sprawdzone 2026-10-10):

```mdx
import { Image } from "astro:assets";
import baner from "../../assets/baner.png";

<Image src={baner} alt="Opis obrazu" width={400} />
```

Ścieżki importów są względne do pliku wpisu.

## Obrazy

Obrazy z `src/assets/` wstawiane przez `<Image>` są w czasie budowy skalowane i zapisywane jako WebP
w `dist/_astro/` z atrybutami `width`, `height`, `loading="lazy"` (sharp jest w szablonie). Pliki
z `public/` trafiają do wyniku bez zmian — tam tylko favicony i pliki, których nie wolno zmieniać.
Atrybut `alt` jest wymagany; pusty `alt=""` tylko dla ozdobników.

## Style

- Własne style: `src/styles/global.css` (dołączony w `Uklad.astro`) i bloki `<style>` w komponentach
  (zakres ograniczony do komponentu).
- Tailwind bez dodatkowych pakietów: `tailwindcss -i src/styles/tw.css -o public/tw.css --minify`
  przed `astro build`, w układzie `<link rel="stylesheet" href="/tw.css">`. Integracja przez Vite
  (`npm install tailwindcss @tailwindcss/vite`) wymaga sieci i zmienia `package.json`.

## Wyspy interaktywne

Komponenty React, Vue albo Svelte wymagają integracji (`@astrojs/react` itd.), której szablon nie ma;
instaluj ją `npm install` w katalogu projektu i dopisz do `integrations` w `astro.config.mjs`.
Komponent renderuje się do HTML w czasie budowy, a JavaScript trafia do przeglądarki tylko z
dyrektywą `client:load`, `client:visible` albo `client:idle` — bez niej strona zostaje bez JS.

## Wdrożenie

1. `site` w `astro.config.mjs` = docelowa domena; dla podkatalogu także `base: '/sciezka'`.
2. `ASTRO_TELEMETRY_DISABLED=1 npx astro build` — kod 0.
3. Kontrola: `vnu` lub `html-validate`, `lychee dist`, opcjonalnie `pagefind --site dist`.
4. Katalog `dist/` na hosting statyczny albo za Caddy (`file_server`). Pliki w `dist/_astro/` mają
   skróty w nazwach i mogą mieć długi czas cache.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `astro-nowy` · danaco-id-1244 · plik `references/content-and-deployment.md`
