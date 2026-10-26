---
skill: pagedjs-cli
danaco-id: danaco-id-0426
program: pagedjs-cli
plik: references/opcje-i-stan-flag.md
temat: "Opcje pagedjs-cli 0.4.3: co działa, co nie, dostęp do plików i sieci, własne skrypty, przeglądarka"
---

# pagedjs-cli: opcje i ich stan w wersji 0.4.3

Kiedy czytać ten plik: zanim użyjesz opcji wiersza poleceń innej niż `-o`, `--style`, `-t` —
część z nich w tej wersji nie działa albo kończy się wyjątkiem, a część zachowuje się inaczej,
niż mówi pomoc.

## Stan opcji

| Opcja | Stan | Sprawdzenie |
|---|---|---|
| `-o PLIK` | działa; rozszerzenie `.pdf` albo `.html` (z `-x`) | 10.10.2026 |
| `-x`, `--html` | działa: HTML po podziale na strony (13 kontenerów `.pagedjs_page` dla 3 stron księgi) | 10.10.2026 |
| `--style PLIK.css` | działa: arkusz doklejony po stylach dokumentu (A5 poziomo z `@page`) | 10.10.2026 |
| `-t MS` | działa: `Navigation timeout of N ms exceeded`, kod 1 | 10.10.2026 |
| `--outline-tags h1,h2` | działa: zawęża zakładki; bez opcji zakładki z `h1,h2,h3` | 10.10.2026 |
| `--media screen` | działa (domyślnie `print`) | 10.10.2026 |
| `--additional-script PLIK.js` | działa: skrypt dodany przed uruchomieniem Paged.js | 10.10.2026 |
| `--blockLocal --allowedPath KATALOG` | działa: PDF powstaje, dostęp tylko do wskazanego katalogu | 10.10.2026 |
| `--landscape`, `--page-size` | **bez efektu** | 10.10.2026 |
| `--width`, `--height` | zmieniają stronę, ale ok. 3,77 raza za mało (100×150 → 27×40 mm) | 10.10.2026 |
| `--blockRemote` | przy zasobie zdalnym wyjątek `ProgressEvent`, brak PDF | 01.10.2026 |
| `--forceTransparentBackground` | `TypeError: page._client.send is not a function` | 01.10.2026 |
| `--browserArgs a,b` | flagi Chromium oddzielone przecinkami (np. `--proxy-server=…`) | pomoc |
| `--browserEndpoint` | zdalny Chrome po WebSocket — na serwerze niepotrzebny | pomoc |
| `--extra-header N:W`, `--allowedDomain` | nagłówek HTTP i biała lista domen przy zasobach zdalnych | pomoc |
| `-d`, `--warn` | więcej komunikatów przy diagnozie | pomoc |
| `--version` | nie istnieje (`unknown option`) | 10.10.2026 |

## Zasoby dokumentu

Najpewniejszy dokument jest w całości lokalny: kroje (`@font-face` z `url("kroje/…woff2")`), obrazy
i style w katalogu obok HTML. Odwołania do sieci (Google Fonts, CDN) spowalniają render, a przy
blokadzie sieci kończą się wyjątkiem zamiast pominięcia zasobu. Do ograniczenia dostępu do dysku
używaj pary `--blockLocal --allowedPath "$PWD"` — sama `--blockLocal` nie blokowała obrazu z tego
samego katalogu.

## Przeglądarka

Nakładka `bin/pagedjs-cli` ustawia `PUPPETEER_EXECUTABLE_PATH` na najnowszy Chromium z
`/danaco-nexus/danaco-programs/web/playwright`, chyba że zmienna wskazuje istniejący plik. Każde
wywołanie startuje nowy Chromium (ok. 1,5 s) — przy setkach dokumentów to główny koszt; pracuj
seriami w jednym skrypcie i ogranicz równoległość do kilku procesów na współdzielonym serwerze.

## Własny skrypt przed składem

`--additional-script` dokleja `<script>` do dokumentu przed Paged.js. Przykład sprawdzony: skrypt z
nasłuchem `DOMContentLoaded` dodał `<meta name="znacznik">` widoczny w wyniku `-x`. Tak dołożysz
dane do dokumentu (np. datę wydania) albo procedury obsługi Paged.js (`class extends Paged.Handler`)
bez zmiany pliku źródłowego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pagedjs-cli` · danaco-id-0426 · plik `references/opcje-i-stan-flag.md`
