<?php

class Kalkulator
{
    public function dodaj($a, $b)
    {
        $dane = array('a' => $a, 'b' => $b);
        if (count($dane) === 2) {
            return $a + $b;
        }
        return null;
    }

    public function sprawdz($tekst)
    {
        return strpos($tekst, 'nexus') !== false;
    }
}
