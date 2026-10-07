#!/usr/bin/env bash
set -euo pipefail
x=0
((x++))
echo "po x++: x=$x (ten wiersz NIE wykona sie, bo ((x++)) gdy x=0 zwraca status 1)"
