<?php
declare(strict_types=1);
namespace App;

final class Faktura
{
    /** @param array<int, array{netto: float, stawka: int}> $pozycje */
    public function __construct(private array $pozycje) {}

    public function brutto(): float
    {
        $suma = 0;
        foreach ($this->pozycje as $p) {
            $suma += $p['netto'] * (1 + $p['stawka'] / 100);
        }
        return round($suma, 2);
    }

    public function opis($jezyk)            // brak typu parametru i zwracanego
    {
        if ($jezyk === 'pl') {
            return 'Faktura VAT';
        }
    }                                        // brak return w jednej ścieżce

    public function pozycja(int $i): array
    {
        return $this->pozycje[$i] ?? null;   // null zamiast array
    }

    public function raport(): string
    {
        $x = $this->bruttoo();               // literówka w nazwie metody
        return 'Suma: ' . $this->brutto();
    }
}
