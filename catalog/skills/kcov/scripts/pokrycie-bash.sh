#!/usr/bin/env bash
# skill: kcov
# danaco-id: danaco-id-1031
# program: kcov
# plik: scripts/pokrycie-bash.sh
# Pokrycie linii skryptu powłoki (kcov) z WIELU wywołań, scalone, z listą niepokrytych linii.
# Każdy zestaw argumentów oddziel `--`. Przykład:
#   pokrycie-bash.sh ./skrypt.sh -- dodaj -- odejmij 5 2 -- nieznany
# Wynik: pokrycie scalone tylko dla wskazanego skryptu (czytany jest wpis pliku z coverage.json,
# nie pole całości, bo przy innych plikach w raporcie liczba całości je dolicza) + niepokryte linie.
# Opcje środowiska: PROG=80 (próg %, kod wyjścia 1 poniżej), WYNIK=katalog (domyślnie wyniki/kcov).
set -uo pipefail
SKRYPT="$(realpath "${1:?podaj skrypt}")"; shift
[ "${1:-}" = "--" ] && shift
WYNIK="${WYNIK:-wyniki/kcov}"; PROG="${PROG:-80}"
mkdir -p "$WYNIK/przebiegi"; i=0; ARGS=()
uruchom() {
  i=$((i+1))
  kcov --include-path="$SKRYPT" "$WYNIK/przebiegi/$i" "$SKRYPT" "${ARGS[@]}" > /dev/null 2>&1
  echo "przebieg $i: ${ARGS[*]:-(bez argumentów)} → kod $?"
  ARGS=()
}
for a in "$@"; do if [ "$a" = "--" ]; then uruchom; else ARGS+=("$a"); fi; done
uruchom
kcov --merge "$WYNIK/scalone" "$WYNIK"/przebiegi/* > /dev/null 2>&1
python3 - "$SKRYPT" "$WYNIK/scalone/kcov-merged" "$PROG" <<'PY'
import json, sys, xml.etree.ElementTree as ET
skrypt, kat, prog = sys.argv[1], sys.argv[2], float(sys.argv[3])
d = json.load(open(f"{kat}/coverage.json"))
wpis = next((f for f in d["files"] if f["file"] == skrypt), None)
if not wpis: print("BRAK wpisu dla", skrypt); sys.exit(3)
proc = float(wpis["percent_covered"])
print(f"POKRYCIE {skrypt}: {proc:.2f}% ({wpis['covered_lines']}/{wpis['total_lines']} linii) próg={prog:.0f}%")
zrodlo = open(skrypt, encoding="utf-8", errors="replace").read().splitlines()
for cls in ET.parse(f"{kat}/cobertura.xml").iter("class"):
    if not skrypt.endswith(cls.get("filename", "@@")): continue
    for l in cls.iter("line"):
        if l.get("hits") == "0":
            n = int(l.get("number")); print(f"  niepokryta {n}: {zrodlo[n-1].strip()}")
sys.exit(0 if proc >= prog else 1)
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kcov` · danaco-id-1031 · plik `scripts/pokrycie-bash.sh`
