#!/usr/bin/env bash
# skill: ast-grep | danaco-id: danaco-id-0631 | program: ast-grep | plik: scripts/refaktor-bezpieczny.sh
# Bezpieczny codemod ast-grep w repozytorium git: liczba trafień -> podgląd -> zapis (powtarzany do
# ustalenia, bo zagnieżdżone trafienia wychodzą w kolejnych przebiegach) -> formater -> kontrola ->
# przy porażce kontroli cofnięcie WYŁĄCZNIE zmienionych plików.
# Użycie: refaktor-bezpieczny.sh -l JĘZYK -p 'WZORZEC' -r 'ZAMIENNIK' [opcje] [ŚCIEŻKA=.]
#    albo: refaktor-bezpieczny.sh -c sgconfig.yml --filter REGEX [opcje] [ŚCIEŻKA]   (reguły z polem fix)
#    albo: refaktor-bezpieczny.sh --regula plik.yml [opcje] [ŚCIEŻKA]
#   -F 'polecenie'  formater uruchamiany po zapisie; lista zmienionych plików w zmiennej FILES (po jednym w wierszu)
#   -s 'polecenie'  kontrola po zapisie i formatowaniu, np. "go build ./... && go test ./..."
#   MAKS=200        powyżej tylu trafień zatrzymanie (kod 3); PRZEBIEGI=5 limit przebiegów zapisu
# Kody wyjścia: 0 sukces, 1 brak trafień, 2 brak repozytorium lub brudne drzewo, 3 za dużo trafień, 4 kontrola nieudana.
set -uo pipefail
L=""; P=""; R=""; S=""; F=""; REG=""; CFG=""; FIL=""
while [ $# -gt 0 ]; do case $1 in
  -l) L=$2; shift 2;; -p) P=$2; shift 2;; -r) R=$2; shift 2;; -s) S=$2; shift 2;; -F) F=$2; shift 2;;
  --regula) REG=$2; shift 2;; -c) CFG=$2; shift 2;; --filter) FIL=$2; shift 2;; *) break;; esac; done
CEL=${1:-.}
git -C "$CEL" rev-parse --git-dir >/dev/null 2>&1 || { echo "BŁĄD: $CEL nie jest w repozytorium git (brak możliwości cofnięcia)"; exit 2; }
git -C "$CEL" diff --quiet || { echo "BŁĄD: niezatwierdzone zmiany - zatwierdź lub schowaj je przed codemodem"; exit 2; }
if [ -n "$REG" ]; then szukaj=(ast-grep scan -r "$REG")
elif [ -n "$CFG" ]; then szukaj=(ast-grep scan -c "$CFG" --filter "${FIL:-.}")
else szukaj=(ast-grep run -l "$L" -p "$P" -r "$R"); fi
TMP=$(mktemp -d "${TMPDIR:-/tmp}/codemod.XXXXXX"); trap 'rm -rf "$TMP"' EXIT
"${szukaj[@]}" --json=stream "$CEL" > "$TMP/trafienia.json" 2>/dev/null
n=$(wc -l < "$TMP/trafienia.json")
pliki=$(python3 -I -c "import json,sys; print(len({json.loads(w)['file'] for w in open(sys.argv[1])}))" "$TMP/trafienia.json")
echo "trafienia: $n w $pliki plikach"
[ "$n" -eq 0 ] && { echo "nic do zmiany - sprawdź wzorzec (--debug-query=ast)"; exit 1; }
[ "$n" -gt "${MAKS:-200}" ] && { echo "STOP: więcej niż ${MAKS:-200} trafień - podziel zmianę (--globs) albo ustaw MAKS"; exit 3; }
echo "--- podgląd (pierwsze 3 trafienia) ---"
python3 -I - "$TMP/trafienia.json" <<'PY'
import json, sys
for i, w in enumerate(open(sys.argv[1])):
    if i == 3:
        break
    d = json.loads(w)
    print(f"{d['file']}:{d['range']['start']['line'] + 1}: {d['lines'].strip()[:90]}")
    if d.get("replacement") is not None:
        print(f"   -> {d['replacement'][:90]}")
PY
start=$(date +%s.%N)
for ((i = 1; i <= ${PRZEBIEGI:-5}; i++)); do
  "${szukaj[@]}" -U "$CEL" > "$TMP/zapis.log" 2>&1
  pozostalo=$("${szukaj[@]}" --json=stream "$CEL" 2>/dev/null | wc -l)
  echo "przebieg $i: $(grep -o 'Applied [0-9]* changes' "$TMP/zapis.log" || echo 'bez zmian'), pozostało trafień: $pozostalo"
  [ "$pozostalo" -eq 0 ] && break
done
czas=$(python3 -c "import sys; print(round($(date +%s.%N) - float(sys.argv[1]), 2))" "$start")
glowny=$(git -C "$CEL" rev-parse --show-toplevel)
zmienione=$(git -C "$CEL" diff --name-only)
echo "zapisano: $(printf '%s\n' "$zmienione" | grep -c .) plików, $(git -C "$CEL" diff --shortstat), czas $czas s"
cofnij() { (cd "$glowny" && printf '%s\n' "$zmienione" | xargs git checkout --); }
if [ -n "$F" ]; then
  (cd "$glowny" && FILES="$zmienione" bash -c "$F") > "$TMP/formater.log" 2>&1 || { echo "FORMATER NIEUDANY - cofam"; tail -5 "$TMP/formater.log"; cofnij; exit 4; }
fi
if [ -n "$S" ]; then
  if (cd "$CEL" && bash -c "$S") > "$TMP/kontrola.log" 2>&1; then echo "SPRAWDZENIE OK: $S"
  else
    echo "SPRAWDZENIE NIEUDANE - cofam zmienione pliki"
    tail -5 "$TMP/kontrola.log" | sed 's/^/   /'
    cofnij; exit 4
  fi
fi
echo "dalej: git diff, przegląd, jeden commit na transformację z poleceniem ast-grep w opisie"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ast-grep` · danaco-id-0631 · plik `scripts/refaktor-bezpieczny.sh`
