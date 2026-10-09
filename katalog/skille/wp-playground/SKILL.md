---
name: wp-playground
description: "WordPress Playground CLI 3.1.55 (wp-playground) — pełny WordPress w PHP-WASM z SQLite, bez serwera WWW i bazy: serwer podglądu, wykonanie blueprintu JSON (opcje, wtyczki, treści, WP-CLI, PHP), test wtyczki lub motywu klienta zamontowanego z dysku, test zgodności z wersjami PHP 5.2–8.5, migawka ZIP całej strony. Użyj, gdy pada „postaw szybko WordPressa do podglądu”, „sprawdź wtyczkę/motyw klienta”, „czy wtyczka działa na PHP 7.4”, „powtarzalne demo WordPressa”, „spakuj stronę demo”. Uczy pisania blueprintów z krokiem kontrolnym, odczytu stanu przez zamontowany katalog, pułapek: wersja PHP z blueprintu wygrywa z --php (baner kłamie), run-blueprint ignoruje --php, runPHP bez wp-load.php, pierwsze żądanie 302, nasłuch na wszystkich interfejsach. Produkcja na MariaDB: wordpress-woocommerce (wp-cli); zwykły PHP: frankenphp."
license: GPL-2.0-or-later (WordPress i WordPress Playground); wtyczki i motywy trzecich stron mają własne licencje.
---

# wp-playground — WordPress w PHP-WASM bez serwera i bazy danych

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Playground uruchamia WordPress w PHP skompilowanym do WebAssembly, w jednym procesie Node.js, z bazą
SQLite (wtyczka integracyjna zamiast MySQL). Stan startowy opisuje **blueprint** — plik JSON z listą
kroków. Każde uruchomienie to świeża strona w katalogu tymczasowym (nic nie zostaje po zatrzymaniu,
chyba że zrobisz migawkę).

Kiedy sięgać:
- podgląd i demo strony WordPress w kilkanaście sekund (`server`);
- test wtyczki lub motywu klienta zamontowanego z dysku, bez instalacji (`--mount`);
- test zgodności z wersją PHP (7.4, 8.0 … 8.5) i WordPressa (`preferredVersions` w blueprincie);
- powtarzalne środowisko w CI: blueprint w repozytorium + `run-blueprint` (kod wyjścia);
- migawka całej strony do ZIP (`build-snapshot`).

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| produkcja albo staging klienta na MariaDB | skill `wordpress-woocommerce` (`wp`, PHP, MariaDB) | Playground to jednorazowa piaskownica, SQLite zamiast MySQL |
| zapytania SQL specyficzne dla MySQL, testy wydajności | prawdziwy MySQL/MariaDB | warstwa SQLite tłumaczy zapytania, wydajność WASM jest inna |
| zwykły skrypt lub aplikacja PHP | `frankenphp` | bez narzutu WordPressa |
| zrzut ekranu strony | `shot-scraper`, `playwright` (na działający serwer) | Playground nie robi zrzutów |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `wp-playground` (nakładka) → `/danaco-nexus/danaco-programs/kod/node/bin/wp-playground-cli` |
| Wersja | `wp-playground --version` → `3.1.55` |
| Pamięć podręczna | nakładka ustawia `HOME=$XDG_CACHE_HOME/wp-playground` (domyślnie `~/.cache/wp-playground`); tam leży pobrany WordPress (`.wordpress-playground/7.1.2.zip`, 36 MB) |
| Sieć | pierwsze uruchomienie pobiera wydanie WordPressa z downloads.w.org; potem z pamięci podręcznej |
| `latest` | w dniu sprawdzenia = WordPress 7.1.2 (widać w `--verbosity=debug`) |
| Czas | `server` gotowy po 8 s (z pamięcią podręczną), `run-blueprint` 8,8 s, `build-snapshot` 16,4 s |

Podkomendy: `start` (autodetekcja projektu w bieżącym katalogu), `server` (pełna kontrola flagami),
`run-blueprint` (wykonaj i zakończ — do skryptów), `build-snapshot` (ZIP), `php` (sam interpreter).

Flagi praktyczne: `--blueprint`, `--port`, `--mount=/host:/vfs` (wielokrotnie),
`--mount-before-install`, `--define NAZWA wartość`, `--define-bool WP_DEBUG true`, `--login`,
`--verbosity=quiet|normal|debug`, `--workers`, `--xdebug`, `--outfile` (tylko `build-snapshot`).

