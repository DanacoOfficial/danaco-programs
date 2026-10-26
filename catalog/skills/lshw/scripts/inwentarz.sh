#!/usr/bin/env bash
# skill: lshw
# danaco-id: danaco-id-1213
# program: lshw
# plik: scripts/inwentarz.sh
# Zwięzły inwentarz sprzętu serwera: płyta i BIOS, procesor, pamięć (z modułami, gdy uruchomiony przez
# root), kontrolery dysków, dyski, karty sieciowe i grafika. Źródła: lshw -json, /sys/class/dmi/id, lsblk.
# Użycie: inwentarz.sh [--bez-numerow] ; --bez-numerow usuwa numery seryjne (lshw -sanitize)
set -euo pipefail
opcje=(-json -quiet)
[ "${1:-}" = "--bez-numerow" ] && opcje+=(-sanitize)
dmi() { cat "/sys/class/dmi/id/$1" 2>/dev/null | sed 's/ *$//' || true; }
drzewo="$(lshw "${opcje[@]}" 2>/dev/null)"
[ -n "$drzewo" ] || { echo "BŁĄD: lshw nie zwrócił danych" >&2; exit 2; }
echo "host: $(hostname)"
[ "$(id -u)" -eq 0 ] || echo "uwaga: bez roota dane niepełne (brak modułów pamięci, płyty z lshw)"
echo "płyta: $(dmi board_vendor) $(dmi board_name)"
echo "bios: $(dmi bios_vendor) $(dmi bios_version) z $(dmi bios_date)"
printf '%s\n' "$drzewo" | jq -r '
  def gib: . / 1073741824 | . * 10 | round / 10 | tostring + " GiB";
  [.. | objects | select(.class? != null)] as $w
  | ($w[] | select(.class == "processor" and .product != null)
      | "procesor: \(.product)\(if .configuration.cores then " (rdzenie \(.configuration.cores), wątki \(.configuration.threads))" else "" end)"),
    ($w[] | select(.class == "memory" and .id == "memory") | "pamięć: \(.size | gib) (\(.description))"),
    ($w[] | select(.class == "memory" and (.id | startswith("bank")) and .size != null)
      | "  moduł \(.slot // .id): \(.size | gib) \(.vendor // "") \(.product // "")"),
    ($w[] | select(.class == "storage") | "kontroler: \(.product // .description) [\(.configuration.driver // "-")]\(if .logicalname then " " + (.logicalname | tostring) else "" end)"),
    ($w[] | select(.class == "network")
      | "sieć: \(.logicalname // "-") \(.product // .description) [\(.configuration.driver // "-")] łącze=\(.configuration.link // "?")\(if .size then " \(.size / 1000000) Mb/s" else "" end)"),
    ($w[] | select(.class == "display") | "grafika: \(.product // .description) [\(.configuration.driver // "-")]")'
lsblk -d -b -n -o NAME,SIZE,MODEL -e 7 | awk '{ n = $1; s = $2; $1 = $2 = ""; printf "dysk: /dev/%s %.1f GB%s\n", n, s / 1e9, $0 }'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lshw` · danaco-id-1213 · plik `scripts/inwentarz.sh`
