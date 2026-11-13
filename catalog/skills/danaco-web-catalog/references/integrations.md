---
skill: danaco-web-catalog
danaco-id: danaco-id-0099
program: danaco-web-catalog
plik: references/integrations.md
temat: "Współpraca danaco-web-catalog z innymi programami: kto za co odpowiada, odesłania do paczek bloki-ui, tailwindcss, shadcn i potok witryny"
---

# Integracje: kto za co odpowiada

Kiedy czytać ten plik: gdy zadanie dotyka kilku programów naraz (strona z Kitu plus blok React, motyw plus komponenty, zrzuty plus
audyt) i trzeba wiedzieć, której paczki użyć zamiast powielać jej wiedzę. Ta paczka odpowiada za gotowce Danaco (Kit: sekcje,
motywy, presety, typy podstron; szablony z kolekcji) i za drogę od koncepcji do złożonej witryny. Reszta ma właściciela.

## Podział odpowiedzialności

| Pytanie | Paczka | Plik do przeczytania |
|---|---|---|
| gotowy kod pojedynczej sekcji (HTML z Tailwind 4, React, Vue, Svelte) do skopiowania | `bloki-ui` | `references/dobor-blokow.md`, `references/adaptacja-na-marke.md` |
| archetypy hero, cennika i stopki z kodu HTML, rubryka 0–2 dla bloków | `bloki-ui` | `references/dobor-blokow.md` |
| klasy Tailwind, skala pisma, siatka, kolor, kontrast, ruch, własny arkusz | `tailwindcss` | `references/typografia-i-rytm.md`, `kolor-i-kontrast.md`, `siatka-i-odstepy.md`, `tokeny-theme.md` |
| komponenty shadcn/ui w aplikacji React, panel, tabela, formularz | `shadcn` | `references/screen-composition.md`, `themes-and-tokens.md` |
| zmienne motywu shadcn z koloru marki | `motyw-shadcn` | opis programu |
| ikony SVG do sekcji | `danaco-icon` | opis programu |
| krój pisma z Google Fonts, podzbiór z polskimi znakami | `danaco-kroj` | opis programu |
| zasoby: ilustracje, 3D, Lottie, biblioteki npm | `danaco-assets` | opis programu |
| koncepcja, rdzeń marki, kierunki | `myslenie-koncepcyjne`, a dla nowej marki `budowanie-marki` | skill |
| przegląd poziomu wykonania przed pracą wizualną | `wzorce-przegladaj` | opis programu |
| zrzuty ekranu na żądanie | `shot-scraper` albo `playwright` | opis programu |
| audyt dostępności, linków, HTML, wydajności | `pa11y`, `lychee`, `vnu`, `lighthouse` | `references/site-verification.md` |
| optymalizacja zdjęć (WebP, AVIF, rozmiary) | programy dziedziny `obraz` | opis programu |

Zasada: w tej paczce nie ma wiedzy o klasach Tailwind ani o komponentach shadcn; jeśli ją potrzebujesz, sięgnij po paczkę, nie
szukaj tu. W drugą stronę: paczki `bloki-ui` i `tailwindcss` odsyłają tutaj po całe sekcje Kitu, motywy i presety.

## Potok witryny

```text
karta koncepcji ─► wzorce-przegladaj (3 arkusze) ─► danaco-web-catalog szukaj ─► arkusz-kandydatow.py
      ─► zloz-witryne.sh (preset + motyw) ─► podmien-marke.py ─► blok-marki.py ─► site.yaml (sekcje)
      ─► pnpm build ─► kontrola-witryny.cjs (jasny, ciemny) ─► obejrzenie zrzutów ─► vnu, lychee, pa11y, lighthouse
```

## Dwa style w jednym projekcie

Typowa kolizja: witryna z Kitu (motyw z tokenami `--color-*`) dostaje blok React z `bloki-ui` (role shadcn `--background`,
`--primary`). Dwa rozwiązania: (1) przepisz blok na sekcję Kitu według `kit/KONTRAKT.md` (schemat Zod, `example.json`, tokeny
`--color-*`), albo (2) zbuduj aplikację React osobno i połącz ją odnośnikiem; nie mieszaj obu systemów w jednym arkuszu.

## Kiedy Kit, kiedy `bloki-ui`

| Sytuacja | Wybór |
|---|---|
| witryna wielostronicowa, spójny system tokenów i dostępność AA bez pracy | Kit (ta paczka) |
| jedna sekcja do statycznej strony HTML | `bloki-ui` (bloki HTML z Tailwind 4) |
| sekcja do aplikacji React z shadcn | `bloki-ui` i `shadcn` |
| panel, tabele, wykresy | szablon z kolekcji (`references/collection-templates.md`) albo `shadcn` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-catalog` · danaco-id-0099 · plik `references/integrations.md`
