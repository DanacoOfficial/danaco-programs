---
name: rector
description: "Automatycznie przepisuje kod PHP regułami na drzewie składni (Rector 2.6.7 z PHPStan 2.2): podniesienie składni do wersji PHP z composer.json (promocja konstruktora, str_contains, match, funkcje strzałkowe), zestawy jakości, martwego kodu i typów, podgląd diff przed zapisem (--dry-run, kod 2), raport JSON z nazwami zastosowanych reguł. Używaj zawsze, gdy pada „rector”, „zmodernizuj kod PHP”, „migracja na PHP 8”, „podnieś wersję PHP projektu”, „dopisz typy w starym kodzie PHP”, „usuń martwy kod PHP”, „masowa zmiana w całym repozytorium PHP”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/rector); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0846
  program: rector
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.6.7"
---

# rector — modernizacja kodu PHP

Rector buduje drzewo składni każdego pliku, stosuje reguły z `rector.php` i zapisuje poprawny kod PHP.
Zmienia strukturę i semantykę, nie tylko formatowanie — dlatego zawsze zaczynaj od `--dry-run`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rector` → nakładka `bin/rector` → `php kod/rector/program/vendor/bin/rector` |
| wersja | Rector 2.6.7 (wbudowany PHPStan 2.2), PHP 8.5.4 |
| konfiguracja | `rector.php` w bieżącym katalogu (albo `--config`); bez niej tylko ostrzeżenie „No "rector.php" config found” i kod 0 — w CI to fałszywy sukces |
| pamięć podręczna | `$TMPDIR/rector_cached_files` |
| kody wyjścia | 0 brak zmian albo zmiany zapisane; 1 błąd przetwarzania (np. składnia); 2 dry-run znalazł zmiany |

Zestawy dla frameworków (`rector/rector-laravel` i podobne) instaluj w projekcie razem z rdzeniem
(`composer require --dev rector/rector rector/rector-laravel`) i uruchamiaj `vendor/bin/rector` — rozszerzenie
doinstalowane do projektu nie współpracuje z globalnym `rector` (błąd `SetListInterface not found`).

## Przepisy

### Podgląd migracji do wersji PHP z composer.json

```bash przepis
sh "$SKILL_DIR/scripts/projekt-legacy.sh" > /dev/null
rector process --dry-run --no-progress-bar > diff.txt || echo "kod $?"
grep -E '^\+|\* ' diff.txt
# oczekiwane: kod 2
# oczekiwane: +    public function __construct(private $numer)
# oczekiwane: +        return str_contains($this->numer, 'KOR');
# oczekiwane: +        return match ($kod) {
# oczekiwane: * ChangeSwitchToMatchRector
```

`withPhpSets()` bez argumentów bierze wersję z `require.php` w `composer.json`. Kod 2 oznacza „są zmiany
do zastosowania” — w CI odróżniaj go od 1 (błąd przetwarzania).

### Pułapka semantyczna switch → match

```bash przepis
php -r '
function stary($k) { switch ($k) { case 1: return "nowa"; default: return "nieznana"; } }
function nowy($k) { return match ($k) { 1 => "nowa", default => "nieznana" }; }
echo "switch: ", stary("1"), ", match: ", nowy("1"), PHP_EOL;'
# oczekiwane: switch: nowa, match: nieznana
```

`switch` porównuje luźno (`==`), `match` ściśle (`===`). Gdy wartości przychodzą jako napisy (formularz,
baza), a `case` ma liczby, `ChangeSwitchToMatchRector` zmienia zachowanie. Przed zatwierdzeniem uruchom
testy z danymi jak z produkcji albo wyłącz regułę: `->withSkip([ChangeSwitchToMatchRector::class])`.

### Jedna reguła po pełnej nazwie z raportu JSON

```bash przepis
sh "$SKILL_DIR/scripts/projekt-legacy.sh" > /dev/null
(rector process --dry-run --output-format=json || true) \
  | php -r 'foreach (json_decode(stream_get_contents(STDIN), true)["file_diffs"][0]["applied_rectors"] as $r) echo $r, PHP_EOL;'
