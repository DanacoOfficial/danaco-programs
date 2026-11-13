#!/usr/bin/env bash
# skill: iperf3
# danaco-id: danaco-id-1219
# program: iperf3
# plik: scripts/sprawdz-gotowosc.sh
# Sprawdza tylko odczytem, czy pomiar iperf3 do serwera zdalnego jest możliwy: iperf3 lokalnie i zdalnie, trasa, ping, reguła zapory dla portu.
# Użycie: sprawdz-gotowosc.sh HOST_SSH ADRES_POMIARU [PORT] ; kod 0 gotowe, 3 brakuje warunków (wypisane)
set -uo pipefail

host="${1:?podaj host SSH, np. danaco-kvm-gra2}"
adres="${2:?podaj adres pomiaru, np. 10.77.0.1}"
port="${3:-5201}"
braki=0

lokalny=$(iperf3 --version 2>/dev/null | head -1)
echo "iperf3 lokalnie: ${lokalny:-brak}"
[ -n "$lokalny" ] || braki=$((braki + 1))

zdalny=$(ssh -o BatchMode=yes -o ConnectTimeout=5 "$host" 'command -v iperf3 && iperf3 --version | head -1' 2>/dev/null)
if [ -n "$zdalny" ]; then
  echo "iperf3 na $host: $(echo "$zdalny" | tr '\n' ' ')"
else
  echo "iperf3 na $host: brak (pakiet systemowy iperf3 albo kopia binarki; decyzja właściciela)"
  braki=$((braki + 1))
fi

echo "trasa: $(ip route get "$adres" 2>&1 | head -1)"
if ping -n -c 3 -i 0.2 -W 1 -q "$adres" > /dev/null 2>&1; then
  echo "ping $adres: odpowiada"
else
  echo "ping $adres: brak odpowiedzi"
  braki=$((braki + 1))
fi

zapora=$(ssh -o BatchMode=yes -o ConnectTimeout=5 "$host" 'sudo -n nft list chain inet danaco_host input 2>/dev/null' 2>/dev/null)
if [ -z "$zapora" ]; then
  echo "zapora na $host: nie udało się odczytać (sudo -n nft list chain inet danaco_host input)"
elif echo "$zapora" | grep -qE "dport ${port} .*accept"; then
  echo "zapora na $host: port $port dopuszczony"
else
  echo "zapora na $host: brak reguły dla portu $port (polityka drop)"
  braki=$((braki + 1))
fi

echo "braki: $braki"
[ "$braki" -eq 0 ] || exit 3

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `iperf3` · danaco-id-1219 · plik `scripts/sprawdz-gotowosc.sh`
