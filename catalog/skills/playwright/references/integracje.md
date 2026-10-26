---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/integracje.md
temat: "Playwright w potoku z tailwindcss, shadcn, danaco-quality-check, backstop, lighthouse"
---

# Playwright w potoku z innymi programami

## Kiedy czytać ten plik

Gdy decydujesz, który program robi którą część kontroli i w jakiej kolejności.


| Program | Co daje | Jak się zazębia z Playwrightem |
|---|---|---|
| `tailwindcss` | budowa stylu, tokeny, skala | paczka ma własny `zrzuty-i-pomiar.mjs` (zrzuty, ciemny motyw, sekcje) i `porownaj-warianty.sh`; po zbudowaniu CSS uruchamiasz tu `ocena-wizualna.mjs` dla progów WCAG i klawiatury; wariantów nie powielaj — użyj skryptu tamtej paczki |
| `shadcn` | komponenty Radix/Base UI | `dostepnosc-klawiatury.mjs` sprawdza okna, menu i listy; `zrzuty-projektu.sh` robi zrzuty całego projektu; tu: ścieżki e2e i ocena całych ekranów |
| `danaco-quality-check` | maszynowe kontrole kodu przed oddaniem | `danaco-quality-check` odpowiada za kod (lint, typy, sekrety); `scripts/kontrola-e2e.sh` za zachowanie w przeglądarce; oddanie wymaga obu |
| `backstop` | duże zestawy scenariuszy wizualnych, raport HTML | gdy stron jest dziesiątki; pojedyncza strona — `--wzorzec` z tej paczki |
| `odiff` | porównanie dwóch PNG, kody 0/21/22 | używany przez `ocena-wizualna.mjs`; samodzielnie do porównania dowolnych zrzutów |
| `lighthouse`, `lhci` | wydajność, Core Web Vitals, SEO | ocena wizualna nie mierzy wydajności; po zielonym pomiarze uruchom lighthouse na tej samej wersji strony |
| `pa11y`, `axe` | pełny audyt WCAG | uzupełnienie kontroli klawiatury i kontrastu; axe w teście przez `@axe-core/playwright` |
| `playwright-mcp` | agent ogląda stronę interaktywnie | eksploracja i diagnoza; powtarzalna kontrola zostaje skryptem z tej paczki |
| `vitest`, `hurl` | logika i API bez przeglądarki | kombinacje danych tam, ścieżki użytkownika tu |

## Kolejność w pracy nad stroną

1. Koncepcja i wykonanie (`tailwindcss`, `shadcn`).
2. Pętla wzroku: `scripts/petla-wzroku.sh` (ta paczka), do skutku.
3. E2E ścieżek i stanów (`e2e-sciezki-krytyczne.md`), trzy profile.
4. Wzorzec zatwierdzony, regresja (`regresja-wizualna.md`).
5. `lighthouse` na wersji produkcyjnej, `danaco-quality-check` na kodzie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/integracje.md`