## 3. Wiedza dziedzinowa: blueprint, wersje, weryfikacja

**Wersja PHP i WordPressa — tylko w blueprincie.** Sprawdzone: przy podanym blueprincie o wersji PHP
decyduje `preferredVersions.php`, a gdy go brak — najnowsze PHP (8.5.10), **niezależnie od `--php`**.
Baner `PHP 7.4  WordPress latest` pokazuje wartość flagi, nie rzeczywistą wersję. `run-blueprint`
ignoruje `--php` w ogóle. Wersję czytaj z nagłówka odpowiedzi GET (`x-powered-by: PHP/8.3.33`) albo z
`PHP_VERSION` w kroku `runPHP`. Dopiero `"preferredVersions": {"php": "7.4"}` dało PHP 7.4.33.

**Kroki blueprintu sprawdzone na tym serwerze:**

| Krok | Przykład | Uwagi |
|---|---|---|
| `setSiteOptions` | `{"step":"setSiteOptions","options":{"blogname":"Demo","permalink_structure":"/%postname%/"}}` | opcje z tabeli `wp_options` |
| `activatePlugin` | `{"step":"activatePlugin","pluginPath":"nexus-demo/nexus-demo.php"}` | wtyczka z `--mount`; przy niespełnionym `Requires PHP` krok kończy się błędem z treścią komunikatu WordPressa |
| `wp-cli` | `{"step":"wp-cli","command":"wp post create --post_type=page --post_status=publish --post_title='O nas'"}` | pełne WP-CLI wewnątrz WASM; wynik polecenia nie jest wypisywany |
| `runPHP` | `{"step":"runPHP","code":"<?php require '/wordpress/wp-load.php'; update_option('blogdescription','Opis');"}` | **bez `require '/wordpress/wp-load.php'`** funkcje WordPressa nie istnieją (`Call to undefined function update_option()`) |
| `login` | `{"step":"login","username":"admin"}` | sesja administratora w przeglądarce |

Inne kroki ze specyfikacji Blueprint (`installPlugin` z URL/ZIP, `installTheme`, `activateTheme`,
`setSiteLanguage`, `writeFile`, `runSql`, `importWxr`) — tu niesprawdzane; schemat:
`"$schema": "https://playground.wordpress.net/blueprint-schema.json"` (edytor podpowie pola).

**Dobry blueprint:** przypięte wersje (`preferredVersions`), kroki od ogólnych do szczegółowych,
**krok kontrolny na końcu** (sprawdza stan i rzuca wyjątek, gdy coś poszło źle), żadnych haseł i
kluczy w pliku (wartości przez `--define`). `exit(1)` w `runPHP` nie przerywa blueprintu — tylko
nieobsłużony wyjątek daje kod 1 (sprawdzone).

**Weryfikacja wyniku:** kod wyjścia `run-blueprint` (0/1), treść strony (`curl -sL` + znacznik
wtyczki), REST API (`/?rest_route=/` — nazwa i opis, `/?rest_route=/wp/v2/pages`), plik stanu zapisany
przez `runPHP` do zamontowanego katalogu (przepis 4).

## 4. Przepisy krok po kroku (sprawdzone 02.10.2026)

Wtyczka próbna `nexus-demo/nexus-demo.php` (nagłówek `Requires PHP: 8.0`, w kodzie `match`), która
dopisuje w stopce `<p id="nexus-demo">NEXUS-DEMO-OK gosc</p>`. Porty z puli zadania.

### Przepis 1. Serwer z blueprintem i wtyczką klienta

```json
{
  "$schema": "https://playground.wordpress.net/blueprint-schema.json",
  "landingPage": "/",
  "preferredVersions": {"php": "8.3", "wp": "latest"},
  "steps": [
    {"step": "setSiteOptions", "options": {"blogname": "Nexus Demo", "permalink_structure": "/%postname%/"}},
    {"step": "activatePlugin", "pluginPath": "nexus-demo/nexus-demo.php"},
    {"step": "wp-cli", "command": "wp post create --post_type=page --post_status=publish --post_title='O nas' --post_content='Treść próbna'"},
    {"step": "runPHP", "code": "<?php require '/wordpress/wp-load.php'; update_option('blogdescription', 'Opis z runPHP');"}
  ]
}
```

