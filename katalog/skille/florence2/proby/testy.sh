#!/bin/bash
# Seria prob florence2 w symulowanej piaskownicy (HOME i TMPDIR w proby/).
P=/danaco/nexus/skille-robocze/florence2/proby
cd "$P"
rm -rf sb out; mkdir -p sb/tmp out
export HOME=$P/sb TMPDIR=$P/sb/tmp LC_NUMERIC=C
PY=/danaco/programy/obraz/python-obrazy/srodowisko/bin/python
t() { local n=$1; shift; local s=$(date +%s.%N); "$@" > out/$n.out 2> out/$n.err; local k=$?; printf '### %s kod=%s czas=%.1fs\n' "$n" "$k" "$(echo "$(date +%s.%N) - $s" | bc)"; }

t f01_krotki florence2 kawa.jpg --zadanie krotki-opis
t f02_opis florence2 kawa.jpg --zadanie opis
t f03_dlugi florence2 kawa.jpg
t f04_od florence2 kot.jpg --zadanie od
t f05_fraza florence2 kot.jpg --zadanie fraza --tekst "the cat's eyes"
t f06_fraza_pl florence2 kot.jpg --zadanie fraza --tekst "oczy kota"
t f07_regiony florence2 rakieta.jpg --zadanie regiony
t f08_ocr_plakat florence2 plakat.jpg --zadanie ocr
t f09_ocr_ramki florence2 faktura-test.png --zadanie ocr-ramki
t f10_ocr_baner florence2 baner.png --zadanie ocr
t f11_logo florence2 logo-danaco.png --zadanie opis
t f12_nexus florence2 nexus-192.png --zadanie opis
t f13_watki4 florence2 kot.jpg --zadanie dlugi-opis --watki 4
t f14_watki16 florence2 kot.jpg --zadanie dlugi-opis --watki 16
t f15_od_rakieta florence2 rakieta.jpg --zadanie od
t f16_ramki $PY ../scripts/rysuj_ramki.py kot.jpg out/f04_od.out out/kot-od.png
t f17_wsad env HF_HUB_OFFLINE=1 $PY ../scripts/florence2_wsad.py kawa.jpg kot.jpg rakieta.jpg --zadania krotki-opis opis
t f18_wsad_beam1 env HF_HUB_OFFLINE=1 $PY ../scripts/florence2_wsad.py kawa.jpg kot.jpg rakieta.jpg --zadania opis --beams 1
t f19_bez_offline env -u HF_HUB_OFFLINE $PY /danaco/programy/obraz/florence2/program/florence2.py kawa.jpg --zadanie krotki-opis
echo "### HOME po probach:"; find "$HOME" -maxdepth 4 -not -path "*/tmp/*" | head -20
echo "### TMPDIR:"; du -sh "$TMPDIR"/* 2>/dev/null
