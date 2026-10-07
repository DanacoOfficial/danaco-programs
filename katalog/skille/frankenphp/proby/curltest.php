<?php
echo extension_loaded('curl') ? "curl: dostepny\n" : "curl: brak\n";
echo extension_loaded('opcache') ? "opcache: dostepny\n" : "opcache: brak\n";
echo extension_loaded('mbstring') ? "mbstring: dostepny\n" : "mbstring: brak\n";
echo extension_loaded('gd') ? "gd: dostepny\n" : "gd: brak\n";
