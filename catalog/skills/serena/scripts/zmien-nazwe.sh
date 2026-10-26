#!/usr/bin/env bash
# skill: serena
# danaco-id: danaco-id-0876
# program: serena
# plik: scripts/zmien-nazwe.sh
# Zmiana nazwy symbolu w całym projekcie przez serwer języka (Serena rename_symbol) z kontrolą:
# czyste drzewo git → rename → diagnostyka zmienionych plików → pozostałe wystąpienia TEKSTOWE
# starej nazwy (komentarze, napisy, dokumentacja – LSP ich nie zmienia) → testy → cofnięcie przy porażce.
# Użycie: zmien-nazwe.sh PROJEKT PLIK_WZGLĘDNY NAZWA_ŚCIEŻKA NOWA_NAZWA ["polecenie testów"]
#   NAZWA_ŚCIEŻKA: np. brutto, Koszyk/suma (metoda), STAWKA_VAT
set -uo pipefail
PR=${1:?projekt}; PL=${2:?plik}; NP=${3:?symbol}; NOWA=${4:?nowa nazwa}; TEST=${5:-}
TU=$(dirname "$(readlink -f "$0")"); cd "$PR" || exit 2
git diff --quiet && git diff --cached --quiet || { echo "BŁĄD: niezatwierdzone zmiany – commit/stash przed zmianą nazwy"; exit 2; }
STARA=${NP##*/}
[ -d .serena ] || serena project create --index --log-level WARNING . < /dev/null >/dev/null 2>&1
wyn=$(python3 "$TU/serena-cli.py" . rename_symbol "{\"name_path\": \"$NP\", \"relative_path\": \"$PL\", \"new_name\": \"$NOWA\"}")
echo "$wyn" | python3 -c 'import json,sys; print("serena:", json.loads(sys.stdin.read())["wynik"])'
zm=$(git diff --name-only); [ -z "$zm" ] && { echo "nic nie zmieniono – sprawdź name_path (get_symbols_overview)"; exit 1; }
echo "zmienione pliki: $(echo "$zm" | tr '\n' ' ')"; git diff --stat | tail -1
# diagnostyka każdego zmienionego pliku kodu
arg=(); for f in $zm; do arg+=(get_diagnostics_for_file "{\"relative_path\": \"$f\"}"); done
python3 "$TU/serena-cli.py" . "${arg[@]}" | python3 -c '
import json, sys
zle = 0
for w in sys.stdin:
    d = json.loads(w)["wynik"]
    if d and d != {} and "blad" not in (d if isinstance(d, dict) else {}):
        zle += 1; print("DIAGNOSTYKA:", json.dumps(d, ensure_ascii=False)[:300])
print("diagnostyka: bez błędów" if not zle else f"diagnostyka: {zle} plików z uwagami")'
# wystąpienia tekstowe starej nazwy, których LSP nie dotyka
rg -n --no-heading -w "$STARA" -g '!.serena' . | head -10 | sed 's/^/  tekst: /'
ile=$(rg -c -w "$STARA" -g '!.serena' . 2>/dev/null | awk -F: '{s+=$2} END{print s+0}')
echo "pozostałe wystąpienia tekstowe „$STARA”: $ile – komentarze, napisy, dokumentacja ALBO inne symbole o tej samej nazwie (te mają zostać); przejrzyj"
if [ -n "$TEST" ]; then
  if bash -c "$TEST" > "${TMPDIR:-/tmp}/zmien-nazwe.$$.log" 2>&1; then echo "TESTY OK: $TEST"
  else echo "TESTY NIEUDANE – cofam ($(tail -1 "${TMPDIR:-/tmp}/zmien-nazwe.$$.log"))"; echo "$zm" | xargs git checkout --; exit 4; fi
fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `serena` · danaco-id-0876 · plik `scripts/zmien-nazwe.sh`
