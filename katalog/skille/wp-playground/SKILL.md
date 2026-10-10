---
name: wp-playground
description: "Uruchamia pełny WordPress w PHP-WASM z SQLite, bez serwera WWW i bazy (WordPress Playground CLI 3.1): serwer podglądu, wykonanie blueprintu JSON (opcje, wtyczki, treści, WP-CLI, PHP) z kodem wyjścia do CI, test wtyczki albo motywu klienta zamontowanego z dysku, test zgodności z PHP 5.2–8.5, migawka ZIP całej strony. Używaj zawsze, gdy zadanie brzmi: postaw szybko WordPressa do podglądu, sprawdź wtyczkę albo motyw klienta, czy wtyczka działa na PHP 7.4, powtarzalne demo WordPressa, spakuj stronę demo, także gdy użytkownik nie wymienia Playground."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom; pierwsze uruchomienie pobiera WordPress z sieci"
metadata:
  danaco-id: danaco-id-1119
  program: wp-playground
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "3.1.56"
---

# wp-playground — WordPress w PHP-WASM bez serwera i bazy

Playground uruchamia WordPress w PHP skompilowanym do WebAssembly, w jednym procesie Node.js, z bazą
SQLite (wtyczka integracyjna zamiast MySQL). Stan startowy opisuje **blueprint** — plik JSON z listą
kroków. Każde uruchomienie to świeża strona w katalogu tymczasowym; nic nie zostaje po zatrzymaniu,
chyba że zrobisz migawkę. Nakładka `wp-playground` ustawia `HOME` na
`$XDG_CACHE_HOME/wp-playground` — tam leży pobrane wydanie WordPressa (pierwsze uruchomienie wymaga
sieci). Alias: `wp-playground-cli` (surowy program bez nakładki — tylko do podkomendy `php`).

## Kiedy wp-playground, a kiedy inny program

- **wp-playground** — podgląd i demo w kilkadziesiąt sekund, test wtyczki lub motywu z dysku,
  zgodność z wersjami PHP i WordPressa, powtarzalne środowisko w CI, migawka ZIP.
- **wp** — prawdziwa instancja na MariaDB (staging, produkcja, WooCommerce), WP-CLI na plikach strony.
- **frankenphp** — aplikacja PHP bez WordPressa.
- **shot-scraper**, **playwright-mcp** — zrzuty i test interfejsu działającego serwera podglądu.

## Zasady pracy

1. **Wersję PHP i WordPressa ustawiaj w blueprincie** (`preferredVersions`). Przy podanym blueprincie
   decyduje on, a nie `--php`; `run-blueprint` ignoruje `--php`, a baner pokazuje wartość flagi, nie
   rzeczywistą wersję. Wersję czytaj z `PHP_VERSION` w kroku kontrolnym albo nagłówka
   `x-powered-by`.
2. **`runPHP` wymaga `require '/wordpress/wp-load.php';`** — bez tego funkcje WordPressa nie
   istnieją (`Call to undefined function update_option()`).
3. **Kontrola w CI wyjątkiem, nie `exit(1)`.** Nieobsłużony wyjątek w `runPHP` daje kod 1
   `run-blueprint`; `exit(1)` nie przerywa blueprintu.
4. **Wyniki `wp-cli` i `runPHP` nie są wypisywane** — stan zapisuj do zamontowanego katalogu
   (`--mount="$PWD/wyniki:/wyniki"`), jak krok kontrolny ze `scripts/blueprint-stan.sh`.
5. **Schemat Blueprint odrzuca nieznane pola** (`This property is not recognized`) — blueprint bez
   komentarzy i pól pomocniczych.
6. **Serwer słucha na wszystkich interfejsach** (`*:PORT`), bez opcji adresu. Trzymaj go krótko,
   nie używaj `--login` (anonimowy klient dostaje wtedy panel administratora) i zawsze zatrzymaj.
7. **Pierwsze żądanie dostaje 302** na tę samą ścieżkę (ciasteczko) — `curl -L`.
8. **SQLite zamiast MySQL i WASM zamiast natywnego PHP** — wtyczki z SQL specyficznym dla MySQL
   i testy wydajności sprawdzaj ostatecznie na MariaDB (`wp`).

## Przepisy

Blueprint z wtyczką z dysku, stroną przez WP-CLI i krokiem kontrolnym; stan zapisany na hoście:

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/blueprint-stan.sh" 8.3 > blueprint.json && mkdir wyniki
timeout 280 nice -n 10 wp-playground run-blueprint --blueprint=blueprint.json \
  --mount="$SKILL_DIR/assets/nexus-demo:/wordpress/wp-content/plugins/nexus-demo" --mount="$PWD/wyniki:/wyniki" > rb.log 2>&1 && echo "kod 0"
