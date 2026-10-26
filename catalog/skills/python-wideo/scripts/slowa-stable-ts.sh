#!/usr/bin/env bash
# skill: python-wideo
# danaco-id: danaco-id-1164
# program: python-wideo
# plik: scripts/slowa-stable-ts.sh
# Transkrypcja z czasami słów (stable-ts, Whisper turbo) na CPU z lokalnym modelem, bez pobierania z sieci.
# Model leży w /danaco-nexus/danaco-programs/models/mowa/openai-whisper; stable-ts szuka go w $XDG_CACHE_HOME/whisper,
# więc skrypt tworzy tymczasowy katalog podręczny z dowiązaniem.
# Użycie: slowa-stable-ts.sh NAGRANIE WYJSCIE.srt [JEZYK=pl] [slowa|segmenty]
#   slowa (domyślnie): w SRT każde słowo osobno jako ramka z podświetleniem; segmenty: zdania.
# Pierwsze uruchomienie: ładowanie modelu ok. 20 s, rozpoznawanie ok. 5 s na sekundę nagrania na obciążonym serwerze.
set -uo pipefail
[ $# -ge 2 ] || { echo "użycie: slowa-stable-ts.sh NAGRANIE WYJSCIE.srt [JEZYK] [slowa|segmenty]" >&2; exit 2; }
nagranie=$1; wyjscie=$2; jezyk=${3:-pl}; poziom=${4:-slowa}
[ -f "$nagranie" ] || { echo "brak pliku wejściowego: $nagranie" >&2; exit 2; }
podreczny=$(mktemp -d "${TMPDIR:-/tmp}/stable-ts.XXXXXX")
trap 'rm -rf "$podreczny"' EXIT
ln -s /danaco-nexus/danaco-programs/models/mowa/openai-whisper "$podreczny/whisper"
if [ "$poziom" = segmenty ]; then slowa=false; else slowa=true; fi
XDG_CACHE_HOME="$podreczny" OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 nice -n 10 timeout "${LIMIT_STABLE_TS:-3600}" \
  python-wideo -m stable_whisper "$nagranie" --model turbo --language "$jezyk" \
  --output "$wyjscie" --output_format srt --word_level "$slowa" --segment_level "$([ "$slowa" = true ] && echo false || echo true)" \
  >"$podreczny/dziennik.txt" 2>&1
kod=$?
if [ $kod -ne 0 ] || [ ! -s "$wyjscie" ]; then
  echo "stable-ts nie powiódł się (kod $kod):" >&2
  tail -8 "$podreczny/dziennik.txt" >&2
  exit 1
fi
echo "zapisano $wyjscie: $(grep -c -- '-->' "$wyjscie") ramek"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-wideo` · danaco-id-1164 · plik `scripts/slowa-stable-ts.sh`
