#!/usr/bin/env bash
# skill: joern-scan
# danaco-id: danaco-id-0068
# program: joern-scan
# plik: scripts/skan-regul.sh
# Uruchamia joern-scan osobno dla każdej wskazanej reguły (--names) i zbiera wiersze Result.
# Użycie: skan-regul.sh JEZYK KATALOG REGUŁA [REGUŁA ...]
jezyk="${1:?podaj język, np. c}"
katalog="${2:?podaj katalog ze źródłami}"
shift 2
if [ "$#" -eq 0 ]; then
  echo "BŁĄD: podaj co najmniej jedną nazwę reguły (joern-scan --list-query-names)" >&2
  exit 1
fi
for regula in "$@"; do
  echo "== reguła: ${regula}"
  joern-scan --language "$jezyk" --names "$regula" "$katalog" < /dev/null 2>&1 | grep '^Result:' || echo "brak zgłoszeń"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `joern-scan` · danaco-id-0068 · plik `scripts/skan-regul.sh`
