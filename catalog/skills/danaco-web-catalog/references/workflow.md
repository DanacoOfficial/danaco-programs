---
skill: danaco-web-catalog
danaco-id: danaco-id-0099
program: danaco-web-catalog
plik: references/workflow.md
temat: "Od zlecenia do witryny: wybór ścieżki, kolejność kroków, kontrole z progami i kryterium zatrzymania"
---

# Przepływ pracy: od zlecenia do witryny

Kiedy czytać ten plik: na początku każdego zlecenia, w którym powstaje strona albo jej sekcja z gotowców Danaco. Model zwykle
zaczyna od `danaco-web-catalog szukaj hero`, bierze pierwszy wynik i składa stronę z tego, co znalazł. Wynik jest poprawny i
bezosobowy: każdy preset wygląda jak preset, a treść domyślna („Porozmawiajmy o Twoim projekcie”) trafia do piekarni. Gotowiec
daje rytm, dostępność i stany, a ideę, treść, tokeny marki i pomiar musisz dołożyć.

## Cztery ścieżki

| Ścieżka | Kiedy | Punkt startu | Czas do pierwszego zrzutu |
|---|---|---|---|
| Preset z Kitu | witryna wielostronicowa dla branży z listy 12 presetów (restauracja, przychodnia, kancelaria, SaaS, szkoła, urząd...) | `scripts/zloz-witryne.sh KATALOG MOTYW PRESET` | ok. 20 s (instalacja 3 s, budowa 4–10 s) |
| Sekcje Kitu na własnej mapie | branża spoza presetów albo strona o nietypowej strukturze | preset najbliższy branży jako szkielet, `site.yaml` przepisany od zera | jak przy ścieżce „Preset z Kitu” |
| Szablon z kolekcji | całość ma wyglądać jak konkretny, nowoczesny szablon (panel, landing, portfolio, blog) | `szablony` w kolekcji, zrzuty w `podglad/` (pole `zrzuty` wyniku `szukaj --json`) | od 5 min (instalacja i budowa Next) |
| Bloki z kodem | pojedyncze sekcje do istniejącego projektu React albo HTML | paczka `bloki-ui` (kod do skopiowania), komponenty: paczka `shadcn` | zależy od projektu |

Reguła wyboru: najpierw ścieżka „Preset z Kitu” lub „Sekcje Kitu na własnej mapie”, bo Kit daje jeden system tokenów i dostępność AA bez pracy; „Szablon z kolekcji”, gdy klient wskazał wygląd
albo potrzebny jest panel (Kit nie ma aplikacji panelowych poza szablonem `apps/next-dashboard`); „Bloki z kodem”, gdy kod trafia do istniejącej
aplikacji. Mieszanie ścieżek w jednym projekcie kończy się dwoma systemami stylów: nie rób tego bez przepisania bloku na tokeny.

## Kolejność kroków

1. **Karta koncepcji** (5 pól, `references/page-concept.md`): rdzeń, trzy kierunki, wybór, ton, dowód. Zapisz ją, zanim
   uruchomisz `danaco-web-catalog`.
2. **Przegląd poziomu wykonania**: program `wzorce-przegladaj`, 3 arkusze z kategorii `web`; nazwij 3 cechy najlepszych wzorców i
   3 banały do ominięcia (wymaga tego hook sesji przed zapisem plików wizualnych).
3. **Kandydaci**: `danaco-web-catalog szukaj FRAZA --json --limit 12 | arkusz-kandydatow.py arkusz.png`, obejrzyj arkusz (Read),
   wybierz 3 kandydatów oceną 0–2 (`references/selection-for-concept.md`). Presety i motywy oglądaj tak samo.
4. **Złożenie**: `scripts/zloz-witryne.sh`, potem w `site.yaml` motyw, nazwa, kontakt i strona główna z własnych sekcji
   (`replace: true`).
5. **Przeróbka na markę** (`references/brand-conversion.md`): blok marki w `tokens.css`, krój nagłówków, treść, podmiana
   fikcyjnej marki, układ strony głównej.
6. **Pętla wzroku**: `scripts/kontrola-witryny.cjs` w trybie jasnym i ciemnym, zrzuty w 375, 768 i 1280 px obejrzane (Read na PNG),
   poprawki, ponowny pomiar. Dwa albo trzy warianty strony głównej porównane obok siebie, nie jeden.
7. **Kontrola końcowa** (`references/site-verification.md`): budowa, HTML, linki, dostępność, wydajność.
8. **Oddanie**: karta koncepcji, lista użytych identyfikatorów sekcji i motywu, wynik pomiaru, obejrzane zrzuty.

## Kontrole

| Kontrola | Warunek przejścia |
|---|---|
| po kroku 1 | karta ma wszystkie pola, a kierunek przechodzi test zamiany nazwy (strona przestaje pasować do konkurenta) |
| po kroku 3 | 3 kandydaci z oceną ≥ 7 z 10 punktów rubryki |
| po kroku 4 | `pnpm build` kod 0, liczba stron zgodna z `site.yaml` |
| po kroku 5 | brak nazwy fikcyjnej marki w `content`, `site.yaml`, `dist`; brak tekstu domyślnego presetu na stronie głównej |
| po kroku 6 | `kontrola-witryny.cjs` kod 0 w trybie jasnym i ciemnym, zrzuty obejrzane |

## Kiedy przestać

Strona jest gotowa, gdy: pomiar ma 0 błędów, trzy zrzuty obejrzane, odpowiedź na „co ta strona mówi w dwie sekundy” pasuje do
rdzenia z karty, a zamiana nazwy marki na konkurenta jest widoczna na pierwszym ekranie. Kolejna iteracja bez zmiany tych
czterech miar to polerowanie, nie praca nad wynikiem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-catalog` · danaco-id-0099 · plik `references/workflow.md`
