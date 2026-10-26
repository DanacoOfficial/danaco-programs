#!/bin/bash
# skill: nbp-kursy
# danaco-id: danaco-id-0104
# program: nbp-kursy
# plik: scripts/szereg-csv.sh
# Szereg kursów średnich (tabela A) z dowolnie długiego okresu jako CSV: data;tabela;kurs.
# API NBP przyjmuje najwyżej 367 dni w jednym zapytaniu, więc okres dzielony jest na odcinki po 360 dni.
# Użycie: szereg-csv.sh WALUTA OD DO   (daty RRRR-MM-DD)
set -euo pipefail
waluta="$1"; od="$2"; do_="$3"
if ! nbp-kursy tabela | jq -e --arg w "$waluta" 'any(.[0].rates[]; .code == $w)' > /dev/null; then
  echo "waluta $waluta nie występuje w tabeli A NBP" >&2; exit 2
fi
echo "data;tabela;kurs"
poczatek="$od"
while [[ "$poczatek" < "$do_" || "$poczatek" == "$do_" ]]; do
  koniec=$(date -d "$poczatek +359 days" +%F)
  [[ "$koniec" > "$do_" ]] && koniec="$do_"
  # Odcinek złożony z samych dni wolnych daje „brak notowania” i kod 1 - to nie jest błąd szeregu.
  if wynik=$(nbp-kursy kurs "$waluta" --od "$poczatek" --do "$koniec" 2>&1); then
    jq -r '.rates[] | "\(.effectiveDate);\(.no);\(.mid)"' <<< "$wynik"
  elif [[ "$wynik" != *"brak notowania"* ]]; then
    echo "$wynik" >&2; exit 1
  fi
  poczatek=$(date -d "$koniec +1 day" +%F)
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nbp-kursy` · danaco-id-0104 · plik `scripts/szereg-csv.sh`
