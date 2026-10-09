#!/bin/sh
# Lektor MOSS-TTS (llama.cpp, CPU) z rozsądnymi ustawieniami dla polskiego.
#   sh moss-mow.sh "Tekst do przeczytania." wynik.wav [probka_glosu.wav]
# Zmienne: MOSS_JEZYK (pl), MOSS_WATKI (16), MOSS_MAX (3072 kroków ~ 4 min mowy),
#          MOSS_OPCJE (dodatkowe opcje, np. "--tokens 50 --audio-temp 1.5").
# Konfigurację z inną liczbą wątków/limitem zapisuje obok pliku wynikowego (katalog roboczy).
set -eu
[ $# -ge 2 ] || { sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
TEKST=$1; WYNIK=$2; REF=${3:-}
PY=/danaco-nexus/danaco-programs/dzwiek/lektor/moss/srodowisko/bin/python
BAZA=/danaco-nexus/danaco-programs/dzwiek/lektor/moss/program/konfiguracja/cpu.yaml
KAT=$(dirname "$WYNIK"); mkdir -p "$KAT"
CFG="$KAT/.moss-cpu.yaml"
sed -e "s/^n_threads: .*/n_threads: ${MOSS_WATKI:-16}/" -e "s/^max_new_tokens: .*/max_new_tokens: ${MOSS_MAX:-3072}/" "$BAZA" > "$CFG"
set -- --config "$CFG" --text "$TEKST" --language "${MOSS_JEZYK:-pl}" --output "$WYNIK"
[ -n "$REF" ] && set -- "$@" --reference "$REF"
# shellcheck disable=SC2086
exec "$PY" -m moss_tts_delay.llama_cpp "$@" ${MOSS_OPCJE:-}
