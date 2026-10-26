#!/usr/bin/env bash
# skill: docker
# danaco-id: danaco-id-1211
# program: docker
# plik: scripts/kontrola-obrazu.sh
# Kontrola przed wdrożeniem: hadolint, trivy config, a przy podanym obrazie także użytkownik, kontrola zdrowia
# i podatności HIGH/CRITICAL z poprawką. Kod 0 = kontrola zielona, 1 = są uwagi, 2 = błąd użycia.
# Użycie: kontrola-obrazu.sh DOCKERFILE [OBRAZ]
set -uo pipefail

if [ "$#" -lt 1 ] || [ ! -f "$1" ]; then
  echo "użycie: kontrola-obrazu.sh DOCKERFILE [OBRAZ]" >&2
  exit 2
fi
plik=$1
obraz=${2:-}
uwagi=0

if hadolint --no-color "$plik"; then
  echo "hadolint: czysto"
else
  uwagi=$((uwagi + 1))
fi

katalog=$(mktemp -d)
trap 'rm -rf "$katalog"' EXIT
cp "$plik" "$katalog/Dockerfile"
konfiguracja=$(trivy config -q -f json "$katalog" | jq '[.Results[]?.Misconfigurations[]? | select(.Severity == "HIGH" or .Severity == "CRITICAL")] | length')
echo "trivy config HIGH/CRITICAL: $konfiguracja"
[ "$konfiguracja" -gt 0 ] && uwagi=$((uwagi + 1))

if [ -n "$obraz" ]; then
  uzytkownik=$(docker image inspect "$obraz" --format '{{.Config.User}}')
  case "$uzytkownik" in
    ""|0|root) echo "użytkownik obrazu: root"; uwagi=$((uwagi + 1)) ;;
    *) echo "użytkownik obrazu: $uzytkownik" ;;
  esac
  zdrowie=$(docker image inspect "$obraz" --format '{{if .Config.Healthcheck}}jest{{else}}brak{{end}}')
  echo "kontrola zdrowia w obrazie: $zdrowie"
  naprawialne=$(trivy image -q --scanners vuln --cache-backend memory --ignore-unfixed --severity HIGH,CRITICAL -f json "$obraz" | jq '[.Results[]?.Vulnerabilities[]?] | length')
  echo "podatności HIGH/CRITICAL z poprawką: $naprawialne"
  [ "$naprawialne" -gt 0 ] && uwagi=$((uwagi + 1))
fi

echo "kontrola obrazu: uwag $uwagi"
[ "$uwagi" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `docker` · danaco-id-1211 · plik `scripts/kontrola-obrazu.sh`
