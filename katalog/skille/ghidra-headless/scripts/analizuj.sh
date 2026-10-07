#!/bin/bash
# Analizuje pojedynczy plik binarny (ELF/PE/Mach-O/.so/.dex/firmware...) przez ghidra-headless:
# import, pelna automatyczna analiza, eksport dekompilacji (pseudo-C) wszystkich funkcji do
# pliku tekstowego, usuniecie projektu tymczasowego.
#
# Bezpieczne w piaskownicy agenta Nexusa: katalog ustawien i pamieci podrecznej Ghidry trzyma
# WEWNATRZ wskazanego katalogu roboczego (przez XDG_CONFIG_HOME/XDG_CACHE_HOME), nie w
# prawdziwym katalogu domowym konta, ktory w piaskownicy moze nie byc zapisywalny.
# Kod wyjscia NIE wystarcza do stwierdzenia sukcesu w ghidra-headless (patrz SKILL.md, sekcja
# o pulapkach) - ten skrypt dodatkowo grepuje log pod katem "ERROR REPORT".
#
# Uzycie: analizuj.sh <plik_binarny> <katalog_roboczy> [plik_wyjsciowy.txt]
# Przyklad: analizuj.sh /sciezka/do/biblioteka.so ./robocze wynik/dekompilacja.txt
set -uo pipefail

PLIK="${1:?podaj plik binarny do analizy}"
ROBOCZY="${2:?podaj katalog roboczy (do zapisu, np. katalog zadania)}"
WYJSCIE="${3:-dekompilacja.txt}"

SKRYPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ ! -f "$PLIK" ]; then
  echo "BLAD: nie znaleziono pliku wejsciowego: $PLIK" >&2
  exit 2
fi

mkdir -p "$ROBOCZY"
PLIK_ABS="$(readlink -f "$PLIK")"
ROBOCZY_ABS="$(readlink -f "$ROBOCZY")"
case "$WYJSCIE" in
  /*) WYJSCIE_ABS="$WYJSCIE" ;;
  *) WYJSCIE_ABS="$ROBOCZY_ABS/$WYJSCIE" ;;
esac
mkdir -p "$(dirname "$WYJSCIE_ABS")" "$ROBOCZY_ABS/.ghidra-config" "$ROBOCZY_ABS/.ghidra-cache" \
  "$ROBOCZY_ABS/projekt"

export XDG_CONFIG_HOME="$ROBOCZY_ABS/.ghidra-config"
export XDG_CACHE_HOME="$ROBOCZY_ABS/.ghidra-cache"

LOG="$ROBOCZY_ABS/ghidra-$(date +%s)-$$.log"

ghidra-headless "$ROBOCZY_ABS/projekt" "analiza-$$" \
  -import "$PLIK_ABS" \
  -scriptPath "$SKRYPT_DIR" \
  -postScript EksportDekompilacji.java "$WYJSCIE_ABS" \
  -deleteProject \
  > "$LOG" 2>&1
KOD=$?

if [ "$KOD" -ne 0 ] || grep -q "ERROR REPORT\|Abort due to Headless" "$LOG"; then
  echo "BLAD: analiza nie powiodla sie (kod wyjscia: $KOD) - fragment logu ($LOG):" >&2
  grep -E "ERROR|Abort due to Headless" "$LOG" | tail -20 >&2
  exit 1
fi

LICZBA=$(grep -c '^// ===' "$WYJSCIE_ABS" 2>/dev/null || echo "0")
echo "OK: dekompilacja ${LICZBA} funkcji zapisana w $WYJSCIE_ABS (log: $LOG)"
