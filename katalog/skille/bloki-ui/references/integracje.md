---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/integracje.md
temat: "Współpraca bloki-ui z innymi programami serwera: tailwindcss, shadcn, motyw-shadcn, danaco-web-katalog, wzorce-przegladaj, shot-scraper, pa11y, lighthouse"
---

# Integracje

Kiedy czytać ten plik: gdy blok ma trafić do większego potoku: budowa arkusza, instalacja komponentów, motyw, przegląd wzorców,
audyt strony.

| Program | Rola w potoku | Polecenie albo uwaga |
|---|---|---|
| `wzorce-przegladaj` | przegląd poziomu wykonania przed pierwszą sekcją (hook wymaga 3 arkuszy) | `wzorce-przegladaj arkusz -k web --arkuszy 3`, potem Read każdego arkusza |
| `bloki-ui` | wybór bloków, miniatury, kopia | `arkusz`, `miniatura`, `pokaz`, `kopiuj` |
| `tailwindcss` | budowa arkusza CSS z tokenów i klas bloków | `tailwindcss -i wejscie.css -o style.css --minify`; skanowanie od katalogu roboczego |
| `shadcn` | komponenty React z rejestru i inicjalizacja projektu | `shadcn add button`; baza `radix` albo `base` zależnie od biblioteki bloku |
| `motyw-shadcn` | motyw kolorów bloków React | `--glowny` nie zmienia koloru tekstu na przycisku: zmierz kontrast |
| `danaco-web-katalog` | całe sekcje i motywy Danaco Web Kit (Astro) z zrzutami oraz szablony stron | gdy potrzebny spójny system z motywami zamiast pojedynczych bloków |
| `shot-scraper` | zrzut sekcji w wybranej szerokości | `shot-scraper plik.html -s '#b' --width 1280 -o s.png` |
| `pa11y`, `lighthouse` | audyt dostępności i wydajności gotowej strony | po złożeniu strony, nie pojedynczej sekcji |
| `apca-kontrast` | pomiar kontrastu pary kolorów | gdy dobierasz `accent` i `on-accent` |
| `danaco-ikona`, `danaco-kroj` | ikony SVG i kroje z polskimi znakami | zamiast emoji i krojów z cudzych hostów |

## Typowe potoki

**Strona statyczna z gotowców:** `wzorce-przegladaj` → karta koncepcji → `bloki-ui arkusz` (HTML i React) → kopia 3 bloków →
tokeny → `zamien-na-tokeny.py` → `porownaj-bloki.sh` → wybór → `kontrola-gotowca.py` → `tailwindcss --minify` → `pa11y`.

**Aplikacja React z shadcn:** `shadcn init` → `bloki-ui arkusz` z `--biblioteka shadcn-ui-blocks` albo `ephraimduncan-blocks` →
`zaleznosci-bloku.py` → `shadcn add` → motyw (`motyw-shadcn`) → zrzuty w trzech szerokościach.

**Strona na Danaco Web Kit:** `danaco-web-katalog szukaj hero --json` dla sekcji w kontrakcie tokenów motywów; `bloki-ui` dla sekcji,
których w Kit nie ma.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/integracje.md`
