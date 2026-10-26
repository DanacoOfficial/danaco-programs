#!/bin/bash
# skill: pdftotext
# danaco-id: danaco-id-0432
# program: pdftotext
# plik: scripts/diagnoza-pdf.sh
#
# Diagnoza PDF przed wyciąganiem tekstu: warstwa tekstu, kroje bez mapy Unicode, znaki na stronę, obrazy (ppi)
# i zalecenie: TEKST, SKAN (OCR), ZLE ZNAKI (OCR) albo MIESZANY.
# Użycie: diagnoza-pdf.sh plik.pdf [hasło]
set -uo pipefail
f=${1:?użycie: diagnoza-pdf.sh plik.pdf [hasło]}
pw=()
[ -n "${2:-}" ] && pw=(-upw "$2")
info=$(pdfinfo "${pw[@]}" "$f" 2>&1) || { echo "BLAD pdfinfo: $info"; exit 2; }
strony=$(awk -F': *' '/^Pages:/{print $2}' <<<"$info")
echo "strony: $strony | $(grep -E '^(Producer|Encrypted|Page size):' <<<"$info" | tr -s ' ' | paste -sd'|')"
fonty=$(pdffonts "${pw[@]}" "$f" 2>/dev/null | tail -n +3)
if [ -n "$fonty" ]; then
  echo "kroje: $(wc -l <<<"$fonty") | nieosadzone: $(awk 'NF>5 && $(NF-4)=="no"' <<<"$fonty" | wc -l) | bez mapy Unicode: $(awk 'NF>5 && $(NF-2)=="no"' <<<"$fonty" | wc -l)"
else
  echo "kroje: 0 (brak tekstu wektorowego)"
fi
puste=0
suma=0
for p in $(seq 1 "$strony"); do
  n=$(pdftotext "${pw[@]}" -f "$p" -l "$p" "$f" - 2>/dev/null | tr -d '[:space:]' | wc -m)
  suma=$((suma + n))
  [ "$n" -lt 50 ] && puste=$((puste + 1))
done
tekst=$(pdftotext "${pw[@]}" "$f" - 2>/dev/null | tr -d '[:space:]')
litery=$(grep -oP '[\p{L}\p{N}.,:;()%/+-]' <<<"$tekst" | wc -l)
smieci=$(grep -oP '[\x{FFFD}\p{Co}\p{Cc}]' <<<"$tekst" | wc -l)
proc=$(( ${#tekst} > 0 ? 100 * litery / ${#tekst} : 0 ))
obrazy=$(pdfimages "${pw[@]}" -list "$f" 2>/dev/null | tail -n +3)
echo "znaki/strone: $((suma / strony)) | strony bez tekstu: $puste/$strony | znaki zwykle: ${proc}% (zastepcze/prywatne: $smieci) | obrazy ppi: $(awk '{print $13}' <<<"$obrazy" | sort -n | uniq | head -3 | paste -sd,)"
if [ "$puste" -eq "$strony" ]; then
  echo "ZALECENIE: SKAN bez warstwy tekstu -> OCR (ocrmypdf -l pol, tesseract)"
elif [ "$proc" -lt 85 ] || [ "$smieci" -gt 0 ]; then
  echo "ZALECENIE: ZLE ZNAKI (brak mapy Unicode) -> OCR stron albo calego pliku (ocrmypdf --force-ocr)"
elif [ "$puste" -gt 0 ]; then
  echo "ZALECENIE: MIESZANY -> tekst z warstwy, strony bez tekstu przez OCR (ocrmypdf --skip-text)"
else
  echo "ZALECENIE: TEKST -> pdftotext"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pdftotext` · danaco-id-0432 · plik `scripts/diagnoza-pdf.sh`
