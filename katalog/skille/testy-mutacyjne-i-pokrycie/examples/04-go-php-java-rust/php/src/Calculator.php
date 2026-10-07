<?php
class Calculator
{
    public function add(int $a, int $b): int
    {
        return $a + $b;
    }

    public function isPositive(int $n): bool
    {
        return $n > 0;
    }
}
