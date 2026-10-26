#!/usr/bin/env bash
# skill: caddy
# danaco-id: danaco-id-0254
# program: caddy
# plik: scripts/prekompresja.sh
#
# Tworzy obok każdego pliku tekstowego warianty .gz (ect), .br (brotli q11) i .zst (zstd -19)
# dla file_server { precompressed br zstd gzip }. Wariant, który nie zmniejsza pliku o co najmniej 5%, jest usuwany.
# Użycie: prekompresja.sh KATALOG
set -eu

if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
  echo "użycie: prekompresja.sh KATALOG" >&2
  exit 2
fi
katalog=$1
razem_zrodlo=0; razem_gz=0; razem_br=0; razem_zst=0; plikow=0

while IFS= read -r plik; do
  rozmiar=$(stat -c %s "$plik")
  [ "$rozmiar" -ge 256 ] || continue
  prog=$((rozmiar * 95 / 100))
  for wariant in gz br zst; do
    [ "$plik.$wariant" -nt "$plik" ] && continue
    case $wariant in
      gz) ect -gzip -9 -quiet "$plik" > /dev/null ;;
      br) node -e '
        const z = require("zlib"), fs = require("fs");
        const b = fs.readFileSync(process.argv[1]);
        fs.writeFileSync(process.argv[1] + ".br", z.brotliCompressSync(b, { params: {
          [z.constants.BROTLI_PARAM_QUALITY]: 11,
          [z.constants.BROTLI_PARAM_LGWIN]: 24,
          [z.constants.BROTLI_PARAM_SIZE_HINT]: b.length } }));' "$plik" ;;
      zst) zstd -19 -q -f -o "$plik.zst" "$plik" ;;
    esac
    if [ "$(stat -c %s "$plik.$wariant")" -gt "$prog" ]; then rm "$plik.$wariant"; fi
  done
  plikow=$((plikow + 1))
  razem_zrodlo=$((razem_zrodlo + rozmiar))
  for wariant in gz br zst; do
    if [ -f "$plik.$wariant" ]; then rozm=$(stat -c %s "$plik.$wariant"); else rozm=$rozmiar; fi
    case $wariant in gz) razem_gz=$((razem_gz + rozm)) ;; br) razem_br=$((razem_br + rozm)) ;; zst) razem_zst=$((razem_zst + rozm)) ;; esac
  done
done < <(find "$katalog" -type f \( -name '*.html' -o -name '*.css' -o -name '*.js' -o -name '*.mjs' -o -name '*.json' -o -name '*.svg' -o -name '*.xml' -o -name '*.txt' -o -name '*.webmanifest' \) )

echo "plików: $plikow  źródło: $razem_zrodlo B  gzip: $razem_gz B  brotli: $razem_br B  zstd: $razem_zst B"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `caddy` · danaco-id-0254 · plik `scripts/prekompresja.sh`
