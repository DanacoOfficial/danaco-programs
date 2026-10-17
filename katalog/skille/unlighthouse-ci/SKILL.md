---
name: unlighthouse-ci
description: "Audytuje Lighthouse całą witrynę naraz bez panelu (Unlighthouse 0.19): sam znajduje podstrony przez robots.txt, sitemap i linki, uruchamia Lighthouse na każdej (wydajność, dostępność, dobre praktyki, SEO) i zapisuje zbiorczy raport JSON lub CSV, a próg --budget daje kod 1, gdy którakolwiek strona w którejkolwiek kategorii spadnie poniżej — kontrola w CI przed wdrożeniem. Używaj zawsze, gdy pada „audyt Lighthouse całej witryny”, „raport SEO i dostępności wszystkich podstron”, „kontrola jakości strony w CI”, „ile stron spełnia próg”, także gdy użytkownik nie wymienia Unlighthouse. Jedna strona to lighthouse, panel na żywo unlighthouse, pomiar wydajności wybranych adresów sitespeed.io, sama dostępność pa11y-ci."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1058
  program: unlighthouse-ci
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.19.0"
---

# unlighthouse-ci

unlighthouse-ci odkrywa podstrony witryny (robots.txt, sitemap.xml, a bez nich pełzanie po
linkach), uruchamia pełny audyt Lighthouse na każdej i oddaje jeden raport. To audyt witryny
wielostronicowej jednym poleceniem zamiast `lighthouse` adres po adresie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `unlighthouse-ci` → nakładka `/danaco-nexus/danaco-programs/bin/unlighthouse-ci` → `kod/node/bin/unlighthouse-ci` |
| wersja | `unlighthouse-ci --version` → `unlighthouse/0.19.0` |
| przeglądarka | nakładka ustawia `CHROME_PATH` na `/danaco-nexus/danaco-programs/bin/chrome` (log: `Using system Chrome`) i `HOME` na `/danaco-nexus/danaco-cache/konta/<konto>/unlighthouse` |
| czas | ok. 12–25 s na małą stronę lokalnie; strony audytowane równolegle |
| wynik | `--output-path` (domyślnie `.unlighthouse/` w bieżącym katalogu): `ci-result.json` lub `.csv`, katalog `reports/` |

Wołaj zawsze nakładkę, nie ścieżkę w `kod/node/bin` — bez niej program pobiera własnego Chrome
(ok. 400 MB) i próbuje pisać do zamkniętego `~`.

**Po każdym przebiegu zostaje osierocony proces Chrome** (sprawdzone 10.10.2026: także po kodzie
0; puppeteer startuje go w osobnej sesji, więc `timeout` ani zabicie grupy go nie usuwa). Dlatego
uruchamiaj audyt skryptem paczki `$SKILL_DIR/scripts/audyt-witryny.sh <opcje unlighthouse-ci>`:
daje programowi prywatny `TMPDIR`, a po zakończeniu zamyka Chrome z profilem z tego katalogu
i oddaje kod wyjścia unlighthouse-ci.

Kiedy co innego: jedna strona z pełną kontrolą przebiegu — `lighthouse`; panel na żywo do
eksploracji przez człowieka — `unlighthouse`; stabilny pomiar wydajności wybranych adresów,
porównanie przed i po — `sitespeed.io`; progi Lighthouse z historią — `lhci`; sama dostępność WCAG
wielu stron — `pa11y-ci`; walidacja HTML — `vnu`; scenariusze z klikaniem — `playwright`.

## Przepisy

Witrynę próbną tworzy `scripts/zbuduj-witryne-probna.sh KATALOG [N]` (strona główna z linkami do
N kart produktu, `robots.txt` blokujący `p2`), a `scripts/serwuj-katalog.sh` serwuje ją na
127.0.0.1 i losowym porcie.

### Audyt z odkrywaniem podstron i raport JSON

```bash przepis
$SKILL_DIR/scripts/zbuduj-witryne-probna.sh w 3
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh w); trap "kill $PID" EXIT
$SKILL_DIR/scripts/audyt-witryny.sh --site http://127.0.0.1:$PORT --no-cache --reporter json --output-path $PWD/out > log.txt 2>&1
grep -o 'finished scanning .*: [0-9]* routes' log.txt
jq -r '.[] | "\(.path) wydajność=\(.performance) dostępność=\(.accessibility) seo=\(.seo)"' out/ci-result.json | grep '^/ '
# oczekiwane: 3 routes
# oczekiwane: / wydajność=
```

Raport to płaska tablica: `path`, `score`, `performance`, `accessibility`, `best-practices`, `seo`
(0–1). `p2` pominięty zgodnie z `robots.txt` (`Skipping route based on robots.txt rule`). Liczbę
zbadanych stron sprawdzaj zawsze w logu i w raporcie, zanim napiszesz „wszystkie strony spełniają
próg”.

### Kontrola w CI: próg w każdej kategorii

