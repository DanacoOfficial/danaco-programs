#!/bin/sh
# skill: audacity
# danaco-id: danaco-id-0483
# program: audacity
# plik: scripts/zrzut-okna-audacity.sh
# Użycie: zrzut-okna-audacity.sh PLIK_AUDIO ZRZUT.png [NUMER_EKRANU]
# Uruchamia Audacity na własnym ekranie Xvfb (domyślnie :77), czeka na okno, zapisuje zrzut całego
# ekranu poleceniem import (ImageMagick) i zamyka oba procesy. Okno pojawia się po około 1 s,
# interfejs dorysowuje się do 5 s. Plik z wiersza poleceń nie otwiera się, dopóki okno
# „Zweryfikuj wtyczki dźwiękowe” nie zostanie zamknięte, więc na zrzucie może być to okno.
set -e
plik="$1"
zrzut="$2"
ekran="${3:-77}"
Xvfb ":$ekran" -screen 0 1600x1000x24 -nolisten tcp > /dev/null 2>&1 &
xvfb_pid=$!
sleep 1
DISPLAY=":$ekran" audacity "$plik" > audacity.log 2>&1 &
audacity_pid=$!
sleep 6
DISPLAY=":$ekran" xwininfo -root -tree | grep -i audacity || true
DISPLAY=":$ekran" import -window root "$zrzut"
kill "$audacity_pid" 2> /dev/null || true
sleep 2
kill "$xvfb_pid" 2> /dev/null || true

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `audacity` · danaco-id-0483 · plik `scripts/zrzut-okna-audacity.sh`
