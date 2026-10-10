#!/bin/sh
# skill: composer
# danaco-id: danaco-id-0675
# program: composer
# plik: scripts/projekt-path.sh
# Zakłada w bieżącym katalogu lokalną bibliotekę pakiety/vat (danaco/vat 1.2.0, PSR-4 Danaco\Vat\)
# i aplikację app/ z repozytorium typu path, wyłączonym Packagist i skryptem test-brutto,
# więc composer install działa bez sieci.
set -eu
mkdir -p pakiety/vat/src app/src
cat > pakiety/vat/composer.json <<'JSON'
{
    "name": "danaco/vat",
    "description": "Stawki VAT",
    "version": "1.2.0",
    "type": "library",
    "license": "proprietary",
    "require": {"php": ">=8.2"},
    "autoload": {"psr-4": {"Danaco\\Vat\\": "src/"}}
}
JSON
cat > pakiety/vat/src/Stawka.php <<'PHP'
<?php
namespace Danaco\Vat;

final class Stawka
{
    public static function brutto(float $netto): float
    {
        return round($netto * 1.23, 2);
    }
}
PHP
cat > app/composer.json <<'JSON'
{
    "name": "danaco/app",
    "description": "Aplikacja próbna",
    "type": "project",
    "license": "proprietary",
    "repositories": [
        {"type": "path", "url": "../pakiety/vat", "options": {"symlink": false}},
        {"packagist.org": false}
    ],
    "require": {"php": "^8.5", "ext-intl": "*", "danaco/vat": "^1.2"},
    "autoload": {"psr-4": {"App\\": "src/"}},
    "scripts": {
        "test-brutto": "php -r 'require \"vendor/autoload.php\"; echo Danaco\\Vat\\Stawka::brutto(100), PHP_EOL;'"
    }
}
JSON
echo "utworzono pakiety/vat i app/"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `composer` · danaco-id-0675 · plik `scripts/projekt-path.sh`
