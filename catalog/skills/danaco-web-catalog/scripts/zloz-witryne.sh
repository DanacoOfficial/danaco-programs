#!/bin/sh
# skill: danaco-web-catalog
# danaco-id: danaco-id-0099
# program: danaco-web-catalog
# plik: scripts/zloz-witryne.sh
# Użycie: zloz-witryne.sh KATALOG_PROJEKTU MOTYW PRESET
# Składa witrynę z Danaco Web Kit według przepisu Kitu z poprawką instalacji:
# kopiuje rdzeń, sekcje, jeden motyw i preset, poprawia ścieżki, instaluje zależności
# (pnpm install --prefer-offline) i buduje witrynę do katalogu dist.
# Ustawia też site.theme w site.yaml na wybrany motyw (preset wskazuje własny).
# Kit jest tylko do odczytu, dlatego wszystko kopiujemy do projektu.
set -e
W="$1"
M="$2"
P="$3"
K=/danaco-nexus/danaco-programs/assets/web/kit
mkdir -p "$W"
rsync -a --exclude node_modules --exclude demo --exclude src/pages/preview \
  --exclude README.md --exclude SZKIELET-GOTOWY.md "$K/core/" "$W/"
cp -r "$K/sections" "$W/sections"
mkdir -p "$W/themes"
cp -r "$K/themes/$M" "$W/themes/$M"
cp "$K/presets/$P/site.yaml" "$W/"
cp -r "$K/presets/$P/content" "$W/content"
cd "$W"
sed -i "0,/^  theme: .*/s//  theme: $M/" site.yaml
cat > danaco.config.mjs <<EOF
export default { sectionsDir: "./sections", themesDir: "./themes", contentDir: "./content",
  siteFile: "./site.yaml", defaultTheme: "$M", themes: ["$M"], preview: false };
EOF
sed -i 's#@source "../../../sections";#@source "../../sections";#' src/styles/global.css
sed -i 's#\.\./sections#sections#g; s#\.\./themes#themes#g' tsconfig.json
pnpm install --prefer-offline
pnpm build

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-web-catalog` · danaco-id-0099 · plik `scripts/zloz-witryne.sh`
