<?php
// skill: psalm
// danaco-id: danaco-id-0824
// program: psalm
// plik: assets/Zamowienia.php
namespace App;

final class Zamowienia
{
    public function rabat(?array $z): float
    {
        return $z['kwota'] * 0.1;
    }

    public function pokaz(): void
    {
        echo "<h1>" . $_GET['tytul'] . "</h1>";
    }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `psalm` · danaco-id-0824 · plik `assets/Zamowienia.php`