python3 -c "import json; s=json.load(open('wyniki/stan.json')); print(s['php'][:3], s['aktywne'], s['opis'])"
# oczekiwane: kod 0
# oczekiwane: 8.3 ['nexus-demo/nexus-demo.php'] Opis z runPHP
```

Zgodność wtyczki z PHP 7.4: nagłówek `Requires PHP: 8.0` zatrzymuje blueprint z kodem 1:

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/blueprint-stan.sh" 7.4 > bp74.json
timeout 280 nice -n 10 wp-playground run-blueprint --blueprint=bp74.json \
  --mount="$SKILL_DIR/assets/nexus-demo:/wordpress/wp-content/plugins/nexus-demo" > r74.log 2>&1 || echo "kod $?"
grep -m1 -o 'Current PHP version (7.4.[0-9]*) does not meet minimum requirements for Nexus Demo' r74.log | sed 's/7\.4\.[0-9]*/7.4/'
# oczekiwane: kod 1
# oczekiwane: Current PHP version (7.4) does not meet minimum requirements for Nexus Demo
```

Serwer podglądu: przekierowanie pierwszego żądania, znacznik wtyczki, REST API, nasłuch `*:PORT`:

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/blueprint-stan.sh" > blueprint.json
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
nice -n 10 wp-playground server --port="$P" --blueprint=blueprint.json \
  --mount="$SKILL_DIR/assets/nexus-demo:/wordpress/wp-content/plugins/nexus-demo" > serwer.log 2>&1 & SRV=$!
trap 'kill $SRV' EXIT
for i in $(seq 1 120); do grep -qE 'Ready|Error when' serwer.log && break; sleep 2; done
curl -s -o /dev/null -w 'pierwsze %{http_code}\n' "http://127.0.0.1:$P/"
curl -sL "http://127.0.0.1:$P/" | grep -o 'NEXUS-DEMO-OK gosc'
curl -s "http://127.0.0.1:$P/?rest_route=/wp/v2/pages" | python3 -c "import json, sys; print([p['title']['rendered'] for p in json.load(sys.stdin)][0])"
ss -ltn | grep -c "\*:$P "
# oczekiwane: pierwsze 302
# oczekiwane: NEXUS-DEMO-OK gosc
# oczekiwane: O nas
# oczekiwane: 1
```

## Polecenia i opcje

| Polecenie | Działanie |
|---|---|
| `server --port=N --blueprint=B --mount=host:/vfs` | serwer podglądu (do zatrzymania) |
| `run-blueprint --blueprint=B` | wykonaj blueprint i zakończ (kod 0 albo 1) — do skryptów i CI |
| `build-snapshot --blueprint=B --outfile=strona.zip` | migawka WordPressa z bazą i zamontowanymi plikami |
| `start` | autodetekcja projektu (wtyczka, motyw) w bieżącym katalogu |
| `wp-playground-cli php --wordpress-install-mode=do-not-attempt-installing --skip-sqlite-setup -- -r 'kod'` | sam interpreter PHP-WASM |

Flagi: `--mount`, `--mount-before-install`, `--define NAZWA wartość`, `--define-bool WP_DEBUG true`,
`--verbosity=quiet|normal|debug`, `--xdebug`, `--workers`, `--php 8.5|8.4|8.3|8.2|8.1|8.0|7.4|5.2`
(tylko bez blueprintu). Kroki blueprintu, migawka, diagnoza i ograniczenia WASM:
`references/blueprint-i-ograniczenia.md`.

## Weryfikacja wyniku

Kod wyjścia `run-blueprint`, plik stanu z zamontowanego katalogu (wersja PHP, aktywne wtyczki,
opcje), treść strony (`curl -sL`) i REST API, serwer zatrzymany po próbie; test docelowy na MariaDB
przed wdrożeniem.

## Pliki paczki

- `scripts/blueprint-stan.sh [wersja-php]` — wypisuje blueprint z opcjami, aktywacją wtyczki,
  stroną, opisem i krokiem kontrolnym zapisującym `/wyniki/stan.json`; wzór blueprintów do CI.
- `assets/nexus-demo/nexus-demo.php` — wtyczka próbna (`Requires PHP: 8.0`, znacznik w stopce)
  do sprawdzenia montowania, aktywacji i zgodności PHP.
- `references/blueprint-i-ograniczenia.md` — czytaj przy pisaniu blueprintów z instalacją wtyczek
  i treści, przy migawkach, diagnozie nieudanego blueprintu i ocenie ograniczeń PHP-WASM.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wp-playground` · danaco-id-1119 · plik `SKILL.md`
