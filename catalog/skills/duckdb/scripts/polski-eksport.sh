#!/usr/bin/env bash
# skill: duckdb
# danaco-id: danaco-id-0130
# program: duckdb
# plik: scripts/polski-eksport.sh
# Tworzy w bieżącym katalogu faktury.csv w kodowaniu CP1250: separator średnik, przecinek dziesiętny,
# spacja jako separator tysięcy, sufiks " zł", daty dd.mm.rrrr, NIP z zerem na początku i jeden wiersz
# z brakami ("brak", "n/d"), jak w typowym eksporcie programu księgowego.
printf 'Data faktury;NIP nabywcy;Nabywca;Kwota brutto;Status\n05.03.2026;0123456789;Zażółć Sp. z o.o.;1 234,50 zł;opłacona\n17.03.2026;5250001009;Łódź Transport;99,00 zł;opłacona\n02.04.2026;0123456789;Zażółć Sp. z o.o.;2 000,00 zł;zaległa\nbrak;;Gęślą Jaźń;n/d;zaległa\n' | iconv -f UTF-8 -t CP1250 > faktury.csv
echo "utworzono: faktury.csv (CP1250)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `duckdb` · danaco-id-0130 · plik `scripts/polski-eksport.sh`