```bash
P=10020
wp-playground server --port=$P --blueprint=blueprint.json \
  --mount="$PWD/nexus-demo:/wordpress/wp-content/plugins/nexus-demo" > srv.log 2>&1 &
until grep -qE 'Ready|Error when' srv.log; do sleep 2; done; tail -2 srv.log
# Ready! WordPress is running on http://127.0.0.1:10020 (6 workers)
curl -sL http://127.0.0.1:$P/ | grep -oE 'NEXUS-DEMO-OK [a-z]+|<title>[^<]*'
# <title>Nexus Demo &#8211; Opis z runPHP     NEXUS-DEMO-OK gosc
curl -s "http://127.0.0.1:$P/?rest_route=/wp/v2/pages" | jq -r '.[] | .title.rendered + " " + .link'
# O nas http://127.0.0.1:10020/o-nas/
```

Pierwsze żądanie bez ciasteczek dostaje `302` z `location: /` — dlatego `curl -L`. Ładne adresy
(`/o-nas/`) działają po ustawieniu `permalink_structure`.

Zatrzymanie (po PID z gniazda — proces nasłuchuje na **wszystkich interfejsach**, `*:PORT`):

```bash
kill "$(ss -ltnp | grep ":$P " | grep -oE 'pid=[0-9]+' | head -1 | cut -d= -f2)"
```

### Przepis 2. Test zgodności wtyczki z PHP 7.4

```bash
echo '{"preferredVersions":{"php":"7.4","wp":"latest"},
 "steps":[{"step":"activatePlugin","pluginPath":"nexus-demo/nexus-demo.php"}]}' > bp74.json
wp-playground run-blueprint --blueprint=bp74.json \
  --mount="$PWD/nexus-demo:/wordpress/wp-content/plugins/nexus-demo" > r74.log 2>&1; echo "kod=$?"
# kod=1
grep -m1 'WordPress said' r74.log
# … Current PHP version (7.4.33) does not meet minimum requirements for Nexus Demo. The plugin requires PHP 8.0.
```

WordPress sprawdza nagłówek `Requires PHP`; gdy nagłówka brak, wtyczka z kodem PHP 8 na 7.4 wywróci
się dopiero przy wczytaniu (błąd składni) — dlatego po aktywacji zawsze sprawdź stronę (przepis 1) z
`--define-bool WP_DEBUG true`. Macierz zgodności: ten sam blueprint w pętli z różnymi
`preferredVersions.php` (7.4, 8.1, 8.3, 8.5).

### Przepis 3. Blueprint z krokiem kontrolnym do CI

Dopisz na końcu krok, który rzuca wyjątek, gdy stan jest zły:

```json
{"step": "runPHP", "code": "<?php require '/wordpress/wp-load.php'; require_once ABSPATH.'wp-admin/includes/plugin.php'; if (!is_plugin_active('nexus-demo/nexus-demo.php')) { throw new Exception('WTYCZKA NIEAKTYWNA'); }"}
```

```bash
wp-playground run-blueprint --blueprint=blueprint-kontrola.json --mount=… > rb.log 2>&1 || { tail -20 rb.log; exit 1; }
```

Sprawdzone: nieobsłużony wyjątek w `runPHP` → kod 1 i sekcje `=== Stdout ===`/`=== Stderr ===` z
treścią błędu; `exit(1)` → kod 0 (nie przerywa).

### Przepis 4. Odczyt stanu strony do pliku na hoście

`runPHP` nie wypisuje wyniku na terminal. Zamontuj katalog wyników i zapisz JSON:

```json
{"step": "runPHP", "code": "<?php require '/wordpress/wp-load.php'; require_once ABSPATH.'wp-admin/includes/plugin.php'; file_put_contents('/wyniki/stan.json', json_encode(['php'=>PHP_VERSION,'aktywne'=>get_option('active_plugins'),'opis'=>get_option('blogdescription')]));"}
```

```bash
mkdir -p wyniki
wp-playground run-blueprint --blueprint=blueprint-stan.json --mount="$PWD/nexus-demo:/wordpress/wp-content/plugins/nexus-demo" --mount="$PWD/wyniki:/wyniki"
cat wyniki/stan.json   # {"php":"8.3.33","aktywne":["nexus-demo/nexus-demo.php"],"opis":"Opis z runPHP"}
```

Tak sprawdzisz wersję PHP, listę aktywnych wtyczek, opcje, liczbę wpisów — bez serwera HTTP.

### Przepis 5. Migawka strony do ZIP

