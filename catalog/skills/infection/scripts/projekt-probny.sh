#!/bin/sh
# skill: infection
# danaco-id: danaco-id-1027
# program: infection
# plik: scripts/projekt-probny.sh
# Zakłada w KATALOG projekt PHP do prób infection: src/Kwoty.php (brutto, rabat od 1000, czyDodatnia,
# netto), tests/KwotyTest.php ze słabymi testami (bez wartości granicznych, bez testu netto),
# phpunit.xml, infection.json5 i composer.json; instaluje PHPUnit przez composer (pamięć serwera).
# Użycie: projekt-probny.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K/src" "$K/tests"
cat > "$K/composer.json" <<'JSON'
{"autoload": {"psr-4": {"": "src/"}}, "require-dev": {"phpunit/phpunit": "*"}}
JSON
cat > "$K/phpunit.xml" <<'XML'
<?xml version="1.0"?>
<phpunit bootstrap="vendor/autoload.php" colors="false">
  <testsuites><testsuite name="unit"><directory>tests</directory></testsuite></testsuites>
  <source><include><directory>src</directory></include></source>
</phpunit>
XML
cat > "$K/infection.json5" <<'JSON'
{
    "source": {"directories": ["src"]},
    "logs": {"text": "wyniki/infection.log", "summaryJson": "wyniki/podsumowanie.json"}
}
JSON
cat > "$K/src/Kwoty.php" <<'PHP'
<?php
class Kwoty
{
    public function brutto(int $netto, int $stawka): int
    {
        return $netto + intdiv($netto * $stawka, 100);
    }

    public function rabat(int $kwota): int
    {
        if ($kwota >= 1000) {
            return $kwota - intdiv($kwota, 10);
        }
        return $kwota;
    }

    public function czyDodatnia(int $n): bool
    {
        return $n > 0;
    }

    public function netto(int $brutto): int
    {
        return intdiv($brutto * 100, 123);
    }
}
PHP
cat > "$K/tests/KwotyTest.php" <<'PHP'
<?php
use PHPUnit\Framework\TestCase;

class KwotyTest extends TestCase
{
    public function testBrutto(): void
    {
        $this->assertSame(123, (new Kwoty())->brutto(100, 23));
    }

    public function testRabat(): void
    {
        $this->assertSame(1800, (new Kwoty())->rabat(2000));
    }

    public function testCzyDodatnia(): void
    {
        $this->assertTrue((new Kwoty())->czyDodatnia(5));
    }
}
PHP
cd "$K" && composer install -n -q
echo "$K"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `infection` · danaco-id-1027 · plik `scripts/projekt-probny.sh`
