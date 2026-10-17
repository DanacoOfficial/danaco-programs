---
name: composer
description: "Menedżer zależności PHP (Composer 2.9.5 na PHP 8.5.4): instaluje pakiety z composer.json i composer.lock, generuje autoload PSR-4, uruchamia skrypty projektu, sprawdza wymagania platformy i podatności (audit, blokada wersji z lukami), zakłada projekty Laravel i Symfony (create-project). Używaj zawsze, gdy pada „composer”, „composer install”, „composer require”, „composer.json”, „vendor/autoload.php”, „Class not found po dodaniu klasy”, „zależności PHP”, „podatne pakiety PHP”, „nowy projekt Laravel albo Symfony”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/composer); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0675
  program: composer
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.9.5"
---

# composer — zależności PHP

Composer rozwiązuje wersje z `composer.json`, zapisuje je w `composer.lock`, instaluje pakiety do
`vendor/` i generuje `vendor/autoload.php`. `install` odtwarza dokładnie wersje z locka, `update`
przelicza je na nowo — w istniejącym projekcie zawsze `install`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `composer` → nakładka `bin/composer` → `kod/php/program/usr/bin/composer` uruchamiany przez `bin/php` |
| wersja | Composer 2.9.5, PHP 8.5.4 (ten sam interpreter i rozszerzenia co `php`) |
| `COMPOSER_HOME` | `/danaco-nexus/danaco-cache/konta/<konto>/composer` (konfiguracja globalna) |
| pamięć pakietów | `/danaco-nexus/danaco-cache/packages/composer` (wspólna dla kont) |
| sieć | `install`/`require`/`update`/`audit` łączą się z repo.packagist.org; repozytoria `path` działają offline |

## Przepisy

### Instalacja z lokalnego pakietu (repozytorium path) i skrypt projektu

```bash przepis
sh "$SKILL_DIR/scripts/projekt-path.sh" > /dev/null
cd app
composer install -n 2>&1 | tail -2
composer run-script test-brutto
composer show
# oczekiwane: Installing danaco/vat (1.2.0): Mirroring from ../pakiety/vat
# oczekiwane: 123
# oczekiwane: danaco/vat 1.2.0
```

Repozytorium `path` podłącza bibliotekę z dysku bez publikacji; `{"packagist.org": false}` wyłącza
Packagist, więc instalacja nie potrzebuje sieci. `"symlink": false` kopiuje pakiet (zamiast dowiązania),
więc `vendor/` nie zmienia się przy edycji źródła biblioteki.

### Własna klasa: autoload PSR-4 po dodaniu pliku

```bash przepis
sh "$SKILL_DIR/scripts/projekt-path.sh" > /dev/null
cd app && composer install -n -q
printf '<?php\nnamespace App;\nfinal class Raport { public function tytul(): string { return "Raport VAT"; } }\n' > src/Raport.php
composer dump-autoload -o 2>&1 | tail -1
php -r 'require "vendor/autoload.php"; echo (new App\Raport())->tytul(), PHP_EOL;'
# oczekiwane: Generated optimized autoload files containing
# oczekiwane: Raport VAT
```

Nowa klasa w katalogu PSR-4 ładuje się sama, ale po zmianie sekcji `autoload` w `composer.json` albo
przy autoloadzie zoptymalizowanym (`-o`, `--classmap-authoritative`) trzeba `composer dump-autoload`.
Sekcji `autoload` nie zmienisz przez `composer config` („Setting autoload.psr-4 does not exist”) —
edytuj plik JSON i pamiętaj o podwójnym `\\` w przestrzeni nazw.

### Kontrola projektu przed oddaniem

```bash przepis
sh "$SKILL_DIR/scripts/projekt-path.sh" > /dev/null
cd app && composer install -n -q
composer validate --strict
composer check-platform-reqs 2>&1 | grep -E '^(php|ext-intl) '
composer licenses | tail -1
echo '{"name":"Zla/Nazwa"}' > ../zly.json
composer validate ../zly.json > /dev/null 2>&1 || echo "zły composer.json: kod $?"
# oczekiwane: ./composer.json is valid
# oczekiwane: ext-intl 8.5.4   success
# oczekiwane: danaco/vat 1.2.0   proprietary
# oczekiwane: zły composer.json: kod 1
```

`check-platform-reqs` porównuje wymagania `php` i `ext-*` z interpreterem — dopisuj je do `require`, żeby
brak rozszerzenia na serwerze docelowym wyszedł przed wdrożeniem. `licenses` wypisuje pole `license`
każdej zależności z `composer.lock`.

### Podatności (wymaga sieci)

```bash
composer audit                      # „No security vulnerability advisories found.”, kod 0
composer require "guzzlehttp/guzzle:7.4.0"   # odmowa: „affected by security advisories” (PKSA-…)
composer require "guzzlehttp/guzzle:^7.9"    # instaluje wersję bez znanych luk
```

Composer 2.9 blokuje instalację wersji z lukami (`audit.block-insecure`). Nie wyłączaj tej blokady;
wyjątek dla konkretnego identyfikatora wpisz do `config.audit.ignore` z uzasadnieniem.

## Polecenia

| Polecenie | Do czego |
|---|---|
| `install -n` | dokładne wersje z `composer.lock`; produkcja: `--no-dev --optimize-autoloader --classmap-authoritative` |
| `require PAKIET:^X.Y`, `remove` | dodanie i usunięcie zależności z aktualizacją locka |
| `update PAKIET` | podniesienie jednego pakietu w granicach `composer.json` |
| `create-project laravel/laravel app` | nowy projekt z szablonu (sieć) |
| `show`, `depends`, `why-not`, `licenses`, `outdated` | co jest zainstalowane, dlaczego, metadane pakietów, nowsze wersje |
| `validate --strict`, `check-platform-reqs`, `audit` | kontrole przed oddaniem |
| `dump-autoload -o`, `run-script NAZWA` | autoload i skrypty z sekcji `scripts` |

## Pułapki

- **Zawsze `-n` (`--no-interaction`)** — bez niego `init`, `create-project` i wtyczki pytają w terminalu
  i agent czeka bez końca.
- **`update` zamiast `install`** w cudzym projekcie wprowadza nieprzetestowane wersje — używaj `install`,
  a `update` tylko świadomie, dla wskazanego pakietu.
- **`composer.lock` do repozytorium aplikacji**, nie biblioteki; `vendor/` zwykle poza repozytorium.
- **Sztywna wersja z lukami** (`"7.4.0"`) blokuje instalację — ograniczenie `^X.Y`.
- **Rozszerzenia PHP spoza `php -m`** (np. `xdebug`, `mongodb`) — `check-platform-reqs` zgłosi brak;
  instalację zgłoś właścicielowi.
- **`COMPOSER_HOME` w `~`** — nie ustawiaj; nakładka i środowisko wskazują katalog konta.

## Kiedy nie composer

- uruchamianie kodu, lint składni, serwer deweloperski — `php`;
- błędy typów i nieistniejące metody — `phpstan`; modernizacja kodu — `rector`;
- formatowanie — `php-cs-fixer`; pełny skan podatności całego repozytorium — `osv-scanner` albo `trivy`;
- zależności Ruby — `bundle`, Pythona — `uv`, Node — `npm` albo `pnpm`.

## Pliki paczki

- `scripts/projekt-path.sh` — zakłada lokalną bibliotekę `pakiety/vat` i aplikację `app/` z repozytorium
  `path` bez Packagist; używaj do prób instalacji, autoloadu i kontroli bez sieci.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `composer` · danaco-id-0675 · plik `SKILL.md`
