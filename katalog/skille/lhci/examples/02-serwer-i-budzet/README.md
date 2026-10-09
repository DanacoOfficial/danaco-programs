# Przykład 02: kilka podstron, serwer startowany przez lhci, preset i budżet zasobów

**Zadanie.** Bramka przed publikacją dwóch podstron (`strona/index.html`, `strona/kontakt.html`):
gotowy zestaw audytów `lighthouse:no-pwa`, kategorie performance ≥ 0,9 i accessibility ≥ 0,95,
budżet: obrazy ≤ 40 KiB, skrypty ≤ 50 KiB, razem ≤ 200 KiB, 0 zasobów stron trzecich.
Serwer ma uruchamiać i zatrzymywać sam lhci.

**Polecenie (sprawdzone 02.10.2026).**
```bash
cp -a /danaco-nexus/danaco-programs/katalog/skille/lhci/examples/02-serwer-i-budzet $TMPDIR/lh2 && cd $TMPDIR/lh2
./przygotuj.sh                       # obrazy hero-600/800/1200 (jpg+webp)
env -u DISPLAY lhci autorun          # lighthouserc.json z katalogu bieżącego; 2 URL × 3 przebiegi ≈ 60 s
```

**Droga do zielonej bramki (każdy krok uruchomiony):**
| Przebieg | Wynik | Wniosek |
|---|---|---|
| 1 | `WARNING: Timed out waiting for the server to start listening` + `Error: Cannot use both budgets AND assertions` | `python3 -m http.server` buforuje wyjście – wzorzec gotowości nie pada → `python3 -u`; `budgetsFile` wyklucza `assertions` → budżet jako asercje `resource-summary:*` |
| 2 | ✘ `errors-in-console` (obie strony) | 404 na `/favicon.ico` i brakujące obrazy → dodany `favicon.ico`, skopiowane obrazy |
| 3 | ✘ `image-delivery-insight` 0,5, ✘ `lcp-discovery-insight` 0 (`fetchpriority=high should be applied`), ✘ `uses-responsive-images` | LCP pobierany przez `<link rel=preload>` bez `fetchpriority` → dodane; brak wariantu 800w dla DPR 1,75 → `hero-800.*`, `sizes` z maks. szerokością kolumny |
| 4 | ✘ `image-delivery-insight` 0,5 – „800×533 dla wyświetlanych 412×274” | audyt porównuje z pikselami CSS, a emulowany ekran ma DPR 1,75 (potrzeba ~721 px) → świadoma decyzja: `warn` z uzasadnieniem |
| 5 | **kod 0**, obie strony 100/100/100/100; pozostało ostrzeżenie `uses-long-cache-ttl` | serwer statyczny bez nagłówków cache – ustawić na produkcji (CDN), nie w bramce |

**Wniosek.** Preset to lista decyzji, nie wyrok: każdy czerwony audyt albo naprawiasz, albo
wyłączasz/obniżasz **z zapisanym uzasadnieniem** (tu: `cache-insight` – serwer testowy,
`image-delivery-insight` – DPR, `uses-http2` i `csp-xss` – sprawa serwera produkcyjnego, nie builda).
