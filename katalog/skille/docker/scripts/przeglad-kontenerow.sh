#!/usr/bin/env bash
# skill: docker
# danaco-id: danaco-id-1211
# program: docker
# plik: scripts/przeglad-kontenerow.sh
# Przegląd stanu wszystkich kontenerów hosta (tylko odczyt): stan, kod wyjścia, restarty, OOM, zdrowie.
# Użycie: przeglad-kontenerow.sh [--tylko-problemy]
set -euo pipefail

tylko_problemy=0
[ "${1:-}" = "--tylko-problemy" ] && tylko_problemy=1

if ! docker info --format '{{.ServerVersion}}' > /dev/null 2>&1; then
  echo "BŁĄD: brak dostępu do demona dockera (grupa docker albo sudo)" >&2
  exit 2
fi

identyfikatory=$(docker ps -aq)
if [ -z "$identyfikatory" ]; then
  echo "kontenery razem: 0"
  echo "kontrola zakończona: problemów 0"
  exit 0
fi

szablon='{{.Name}}|{{.State.Status}}|{{.State.ExitCode}}|{{.RestartCount}}|{{.State.OOMKilled}}|{{if .State.Health}}{{.State.Health.Status}}{{else}}-{{end}}|{{.HostConfig.RestartPolicy.Name}}|{{index .Config.Labels "com.docker.compose.project"}}'
razem=0
problemy=0
while IFS='|' read -r nazwa stan kod restarty oom zdrowie polityka projekt; do
  razem=$((razem + 1))
  uwagi=""
  [ "$stan" = "restarting" ] && uwagi="$uwagi pętla-restartów"
  [ "$stan" = "exited" ] && [ "$kod" != "0" ] && uwagi="$uwagi kod-wyjścia-$kod"
  [ "$oom" = "true" ] && uwagi="$uwagi zabity-przez-OOM"
  [ "$stan" = "running" ] && [ "$zdrowie" = "unhealthy" ] && uwagi="$uwagi niezdrowy"
  [ "$restarty" != "0" ] && uwagi="$uwagi restartów-$restarty"
  [ "$stan" = "dead" ] && uwagi="$uwagi martwy"
  [ -n "$uwagi" ] && problemy=$((problemy + 1))
  if [ "$tylko_problemy" -eq 0 ] || [ -n "$uwagi" ]; then
    printf '%-45s %-10s zdrowie=%-9s polityka=%-14s projekt=%s%s\n' \
      "${nazwa#/}" "$stan" "$zdrowie" "$polityka" "${projekt:--}" "${uwagi:+ UWAGA:$uwagi}"
  fi
done < <(docker inspect --format "$szablon" $identyfikatory)

echo "kontenery razem: $razem"
echo "kontrola zakończona: problemów $problemy"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `docker` · danaco-id-1211 · plik `scripts/przeglad-kontenerow.sh`
