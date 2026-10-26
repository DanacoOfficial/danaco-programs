#!/bin/bash
# skill: mozjpeg-cjpeg · danaco-id: danaco-id-0978 · program: mozjpeg-cjpeg · plik: scripts/dobierz-jakosc.sh
# Najniższa jakość mozjpeg-cjpeg, przy której ssimulacra2 względem wzorca osiąga próg.
# Użycie: dobierz-jakosc.sh WZORZEC.png PROG WYNIK.jpg [MIN] [MAX]
# Wyszukiwanie binarne po -quality (domyślnie 40..95); wypisuje "jakosc=N rozmiar=B ssimulacra2=S".
# Kod 2: próg nieosiągalny nawet przy MAX (wtedy WYNIK.jpg nie powstaje).
set -euo pipefail
wzorzec=$1 prog=$2 wynik=$3 lo=${4:-40} hi=${5:-95}
tmp=$(mktemp -d "${TMPDIR:-/tmp}/dobierz.XXXXXX")
trap 'rm -r "$tmp"' EXIT
ocena() {
  mozjpeg-cjpeg -quality "$1" -outfile "$tmp/q$1.jpg" "$wzorzec"
  ssimulacra2 "$wzorzec" "$tmp/q$1.jpg"
}
spelnia() { awk -v s="$1" -v p="$prog" 'BEGIN{exit !(s+0 >= p+0)}'; }
s=$(ocena "$hi")
if ! spelnia "$s"; then
  echo "prog $prog nieosiagalny: jakosc=$hi ssimulacra2=$s" >&2
  exit 2
fi
najlepsza=$hi wynik_s=$s
while [ "$lo" -lt "$najlepsza" ]; do
  q=$(( (lo + najlepsza) / 2 ))
  s=$(ocena "$q")
  if spelnia "$s"; then najlepsza=$q wynik_s=$s; else lo=$((q + 1)); fi
done
cp "$tmp/q$najlepsza.jpg" "$wynik"
echo "jakosc=$najlepsza rozmiar=$(stat -c%s "$wynik") ssimulacra2=$wynik_s"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mozjpeg-cjpeg` · danaco-id-0978 · plik `scripts/dobierz-jakosc.sh`
