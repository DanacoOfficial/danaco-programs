#!/usr/bin/env bash
# skill: wp-playground · danaco-id: danaco-id-1119 · program: wp-playground · plik: scripts/blueprint-stan.sh
# Wypisuje blueprint: opcje strony, aktywacja wtyczki nexus-demo, strona przez WP-CLI, opis przez runPHP
# i krok kontrolny, który rzuca wyjątek przy nieaktywnej wtyczce oraz zapisuje stan do /wyniki/stan.json.
# Użycie: blueprint-stan.sh [wersja-php=8.3] > blueprint.json   (schemat Blueprint nie dopuszcza komentarzy w JSON)
set -euo pipefail
PHP_WERSJA="${1:-8.3}"
cat <<JSON
{
  "\$schema": "https://playground.wordpress.net/blueprint-schema.json",
  "landingPage": "/",
  "preferredVersions": { "php": "$PHP_WERSJA", "wp": "latest" },
  "steps": [
    { "step": "setSiteOptions", "options": { "blogname": "Nexus Demo", "permalink_structure": "/%postname%/" } },
    { "step": "activatePlugin", "pluginPath": "nexus-demo/nexus-demo.php" },
    { "step": "wp-cli", "command": "wp post create --post_type=page --post_status=publish --post_title='O nas' --post_content='Treść próbna'" },
    { "step": "runPHP", "code": "<?php require '/wordpress/wp-load.php'; update_option('blogdescription', 'Opis z runPHP');" },
    { "step": "runPHP", "code": "<?php require '/wordpress/wp-load.php'; require_once ABSPATH . 'wp-admin/includes/plugin.php'; if (!is_plugin_active('nexus-demo/nexus-demo.php')) { throw new Exception('WTYCZKA NIEAKTYWNA'); } if (is_dir('/wyniki')) { file_put_contents('/wyniki/stan.json', json_encode(['php' => PHP_VERSION, 'wp' => get_bloginfo('version'), 'aktywne' => get_option('active_plugins'), 'opis' => get_option('blogdescription')])); }" }
  ]
}
JSON
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wp-playground` · danaco-id-1119 · plik `scripts/blueprint-stan.sh`
