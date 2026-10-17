---
name: psalm
description: "Analizuje statycznie kod PHP (Psalm 6.18): błędy typów i null, nieużywany kod, poziomy surowości 1–8, plik bazowy dla starego długu, a w trybie --taint-analysis śledzi skażone dane od $_GET i $_POST do SQL, HTML, include i powłoki (XSS, SQL injection, wstrzyknięcie poleceń). Raporty compact, json, checkstyle, sarif; kod 2 przy błędach. Używaj zawsze, gdy pada „psalm”, „błędy typów w PHP”, „XSS albo SQL injection w kodzie PHP”, „taint analysis PHP”, „analiza statyczna PHP przed wdrożeniem”, „baseline psalm”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/psalm); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0824
  program: psalm
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.18.1"
---

# psalm — typy i skażone dane w PHP

Psalm czyta projekt PHP bez uruchamiania go i wnioskuje typy: zgłasza wartości mogące być `null`,
złe operandy, nieużywane klasy i metody. Tryb `--taint-analysis` śledzi dane od źródeł
(`$_GET`, `$_POST`, `$_COOKIE`) do miejsc niebezpiecznych (zapytanie SQL, `echo`, `include`,
`shell_exec`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `psalm` → nakładka `bin/psalm` → `php kod/psalm/program/psalm.phar` (PHP 8.5.4) |
| wersja | Psalm 6.18.1 |
| wymagania | `psalm.xml` w projekcie (`psalm --init`); gdy jest `composer.json` — także `vendor/autoload.php` |
| pamięć podręczna | `~/.cache/psalm` (pamięć konta); po zmianie zależności `--no-cache` |
| wątki | na współdzielonym serwerze `--threads=4` (albo mniej) |

Kody wyjścia: **0** brak błędów na ustawionym poziomie, **2** są błędy, **1** błąd konfiguracji
(np. `Could not find any composer autoloaders`).

## Przepisy

### Pierwsza analiza: init, autoloader, błędy typów

```bash przepis
mkdir src && cp "$SKILL_DIR/assets/Zamowienia.php" src/
printf '{"name":"d/p","autoload":{"psr-4":{"App\\\\":"src/"}}}' > composer.json
composer dump-autoload -n -q
psalm --init src 3 > /dev/null 2>&1 && grep -o 'errorLevel="3"' psalm.xml
psalm --no-cache --threads=1 --output-format=json 2>/dev/null > raport.json || echo "kod=$?"
python3 -c "import json; [print(i['type'], i['line_from']) for i in json.load(open('raport.json'))]"
# oczekiwane: errorLevel="3"
# oczekiwane: kod=2
# oczekiwane: PossiblyNullArrayAccess 12
# oczekiwane: PossiblyInvalidOperand 17
```

`composer dump-autoload` tworzy `vendor/autoload.php` z samego `composer.json`, bez sieci.
`PossiblyInvalidOperand` przy `$_GET['tytul']` oznacza, że parametr może być tablicą
(`?tytul[]=x`) — sklejanie z napisem wtedy zawiedzie.

### Analiza skażeń (XSS)

```bash przepis
mkdir src && cp "$SKILL_DIR/assets/Zamowienia.php" src/
printf '{"name":"d/p","autoload":{"psr-4":{"App\\\\":"src/"}}}' > composer.json
composer dump-autoload -n -q && psalm --init src 3 > /dev/null 2>&1
psalm --no-cache --threads=1 --taint-analysis --output-format=json 2>/dev/null > taint.json || true
python3 -c "import json; print(sorted({i['type'] for i in json.load(open('taint.json'))}))"
# oczekiwane: TaintedHtml
```

Typy zgłoszeń: `TaintedHtml` i `TaintedTextWithQuotes` (XSS), `TaintedSql`, `TaintedInclude`,
`TaintedShell`, `TaintedFile`. Brak zgłoszenia nie dowodzi bezpieczeństwa — część wzorców
(np. SQL sklejany i przekazany do `PDO::query()` przez właściwość klasy) Psalm 6.18 przepuszcza;
uzupełnij skanem `semgrep` i przeglądem. Do code scanning: `--report=psalm.sarif`.

### Plik bazowy: stary dług przyjęty, nowy błąd zatrzymany

```bash przepis
mkdir src && cp "$SKILL_DIR/assets/Zamowienia.php" src/
printf '{"name":"d/p","autoload":{"psr-4":{"App\\\\":"src/"}}}' > composer.json
composer dump-autoload -n -q && psalm --init src 3 > /dev/null 2>&1
psalm --no-cache --threads=1 --set-baseline=baseline.xml > /dev/null 2>&1 || true
psalm --no-cache --threads=1 > /dev/null 2>&1 && echo "stare błędy w baseline, kod=0"
printf '<?php\nnamespace App;\nfunction nowa(?string $s): int { return strlen($s); }\n' > src/nowa.php
psalm --no-cache --threads=1 --output-format=compact 2>/dev/null | grep -o 'PossiblyNullArgument' || true
# oczekiwane: stare błędy w baseline, kod=0
# oczekiwane: PossiblyNullArgument
```

`--set-baseline` zapisuje obecne błędy i dopisuje `errorBaseline="baseline.xml"` do `psalm.xml`.
Po naprawach `--update-baseline` usuwa nieaktualne wpisy. Baseline w repozytorium to kontrola „nie
pogarszaj”.

### Brak autoloadera i miara typowania

```bash przepis
mkdir src && cp "$SKILL_DIR/assets/Zamowienia.php" src/
printf '{"name":"d/p","autoload":{"psr-4":{"App\\\\":"src/"}}}' > composer.json
psalm --init src 3 > /dev/null 2>&1 || true
psalm --no-cache 2>&1 | grep -m1 -o 'Could not find any composer autoloaders' || true
composer dump-autoload -n -q
test -f psalm.xml || psalm --init src 3 > /dev/null 2>&1
psalm --no-cache --threads=1 --stats 2>/dev/null | grep -o 'infer types for [0-9.]*%' || true
# oczekiwane: Could not find any composer autoloaders
# oczekiwane: infer types for
```

`--stats` podaje odsetek kodu z wywnioskowanymi typami — zapisuj go w raporcie przed i po pracy.

## Poziomy i naprawy automatyczne

- `errorLevel` 1 (najsurowszy, także `mixed`) … 8 (najłagodniejszy). Nowy kod: 1–2. Przejmowany
  projekt: poziom z dziesiątkami, nie tysiącami błędów, plus baseline; poziom obniżaj, gdy baseline
  się opróżni.
- `psalm --alter --issues=MissingReturnType,ClassMustBeFinal --dry-run` pokazuje automatyczne
  poprawki (Psalter); bez `--dry-run` zapisuje pliki.
- Wyciszenie pojedynczego zgłoszenia: `/** @psalm-suppress PossiblyNullArgument */` z uzasadnieniem;
  klasa publicznego API biblioteki: `@psalm-api` (znika `UnusedClass`).

## Pułapki

- **Bez `psalm.xml`** — „Could not locate a config XML file”; najpierw `psalm --init KATALOG POZIOM`.
- **`composer.json` bez `vendor/autoload.php`** — kod 1; `composer dump-autoload` albo `composer install`.
- **Wątki** — bez `--threads` Psalm sam dobiera ich liczbę; na współdzielonym serwerze ogranicz.
- **Pamięć podręczna** daje nieaktualne wyniki po zmianie zależności albo wersji PHP — `--no-cache`.
- **Taint analysis przechodzi cały projekt** — na dużym kodzie trwa długo; zapisuj raport `--report`.

## Kiedy nie psalm

- szybka kontrola typów z rozszerzeniami frameworków (Laravel, Symfony) — `phpstan`;
- formatowanie — `php-cs-fixer`; modernizacja składni — `rector`;
- skanowanie wzorców bezpieczeństwa w wielu językach — `semgrep`; działająca aplikacja — `zap`.

## Pliki paczki

- `assets/Zamowienia.php` — klasa z dostępem do tablicy mogącej być `null` i `$_GET` wypisywanym do
  HTML; do prób analizy typów, skażeń i baseline.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `psalm` · danaco-id-0824 · plik `SKILL.md`
