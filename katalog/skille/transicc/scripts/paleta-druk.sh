#!/bin/bash
# skill: transicc
# danaco-id: danaco-id-0618
# program: transicc
# plik: scripts/paleta-druk.sh
# Kontrola palety RGB (hex) przed drukiem CMYK: wartości CMYK, suma farb (TAC),
# ΔE2000 po podróży sRGB -> CMYK -> Lab względem oryginału i werdykt.
# Użycie: paleta-druk.sh PROFIL.icc '#4B3BFF' '#FF6A00' ...   [TAC_MAX=330 INTENCJA=1]
# Sprawdzone 01.10.2026 na danaco-nexus (transicc 5.1 / LittleCMS 2.17, python-kolor z colour 0.4.7).
set -euo pipefail
profil="$1"; shift
tac_max="${TAC_MAX:-330}"; t="${INTENCJA:-1}"
[ -r "$profil" ] || { echo "brak profilu: $profil" >&2; exit 2; }
# L* najciemniejszej czerni, jaką da ten profil (czerń z papieru i farby):
kblack=$(echo "0 0 0" | transicc -n -i'*sRGB' -o"$profil" -t1 -b 2>/dev/null)
lblack=$(echo "$kblack" | transicc -n -i"$profil" -o'*Lab' -t1 2>/dev/null | awk '{print $1}')
echo "# najciemniejsza czern profilu: L*=$lblack (CMYK $kblack)" >&2
printf 'kolor\tC\tM\tY\tK\tTAC\tdE00\twerdykt\n'
for hex in "$@"; do
  h="${hex#\#}"
  rgb="$((16#${h:0:2})) $((16#${h:2:2})) $((16#${h:4:2}))"
  lab0=$(echo "$rgb" | transicc -n -i'*sRGB' -o'*Lab' -t"$t" 2>/dev/null)
  cmyk=$(echo "$rgb" | transicc -n -i'*sRGB' -o"$profil" -t"$t" -b 2>/dev/null)
  lab1=$(echo "$cmyk" | transicc -n -i"$profil" -o'*Lab' -t1 2>/dev/null)
  python-kolor - "$hex" "$lab0" "$cmyk" "$lab1" "$tac_max" "$lblack" <<'PY'
import sys, numpy as np, colour
hexv, lab0, cmyk, lab1, tac_max, lblack = sys.argv[1:]
a = np.array(lab0.split(), float); b = np.array(lab1.split(), float)
c = [float(x) for x in cmyk.split()]
tac = sum(c); de = float(colour.delta_E(a, b, method='CIE 2000'))
if tac > float(tac_max): w = 'ZA DUZO FARBY'
elif de <= 2: w = 'ok'
elif a[0] < float(lblack) + 3 and abs(a[1]) < 6 and abs(a[2]) < 6: w = 'czern - najciemniej, jak sie da'
elif de <= 5: w = 'widoczna roznica - proof'
else: w = 'poza gamutem - kolor dodatkowy/Pantone'
print(hexv, *(f'{x:.0f}' for x in c), f'{tac:.0f}', f'{de:.1f}', w, sep='\t')
PY
done

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `transicc` · danaco-id-0618 · plik `scripts/paleta-druk.sh`
