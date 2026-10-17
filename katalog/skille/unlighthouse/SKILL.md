---
name: unlighthouse
description: "Uruchamia panel WWW Unlighthouse 0.19, który sam znajduje podstrony witryny (robots.txt, sitemap, linki), audytuje każdą Lighthouse (wydajność, dostępność, dobre praktyki, SEO) i pokazuje wyniki na żywo ze zrzutami i szczegółami reguł; ten sam panel wystawia API JSON z raportami, które agent może czytać. Używaj, gdy człowiek ma przejrzeć audyt całej witryny w przeglądarce, gdy pada „panel Unlighthouse”, „która podstrona ma najsłabszy wynik”, „pokaż audyt witryny na żywo”, także gdy użytkownik nie wymienia Unlighthouse. Raport do pliku i kontrola w CI to unlighthouse-ci, jedna strona lighthouse."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1057
  program: unlighthouse
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.19.0"
---

# unlighthouse

`unlighthouse` to wariant interaktywny: skanuje witrynę jak `unlighthouse-ci`, ale zamiast raportu
do pliku stawia serwer z panelem WWW (lista podstron, oceny w czterech kategoriach, zrzuty,
rozwijane reguły Lighthouse) i działa do zatrzymania. Panel służy człowiekowi do eksploracji
„dlaczego ta podstrona ma niski wynik”, zanim ustawi twardy próg w CI.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `unlighthouse` → nakładka `/danaco-nexus/danaco-programs/bin/unlighthouse` (Chrome serwera, `HOME` w `/danaco-nexus/danaco-cache/konta/<konto>/unlighthouse`) |
| wersja | `unlighthouse/0.19.0` |
| panel | domyślnie `http://localhost:5678/`, opcji `--port` nie ma; port i `open: false` ustawia plik `--config-file` z `server: { port, open }` |
| API | `GET <panel>/api/reports` — tablica raportów: `route.path`, `report.score`, `report.categories`, `report.audits`, `artifactPath` |
| ograniczenia domyślne | `scanner.maxRoutes: 200`, `dynamicSampling: 8`, profil `mobile`, `throttle: true` (z `lib/node_modules/unlighthouse/node_modules/@unlighthouse/core`) |

Port 5678 bywa zajęty przez inne programy serwera (10.10.2026 nasłuchiwała na nim Krita), a panel
działa do zatrzymania i — jak `unlighthouse-ci` — zostawia osierocony Chrome. Dlatego uruchamiaj go
skryptem paczki: `$SKILL_DIR/scripts/panel.sh start KATALOG <opcje>` wybiera wolny port przez plik
konfiguracji, daje Chrome krótki prywatny katalog profilu, czeka na koniec skanu i wypisuje adres;
`panel.sh stop KATALOG` zamyka panel i jego Chrome. Panel słucha na 127.0.0.1 — człowiekowi
udostępnij go tunelem SSH (`ssh -L 5678:127.0.0.1:<port> danaco-nexus`).

Kiedy co innego: raport JSON lub CSV, kontrola `--budget`, praca bez człowieka — `unlighthouse-ci`;
jedna strona — `lighthouse`; wydajność wybranych adresów z wielu przebiegów — `sitespeed.io`.

## Przepisy

### Panel na wolnym porcie i odczyt wyników przez API

```bash przepis
# limit: 300
$SKILL_DIR/scripts/zbuduj-witryne-probna.sh w 2
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh w)
A=$($SKILL_DIR/scripts/panel.sh start $PWD/panel --site http://127.0.0.1:$PORT --no-cache)
trap "$SKILL_DIR/scripts/panel.sh stop $PWD/panel; kill $PID" EXIT
curl -s -o /dev/null -w 'panel: %{http_code}\n' $A
curl -s ${A}api/reports | jq -r '.[] | "\(.route.path) \(.report.score)"' | sort
# oczekiwane: panel: 200
# oczekiwane: /sklep/p1.html 0.
```

Panel odkrył `/` i `/sklep/p1.html` (`p2` blokuje `robots.txt`). API daje te same dane, które
człowiek widzi w panelu: `report.categories` (oceny kategorii), `report.audits` (reguły),
`artifactPath` (katalog z raportem Lighthouse i zrzutem strony).

### Port zajęty i plik konfiguracji

```bash przepis
P=$((20000 + RANDOM % 20000))
printf 'export default { server: { port: %s, open: false }, scanner: { maxRoutes: 500 } }\n' $P > unlighthouse.config.mjs
cat unlighthouse.config.mjs
unlighthouse --help | grep -o -e '--config-file' -e '--output-path' | sort -u
# oczekiwane: server: { port:
# oczekiwane: --config-file
```

Plik konfiguracji przyjmuje też ustawienia bez odpowiednika w wierszu poleceń, np.
`scanner.maxRoutes` (domyślnie 200 — na większej witrynie reszta podstron po cichu zostaje
pominięta) i `scanner.dynamicSampling` (domyślnie 8 stron na wzorzec adresu).

### Zatrzymanie bez osieroconych procesów

```bash przepis
# limit: 300
$SKILL_DIR/scripts/zbuduj-witryne-probna.sh w 1
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh w); trap "kill $PID" EXIT
$SKILL_DIR/scripts/panel.sh start $PWD/panel --site http://127.0.0.1:$PORT --no-cache --urls / >/dev/null
PROFIL=$(cat panel/profil)
$SKILL_DIR/scripts/panel.sh stop $PWD/panel; sleep 1
echo "procesy Chrome panelu: $(pgrep -fc -- "--user-data-dir=$PROFIL/" || true)"
# oczekiwane: procesy Chrome panelu: 0
```

Samo zabicie procesu panelu (albo `timeout`) zostawia Chrome uruchomiony przez puppeteera
w osobnej sesji; skrypt rozpoznaje go po katalogu profilu i zamyka.

## Pliki paczki

- `scripts/panel.sh` — start i stop panelu na wolnym porcie z porządkiem po Chrome; używaj zawsze
  zamiast gołego `unlighthouse`.
- `scripts/zbuduj-witryne-probna.sh` — witryna próbna (strona główna, karty produktu, `robots.txt`)
  do prób i pokazania panelu.
- `scripts/serwuj-katalog.sh` — serwer statyczny na 127.0.0.1 dla witryny próbnej albo lokalnego buildu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EADDRINUSE` albo panel innego programu pod 5678 | port domyślny zajęty | `panel.sh` (port z pliku konfiguracji) |
| po zatrzymaniu zostaje Chrome | puppeteer startuje go w osobnej sesji | `panel.sh stop` |
| `Socket path too long … SingletonSocket` | długi `TMPDIR`, profil Chrome głęboko w drzewie | krótki katalog profilu (robi to `panel.sh`) |
| brakuje podstron | `maxRoutes` 200, próbkowanie, `robots.txt` | `scanner.maxRoutes`, `--disable-dynamic-sampling`, `--disable-robots-txt` |
| agent nie widzi panelu | panel to strona dla człowieka | `api/reports` albo `unlighthouse-ci` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unlighthouse` · danaco-id-1057 · plik `SKILL.md`
