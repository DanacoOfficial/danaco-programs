---
skill: dembrandt
danaco-id: danaco-id-1073
program: dembrandt
plik: references/opcje-i-formaty-eksportu.md
temat: "Opcje dembrandt, formaty eksportu (JSON, DTCG, Tailwind v4, shadcn, DESIGN.md), wykrywanie dryfu, kontrast WCAG, piaskownica i pułapki"
---

# Opcje i formaty eksportu dembrandt

## Kiedy czytać ten plik

Czytaj go, gdy trzeba wybrać opcje `dembrandt` do konkretnego zadania (eksport, wersja ciemna lub mobilna, wiele
podstron, kontrola dryfu, kontrast), gdy wynik wygląda na niepełny albo gdy polecenie kończy się błędem, zawiesza się
lub zwraca zepsuty JSON.

## Spis treści

1. Co wyciąga dembrandt
2. Opcje ekstrakcji
3. Opcje eksportu
4. Formaty eksportu i ich cechy
5. Dryf wizualny
6. Kontrast WCAG
7. Piaskownica agenta
8. Pomiary
9. Pułapki
10. Licencja

## 1. Co wyciąga dembrandt

`dembrandt` otwiera podany adres w prawdziwej przeglądarce (Chromium) i wyciąga z działającej strony system
projektowy: paletę kolorów z wykrytymi rolami (tło, tekst, akcent), skalę typografii, odstępy, promienie
zaokrągleń, cienie, style komponentów (przyciski ze stanami `:hover` i `:focus`, pola formularzy, linki), punkty
przełamania układu, favicony, logo i wykryte frameworki CSS. Wykrywa wartości faktycznie renderowane i obliczone, a
nie wartości z samego CSS źródłowego. Dla koloru akcentu sam dopisuje wariant stanu najechania (w próbie `#694ed9`
dla `#7c5cff`).

## 2. Opcje ekstrakcji

Wzorzec: `dembrandt URL [ścieżki...] [opcje]`. Ścieżki (na przykład `/cennik /dokumentacja`) dociągają i scalają
tokeny z podstron tej samej domeny.

| Opcja | Działanie |
|---|---|
| `--dark-mode` | osobny przebieg dla wersji ciemnej |
| `--mobile` | osobny przebieg dla widoku mobilnego |
| `--slow` | trzykrotnie dłuższe limity czasu dla ciężkich stron i aplikacji SPA |
| `--crawl [N]` | autodetekcja do N podstron przez linki w DOM |
| `--sitemap` | odkrywanie podstron przez `sitemap.xml` |
| `--cookie`, `--header` | uwierzytelnienie i nagłówki |
| `--user-agent`, `--locale`, `--timezone`, `--screen-size` | parametry przeglądarki |
| `--no-sandbox` | wymagane w piaskownicy agenta |
| `--stealth` | spoofing przeglądarki i symulacja ruchu myszy; dosłowne zastrzeżenie w pomocy: używać tylko za zgodą |

## 3. Opcje eksportu

| Opcja | Wynik |
|---|---|
| `--json-only` | czysty JSON na standardowe wyjście |
| `--save-output` | zapis do katalogu `output/<domena>/` |
| `--dtcg` | tokeny w formacie W3C Design Tokens |
| `--tailwind [ścieżka]` | motyw Tailwind v4 (`@theme`) |
| `--shadcn [ścieżka]` | motyw shadcn/ui |
| `--design-md` | raport `DESIGN.md` |
| `--brand-guide` | przewodnik marki w PDF |
| `--html [ścieżka]` | samodzielny raport HTML |
| `--screenshot ŚCIEŻKA` | zrzut widoku (nie całej strony) |
| `--raw-colors` | kolory bez grupowania |
| `--color-format {hex,rgb,oklch,lch,source}` | notacja kolorów w wyniku |
| `--ai` | eksperymentalne przewidywanie koloru głównego modelem ML |
| `--key` | klucz do synchronizacji z kontem usługi; niepotrzebny do pracy lokalnej |

## 4. Formaty eksportu i ich cechy

- JSON ma klucze: colors, typography, spacing, borderRadius, shadows, components, breakpoints, logo, favicons i
  frameworks. Kolory semantyczne w próbie zgadzały się ze źródłem: tło `rgb(11,13,20)` (`#0b0d14`), tekst
  `rgb(232,230,240)`, główny `rgb(124,92,255)` (`#7c5cff`).
- DTCG (`--dtcg --save-output`) tworzy w `output/<domena>/` dwa pliki: pełną ekstrakcję ze znacznikiem czasu oraz plik
  `...tokens.json` w formacie DTCG. Log wypisuje drzewo komponentu (przycisk: tło, tekst, `padding: 12px 24px`,
  `radius: 8px`, cień `rgba(124,92,255,0.4) 0px 4px 12px 0px`).
