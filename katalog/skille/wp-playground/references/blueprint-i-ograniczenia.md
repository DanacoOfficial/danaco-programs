---
skill: wp-playground
danaco-id: danaco-id-1119
program: wp-playground
plik: references/blueprint-i-ograniczenia.md
temat: "Kroki blueprintu, demo z wtyczką i treścią, migawka ZIP, diagnoza nieudanego blueprintu, debugowanie wtyczki, ograniczenia PHP-WASM i SQLite"
---

# Blueprinty, migawki i ograniczenia Playground

Kiedy czytać ten plik: przy pisaniu blueprintu demo dla klienta (wtyczki, motyw, treści), przy
migawce ZIP, gdy blueprint kończy się błędem i przy ocenie, czy wynik z Playground przeniesie się na
serwer z MariaDB.

## Kroki blueprintu

Sprawdzone na serwerze (02.10 i 10.10.2026):

| Krok | Przykład | Uwagi |
|---|---|---|
| `setSiteOptions` | `{"step":"setSiteOptions","options":{"blogname":"Demo","permalink_structure":"/%postname%/"}}` | opcje `wp_options`; ładne adresy po ustawieniu `permalink_structure` |
| `activatePlugin` | `{"step":"activatePlugin","pluginPath":"nexus-demo/nexus-demo.php"}` | wtyczka z `--mount`; niespełnione `Requires PHP` kończy blueprint błędem z komunikatem WordPressa |
| `wp-cli` | `{"step":"wp-cli","command":"wp post create --post_type=page --post_status=publish --post_title='O nas'"}` | pełne WP-CLI w WASM, bez wypisywania wyniku |
| `runPHP` | `{"step":"runPHP","code":"<?php require '/wordpress/wp-load.php'; update_option('blogdescription','Opis');"}` | bez `wp-load.php` brak funkcji WordPressa |
| `login` | `{"step":"login","username":"admin"}` | sesja administratora w przeglądarce |

Kroki ze specyfikacji Blueprint niesprawdzone tutaj: `installPlugin` (z URL albo ZIP), `installTheme`,
`activateTheme`, `setSiteLanguage`, `writeFile`, `runSql`, `importWxr`. Pole `$schema`
(`https://playground.wordpress.net/blueprint-schema.json`) daje podpowiedzi w edytorze. Wtyczkę
z dysku montuj (`--mount`) zamiast wystawiać ją przez serwer HTTP dla `installPlugin`.

Dobry blueprint: przypięte wersje, kroki od ogólnych do szczegółowych, krok kontrolny na końcu,
żadnych haseł i kluczy w pliku (wartości przez `--define`).

## Migawka ZIP

```bash
wp-playground build-snapshot --blueprint=blueprint.json --outfile=snap.zip --mount="$PWD/nexus-demo:/wordpress/wp-content/plugins/nexus-demo"
unzip -l snap.zip | grep -E 'nexus-demo|\.ht\.sqlite'
```

Próba z 02.10.2026: 16,4 s, 37 MB, 3788 plików — cały WordPress, baza
`wp-content/database/.ht.sqlite` i zamontowane pliki. Flaga to tylko `--outfile`. To archiwum demo,
nie kopia do wdrożenia na hostingu z MySQL. Przed przekazaniem migawki dalej zmień hasło
administratora z kroku `login` na unikalne.

## Diagnoza nieudanego blueprintu

```bash
wp-playground run-blueprint --blueprint=b.json --verbosity=debug > d.log 2>&1; echo $?
grep -nE 'Resolved WordPress|Error when executing|=== Std|not recognized' d.log
```

Tryb `debug` pokazuje rzeczywiste wydanie WordPressa (`Resolved WordPress release URL`), punkty
montowania VFS i numer kroku, który zawiódł; nieobsłużony wyjątek daje sekcje `=== Stdout ===`
i `=== Stderr ===`. `Failed to find stale Playground temp dirs: … ENOENT` jest nieszkodliwe. Błąd
schematu (`This property is not recognized`) pojawia się przed startem WordPressa.

## Debugowanie wtyczki

```bash
wp-playground server --port=N --blueprint=blueprint.json --define-bool WP_DEBUG true --define-bool WP_DEBUG_DISPLAY true --mount=…
```

Błędy PHP pojawią się w treści strony. `--xdebug` dołącza Xdebug. Wtyczka bez nagłówka
`Requires PHP` z kodem PHP 8 na PHP 7.4 aktywuje się, ale wywraca przy wczytaniu — po aktywacji
zawsze sprawdź stronę. Macierz zgodności: ten sam blueprint z różnymi `preferredVersions.php`
(7.4, 8.1, 8.3, 8.5).

## Ograniczenia PHP-WASM i SQLite

- Rozszerzenia wymagające kodu natywnego mogą być niedostępne — sprawdzaj `extension_loaded()`
  w kroku kontrolnym przed założeniem zgodności z serwerem klienta.
- Wydajność niższa niż natywny PHP — Playground nie nadaje się do testu wydajności.
- System plików jest wirtualny; zmiany znikają z procesem, chyba że trafiają do zamontowanego
  katalogu albo migawki.
- SQLite przez warstwę tłumaczącą zapytania — wtyczki z SQL specyficznym dla MySQL testuj na MariaDB.

| Kryterium | `wp-playground` | `wp` na MariaDB |
|---|---|---|
| start | kilkadziesiąt sekund, bez bazy | instalacja i baza danych |
| stan | blueprint JSON, świeży przy każdym starcie | trwały |
| zgodność z produkcją | przybliżona | pełna |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wp-playground` · danaco-id-1119 · plik `references/blueprint-i-ograniczenia.md`
