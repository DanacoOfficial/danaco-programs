#!/bin/sh
# skill: lilypond
# danaco-id: danaco-id-0507
# program: lilypond
# plik: scripts/kontrola-pdf.sh
set -eu

if [ "$#" -ne 1 ]; then
    echo "użycie: kontrola-pdf.sh PLIK.pdf (strony, twórca, linki ze ścieżką serwera, stopka LilyPonda)" >&2
    exit 2
fi

pdf=$1
if [ ! -s "$pdf" ]; then
    echo "brak pliku albo plik pusty: $pdf" >&2
    exit 2
fi

informacje=$(pdfinfo "$pdf")
strony=$(printf '%s\n' "$informacje" | grep '^Pages:' | tr -s ' ' | cut -d' ' -f2)
tworca=$(printf '%s\n' "$informacje" | grep '^Creator:' | sed 's/^Creator:[[:space:]]*//')
linki=$(grep -a -c 'textedit://' "$pdf" || true)
stopka=$(pdftotext "$pdf" - | grep -c 'Music engraving by LilyPond' || true)

echo "strony: $strony"
echo "twórca: $tworca"
echo "linki-textedit: $linki"
if [ "$stopka" -gt 0 ]; then
    echo "stopka-lilypond: tak"
else
    echo "stopka-lilypond: nie"
fi

if [ "$linki" -gt 0 ]; then
    echo "uwaga: PDF zawiera ścieżki serwera, złóż z -dno-point-and-click" >&2
    exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lilypond` · danaco-id-0507 · plik `scripts/kontrola-pdf.sh`
