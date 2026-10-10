---
name: phpstan
description: "Statyczna analiza kodu PHP bez uruchamiania (PHPStan 2.2.16 na PHP 8.5.4): nieistniejące metody i klasy, złe typy argumentów i wyników, null tam, gdzie oczekiwana wartość, martwy kod, poziomy 0–10, linia bazowa (baseline) dla starego kodu, wyjście JSON i raw do CI. Używaj zawsze, gdy pada „phpstan”, „analiza statyczna PHP”, „sprawdź kod PHP przed wdrożeniem”, „Call to an undefined method”, „should return … but returns”, „błędy typów w Laravel albo Symfony”, „phpstan.neon”, „baseline”, także przy przeglądzie kodu PHP wygenerowanego przez model."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/phpstan); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0816
  program: phpstan
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.2.16"
---

# phpstan — statyczna analiza PHP

PHPStan czyta kod i wnioskuje typy bez jego wykonania. Wykrywa błędy, których `php -l` nie widzi:
wywołanie metody z literówką, zwrot `null` z metody typu `array`, brak typów. Poziom (`-l 0`–`10`)
wybiera kategorie reguł; każdy wyższy dokłada nowe kategorie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `phpstan` → nakładka `bin/phpstan` → `php kod/phpstan/program/phpstan.phar` |
| wersja | PHPStan 2.2.16, PHP 8.5.4 |
| pamięć podręczna | `$TMPDIR/phpstan` (wynik poprzedniej analizy, przyspiesza kolejne) |
| konfiguracja | `phpstan.neon` albo `phpstan.neon.dist` z bieżącego katalogu wczytywany **automatycznie** |
| kody wyjścia | 0 brak błędów, 1 są błędy, inne — błąd konfiguracji lub wewnętrzny |

Na stderr PHPStan 2.2 wypisuje blok „Instructions for interpreting errors” (każdy błąd ma identyfikator
z dokumentacją). Naprawiaj przyczynę — nie wyciszaj błędów komentarzem `@phpstan-ignore`, rzutowaniem
ani poszerzaniem typów.

## Przepisy

### Co wykrywa który poziom

```bash przepis
sh "$SKILL_DIR/scripts/faktura-php.sh" > /dev/null
for l in 0 5 6 10; do
  n=$( (phpstan analyse -l $l --no-progress --error-format=json src 2>/dev/null || true) \
       | php -r 'echo json_decode(stream_get_contents(STDIN), true)["totals"]["file_errors"];')
  echo "poziom $l: $n"
done
# oczekiwane: poziom 0: 1
# oczekiwane: poziom 5: 2
# oczekiwane: poziom 6: 6
# oczekiwane: poziom 10: 9
```

| Poziom | Co doszło na pliku próbnym |
|---|---|
| 0 | `Call to an undefined method App\Faktura::sumaa()` (`method.notFound`) |
| 5 | `pozycja() should return array but returns float\|null` (`return.type`) |
| 6 | brak typów: `missingType.return`, `missingType.parameter`, `missingType.iterableValue` |
| 10 | `mixed` w kluczach i wartościach (`offsetAccess.invalidOffset`, `assign.propertyType`) |

Nowy kod analizuj na poziomie co najmniej 8 (kontrola `null`), stary — od 5 z linią bazową.

### Format do skryptów i CI

```bash przepis
sh "$SKILL_DIR/scripts/faktura-php.sh" > /dev/null
phpstan analyse -l 5 --no-progress --error-format=raw src 2>/dev/null > bledy.txt || echo "kod $?"
sed 's#.*/src/#src/#' bledy.txt
# oczekiwane: kod 1
# oczekiwane: src/Faktura.php:21:Method App\Faktura::pozycja() should return array but returns float|null. [identifier=return.type]
# oczekiwane: src/Faktura.php:26:Call to an undefined method App\Faktura::sumaa(). [identifier=method.notFound]
```

`raw` daje jeden błąd w wierszu (`plik:wiersz:komunikat [identifier=…]`), `json` — liczby i listę
do raportu, `github` i `checkstyle` — adnotacje w CI.

