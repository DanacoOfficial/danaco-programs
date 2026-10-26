<?php
/**
 * Plugin Name: Nexus Demo
 * Description: Wtyczka próbna skilla wp-playground: znacznik w stopce strony.
 * Version: 1.0.0
 * Requires PHP: 8.0
 */
// skill: wp-playground · danaco-id: danaco-id-1119 · program: wp-playground · plik: assets/nexus-demo/nexus-demo.php

add_action('wp_footer', function () {
    $kto = match (is_user_logged_in()) {
        true => 'zalogowany',
        false => 'gosc',
    };
    echo '<p id="nexus-demo">NEXUS-DEMO-OK ' . esc_html($kto) . '</p>';
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `wp-playground` · danaco-id-1119 · plik `assets/nexus-demo/nexus-demo.php`