- Tailwind v4 (`--tailwind`) zapisuje `theme.css` z komentarzem „Observed values only... This is a draft to check, not
  a source of truth”. Narzędzie nie zgaduje brakujących odcieni skali, tylko zapisuje to, co zmierzyło.
- shadcn (`--shadcn`) zapisuje `shadcn.css` z komentarzem „4 of 18 slots were observed” i listą slotów, których
  nie wykryto (na przykład `card`, `popover`, `destructive`, `border`); pozostają na wartościach domyślnych shadcn.
  Kolory są w `oklch()`.
- DESIGN.md (`--design-md`) to raport Markdown: role kolorów, do trzech stylów tekstu (rodzina, rozmiar, waga) i
  pełna skala odstępów z zmierzonymi wartościami.
- Eksport Tailwind i shadcn to szkic do weryfikacji, nie gotowy system. Pełniejszy system uzyskasz, dociągając więcej
  podstron (`--crawl`, `--sitemap`).

## 5. Dryf wizualny

`--compare BAZA.json` porównuje bieżącą ekstrakcję z zapisaną bazą. Kod wyjścia 1 oznacza wykryty dryf, a 2 oznacza
nieczytelny plik bazowy, więc polecenie jest gotową bramką dla skryptu lub CI.

| Sytuacja | Wynik |
|---|---|
| brak zmian | `Drift vs baza.json (local): stable 0 — 0 changed, 0 added, 0 removed`, kod 0 |
| zmiana koloru akcentu z fioletu na czerwień | `drift 36 (threshold 10) — 1 changed, 1 added, 1 removed`, kod 1 |
| `--approve` po świadomej zmianie | `Baseline accepted (--approve): baza.json`, kolejne porównanie wraca do `stable 0` |

Baza powstaje poleceniem `--json-only > baza.json`. Cykl: zapisz bazę po akceptacji wyglądu, porównuj okresowo,
przy niezerowym kodzie zdecyduj o `--approve` (świadoma zmiana) albo o przywróceniu wyglądu.

## 6. Kontrast WCAG

`--wcag` dodaje do JSON klucz `wcag`, a każdy kolor palety dostaje pole `contrastAgainst` z konkretnymi parami.
Przykład dla czerwieni: na ciemnym tle `{"bg": "#0b0d14", "ratio": 4.85, "aa": true}`, na białym
`{"bg": "#ffffff", "ratio": 4, "aa": false}` (próg AA dla zwykłego tekstu to 4,5:1). To węższy widok niż audyt całej
strony programami `pa11y` czy `axe`: liczy pary kolorów z wykrytej palety.

## 7. Piaskownica agenta

Cel ekstrakcji to zwykle publiczny adres, a w piaskownicy sieć jest wyłącznie przez pośrednika na portach 80 i 443.
Sprawdź, czy `dembrandt` honoruje zmienne `HTTPS_PROXY` i `HTTP_PROXY`, albo użyj zewnętrznej instancji Chromium z
flagą `--proxy-server`. Strony lokalne (`127.0.0.1`) nie wymagają pośrednika. Zawsze dodawaj `--no-sandbox`: Chromium
bez piaskownicy jądra w kontenerach inaczej odmawia startu. Limit zadania w `run_program` to 600 s; `--crawl` i
`--sitemap` ogranicz liczbą podstron.

## 8. Pomiary

Pojedyncza ekstrakcja trwa od 12,8 do 13,9 s niezależnie od formatu eksportu (dominuje start przeglądarki i render).
Strona python.org: 9,3 s. Lokalna strona testowa: 8 s w jednym pomiarze. Dla `--crawl N` licz czas proporcjonalnie do N.

## 9. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EXTRACTION_FAILED` po około 2 minutach | strona z treścią krótszą niż około 100 znaków uznana za pustą | testuj na pełnej stronie |
| zepsuty JSON | `> plik.json 2>&1` miesza strumienie | `> plik.json 2>log.txt` |
| wywołanie wisi kilka minut | nieoczekiwana próba instalacji przeglądarki | opakuj w `timeout` (60 do 120 s) |
| niepełna paleta na wolnej stronie | strona nie zdążyła się wyrenderować | `--slow` |
| brak ciemnych kolorów | domyślny przebieg jasny | `--dark-mode` |
| kod 2 z `--compare` | nieczytelny plik bazowy | odtwórz bazę |

## 10. Licencja

Narzędzie ma płatny poziom synchronizacji z kontem usługi (`--key`, zmienna `DEMBRANDT_KEY`), ale pełna ekstrakcja
lokalna i wszystkie formaty eksportu działają bez klucza; płatna funkcja dotyczy tylko zapisu wyników w chmurze.
Przed użyciem w projekcie komercyjnym na dużą skalę sprawdź aktualny regulamin dostawcy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dembrandt` · danaco-id-1073 · plik `references/opcje-i-formaty-eksportu.md`
