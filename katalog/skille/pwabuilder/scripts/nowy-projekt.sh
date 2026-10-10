#!/usr/bin/env bash
# skill: pwabuilder
# danaco-id: danaco-id-1099
# program: pwabuilder
# plik: scripts/nowy-projekt.sh
# Zakłada projekt PWA z szablonu default, sprawdza, że powstał (pwabuilder create kończy się kodem 0 także przy błędzie), naprawia podatności zależności i buduje.
# Użycie: nowy-projekt.sh NAZWA   (w bieżącym katalogu powstaje NAZWA/; nazwa: litery, cyfry, - i _; katalog nie może istnieć)
# Wymaga sieci (GitHub, npm). Czas ok. 20-60 s. Szablon basic pomijamy: używa Vite 2, TypeScript 4 i Lit 2.
set -euo pipefail
nazwa=${1:?podaj nazwę projektu}
if [[ ! "$nazwa" =~ ^[A-Za-z0-9_-]+$ ]]; then
  echo "nazwa projektu może mieć tylko litery, cyfry, - i _ (pwabuilder przy innej nazwie nie robi nic i kończy się kodem 0)" >&2
  exit 2
fi
if [ -e "$nazwa" ]; then
  echo "katalog $nazwa już istnieje (pwabuilder nic wtedy nie robi i kończy się kodem 0)" >&2
  exit 2
fi
nice -n 10 timeout 600 pwabuilder create "$nazwa" -t default > "$nazwa.create.log" 2>&1 || true
if [ ! -f "$nazwa/package.json" ]; then
  echo "projekt nie powstał, dziennik: $nazwa.create.log" >&2
  exit 1
fi
rm -f "$nazwa.create.log"
cd "$nazwa"
npm audit fix --no-fund > ../"$nazwa".audit.log 2>&1 || true
rm -f ../"$nazwa".audit.log
nice -n 10 timeout 600 pwabuilder build > build.log 2>&1 || { echo "budowa nie powiodła się, dziennik: $PWD/build.log" >&2; exit 1; }
rm -f build.log
echo "projekt $nazwa gotowy: dist/ z manifest.json i sw.js; podatności: $(npm audit 2>&1 | grep -c 'Severity:')"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwabuilder` · danaco-id-1099 · plik `scripts/nowy-projekt.sh`
