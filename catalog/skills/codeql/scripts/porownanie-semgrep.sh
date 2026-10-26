#!/usr/bin/env bash
# skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: scripts/porownanie-semgrep.sh
# Ten sam projekt przez CodeQL (security-extended) i semgrepa: czas, rozmiar baz, TP/FP/FN.
set -euo pipefail

[ $# -eq 2 ] || { echo "uzycie: porownanie-semgrep.sh KATALOG_PROBKI KATALOG_WYNIKOW" >&2; echo "probka: python/, javascript/, go/, java/{src,stub}/ jak assets/probka" >&2; exit 3; }
probka=$(cd "$1" && pwd)
mkdir -p "$2"
wyniki=$(cd "$2" && pwd)
skrypty=$(cd "$(dirname "$0")" && pwd)
semgrep_kontrola="$skrypty/../../semgrep/scripts/kontrola-sast.sh"
export GOTOOLCHAIN=local GOFLAGS=-mod=mod
export JAVA_HOME=/danaco-nexus/danaco-programs/code/java/jdk-21

czas() { date +%s.%N; }
sekundy() { awk -v a="$1" -v b="$2" 'BEGIN { printf "%.0f", b - a }'; }

polecenia=(
  "python|python|"
  "javascript|javascript|"
  "go|go|go build -buildvcs=false -o /dev/null ./..."
  "java|java|javac -d $wyniki/klasy -sourcepath stub:src src/pl/danaco/sklep/SklepServlet.java"
)

echo -e "jezyk\tbudowa\tanaliza\trozmiar_bazy"
suma=0
sarify=()
for wpis in "${polecenia[@]}"; do
  IFS='|' read -r jezyk katalog polecenie <<<"$wpis"
  baza="$wyniki/baza-$jezyk"
  p0=$(czas)
  opcje=(--language="$jezyk" --source-root="$probka/$katalog" --threads=4 --overwrite)
  [ -n "$polecenie" ] && opcje+=(--command="$polecenie")
  nice -n 10 codeql database create "$baza" "${opcje[@]}" >"$baza.log" 2>&1
  p1=$(czas)
  rozmiar=$(du -sm "$baza" | cut -f1)
  nice -n 10 codeql database analyze "$baza" "codeql/$jezyk-queries:codeql-suites/$jezyk-security-extended.qls" \
    --threads=4 --format=sarif-latest --output="$wyniki/$jezyk.sarif" >>"$baza.log" 2>&1
  p2=$(czas)
  sarify+=("$wyniki/$jezyk.sarif")
  echo -e "$jezyk\t$(sekundy "$p0" "$p1") s\t$(sekundy "$p1" "$p2") s\t$rozmiar MB"
  suma=$((suma + $(sekundy "$p0" "$p2")))
done
echo "CodeQL razem: ${suma} s"
echo "--- CodeQL (security-extended)"
python3 -I "$skrypty/pomiar-trafien.py" "$probka" "${sarify[@]}"

s0=$(czas)
nice -n 10 "$semgrep_kontrola" "$probka" --wyniki "$wyniki/semgrep" >"$wyniki/semgrep.txt" 2>&1 || true
s1=$(czas)
echo "Semgrep razem: $(sekundy "$s0" "$s1") s"
echo "--- Semgrep (zestawy dobrane przez kontrola-sast.sh, bez strojenia)"
python3 -I "$skrypty/pomiar-trafien.py" "$probka" "$wyniki/semgrep/semgrep.json"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `codeql` · danaco-id-0059 · plik `scripts/porownanie-semgrep.sh`
