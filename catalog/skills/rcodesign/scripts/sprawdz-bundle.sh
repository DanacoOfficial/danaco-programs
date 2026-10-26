#!/usr/bin/env bash
# skill: rcodesign
# danaco-id: danaco-id-0944
# program: rcodesign
# plik: scripts/sprawdz-bundle.sh
# Kontrola podpisu pakietu .app na Linuksie: uzupełnia rcodesign verify, które przyjmuje tylko Mach-O
# i nie sprawdza Info.plist. Sprawdza każdy plik Mach-O, skrót Info.plist względem slotu Info (1)
# w podpisie, obecność CodeResources oraz drukuje flagi, identyfikator, Team ID i czas podpisu.
# Użycie: sprawdz-bundle.sh Aplikacja.app
# Kod wyjścia: 0 bez problemów, 1 wykryto problemy, 2 błąd użycia.
set -uo pipefail

if [ "$#" -ne 1 ] || [ ! -d "$1/Contents" ]; then
  echo "BŁĄD: podaj katalog pakietu .app (z podkatalogiem Contents)" >&2
  exit 2
fi

pakiet=$1
bledy=0
nazwa_pliku=$(grep -A1 '<key>CFBundleExecutable</key>' "$pakiet/Contents/Info.plist" | sed -n 's:.*<string>\([^<]*\)</string>.*:\1:p' | head -1)
glowny="$pakiet/Contents/MacOS/$nazwa_pliku"

if [ ! -f "$pakiet/Contents/_CodeSignature/CodeResources" ]; then
  echo "BLAD: brak _CodeSignature/CodeResources (zasoby niepodpisane)"
  bledy=1
fi

while IFS= read -r -d '' plik; do
  if file -b "$plik" | grep '^Mach-O' > /dev/null; then
    if rcodesign verify "$plik" > /dev/null 2>&1; then
      echo "OK    $plik"
    else
      echo "BLAD  $plik"
      rcodesign verify "$plik" 2>&1 | grep -v '^(' | sed 's/^/      /'
      bledy=1
    fi
  fi
done < <(find "$pakiet" -type f -print0)

informacje=$(rcodesign print-signature-info "$glowny" 2> /dev/null || true)
skrot_w_podpisie=$(printf '%s\n' "$informacje" | grep -m1 'Info (1)' | grep -oE '[0-9a-f]{64}' || true)
skrot_aktualny=$(sha256sum "$pakiet/Contents/Info.plist" | cut -c1-64)

if [ -z "$skrot_w_podpisie" ]; then
  echo "BLAD: główny plik bez skrótu Info.plist w podpisie"
  bledy=1
elif [ "$skrot_w_podpisie" != "$skrot_aktualny" ]; then
  echo "BLAD: Info.plist zmieniony po podpisaniu"
  bledy=1
else
  echo "OK    Info.plist zgodny z podpisem"
fi

printf '%s\n' "$informacje" | grep -E '^ +flags: Code|^ +identifier:|apple_team_id|signing_time' | sort -u | sed 's/^ */      /'
exit "$bledy"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rcodesign` · danaco-id-0944 · plik `scripts/sprawdz-bundle.sh`
