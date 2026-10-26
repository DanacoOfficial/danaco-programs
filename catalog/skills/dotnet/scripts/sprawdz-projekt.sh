#!/usr/bin/env bash
# skill: dotnet
# danaco-id: danaco-id-0695
# program: dotnet
# plik: scripts/sprawdz-projekt.sh
# Buduje projekt lub rozwiązanie .NET w konfiguracji Release, uruchamia testy (jeśli są) i wypisuje
# krótkie podsumowanie: liczba błędów i ostrzeżeń oraz wiersze błędów kompilatora. Zmienia tylko bin/ i obj/.
# Użycie: sprawdz-projekt.sh [KATALOG_LUB_PLIK_PROJEKTU]
# Kody wyjścia: 0 budowa i testy bez błędów, 1 błąd budowy lub testów, 2 błąd użycia.
set -euo pipefail

cel=${1:-.}
if [ ! -e "$cel" ]; then
  echo "BŁĄD: nie ma ścieżki $cel" >&2
  exit 2
fi
export DOTNET_CLI_UI_LANGUAGE=en

dziennik=$(mktemp)
trap 'rm -f "$dziennik"' EXIT

status=0
timeout 600 nice -n 10 dotnet build "$cel" -c Release --nologo -v q > "$dziennik" 2>&1 || status=1

bledy=$( { grep -E ': error [A-Z]+[0-9]+' "$dziennik" || true; } | sort -u | wc -l)
ostrzezenia=$( { grep -E ': warning [A-Z]+[0-9]+' "$dziennik" || true; } | sort -u | wc -l)
echo "budowa: błędów $bledy, ostrzeżeń $ostrzezenia"
{ grep -E ': error [A-Z]+[0-9]+' "$dziennik" || true; } | sort -u | head -n 20

if [ "$status" -eq 0 ]; then
  testy=$(mktemp)
  if timeout 600 nice -n 10 dotnet test "$cel" -c Release --no-build --nologo > "$testy" 2>&1; then
    grep -E '^(Passed|Failed)!|No test is available' "$testy" || echo "testy: brak projektów testowych"
  else
    if grep -q 'No test is available' "$testy"; then
      echo "testy: brak projektów testowych"
    else
      grep -E 'Failed |^Failed!' "$testy" | head -n 20 || true
      status=1
    fi
  fi
  rm -f "$testy"
fi
exit "$status"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dotnet` · danaco-id-0695 · plik `scripts/sprawdz-projekt.sh`