### Linia bazowa dla odziedziczonego kodu

```bash przepis
sh "$SKILL_DIR/scripts/faktura-php.sh" > /dev/null
phpstan analyse -l 8 --no-progress src --generate-baseline baseline.neon 2>&1 | grep Baseline
printf 'includes:\n  - baseline.neon\nparameters:\n  level: 8\n  paths: [src]\n' > phpstan.neon
phpstan analyse --no-progress 2>/dev/null | grep OK
sed -i 's/sumaa()/suma()/' src/Faktura.php
phpstan analyse --no-progress --error-format=raw > po.txt 2>/dev/null || echo "po naprawie: kod $?"
grep -o 'was not matched in reported errors' po.txt | head -1
# oczekiwane: Baseline generated with 6 errors.
# oczekiwane: [OK] No errors
# oczekiwane: po naprawie: kod 1
# oczekiwane: was not matched in reported errors
```

Baseline zamraża obecne błędy, więc CI łapie tylko nowe. Po naprawie błędu jego wzorzec przestaje
pasować i PHPStan zgłasza `ignore.unmatched` — wygeneruj baseline ponownie, żeby się zmniejszył; nigdy
go nie powiększaj ręcznie.

## Opcje i konfiguracja

| Opcja | Kiedy |
|---|---|
| `analyse -l N ŚCIEŻKI` | poziom i katalogi; bez `-l` i bez konfiguracji działa poziom 0 — za słaby do oceny kodu |
| `-c PLIK.neon` | konfiguracja inna niż `phpstan.neon` z bieżącego katalogu |
| `--error-format=raw\|json\|github\|checkstyle\|table` | format wyniku |
| `--generate-baseline PLIK` | zamrożenie obecnych błędów |
| `--memory-limit=2G` | duże projekty |
| `-a PLIK` (`--autoload-file`) | autoload, gdy projekt nie ma `vendor/autoload.php` |
| `--no-progress`, `--debug` | czysty wynik; `--debug` analizuje plik po pliku bez równoległości |

W `phpstan.neon`: `parameters.level`, `paths`, `excludePaths`, `ignoreErrors`, a na wspólnym serwerze
`parallel: maximumNumberOfProcesses: 4` — domyślnie PHPStan uruchamia tyle procesów, ile jest rdzeni.

## Pułapki

- **Automatyczna konfiguracja z bieżącego katalogu** — `phpstan.neon` projektu (z baseline, innym poziomem)
  zmienia wynik polecenia z jawnym `-l`; sprawdzaj, z jakiego katalogu uruchamiasz.
- **„Class … not found”** w projekcie bez `composer install` — najpierw `composer install`, inaczej każdy
  typ z `vendor/` to fałszywy błąd.
- **Laravel i Symfony** bez rozszerzeń (`larastan`, `phpstan-symfony`) zgłaszają magiczne metody fasad
  i kontenera jako nieistniejące — rozszerzenia instaluj w projekcie (`composer require --dev`) i uruchamiaj
  `vendor/bin/phpstan`.
- **Równoległość na wspólnym serwerze** — ogranicz liczbę procesów w `phpstan.neon` i uruchamiaj
  z `nice -n 10`.
- **Wyciszanie zamiast naprawy** (`@phpstan-ignore`, `assert()`, `@var`) ukrywa prawdziwe błędy; dopuszczalne
  tylko dla konkretnego identyfikatora z uzasadnieniem w komentarzu.

## Kiedy nie phpstan

- składnia jednego pliku — `php -l`; uruchomienie i testy — `php`, `vendor/bin/phpunit`;
- automatyczna naprawa i modernizacja — `rector`; styl — `php-cs-fixer`;
- analiza przepływu danych niezaufanych (SQL injection, XSS) — `psalm --taint-analysis`.

## Pliki paczki

- `scripts/faktura-php.sh` — zakłada `src/Faktura.php` z wadami wykrywanymi na poziomach 0, 5, 6 i 10;
  używaj do prób poziomów, formatów i linii bazowej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `phpstan` · danaco-id-0816 · plik `SKILL.md`
