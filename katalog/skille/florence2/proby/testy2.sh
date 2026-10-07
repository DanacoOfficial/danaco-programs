#!/bin/bash
P=/danaco/nexus/skille-robocze/florence2/proby
cd "$P"; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp LC_NUMERIC=C
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.out 2> out/$n.err; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }
t f20_fraza_lyzka florence2 kawa.jpg --zadanie fraza --tekst "spoon"
t f21_ocr_drobny florence2 drobny.png --zadanie ocr
t f22_pamiec /usr/bin/time -v florence2 kawa.jpg --zadanie krotki-opis
t f23_alt_pl bash -c 'florence2 kawa.jpg --zadanie opis 2>/dev/null | translateLocally -m en-pl-tiny'
t f24_duzy florence2 kawa-duza.jpg --zadanie krotki-opis
