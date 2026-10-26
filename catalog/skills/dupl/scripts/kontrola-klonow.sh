#!/bin/sh
# skill: dupl
# danaco-id: danaco-id-1270
# program: dupl
# plik: scripts/kontrola-klonow.sh
#
# Kontrola jakości dla klonów kodu Go: dupl zawsze kończy się kodem 0, więc skrypt liczy wiersze trybu
# -plumbing i zwraca kod 1, gdy par klonów jest więcej niż dopuszczono. Domyślnie pomija pliki *_test.go.
# Zmienne: PROG (minimalna liczba tokenów, domyślnie 100), DOPUSZCZONE (liczba par, domyślnie 0),
# Z_TESTAMI=1 (analizuj także pliki testowe).
# Użycie: kontrola-klonow.sh KATALOG

if [ "$#" -ne 1 ]; then
  echo "Użycie: kontrola-klonow.sh KATALOG" >&2
  exit 64
fi

katalog=$1
prog=${PROG:-100}
dopuszczone=${DOPUSZCZONE:-0}

if [ "${Z_TESTAMI:-0}" = "1" ]; then
  pliki=$(find "$katalog" -name '*.go' -not -path '*/vendor/*')
else
  pliki=$(find "$katalog" -name '*.go' -not -name '*_test.go' -not -path '*/vendor/*')
fi

if [ -z "$pliki" ]; then
  echo "Brak plików Go w $katalog" >&2
  exit 1
fi

raport=$(echo "$pliki" | dupl -t "$prog" -files -plumbing) || exit $?
pary=$(echo "$raport" | grep -c 'duplicate of' || true)
# W trybie plumbing każda para jest raportowana z obu stron.
pary=$((pary / 2))

if [ "$pary" -gt 0 ]; then
  echo "$raport"
fi
echo "pary klonów: $pary (dopuszczone: $dopuszczone, próg: $prog tokenów)"
[ "$pary" -le "$dopuszczone" ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dupl` · danaco-id-1270 · plik `scripts/kontrola-klonow.sh`
