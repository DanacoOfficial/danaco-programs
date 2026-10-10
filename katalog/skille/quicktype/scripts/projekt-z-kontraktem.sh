#!/bin/bash
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/projekt-z-kontraktem.sh
# Tworzy repozytorium z gotowym potokiem kontraktu: próbki, poprawki, kopie skryptów, hak lefthook,
# reguły ast-grep i pierwszy zatwierdzony wynik generatora. Do prób haka i do wzoru układu projektu.
# Użycie: projekt-z-kontraktem.sh KATALOG
set -euo pipefail
skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
paczka=$(dirname "$skrypty")
katalog=${1:?podaj katalog}
mkdir -p "$katalog/kontrakt" "$katalog/narzedzia"
cd "$katalog"
python3 -I "$skrypty/generuj-probki.py" kontrakt/probki -n 12 > /dev/null
cp "$paczka/assets/poprawki-faktura.json" kontrakt/poprawki.json
cp "$skrypty/zbuduj-typy.sh" "$skrypty/dopracuj-schemat.py" "$skrypty/roznica-schematow.py" narzedzia/
cp "$paczka/assets/lefthook.yml" .
cp -r "$paczka/assets/ast-grep" .ast-grep
git init -q .
git config user.email kontrakt@przyklad.invalid
git config user.name kontrakt
bash narzedzia/zbuduj-typy.sh -p kontrakt/probki -t Faktura -o src/wygenerowane -d kontrakt/poprawki.json -l ts > /dev/null
lefthook install > /dev/null
echo "projekt w $katalog: hak zainstalowany, wynik generatora w src/wygenerowane"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/projekt-z-kontraktem.sh`
