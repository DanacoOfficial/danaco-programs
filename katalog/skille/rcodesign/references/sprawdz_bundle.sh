#!/bin/bash
# Kontrola podpisu bundla .app na Linuksie (uzupelnia `rcodesign verify`, ktore przyjmuje tylko Mach-O
# i nie sprawdza Info.plist). Uzycie: sprawdz_bundle.sh Aplikacja.app
# Sprawdza: kazdy plik Mach-O w bundlu (rcodesign verify), skrot Info.plist vs slot "Info (1)",
# obecnosc _CodeSignature/CodeResources, flagi (RUNTIME), identyfikator, Team ID, znacznik czasu.
# Kod wyjscia: 0 - bez problemow, 1 - problemy.
set -uo pipefail
app=${1:?uzycie: sprawdz_bundle.sh Aplikacja.app}
bledy=0
glowny="$app/Contents/MacOS/$(/usr/bin/grep -A1 '<key>CFBundleExecutable</key>' "$app/Contents/Info.plist" | sed -n 's:.*<string>\([^<]*\)</string>.*:\1:p' | head -1)"
[ -f "$app/Contents/_CodeSignature/CodeResources" ] || { echo "BLAD: brak _CodeSignature/CodeResources (zasoby niepodpisane)"; bledy=1; }
while IFS= read -r -d '' f; do
  if file -b "$f" | /usr/bin/grep -q '^Mach-O'; then
    if rcodesign verify "$f" >/dev/null 2>&1; then echo "OK    $f"; else echo "BLAD  $f"; rcodesign verify "$f" 2>&1 | /usr/bin/grep -v '^(' | sed 's/^/      /'; bledy=1; fi
  fi
done < <(find "$app" -type f -print0)
info=$(rcodesign print-signature-info "$glowny" 2>/dev/null | /usr/bin/grep -m1 "Info (1)" | /usr/bin/grep -oE '[0-9a-f]{64}')
akt=$(sha256sum "$app/Contents/Info.plist" | cut -c1-64)
if [ -z "$info" ]; then echo "BLAD: glowny plik bez skrotu Info.plist w podpisie"; bledy=1
elif [ "$info" != "$akt" ]; then echo "BLAD: Info.plist zmieniony po podpisaniu"; bledy=1
else echo "OK    Info.plist zgodny z podpisem"; fi
rcodesign print-signature-info "$glowny" 2>/dev/null | /usr/bin/grep -E "^ +flags: Code|^ +identifier:|apple_team_id|signing_time" | sort -u | sed 's/^ */      /'
exit $bledy
