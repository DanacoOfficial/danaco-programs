<?php

class Kalkulator
{
    public function dodaj($a, $b)
    {
        $dane = array('a' => $a, 'b' => $b);
        if (count($dane) == 2) {
            return $a + $b;
        }
    }

    public function sprawdz($tekst)
    {
        if (strpos($tekst, 'nexus') !== false) {
            return true;
        }
        return false;
    }
}
