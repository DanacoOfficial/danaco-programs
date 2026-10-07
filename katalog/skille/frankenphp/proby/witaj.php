<?php
echo "Witaj z FrankenPHP: " . phpversion() . "\n";
$dane = ["imie" => "Ala", "wiek" => 30];
echo json_encode($dane, JSON_UNESCAPED_UNICODE) . "\n";
