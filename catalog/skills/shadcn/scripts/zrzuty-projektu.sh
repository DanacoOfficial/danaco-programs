#!/usr/bin/env bash
# skill: shadcn
# danaco-id: danaco-id-1102
# program: shadcn
# plik: scripts/zrzuty-projektu.sh
# Buduje projekt Vite, uruchamia podgląd na wolnym porcie i dla każdego scenariusza z pliku wzorzec.json robi
# zrzuty w 375, 768 i 1280 px oraz pomiar (zrzuty-i-pomiar.mjs). Po pracy zatrzymuje podgląd.
# Użycie: zrzuty-projektu.sh PROJEKT KATALOG_WYNIKOW [--scenariusze wzorzec.json] [--ciemny] [--bez-budowy]
#         [--klawiatura | --tylko-klawiatura]
# --klawiatura dodaje kontrolę klawiatury z pola dostepnosc pliku wzorzec.json; --tylko-klawiatura pomija zrzuty.
# Scenariusze: pole "scenariusze" pliku wzorzec.json: [{"nazwa", "adres", "akcje"}], akcje w składni
# opcji --akcje pomiaru. Domyślny plik: PROJEKT/wzorzec.json; bez niego mierzona jest tylko strona "/".
# Kod wyjścia: 0 brak błędów pomiaru, 1 są błędy, 2 błąd uruchomienia.
set -euo pipefail

skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
if [ "$#" -lt 2 ]; then
  echo "Użycie: $0 PROJEKT KATALOG_WYNIKOW [--scenariusze wzorzec.json] [--ciemny] [--bez-budowy] [--klawiatura|--tylko-klawiatura]" >&2
  exit 2
fi
projekt=$(cd "$1" && pwd)
mkdir -p "$2"
wyniki=$(cd "$2" && pwd)
shift 2
scenariusze="$projekt/wzorzec.json"
ciemny=""
budowa=1
klawiatura=0
zrzuty=1
while [ "$#" -gt 0 ]; do
  case "$1" in
    --scenariusze) scenariusze=$(realpath "$2"); shift 2 ;;
    --ciemny) ciemny="--ciemny"; shift ;;
    --bez-budowy) budowa=0; shift ;;
    --klawiatura) klawiatura=1; shift ;;
    --tylko-klawiatura) klawiatura=1; zrzuty=0; shift ;;
    *) echo "Nieznana opcja: $1" >&2; exit 2 ;;
  esac
done

cd "$projekt"
if [ "$budowa" -eq 1 ]; then
  timeout 300 nice -n 10 npx --no-install vite build > /dev/null
fi

port=$(python3 -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()')
setsid nice -n 10 npx --no-install vite preview --port "$port" --strictPort --host 127.0.0.1 > "$wyniki/podglad.log" 2>&1 < /dev/null &
podglad=$!
trap 'kill -- "-$podglad" 2> /dev/null || true' EXIT
for _ in $(seq 1 40); do
  if curl -fs "http://127.0.0.1:$port/" > /dev/null 2>&1; then break; fi
  sleep 0.5
done
if ! curl -fs "http://127.0.0.1:$port/" > /dev/null 2>&1; then
  echo "Podgląd nie wystartował; log: $wyniki/podglad.log" >&2
  exit 2
fi

lista=$(mktemp)
trap 'kill -- "-$podglad" 2> /dev/null || true; rm -f "$lista"' EXIT
if [ -f "$scenariusze" ]; then
  python3 -I -c 'import json, sys
for s in json.load(open(sys.argv[1])).get("scenariusze", []):
    print("\t".join([s["nazwa"], s["adres"], s.get("akcje", "")]))' "$scenariusze" > "$lista"
fi
if [ ! -s "$lista" ]; then
  printf 'strona\t/\t\n' > "$lista"
fi

razem=0
if [ "$zrzuty" -eq 0 ]; then : > "$lista"; fi
while IFS=$'\t' read -r nazwa sciezka akcje; do
  case "$nazwa" in ''|\#*) continue ;; esac
  argumenty=(--katalog "$wyniki" --nazwa "$nazwa")
  if [ -n "$ciemny" ]; then argumenty+=("$ciemny"); fi
  if [ -n "${akcje:-}" ]; then argumenty+=(--akcje "$akcje"); fi
  echo "### scenariusz: $nazwa"
  set +e
  nice -n 10 timeout 180 node "$skill/scripts/zrzuty-i-pomiar.mjs" "http://127.0.0.1:$port$sciezka" "${argumenty[@]}" > "$wyniki/$nazwa.pomiar.txt" 2>&1
  kod=$?
  set -e
  grep -E "BŁĄD|ostrzeżenie|Razem" "$wyniki/$nazwa.pomiar.txt" || true
  if [ "$kod" -ge 2 ]; then
    echo "Pomiar scenariusza $nazwa zakończył się błędem uruchomienia (kod $kod)." >&2
    tail -n 5 "$wyniki/$nazwa.pomiar.txt" >&2
    exit 2
  fi
  liczba=$(grep -c "BŁĄD" "$wyniki/$nazwa.pomiar.txt" || true)
  razem=$((razem + liczba))
done < "$lista"

if [ "$klawiatura" -eq 1 ]; then
  echo "### klawiatura"
  set +e
  nice -n 10 timeout 300 node "$skill/scripts/dostepnosc-klawiatury.mjs" "http://127.0.0.1:$port/" "$projekt/wzorzec.json" > "$wyniki/klawiatura.pomiar.txt" 2>&1
  kod=$?
  set -e
  grep -E "BŁĄD|Razem" "$wyniki/klawiatura.pomiar.txt" || true
  if [ "$kod" -ge 2 ]; then
    echo "Kontrola klawiatury zakończyła się błędem uruchomienia (kod $kod)." >&2
    tail -n 5 "$wyniki/klawiatura.pomiar.txt" >&2
    exit 2
  fi
  razem=$((razem + $(grep -c "BŁĄD" "$wyniki/klawiatura.pomiar.txt" || true)))
fi

echo "Razem błędów we wszystkich scenariuszach: $razem"
if [ "$razem" -gt 0 ]; then exit 1; fi

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `shadcn` · danaco-id-1102 · plik `scripts/zrzuty-projektu.sh`
