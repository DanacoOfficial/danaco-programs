#!/usr/bin/env bash
# skill: docker
# danaco-id: danaco-id-1211
# program: docker
# plik: scripts/pomiar-obrazu.sh
# Buduje obraz i podaje trzy liczby: rozmiar, czas budowy, podatności (trivy) — wiersz TSV do porównania przed i po.
# Rozmiar: na dysku (docker image ls) oraz pobierany z rejestru (docker save, warstwy skompresowane przez magazyn containerd).
# Użycie: pomiar-obrazu.sh KONTEKST DOCKERFILE OBRAZ [--bez-pamieci]
#   OBRAZ musi mieć prefiks k4- albo inny własny prefiks próby; skrypt nie usuwa obrazu.
set -euo pipefail
export LC_ALL=C

if [ "$#" -lt 3 ]; then
  echo "użycie: pomiar-obrazu.sh KONTEKST DOCKERFILE OBRAZ [--bez-pamieci]" >&2
  exit 2
fi
kontekst=$1
plik=$2
obraz=$3
opcje=()
[ "${4:-}" = "--bez-pamieci" ] && opcje+=(--no-cache)

poczatek=$(date +%s.%N)
docker build -q "${opcje[@]}" -t "$obraz" -f "$plik" "$kontekst" > /dev/null 2>&1
czas=$(echo "$(date +%s.%N) - $poczatek" | bc)

na_dysku=$(docker image ls "$obraz" --format '{{.Size}}')
pobranie=$(docker save "$obraz" | wc -c)
raport=$(mktemp)
trap 'rm -f "$raport"' EXIT
trivy image -q --scanners vuln --cache-backend memory -f json --output "$raport" "$obraz"
razem=$(jq '[.Results[]?.Vulnerabilities[]?] | length' "$raport")
naprawialne=$(jq '[.Results[]?.Vulnerabilities[]? | select((.FixedVersion // "") != "") | select(.Severity == "HIGH" or .Severity == "CRITICAL")] | length' "$raport")

printf 'obraz\tna_dysku\tpobranie_mb\tczas_budowy_s\tpodatnosci_razem\thigh_critical_z_poprawka\n'
printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$obraz" "$na_dysku" "$((pobranie / 1000000))" "$(printf '%.1f' "$czas")" "$razem" "$naprawialne"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `docker` · danaco-id-1211 · plik `scripts/pomiar-obrazu.sh`
