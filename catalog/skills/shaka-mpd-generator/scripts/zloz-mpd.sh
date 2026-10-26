#!/usr/bin/env bash
# skill: shaka-mpd-generator
# danaco-id: danaco-id-1169
# program: shaka-mpd-generator
# plik: scripts/zloz-mpd.sh
# Pakuje osobno każde źródło (profil on-demand, plik z indeksem sidx) i składa z ich opisów .media_info jeden manifest DASH.
# Użycie: zloz-mpd.sh KATALOG_WYJSCIA MANIFEST.mpd PLIK:RODZAJ[:JĘZYK] ...
#   RODZAJ: video | audio | text (np. v720.mp4:video  a.mp4:audio:pl  napisy.vtt:text:pl)
# Pliki wynikowe i manifest leżą w KATALOG_WYJSCIA; nazwy plików źródłowych (bez katalogów) muszą być różne.
set -euo pipefail
[ $# -ge 3 ] || { echo "użycie: zloz-mpd.sh KATALOG MANIFEST.mpd PLIK:RODZAJ[:JĘZYK] ..." >&2; exit 2; }
SKILL_DIR=${SKILL_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}
katalog=$1; manifest=$2; shift 2
mkdir -p "$katalog"
katalog=$(cd "$katalog" && pwd)
opisy=(); nazwy=()
for spec in "$@"; do
  IFS=: read -r plik rodzaj jezyk <<<"$spec"
  [ -f "$plik" ] || { echo "brak pliku wejściowego: $plik" >&2; exit 2; }
  case "$rodzaj" in video|audio|text) ;; *) echo "rodzaj '$rodzaj' w '$spec' nieznany (video, audio, text)" >&2; exit 2 ;; esac
  nazwa=$(basename "$plik")
  for n in "${nazwy[@]:-}"; do [ "$n" = "$nazwa" ] && { echo "powtórzona nazwa pliku: $nazwa" >&2; exit 2; }; done
  nazwy+=("$nazwa")
  deskryptor="in=$(realpath "$plik"),stream=$rodzaj,output=$nazwa"
  [ -n "${jezyk:-}" ] && deskryptor+=",language=$jezyk"
  (cd "$katalog" && shaka-packager "$deskryptor" --output_media_info >"$katalog/.pakowanie-$nazwa.log" 2>&1) \
    || { tail -3 "$katalog/.pakowanie-$nazwa.log" >&2; echo "pakowanie $plik nie powiodło się" >&2; exit 1; }
  rm -f "$katalog/.pakowanie-$nazwa.log"
  opisy+=("$katalog/$nazwa.media_info")
done
lista=$(IFS=,; echo "${opisy[*]}")
(cd "$katalog" && shaka-mpd-generator --input="${lista//$katalog\//}" --output="$manifest" 2>&1 | grep -E 'failed|Failed|skipping' >&2) || true
[ -s "$katalog/$manifest" ] || { echo "mpd_generator nie utworzył manifestu $manifest" >&2; exit 1; }
python3 "$SKILL_DIR/scripts/kontrola-mpd.py" "$katalog/$manifest"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `shaka-mpd-generator` · danaco-id-1169 · plik `scripts/zloz-mpd.sh`
