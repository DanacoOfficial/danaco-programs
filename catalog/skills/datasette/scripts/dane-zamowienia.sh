#!/bin/sh
# skill: datasette
# danaco-id: danaco-id-0126
# program: datasette
# plik: scripts/dane-zamowienia.sh
# Użycie: dane-zamowienia.sh [PLIK_BAZY]
# Tworzy w bieżącym katalogu bazę próbną (domyślnie z.db) z tabelą zam (klucz nr, polskie znaki)
# i indeksem pełnotekstowym FTS5 kolumny opis z wyzwalaczami.
set -e
baza="${1:-z.db}"
cat > zam.csv <<'KONIEC'
nr,klient,miasto,kwota,opis
Z/1,Jan Kowalski,Warszawa,120.5,Faktura za usługi księgowe
Z/2,Anna Nowak,Kraków,95,Przegląd klimatyzacji
Z/3,Jan Kowalski,Warszawa,300,Wdrożenie systemu
Z/4,Ewa Zając,Łódź,40,Konsultacja księgowa
KONIEC
sqlite-utils insert "$baza" zam zam.csv --csv --pk nr
sqlite-utils enable-fts "$baza" zam opis --fts5 --create-triggers

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `datasette` · danaco-id-0126 · plik `scripts/dane-zamowienia.sh`
