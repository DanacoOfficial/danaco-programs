#!/bin/sh
# skill: swaks
# danaco-id: danaco-id-1276
# program: swaks
# plik: scripts/przeglad-serwera.sh
# Sprawdza swaksem podstawową postawę serwera SMTP: ogłaszane rozszerzenia, odmowę przekazywania poczty obcym domenom
# (open relay), odmowę nieznanego adresata, przyjęcie znanego i wymuszanie STARTTLS przed AUTH. Kod wyjścia 1 przy każdym problemie.
# Użycie: przeglad-serwera.sh HOST:PORT DOMENA_LOKALNA ADRESAT_ZNANY ADRESAT_NIEZNANY
SERWER="$1"
DOMENA="$2"
ZNANY="$3"
NIEZNANY="$4"
BLEDY=0
WYJSCIE=$(mktemp "${TMPDIR:-/tmp}/przeglad.XXXXXX")
trap 'rm -f "$WYJSCIE"' EXIT

sprawdz() {
  OPIS="$1"
  OCZEKIWANY_KOD="$2"
  shift 2
  swaks --server "$SERWER" --from "kontrola@$DOMENA" --hide-send "$@" > "$WYJSCIE" 2>&1
  KOD=$?
  if [ "$KOD" -eq "$OCZEKIWANY_KOD" ]; then
    echo "ZGODNE   $OPIS (kod swaksa $KOD)"
  else
    echo "NIEZGODNE $OPIS: oczekiwano kodu $OCZEKIWANY_KOD, jest $KOD"
    BLEDY=1
  fi
}

swaks --server "$SERWER" --to "$ZNANY" --from "kontrola@$DOMENA" --quit-after helo > "$WYJSCIE" 2>&1
echo "rozszerzenia: $(grep -E '^<-  250[- ]' "$WYJSCIE" | sed -E 's/^<-  250[- ]//' | tr '\n' ' ')"
grep -q 'STARTTLS' "$WYJSCIE" || { echo "NIEZGODNE serwer nie ogłasza STARTTLS"; BLEDY=1; }
grep -q 'AUTH' "$WYJSCIE" && grep -q 'STARTTLS' "$WYJSCIE" && echo "UWAGA    AUTH ogłaszany także przed STARTTLS: hasło może iść jawnym tekstem"

sprawdz "adresat znany przyjęty" 0 --to "$ZNANY" --quit-after rcpt
sprawdz "adresat nieznany odrzucony" 24 --to "$NIEZNANY" --quit-after rcpt
sprawdz "obca domena odrzucona (brak open relay)" 24 --to "ofiara@domena-obca.invalid" --quit-after rcpt
exit "$BLEDY"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `swaks` · danaco-id-1276 · plik `scripts/przeglad-serwera.sh`
