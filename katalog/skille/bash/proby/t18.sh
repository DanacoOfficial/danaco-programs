#!/usr/bin/env bash
set -euo pipefail
echo "abc" > dane.txt
liczba=$(command grep -c "xyz" dane.txt | true) || true
echo "1) z '|| true' po substytucji: przezylo, liczba='$liczba'"

liczba2=$(command grep -c "xyz" dane.txt || true)
echo "2) grep || true wewnatrz substytucji: liczba2='$liczba2'"

set +e
command grep "xyz" dane.txt
kod=$?
set -e
echo "3) jawne wylaczenie -e na czas grep: kod=$kod"
