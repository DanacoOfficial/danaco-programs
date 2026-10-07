<?php
$pdo = new PDO("sqlite::memory:");
$pdo->exec("CREATE TABLE t (id INTEGER, nazwa TEXT)");
$pdo->exec("INSERT INTO t VALUES (1, 'Ala')");
$w = $pdo->query("SELECT * FROM t")->fetch(PDO::FETCH_ASSOC);
echo json_encode($w, JSON_UNESCAPED_UNICODE) . "\n";
