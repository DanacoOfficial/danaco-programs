#!/usr/bin/env bash
# skill: bpftrace
# danaco-id: danaco-id-0252
# program: bpftrace
# plik: scripts/szkielet-bt.sh
# Tworzy szkielet skryptu .bt dla Operatora: nagłówek Cel/Uruchom/Wynik/Narzut, sonda z filtrem i agregacja count().
# Użycie: szkielet-bt.sh PLIK SONDA FILTR CEL ; FILTR podaj w postaci /warunek/ albo "" dla braku filtra
plik="${1:?podaj nazwę pliku .bt}"
sonda="${2:?podaj sondę, np. tracepoint:syscalls:sys_enter_openat}"
filtr="${3-}"
cel="${4:?podaj cel w jednym zdaniu}"
if [ -e "$plik" ]; then
  echo "BŁĄD: plik $plik już istnieje" >&2
  exit 1
fi
cat > "$plik" <<BT
// Cel: ${cel}
// Uruchom: sudo timeout -s INT 30 bpftrace ${plik}
// Wynik: dziesięć nazw procesów z największą liczbą zdarzeń, wypisanych na końcu przebiegu
// Narzut: filtr ${filtr:-brak}, agregacja count() zamiast wypisywania zdarzeń
${sonda} ${filtr} { @[comm] = count(); }
END { print(@, 10); clear(@); }
BT
echo "utworzono: ${plik}"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bpftrace` · danaco-id-0252 · plik `scripts/szkielet-bt.sh`