```bash przepis
$SKILL_DIR/scripts/zbuduj-witryne-probna.sh w 2
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh w); trap "kill $PID" EXIT
$SKILL_DIR/scripts/audyt-witryny.sh --site http://127.0.0.1:$PORT --no-cache --urls / --budget 95 --reporter csv --output-path $PWD/out > log.txt 2>&1 || echo "kod=$?"
grep -o 'invalid score [0-9.]* for category seo' log.txt
head -n 1 out/ci-result.csv
# oczekiwane: kod=1
# oczekiwane: for category seo
# oczekiwane: URL,Score,Performance,Accessibility,Best Practices,SEO
```

`--budget N` porównuje z progiem każdą kategorię osobno, więc strona z `score` 0,96 oblewa 95,
gdy SEO ma 0,90 (tu brak `meta description`). Kod sprawdzaj bezpośrednio — `… | tail` zwróci kod
`tail`. Próg ustaw na poziomie, który witryna już spełnia, i podnoś stopniowo; log wypisuje każdą
stronę i kategorię poniżej progu. `--urls /,/a` podaje jawną listę i wyłącza odkrywanie,
sitemap, robots i próbkowanie. CSV (wartości 0–100) nadaje się do arkusza dla klienta.

### Ile stron naprawdę zbadano: próbkowanie dynamiczne

```bash przepis
# limit: 400
$SKILL_DIR/scripts/zbuduj-witryne-probna.sh w 12
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh w); trap "kill $PID" EXIT
$SKILL_DIR/scripts/audyt-witryny.sh --site http://127.0.0.1:$PORT --no-cache --output-path $PWD/a > a.log 2>&1
$SKILL_DIR/scripts/audyt-witryny.sh --site http://127.0.0.1:$PORT --no-cache --disable-dynamic-sampling --output-path $PWD/b > b.log 2>&1
echo "domyślnie: $(jq length a/ci-result.json), bez próbkowania: $(jq length b/ci-result.json)"
# oczekiwane: domyślnie: 9, bez próbkowania: 12
```

Próbkowanie bada tylko kilka stron o tym samym wzorcu adresu (tu 8 z 11 kart produktu) — to
szybki przegląd szablonów, nie „cała witryna”. Do odbioru przed wdrożeniem albo gdy strony jednego
szablonu różnią się treścią: `--disable-dynamic-sampling`. `--site` podawaj jako korzeń serwisu:
ścieżka w adresie (`/sklep/strona1.html`) wyłącza odkrywanie i bada jedną stronę.

## Inne opcje

- Zakres: `--exclude-urls '/admin.*,/api.*'`, `--include-urls`, `--disable-robots-txt`,
  `--disable-sitemap` (czyste pełzanie po linkach na witrynie roboczej bez mapy), `--sitemaps`.
- SPA: `--enable-javascript` — bez tego pełzacz czyta surowy HTML i nie znajdzie linków
  wstawianych skryptem.
- Realizm: `--desktop` / `--mobile` (mobilny profil jest surowszy dla wydajności — testuj oba),
  `--throttle`, `--samples N` (średnia z N pomiarów, N razy dłużej).
- Dostęp do stagingu: `--auth login:hasło`, `--cookies 'a=b;c=d'`, `--extra-headers k=v`.
- Raport HTML do przejrzenia: `--build-static` (zrzuty ekranu i panel; na setkach stron setki MB —
  tylko na żądanie, do `$TMPDIR`). `--reporter jsonExpanded|csvExpanded` — wszystkie metryki.
- Wydajność waha się między przebiegami (obciążenie serwera); dostępność, SEO i dobre praktyki są
  powtarzalne. Różnicę kilku punktów wydajności traktuj jako szum. Audytuj build produkcyjny.

## Pliki paczki

- `scripts/audyt-witryny.sh` — uruchamiaj nim każdy audyt; usuwa osierocony Chrome i zwraca kod
  unlighthouse-ci.
- `scripts/zbuduj-witryne-probna.sh` — witryna próbna do prób, kalibracji progu i odtworzenia błędu.
- `scripts/serwuj-katalog.sh` — serwer statyczny na 127.0.0.1 dla witryny próbnej albo lokalnego buildu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| po audycie zostaje proces Chrome | osierocony Chrome puppeteera | `scripts/audyt-witryny.sh` |
| pobiera ok. 400 MB albo pisze do `~` | wywołanie z pominięciem nakładki | `unlighthouse-ci` z `bin/` |
| `$?` = 0 mimo stron poniżej progu | kod zgubiony w potoku | sprawdzaj kod bezpośrednio |
| audyt znalazł tylko stronę startową | SPA albo ścieżka w `--site` | `--enable-javascript`; `--site` = korzeń |
| mniej stron niż w serwisie | próbkowanie dynamiczne, `robots.txt` | `--disable-dynamic-sampling`, `--disable-robots-txt` |
| SEO poniżej 100 na poprawnej stronie | brak `meta description`, opisowych linków | popraw stronę albo próg |
| dysk się zapełnia | `--build-static` na wielu stronach | pomiń, kieruj do `$TMPDIR` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unlighthouse-ci` · danaco-id-1058 · plik `SKILL.md`