rector process --only='Rector\Php80\Rector\NotIdentical\StrContainsRector' --no-progress-bar | tail -2
rector process --dry-run --no-progress-bar > /dev/null || echo "zostało do zmiany: kod $?"
# oczekiwane: Rector\Php80\Rector\NotIdentical\StrContainsRector
# oczekiwane: 1 file has been changed by Rector
# oczekiwane: zostało do zmiany: kod 2
```

Nazwy reguł kopiuj z `applied_rectors`, nie z pamięci — przestrzenie nazw (`…\Php80\Rector\NotIdentical\…`)
łatwo pomylić. `--only` pozwala wprowadzać migrację regułą po regule, osobnymi commitami.

### Błąd składni zatrzymuje przetwarzanie pliku

```bash przepis
sh "$SKILL_DIR/scripts/projekt-legacy.sh" > /dev/null
printf '<?php\nfunction f( {\n' > src/Zly.php
rector process --dry-run --no-progress-bar > wynik.txt 2>&1 || echo "kod $?"
grep -o 'Could not process "src/Zly.php" file' wynik.txt
# oczekiwane: kod 1
# oczekiwane: Could not process "src/Zly.php" file
```

## Konfiguracja rector.php

```php
return RectorConfig::configure()
    ->withPaths([__DIR__ . '/src', __DIR__ . '/tests'])
    ->withParallel(120, 4)                                   // limit czasu, najwyżej 4 procesy
    ->withPhpSets()                                          // wersja z composer.json
    ->withPreparedSets(deadCode: true, codeQuality: true)    // także typeDeclarations, earlyReturn…
    ->withTypeCoverageLevel(5)                               // typy stopniowo: 5, 10, 20, 50…
    ->withSkip([Rector\Php80\Rector\Switch_\ChangeSwitchToMatchRector::class]);
```

Kolejność migracji projektu: testy przechodzą → `withPhpSets()` (osobny commit, przegląd `switch`→`match`)
→ `deadCode` → `withTypeCoverageLevel` rosnąco z `phpstan` między krokami → `codeQuality` → formatowanie
`php-cs-fixer`. Typ zwracany dopisany w metodzie publicznej zmienia kontrakt klas dziedziczących.

## Opcje warte zapamiętania

| Opcja | Kiedy |
|---|---|
| `process --dry-run` | diff bez zapisu (kod 2 przy zmianach) |
| `--only=KLASA` | jedna reguła; `--filter=WZORZEC` — tylko pasujące pliki |
| `--output-format=json` | `totals.changed_files` i `file_diffs[].applied_rectors` do skryptów |
| `--max-changes=N` | zatrzymanie po N zmianach — migracja małymi porcjami |
| `--clear-cache` | po zmianie samej konfiguracji reguł |
| `-a PLIK` (`--autoload-file`) | dodatkowy autoload, gdy projekt nie ma `vendor/autoload.php` |
| `--no-progress-bar` | czysty wynik w logu |

## Pułapki

- **Bez `--dry-run` pliki są nadpisywane od razu** — uruchamiaj na czystym drzewie git, żeby `git diff`
  pokazał całość i dało się ją cofnąć.
- **Zmiana zachowania** (`switch`→`match`, porównania ścisłe, `deadCode` usuwający przypisania) — po
  każdym zestawie pełne testy projektu.
- **Równoległość** — bez `withParallel(…, 4)` Rector uruchamia wiele procesów naraz; na wspólnym serwerze
  ogranicz je i dodaj `nice -n 10`.
- **Autoload projektu** — bez `composer install` reguły zależne od typów działają słabiej albo wcale.
- **Formatowanie po Rectorze** — Rector nie dba o styl; potem `php-cs-fixer fix`.

## Kiedy nie rector

- samo wykrywanie błędów bez zmian w plikach — `phpstan` albo `psalm`;
- styl i białe znaki — `php-cs-fixer`; składnia — `php -l`;
- refaktoryzacja kodu Javy — `openrewrite`, JavaScriptu — `jscodeshift`.

## Pliki paczki

- `scripts/projekt-legacy.sh` — zakłada projekt w stylu sprzed PHP 8 z `composer.json` (php >=8.3)
  i `rector.php` z `withPhpSets()`; używaj do prób migracji, raportu JSON i reguł pojedynczych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rector` · danaco-id-0846 · plik `SKILL.md`
