#!/usr/bin/env bash
# skill: sha256sum
# danaco-id: danaco-id-0338
# program: sha256sum
# plik: scripts/porownaj-kopie.sh
# Porównuje zawartość dwóch katalogów przez sumy SHA-256 i wypisuje różnice w nazwach i w treści.
# Użycie: porownaj-kopie.sh ZRODLO KOPIA ; kod wyjścia 0 oznacza identyczną zawartość, 1 różnice
zrodlo="${1:?podaj katalog źródłowy}"
kopia="${2:?podaj katalog kopii}"
for katalog in "$zrodlo" "$kopia"; do
  [ -d "$katalog" ] || { echo "BŁĄD: $katalog nie jest katalogiem" >&2; exit 2; }
done
robocze="$(mktemp -d)"
trap 'rm -r "$robocze"' EXIT
(cd "$zrodlo" && find . -type f -print0 | sort -z | xargs -0 -r sha256sum --) > "$robocze/zrodlo.txt"
(cd "$kopia" && find . -type f -print0 | sort -z | xargs -0 -r sha256sum --) > "$robocze/kopia.txt"
if diff -u "$robocze/zrodlo.txt" "$robocze/kopia.txt" > "$robocze/roznice.txt"; then
  echo "kopia identyczna: $(wc -l < "$robocze/zrodlo.txt") plików"
else
  echo "kopia różni się od źródła:"
  grep -E '^[-+][0-9a-f]' "$robocze/roznice.txt"
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sha256sum` · danaco-id-0338 · plik `scripts/porownaj-kopie.sh`
