#!/usr/bin/env bash
# skill: observable
# danaco-id: danaco-id-0156
# program: observable
# plik: assets/wzorzec-raportu/src/data/rytm.csv.sh
# Liczba zamówień według dnia tygodnia (0 = poniedziałek) i godziny: 7 x 24 pól do mapy cieplnej.
set -euo pipefail
katalog="$(cd "$(dirname "$0")" && pwd)"
duckdb -csv -c "
  WITH siatka AS (SELECT d AS dzien, g AS godzina FROM range(0, 7) a(d), range(0, 24) b(g)),
  zlicz AS (
    SELECT isodow(data) - 1 AS dzien, godzina, count(*) AS zamowien
    FROM read_csv('$katalog/zamowienia.csv', header = true, types = {'data': 'DATE'}) GROUP BY 1, 2)
  SELECT s.dzien, s.godzina, coalesce(z.zamowien, 0) AS zamowien
  FROM siatka s LEFT JOIN zlicz z USING (dzien, godzina) ORDER BY 1, 2"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `observable` · danaco-id-0156 · plik `assets/wzorzec-raportu/src/data/rytm.csv.sh`
