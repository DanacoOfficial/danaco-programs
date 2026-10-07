#!/bin/bash
# Diagnoza PDF przed wyciaganiem tekstu: czy jest warstwa tekstowa, czy znaki sa czytelne, jaki tryb wybrac.
# Uzycie: diagnoza_pdf.sh plik.pdf [haslo]
# Wynik: strony, producent, szyfrowanie, kroje (bez osadzenia / bez mapy Unicode), znaki na strone,
#        odsetek liter, obrazy (ppi) i zalecenie: TEKST / SKAN (OCR) / ZLE ZNAKI (OCR) / MIESZANY.
set -uo pipefail
f=${1:?uzycie: diagnoza_pdf.sh plik.pdf [haslo]}; pw=()
[ -n "${2:-}" ] && pw=(-upw "$2")
info=$(pdfinfo "${pw[@]}" "$f" 2>&1) || { echo "BLAD pdfinfo: $info"; exit 2; }
strony=$(awk -F': *' '/^Pages:/{print $2}' <<<"$info")
echo "strony: $strony | $(grep -E '^(Producer|Encrypted|Page size):' <<<"$info" | tr -s ' ' | paste -sd'|')"
fonty=$(pdffonts "${pw[@]}" "$f" 2>/dev/null | tail -n +3)
if [ -n "$fonty" ]; then
  echo "kroje: $(wc -l <<<"$fonty") | nieosadzone: $(awk 'NF>5 && $(NF-4)=="no"' <<<"$fonty" | wc -l) | bez mapy Unicode: $(awk 'NF>5 && $(NF-2)=="no"' <<<"$fonty" | wc -l)"
else echo "kroje: 0 (brak tekstu wektorowego)"; fi
puste=0; suma=0
for p in $(seq 1 "$strony"); do
  n=$(pdftotext "${pw[@]}" -f "$p" -l "$p" "$f" - 2>/dev/null | tr -d '[:space:]' | wc -m)
  suma=$((suma + n)); [ "$n" -lt 50 ] && puste=$((puste + 1))
done
tekst=$(pdftotext "${pw[@]}" "$f" - 2>/dev/null | tr -d '[:space:]')
litery=$(grep -oP '[\p{L}\p{N}.,:;()%/+-]' <<<"$tekst" | wc -l)   # znaki „normalne” dla dokumentu
smieci=$(grep -oP '[\x{FFFD}\p{Co}\p{Cc}]' <<<"$tekst" | wc -l)
proc=$(( ${#tekst} > 0 ? 100 * litery / ${#tekst} : 0 ))
obrazy=$(pdfimages "${pw[@]}" -list "$f" 2>/dev/null | tail -n +3)
echo "znaki/strone: $((suma / strony)) | strony bez tekstu: $puste/$strony | znaki zwykle: ${proc}% (zastepcze/prywatne: $smieci) | obrazy: $(wc -l <<<"${obrazy:-}" | tr -d ' ') (ppi: $(awk '{print $13}' <<<"$obrazy" | sort -n | uniq | head -3 | paste -sd,))"
if [ "$puste" -eq "$strony" ]; then echo "ZALECENIE: SKAN bez warstwy tekstu -> OCR (ocrmypdf -l pol, tesseract)"
elif [ "$proc" -lt 85 ] || [ "$smieci" -gt 0 ]; then echo "ZALECENIE: ZLE ZNAKI (brak mapy Unicode / szyfrowane kroje) -> OCR stron albo calego pliku"
elif [ "$puste" -gt 0 ]; then echo "ZALECENIE: MIESZANY -> tekst z warstwy, strony bez tekstu przez OCR (ocrmypdf --skip-text)"
else echo "ZALECENIE: TEKST -> pdftotext; tryb wg ukladu (SKILL.md, sekcja 2)"; fi
