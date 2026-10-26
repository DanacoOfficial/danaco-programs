#!/usr/bin/env bash
# skill: wp · danaco-id: danaco-id-1118 · program: wp · plik: scripts/sklep-pl.sh
# Ustawienia WooCommerce dla polskiego sklepu detalicznego: PLN, kraj PL, ceny wpisywane i pokazywane
# brutto, stawka VAT 23% (standardowa klasa podatkowa). Uruchamiaj w katalogu WordPressa po aktywacji WooCommerce.
set -euo pipefail
wp option update woocommerce_currency PLN --quiet
wp option update woocommerce_default_country PL --quiet
wp option update woocommerce_calc_taxes yes --quiet
wp option update woocommerce_prices_include_tax yes --quiet
wp option update woocommerce_tax_display_shop incl --quiet
wp option update woocommerce_tax_display_cart incl --quiet
wp eval 'if (!WC_Tax::get_rates_for_tax_class("")) { WC_Tax::_insert_tax_rate(["tax_rate_country" => "PL", "tax_rate" => "23.0000", "tax_rate_name" => "VAT", "tax_rate_priority" => 1, "tax_rate_shipping" => 1, "tax_rate_class" => ""]); }'
echo "sklep PL: waluta $(wp option get woocommerce_currency), VAT $(wp eval 'echo implode(",", array_map(fn($r) => (float) $r->tax_rate, WC_Tax::get_rates_for_tax_class("")));')%"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wp` · danaco-id-1118 · plik `scripts/sklep-pl.sh`
