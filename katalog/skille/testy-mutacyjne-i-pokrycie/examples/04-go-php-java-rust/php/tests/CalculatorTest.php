<?php
use PHPUnit\Framework\TestCase;
require_once __DIR__ . '/../src/Calculator.php';

class CalculatorTest extends TestCase
{
    public function testAdd(): void
    {
        $c = new Calculator();
        $this->assertSame(5, $c->add(2, 3));
    }
}
