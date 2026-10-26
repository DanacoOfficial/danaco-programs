#!/usr/bin/env bash
# skill: xfreerdp3
# danaco-id: danaco-id-0371
# program: xfreerdp3
# plik: scripts/rdp-logowanie.sh
# Sprawdza logowanie RDP bez otwierania sesji (+auth-only) i bez hasła w argumentach procesu.
# Użycie: RDP_HASLO=... rdp-logowanie.sh HOST[:PORT] UŻYTKOWNIK [DOMENA] [LIMIT_MS]
#         albo RDP_HASLO_PLIK=plik (prawa 600) zamiast RDP_HASLO.
# Argumenty trafiają do xfreerdp3 przez stdin (/args-from:stdin), więc hasła nie widać w ps.
# Kod wyjścia jak xfreerdp3; wiersz „wynik:” tłumaczy kody zaobserwowane na tym serwerze.
set -uo pipefail
host="${1:?podaj HOST[:PORT]}"
uzytkownik="${2:?podaj użytkownika}"
domena="${3:-}"
limit="${4:-5000}"
if [ -n "${RDP_HASLO_PLIK:-}" ]; then haslo=$(< "$RDP_HASLO_PLIK"); else haslo="${RDP_HASLO:?ustaw RDP_HASLO albo RDP_HASLO_PLIK}"; fi
{
  printf '/v:%s\n/u:%s\n/p:%s\n' "$host" "$uzytkownik" "$haslo"
  [ -n "$domena" ] && printf '/d:%s\n' "$domena"
  printf '/cert:%s\n+auth-only\n/timeout:%s\n/log-level:ERROR\n' "${RDP_CERT:-tofu}" "$limit"
} | xfreerdp3 /args-from:stdin > "${RDP_DZIENNIK:-/dev/null}" 2>&1
kod=$?
case $kod in
  0) opis="logowanie poprawne" ;;
  141) opis="brak połączenia TCP: zły adres lub port, zapora, serwer wyłączony" ;;
  133) opis="port odpowiada, ale uzgodnienie zabezpieczeń RDP nie wyszło (to nie RDP albo niezgodne /sec)" ;;
  136) opis="błąd przed połączeniem (brak hasła albo ekranu)" ;;
  *) opis="inny błąd — szczegóły w dzienniku (RDP_DZIENNIK=plik)" ;;
esac
echo "wynik: kod=$kod — $opis"
exit "$kod"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `xfreerdp3` · danaco-id-0371 · plik `scripts/rdp-logowanie.sh`
