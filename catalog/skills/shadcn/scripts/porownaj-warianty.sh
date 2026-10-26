#!/usr/bin/env bash
# skill: shadcn
# danaco-id: danaco-id-1102
# program: shadcn
# plik: scripts/porownaj-warianty.sh
# Porównuje warianty tego samego ekranu (kilka projektów Vite z shadcn/ui): dla każdego uruchamia
# kontrolę kodu, kontrast tokenów i pomiar w przeglądarce, po czym wypisuje tabelę z liczbą błędów.
# Użycie: porownaj-warianty.sh KATALOG_WYNIKOW PROJEKT [PROJEKT...]
# Kod wyjścia: 0 przynajmniej jeden wariant ma zero błędów, 1 żaden nie przeszedł, 2 błąd uruchomienia.
set -euo pipefail

skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
if [ "$#" -lt 2 ]; then
  echo "Użycie: $0 KATALOG_WYNIKOW PROJEKT [PROJEKT...]" >&2
  exit 2
fi
mkdir -p "$1"
wyniki=$(cd "$1" && pwd)
shift

liczba() {
  grep -oE "$1" | tail -n 1 | grep -oE '[0-9]+' | head -n 1
}

printf '%-24s %8s %8s %8s %10s\n' wariant kod tokeny pomiar wariantow
najlepszy=""
najmniej=999999
for projekt in "$@"; do
  nazwa=$(basename "$projekt")
  kod_wynik=$(python3 -I "$skill/scripts/kontrola-kodu-ui.py" "$projekt/src" || true)
  kod=$(printf '%s\n' "$kod_wynik" | liczba 'Razem błędów: [0-9]+')
  warianty=$(printf '%s\n' "$kod_wynik" | liczba 'warianty przycisków w projekcie: [0-9]+')
  tokeny_wynik=$(python3 -I "$skill/scripts/kontrast-tokenow.py" "$projekt/src/index.css" || true)
  tokeny=$(printf '%s\n' "$tokeny_wynik" | liczba 'Razem par poniżej progu: [0-9]+')
  pomiar_wynik=$("$skill/scripts/zrzuty-projektu.sh" "$projekt" "$wyniki/$nazwa" || true)
  pomiar=$(printf '%s\n' "$pomiar_wynik" | liczba 'Razem błędów we wszystkich scenariuszach: [0-9]+')
  suma=$((kod + tokeny + pomiar))
  printf '%-24s %8s %8s %8s %10s\n' "$nazwa" "$kod" "$tokeny" "$pomiar" "$warianty"
  if [ "$suma" -lt "$najmniej" ]; then
    najmniej=$suma
    najlepszy=$nazwa
  fi
done
echo "Najmniej błędów: $najlepszy (razem $najmniej). Obejrzyj zrzuty w $wyniki/<wariant>/ przed wyborem."
if [ "$najmniej" -gt 0 ]; then exit 1; fi

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `shadcn` · danaco-id-1102 · plik `scripts/porownaj-warianty.sh`
