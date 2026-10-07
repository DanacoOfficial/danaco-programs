<?php
function mandel(int $n): int { $c = 0;
  for ($y = 0; $y < $n; $y++) for ($x = 0; $x < $n; $x++) {
    $cr = 2.0 * $x / $n - 1.5; $ci = 2.0 * $y / $n - 1.0; $zr = $zi = 0.0; $i = 0;
    while ($i < 50 && $zr*$zr + $zi*$zi < 4.0) { $t = $zr*$zr - $zi*$zi + $cr; $zi = 2*$zr*$zi + $ci; $zr = $t; $i++; }
    if ($i === 50) $c++; }
  return $c; }
echo mandel(400), PHP_EOL;
