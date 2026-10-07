#!/bin/bash
cd ~/tmp/skille-proby/ghidra-headless || exit 1
SRC=src
SCRIPTS=scripts
OUT=wyniki
mkdir -p projekty "$OUT"

echo "### PRZEPIS 1 dokladna liczba funkcji ###"
ghidra-headless projekty p1 -import "$SRC/prosty" \
  -scriptPath "$SCRIPTS" -postScript EksportDekompilacji.java "$OUT/dekompilacja-prosty.txt" \
  -deleteProject > "$OUT/log-p1.txt" 2>&1
echo "kod: $?"
echo "liczba funkcji (linie // ===):"
grep -c '^// ===' "$OUT/dekompilacja-prosty.txt"
echo "wszystkie naglowki:"
grep '^// ===' "$OUT/dekompilacja-prosty.txt"

echo "### PRZEPIS 2 CountSymbolsScript - tresc logu (nie tylko exit code) ###"
ghidra-headless projekty p2 -import "$SRC/prosty" \
  -postScript CountSymbolsScript.java \
  -deleteProject > "$OUT/log-p2.txt" 2>&1
echo "kod: $?"
echo "linie z CountSymbolsScript w logu:"
grep -A 100 "CountSymbolsScript.java>" "$OUT/log-p2.txt" | head -30

echo "### PRZEPIS 3 ListaFunkcji.java - tresc TSV ###"
ghidra-headless projekty p3 -import "$SRC/prosty" \
  -scriptPath "$SCRIPTS" -postScript ListaFunkcji.java "$OUT/funkcje-prosty.tsv" \
  -deleteProject > "$OUT/log-p3.txt" 2>&1
echo "kod: $?"
cat "$OUT/funkcje-prosty.tsv"

echo "### PRZEPIS 11 dokladnie: .so + -analysisTimeoutPerFile 120 ###"
ghidra-headless projekty p11 -import "$SRC/libprosta.so" \
  -scriptPath "$SCRIPTS" -postScript ListaFunkcji.java "$OUT/funkcje-lib.tsv" \
  -analysisTimeoutPerFile 120 -deleteProject > "$OUT/log-p11.txt" 2>&1
echo "kod: $?"
cat "$OUT/funkcje-lib.tsv"

echo "### PRZEPIS 14 dokladnie: -max-cpu 2 -readOnly razem ###"
ghidra-headless projekty p14 -import "$SRC/prosty" -max-cpu 2 -readOnly -deleteProject \
  > "$OUT/log-p14.txt" 2>&1
echo "kod: $?"
grep -E "REPORT|Total Time" "$OUT/log-p14.txt" | tail -10

echo "=== KONIEC ==="
