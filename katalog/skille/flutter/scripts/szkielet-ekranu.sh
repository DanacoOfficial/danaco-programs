#!/bin/bash
# skill: flutter
# danaco-id: danaco-id-0940
# program: flutter
# plik: scripts/szkielet-ekranu.sh
# Zakłada projekt Flutter z szablonu ekranu: motyw z tokenami, trzy stany, testy złotych zrzutów i dostępności.
# Użycie: szkielet-ekranu.sh KATALOG_PROJEKTU [nazwa_pakietu]
set -euo pipefail
KAT="${1:?podaj katalog projektu (poza ~ i poza katalogiem paczki)}"
NAZWA="${2:-$(basename "$KAT" | tr '-' '_' | tr -cd 'a-z0-9_')}"
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
KROJ=/danaco-nexus/danaco-programs/zasoby/kroje/'Figtree[wght].ttf'

[ -e "$KAT/pubspec.yaml" ] && { echo "w $KAT jest już projekt" >&2; exit 1; }
mkdir -p "$(dirname "$KAT")"
nice -n 10 flutter --no-version-check create --offline --empty --platforms=android,web \
  --org pl.danaco --project-name "$NAZWA" "$KAT" >/dev/null
cd "$KAT"

rm -rf lib test
mkdir -p assets/kroje
cp -r "$SKILL_DIR/assets/szablon-ekranu/lib" "$SKILL_DIR/assets/szablon-ekranu/test" .
cp "$KROJ" assets/kroje/Figtree.ttf
grep -rl 'APLIKACJA' lib test | xargs sed -i "s/APLIKACJA/$NAZWA/g"
find lib test -name '*.dart' -print0 | xargs -0 sed -i '/danaco-id-0940/d;/Danaco Holding Group/d'

python3 -I - "$NAZWA" <<'PY'
import re, sys
p = open('pubspec.yaml', encoding='utf-8').read()
blok = ("flutter:\n  uses-material-design: true\n  fonts:\n    - family: Figtree\n"
        "      fonts:\n        - asset: assets/kroje/Figtree.ttf\n")
p = re.sub(r"flutter:\n  uses-material-design: true\n", blok, p, count=1)
open('pubspec.yaml', 'w', encoding='utf-8').write(p)
PY
nice -n 10 flutter --no-version-check pub get --offline >/dev/null
echo "gotowe: $KAT (pakiet $NAZWA)"
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flutter` · danaco-id-0940 · plik `scripts/szkielet-ekranu.sh`
