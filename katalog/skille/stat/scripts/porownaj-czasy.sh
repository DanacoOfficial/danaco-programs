#!/usr/bin/env bash
# skill: stat
# danaco-id: danaco-id-0342
# program: stat
# plik: scripts/porownaj-czasy.sh
# Porównuje czasy modyfikacji dwóch plików w sekundach od epoki i wypisuje, który jest nowszy.
# Użycie: porownaj-czasy.sh PLIK_A PLIK_B ; kod 0 gdy A nie jest starszy od B, 1 gdy A starszy
a="${1:?podaj plik A}"
b="${2:?podaj plik B}"
czas_a="$(stat -c %Y -- "$a")" || exit 2
czas_b="$(stat -c %Y -- "$b")" || exit 2
echo "A (${a}): ${czas_a}"
echo "B (${b}): ${czas_b}"
if [ "$czas_a" -gt "$czas_b" ]; then
  echo "nowszy: A"
elif [ "$czas_a" -lt "$czas_b" ]; then
  echo "nowszy: B"
  exit 1
else
  echo "nowszy: oba z tym samym czasem"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `stat` · danaco-id-0342 · plik `scripts/porownaj-czasy.sh`
