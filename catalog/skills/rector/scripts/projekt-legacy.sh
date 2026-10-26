#!/bin/sh
# skill: rector
# danaco-id: danaco-id-0846
# program: rector
# plik: scripts/projekt-legacy.sh
# Zakłada w bieżącym katalogu projekt PHP w stylu sprzed PHP 8: src/Faktura.php (przypisanie właściwości
# w konstruktorze, strpos() !== false, switch zwracający napisy), composer.json z wymaganiem php >=8.3
# oraz rector.php z withPhpSets() bez argumentów, czyli wersją docelową z composer.json.
set -eu
mkdir -p src
printf '{"require": {"php": ">=8.3"}, "autoload": {"psr-4": {"App\\\\": "src/"}}}\n' > composer.json
cat > src/Faktura.php <<'PHP'
<?php
namespace App;

class Faktura
{
    private $numer;

    public function __construct($numer)
    {
        $this->numer = $numer;
    }

    public function czyKorekta()
    {
        return strpos($this->numer, 'KOR') !== false;
    }

    public function status($kod)
    {
        switch ($kod) {
            case 1:
                return 'nowa';
            default:
                return 'nieznana';
        }
    }
}
PHP
cat > rector.php <<'PHP'
<?php
use Rector\Config\RectorConfig;

return RectorConfig::configure()
    ->withPaths([__DIR__ . '/src'])
    ->withParallel(120, 4)
    ->withPhpSets();
PHP
echo "utworzono composer.json, src/Faktura.php, rector.php"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rector` · danaco-id-0846 · plik `scripts/projekt-legacy.sh`
