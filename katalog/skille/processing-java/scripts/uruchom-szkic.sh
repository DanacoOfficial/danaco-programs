#!/usr/bin/env bash
# skill: processing-java
# danaco-id: danaco-id-0594
# program: processing-java
# plik: scripts/uruchom-szkic.sh
# Uruchamia pojedynczy plik .pde o dowolnej nazwie: buduje katalog szkicu o nazwie zgodnej z Javą
# (myślnik i inne znaki zamienione na _), dołącza obok leżący katalog data/, uruchamia szkic
# i przenosi wszystko, co szkic zapisał, do katalogu wyników.
# Użycie: uruchom-szkic.sh plik.pde katalog_wynikow [argumenty szkicu...]
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: $0 plik.pde katalog_wynikow [argumenty...]" >&2; exit 2; }
pde=$(realpath "$1"); wyniki=$2; shift 2
nazwa=$(basename "$pde" .pde | sed 's/[^A-Za-z0-9_]/_/g; s/^\([0-9]\)/s\1/')
rob=$(mktemp -d)
trap 'rm -rf "$rob"' EXIT
mkdir -p "$rob/$nazwa" "$wyniki"
cp "$pde" "$rob/$nazwa/$nazwa.pde"
[ -d "$(dirname "$pde")/data" ] && cp -r "$(dirname "$pde")/data" "$rob/$nazwa/"
kod=0
processing-java --sketch="$rob/$nazwa" --force --run "$@" > "$rob/log.txt" 2>&1 || kod=$?
grep -v -E 'java\.util\.prefs|^WARNING: |^[A-Z][a-z]{2} [0-9]{1,2}, [0-9]{4} ' "$rob/log.txt" || true
if [ "$kod" -ne 0 ]; then echo "szkic zakończony kodem $kod" >&2; exit "$kod"; fi
find "$rob/$nazwa" -mindepth 1 -maxdepth 1 ! -name "$nazwa.pde" ! -name data -exec mv -t "$wyniki" {} +
echo "wyniki w: $wyniki"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `processing-java` · danaco-id-0594 · plik `scripts/uruchom-szkic.sh`
