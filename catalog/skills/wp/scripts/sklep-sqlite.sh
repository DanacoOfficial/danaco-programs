#!/usr/bin/env bash
# skill: wp · danaco-id: danaco-id-1118 · program: wp · plik: scripts/sklep-sqlite.sh
# WordPress z szablonu serwera (polski rdzeń + WooCommerce) na SQLite zamiast MariaDB: kopia szablonu,
# wtyczka sqlite-database-integration (pobierana raz do pamięci podręcznej), wp-config, instalacja.
# Hasło administratora trafia do pliku <katalog>.haslo z prawami 600, nie na ekran.
# Użycie: sklep-sqlite.sh <katalog> [adres-url]
set -euo pipefail
KATALOG="${1:?użycie: sklep-sqlite.sh <katalog> [adres-url]}"
ADRES="${2:-http://127.0.0.1:8080}"
SZABLON=/danaco-nexus/danaco-programs/applications/woocommerce/program/wordpress
PAMIEC="${XDG_CACHE_HOME:-$HOME/.cache}/wp-sqlite"
ZIP="$PAMIEC/sqlite-database-integration.zip"
[ -e "$KATALOG" ] && { echo "istnieje: $KATALOG" >&2; exit 1; }
mkdir -p "$PAMIEC"
[ -s "$ZIP" ] || curl -fsSL -o "$ZIP" https://downloads.wordpress.org/plugin/sqlite-database-integration.latest-stable.zip
cp -a "$SZABLON" "$KATALOG"
KATALOG="$(cd "$KATALOG" && pwd)"
python3 -c "import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" "$ZIP" "$KATALOG/wp-content/plugins"
WTYCZKA="$KATALOG/wp-content/plugins/sqlite-database-integration"
sed -e "s#{SQLITE_IMPLEMENTATION_FOLDER_PATH}#$WTYCZKA#" -e "s#{SQLITE_PLUGIN}#sqlite-database-integration/load.php#" \
    "$WTYCZKA/db.copy" > "$KATALOG/wp-content/db.php"
umask 077
openssl rand -hex 16 > "$KATALOG.haslo"
cd "$KATALOG"
wp config create --dbname=wordpress --dbuser=nieuzywany --dbpass=nieuzywane --skip-check --locale=pl_PL --quiet
wp core install --url="$ADRES" --title="Sklep próbny" --admin_user=admin \
    --admin_password="$(cat "$KATALOG.haslo")" --admin_email=admin@example.com --skip-email --quiet
echo "zainstalowano: $KATALOG (hasło administratora w $KATALOG.haslo)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wp` · danaco-id-1118 · plik `scripts/sklep-sqlite.sh`
