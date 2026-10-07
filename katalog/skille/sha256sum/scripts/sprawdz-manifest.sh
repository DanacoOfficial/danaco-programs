#!/usr/bin/env bash
# skill: sha256sum
# danaco-id: danaco-id-0338
# program: sha256sum
# plik: scripts/sprawdz-manifest.sh
# Sprawdza katalog względem manifestu SHA-256 i wypisuje tylko niezgodne pliki oraz podsumowanie.
# Użycie: sprawdz-manifest.sh KATALOG PLIK_MANIFESTU [--ignore-missing]
katalog="${1:?podaj katalog}"
manifest="${2:?podaj plik manifestu}"
dodatkowe=()
if [ "${3-}" = "--ignore-missing" ]; then
  dodatkowe=(--ignore-missing)
fi
[ -r "$manifest" ] || { echo "BŁĄD: nie można odczytać manifestu $manifest" >&2; exit 2; }
manifest_bezwzgledny="$(cd "$(dirname "$manifest")" && pwd)/$(basename "$manifest")"
if (cd "$katalog" && sha256sum -c --quiet "${dodatkowe[@]}" "$manifest_bezwzgledny"); then
  echo "wynik: wszystkie sumy zgodne"
else
  echo "wynik: są niezgodne lub brakujące pliki" >&2
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sha256sum` · danaco-id-0338 · plik `scripts/sprawdz-manifest.sh`
