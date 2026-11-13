---
skill: backstop
danaco-id: danaco-id-1004
program: backstop
plik: references/stabilization-and-thresholds.md
temat: "Stabilizacja zrzutów BackstopJS, dobór progów, haki onBefore i onReady, zarządzanie wzorcami"
---

# Stabilizacja zrzutów, progi i wzorce w BackstopJS

Kiedy czytać ten plik: gdy test bez zmian w kodzie bywa czerwony (fałszywe alarmy), gdy trzeba
dobrać `misMatchThreshold` do rodzaju materiału, gdy strona wymaga logowania albo blokady reklam
przed zrzutem, albo gdy ustalasz, kiedy i jak zatwierdzać nowe wzorce.

## 1. Źródła niestabilności i lekarstwa

| Źródło | Objaw | Lekarstwo w BackstopJS |
|---|---|---|
| data, godzina, liczniki, losowe treści | czerwony test bez zmian w kodzie, czasem inne wymiary | `hideSelectors` (element zostaje, jest niewidoczny) albo `removeSelectors` (znika z układu) |
| animacje, karuzele, przejścia | różne klatki animacji | `onReadyScript` wstrzykujący `animation:none;transition:none` (wzór w `scripts/projekt-probny.sh`) |
| kursor w polu tekstowym | migający pasek | `caret-color: transparent` w tym samym stylu |
| fonty ładowane asynchronicznie | inna szerokość tekstu | `await page.evaluate(() => document.fonts.ready)` w `onReady.js`; fonty lokalne zamiast CDN |
| obrazy `loading=lazy`, treść doładowywana | puste miejsca | `readySelector`, `readyEvent`, `delay`, przewinięcie strony w `onReady.js` |
| reklamy, analityka, widżety | losowe treści | `onBeforeScript` z `page.setRequestInterception(true)` i odrzuceniem żądań (gotowy: `assets/onBefore-stabilizacja.js`, zamraża też `Date` i `Math.random`) |
| inny system, przeglądarka, fonty systemowe | różnice w całym tekście | wzorce generowane w tym samym środowisku co test (ten sam serwer albo obraz CI) |

Gotowe haki: `assets/onBefore-stabilizacja.js` i `assets/onReady-stabilizacja.js`, kopiowane przez `scripts/generuj-konfiguracje.py`. Pomiar stabilności: `scripts/stabilnosc.sh backstop.json 3`.

Zasada: test bez zmian w kodzie musi być zielony 3 razy pod rząd, zanim uznasz konfigurację za gotową.
Niestabilny test uczy zatwierdzać różnice bez patrzenia — wtedy nie łapie żadnej regresji.

## 2. Progi

| Pole | Znaczenie | Ustawienie |
|---|---|---|
| `misMatchThreshold` | procent pikseli, który może się różnić bez błędu (na scenariusz) | elementy marki i komponenty: 0; całe strony z treścią: 0,1–1; nigdy powyżej 5 bez decyzji |
| `requireSameDimensions` | zmiana wysokości lub szerokości zrzutu jest błędem | włączone dla stron — przesunięcie układu zawsze widać |
| `selectors` | zrzut wybranych elementów zamiast strony | sekcje i komponenty, które mają być wykrywane czule |

Granulacja decyduje o czułości: zmiana promienia przycisku 6 → 10 px dała w zrzucie sekcji `.karty`
0,12–0,15% różnicy (błąd przy progu 0), a w zrzucie całej strony mieściła się w progu 0,1%
(sprawdzone 10.10.2026, przepis „Regresja promienia”). Komponenty zrzucaj osobno. Bez `resembleOutputOptions.usePreciseMatching` backstop widzi różnice dopiero od 0,01%; pełne progi i klasy: `references/quality-criteria.md`.

## 3. Haki

- `onBeforeScript` — po starcie przeglądarki, przed nawigacją: ciasteczka logowania
  (`page.setCookie`), nagłówki, blokada żądań.
- `onReadyScript` — po załadowaniu i `delay`, przed zrzutem: wyłączenie animacji, oczekiwanie na
  fonty, kliknięcie przełącznika, otwarcie menu.
- Ścieżki haków są względne wobec `paths.engine_scripts`. `backstop init` zakłada wzorcowe haki
  w `backstop_data/engine_scripts/puppet/`.
- W scenariuszu: `clickSelector`, `hoverSelector`, `keyPressSelectors`, `scrollToSelector`,
  `postInteractionWait` — stany bez pisania haka.

## 4. Co zrzucać

- Komponenty i sekcje (`selectors`) — czułe, małe, wykrywają zmiany kształtu i koloru.
- Całe strony (`document`) — wykrywają zmiany układu i wysokości.
- Szerokości z punktów przełamania CSS (np. 375, 768, 1280), nie wszystkie możliwe.
- Stany: hover, focus, otwarte menu, błąd formularza, tryb ciemny.

## 5. Wzorce

- Wzorce (`paths.bitmaps_reference`) trzymaj w repozytorium; duże zestawy w Git LFS.
- `backstop reference` nadpisuje wszystkie wzorce — używaj przy pierwszym uruchomieniu albo
  świadomym resecie. Po przeglądzie różnic zatwierdzaj `backstop approve` (kopiuje ostatnie zrzuty
  testu do wzorców), z `--filter`, gdy zmiana dotyczy jednego scenariusza.
- Redesign zatwierdzaj w całości osobnym commitem „aktualizacja wzorców”.
- Raport różnic (`failed_diff_*.png`, raport HTML) dołącz do PR — to dowód decyzji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `references/stabilization-and-thresholds.md`