```bash
wp-playground build-snapshot --blueprint=blueprint.json --outfile=snap.zip --mount="$PWD/nexus-demo:/wordpress/wp-content/plugins/nexus-demo"
# Exported to snap.zip   (16,4 s, 37 MB, 3788 plików)
unzip -l snap.zip | grep -E 'nexus-demo|\.ht\.sqlite'
# /wordpress/wp-content/database/.ht.sqlite   /wordpress/wp-content/plugins/nexus-demo/nexus-demo.php
```

Migawka zawiera cały WordPress, bazę SQLite i zamontowane pliki. Flaga to tylko `--outfile`
(`--output-file` → `Nieznane argumenty`). Do przekazania demo albo archiwum stanu; nie jest to kopia
do wdrożenia na hostingu z MySQL.

### Przepis 6. Diagnoza nieudanego blueprintu

```bash
wp-playground run-blueprint --blueprint=b.json --verbosity=debug > d.log 2>&1; echo $?
grep -nE 'Resolved WordPress|Error when executing|=== Std' d.log
```

Tryb `debug` pokazuje rzeczywiste wydanie (`Resolved WordPress release URL: …wordpress-7.1.2.zip`),
punkty montowania VFS (`/home`, `/tmp`, `/tools`, `/wordpress` → katalogi w `$TMPDIR`) i numer kroku,
który zawiódł. Komunikat `Failed to find stale Playground temp dirs: … ENOENT …` jest nieszkodliwy.

### Przepis 7. Debugowanie wtyczki

```bash
wp-playground server --port=$P --blueprint=blueprint.json --define-bool WP_DEBUG true --define-bool WP_DEBUG_DISPLAY true --mount=…
```

Błędy PHP pojawią się w treści strony. `--xdebug` dołącza Xdebug (w banerze `Extensions intl, redis,
memcached, xdebug`).

### Przepis 8. Sam interpreter PHP (bez WordPressa)

```bash
wp-playground-cli php --wordpress-install-mode=do-not-attempt-installing --skip-sqlite-setup -- -r 'echo 7*6;'
# 42
```

Surowe `wp-playground-cli` (bez nakładki) nadaje się tylko do tego — `start`, `server`,
`build-snapshot`, `run-blueprint` próbują zapisać wydania WordPressa w zamkniętym `~` i kończą się
`EACCES`. `wp-playground php --code=…` nie istnieje (`Nieznany argument: code`).

## 5. Pułapki (sprawdzone)

- **`--php` przegrywa z blueprintem**, `run-blueprint` ignoruje `--php`, baner pokazuje wartość flagi —
  wersję ustawiaj w `preferredVersions`, sprawdzaj nagłówkiem lub `PHP_VERSION`.
- **Nasłuch na wszystkich interfejsach** (`*:PORT` w `ss`), brak opcji adresu — trzymaj serwer krótko,
  nie używaj `--login` (sprawdzone: anonimowy `curl` dostał pasek administratora i `/wp-admin/` z kodem
  200 — każdy, kto dosięgnie portu, jest administratorem), zawsze zatrzymaj proces.
- **Pierwsze żądanie: 302** na tę samą ścieżkę (ciasteczko) — `curl -L`.
- **`runPHP` bez `wp-load.php`** — brak funkcji WordPressa.
- **`exit()` w `runPHP` nie jest błędem** — kontrolę rób wyjątkiem.
- **Wynik `wp-cli` i `runPHP` nie jest wypisywany** — zapisuj do zamontowanego katalogu.
- **SQLite zamiast MySQL** — wtyczki z surowym SQL specyficznym dla MySQL mogą działać inaczej;
  ostateczny test na MariaDB (skill `wordpress-woocommerce`).
- **Pierwsze uruchomienie wymaga sieci** (pobranie WordPressa); offline działa tylko z wypełnioną
  pamięcią podręczną (`$XDG_CACHE_HOME/wp-playground`).

## 6. Łączenie z innymi programami

- `curl` + `jq` — strona i REST API (przepis 1); `unzip -l` — zawartość migawki.
- `shot-scraper` / `playwright` — zrzut ekranu działającego serwera dla klienta.
- `wordpress-woocommerce` (`wp` na MariaDB) — test docelowy przed wdrożeniem.
- `lychee` — sprawdzenie linków na działającej stronie demo.
- `frankenphp` — PHP bez WordPressa.

## 7. Licencja

WordPress i Playground — GPL-2.0-or-later. Wtyczki i motywy klienta testowane w Playground mają własne
licencje — sprawdzaj je przy każdym materiale.
