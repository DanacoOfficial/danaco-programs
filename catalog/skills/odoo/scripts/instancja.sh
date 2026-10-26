#!/usr/bin/env bash
# skill: odoo
# danaco-id: danaco-id-1094
# program: odoo
# plik: scripts/instancja.sh
# Stawia próbną instancję Odoo 19 z własnym klastrem PostgreSQL: konfiguracja 600, baza z językiem pl_PL i krajem PL, serwer, hasło administratora i klucz API w plikach 600.
# Użycie: instancja.sh start KATALOG PORT_PG PORT_WWW [BAZA]   (BAZA domyślnie "projekt")
#         instancja.sh stop KATALOG                              zatrzymuje serwer i klaster
# Efekt w KATALOG: odoo.conf, admin.haslo, api.key, serwer.log, serwer.pid, dane/ (filestore), pg/ (klaster). Czas ok. 30 s.
# ODOO_BEZ_SERWERA=1 kończy po utworzeniu bazy (do poleceń db, module, shell i testów, które same wymagają wolnego portu HTTP).
# Serwer pracuje w trybie bez procesów roboczych (--workers=0); do produkcji ustaw workers, limity i proxy (references/instancja.md).
set -euo pipefail
polecenie=${1:?użycie: instancja.sh start KATALOG PORT_PG PORT_WWW [BAZA] | stop KATALOG}
katalog=$(realpath -m "${2:?podaj katalog}")
skrypty=$(dirname "$(realpath "$0")")
case "$polecenie" in
start)
  port_pg=${3:?podaj port PostgreSQL powyżej 20000}
  port_www=${4:?podaj port HTTP powyżej 20000}
  baza=${5:-projekt}
  mkdir -p "$katalog/dane"
  bash "$skrypty/klaster-pg.sh" start "$katalog" "$port_pg" > /dev/null
  umask 077
  cat > "$katalog/odoo.conf" <<KONF
[options]
addons_path = /danaco-nexus/danaco-programs/applications/odoo/program/addons
data_dir = $katalog/dane
db_host = 127.0.0.1
db_port = $port_pg
db_user = odoo_projekt
http_interface = 127.0.0.1
http_port = $port_www
list_db = False
log_level = warn
KONF
  head -c 18 /dev/urandom | base64 | tr -d '/+=' > "$katalog/admin.haslo"
  nice -n 10 timeout 600 odoo db -c "$katalog/odoo.conf" init --language pl_PL --country PL --username admin --password "$(cat "$katalog/admin.haslo")" "$baza" > "$katalog/db-init.log" 2>&1
  if [ "${ODOO_BEZ_SERWERA:-0}" = 1 ]; then
    echo "baza $baza gotowa bez serwera HTTP (klaster na 127.0.0.1:$port_pg, konfiguracja $katalog/odoo.conf)"
    exit 0
  fi
  nohup nice -n 10 odoo -c "$katalog/odoo.conf" -d "$baza" --workers=0 > "$katalog/serwer.log" 2>&1 &
  echo $! > "$katalog/serwer.pid"
  timeout 180 bash -c "until curl -s -o /dev/null http://127.0.0.1:$port_www/web/health; do sleep 1; done"
  odoo shell -c "$katalog/odoo.conf" -d "$baza" --no-http < "$skrypty/klucz-api.py" 2>/dev/null | grep '^KLUCZ=' | cut -d= -f2 > "$katalog/api.key"
  echo "instancja gotowa: http://127.0.0.1:$port_www, baza $baza, hasło administratora w $katalog/admin.haslo, klucz API w $katalog/api.key"
  ;;
stop)
  [ -f "$katalog/serwer.pid" ] && kill "$(cat "$katalog/serwer.pid")" 2>/dev/null || true
  sleep 1
  bash "$skrypty/klaster-pg.sh" stop "$katalog" > /dev/null 2>&1 || true
  echo "instancja zatrzymana"
  ;;
*)
  echo "użycie: instancja.sh start KATALOG PORT_PG PORT_WWW [BAZA] | stop KATALOG" >&2
  exit 2
  ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `odoo` · danaco-id-1094 · plik `scripts/instancja.sh`
