#!/bin/sh
# skill: phpstan
# danaco-id: danaco-id-0816
# program: phpstan
# plik: scripts/faktura-php.sh
# Zakłada w bieżącym katalogu src/Faktura.php z wadami wykrywanymi na różnych poziomach PHPStan:
# literówka w nazwie metody (poziom 0), null zwracany zamiast tablicy (5), brak typów parametrów
# i wyniku (6), klucz tablicy typu mixed (10).
set -eu
mkdir -p src
cat > src/Faktura.php <<'PHP'
<?php
namespace App;

final class Faktura
{
    /** @var array<string, float> */
    private array $pozycje = [];

    public function dodaj($nazwa, $kwota)
    {
        $this->pozycje[$nazwa] = $kwota;
    }

    public function suma(): float
    {
        return array_sum($this->pozycje);
    }

    public function pozycja(string $nazwa): array
    {
        return $this->pozycje[$nazwa] ?? null;
    }

    public function brutto(): float
    {
        return $this->sumaa() * 1.23;
    }
}
PHP
echo "utworzono src/Faktura.php"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `phpstan` · danaco-id-0816 · plik `scripts/faktura-php.sh`
