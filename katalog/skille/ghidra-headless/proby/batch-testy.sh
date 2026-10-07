#!/bin/bash
# Seria testow ghidra-headless w jednej sesji flock (kazdy pojedynczy test jest mikroskopijny
# obliczeniowo - ~1-3 s Ghidry - ale JVM startuje sie za kazdym razem osobno, wiec calosc
# opakowana w jedno flock/timeout zamiast 15 oddzielnych, kazde czekajace w kolejce od nowa).
cd ~/tmp/skille-proby/ghidra-headless || exit 1
SRC=src
SCRIPTS=skrypty
OUT=wyniki
mkdir -p projekty "$OUT"

echo "### TEST 2: postScript wbudowany CountSymbolsScript.java ###"
time ghidra-headless projekty test2 -import "$SRC/prosty" \
  -postScript CountSymbolsScript.java \
  -deleteProject > "$OUT/log-test2-countsymbols.txt" 2>&1
echo "kod: $?"

echo "### TEST 3: wlasny skrypt ListaFunkcji.java (TSV) ###"
time ghidra-headless projekty test3 -import "$SRC/prosty" \
  -scriptPath "$SCRIPTS" -postScript ListaFunkcji.java "$OUT/funkcje-prosty.tsv" \
  -deleteProject > "$OUT/log-test3-listafunkcji.txt" 2>&1
echo "kod: $?"

echo "### TEST 4: import trwaly (bez -deleteProject) - przygotowanie pod -process ###"
time ghidra-headless projekty trwaly -import "$SRC/prosty" \
  > "$OUT/log-test4-import-trwaly.txt" 2>&1
echo "kod: $?"

echo "### TEST 5: -process (ponowna analiza istniejacego projektu, bez -import) + -noanalysis ###"
time ghidra-headless projekty trwaly -process prosty \
  -scriptPath "$SCRIPTS" -postScript EksportDekompilacji.java "$OUT/dekompilacja-ponowna.txt" \
  -noanalysis > "$OUT/log-test5-process.txt" 2>&1
echo "kod: $?"

echo "### TEST 6: import na zajety projekt BEZ -overwrite (oczekiwany blad) ###"
time ghidra-headless projekty trwaly -import "$SRC/prosty" \
  > "$OUT/log-test6-duplikat-bez-overwrite.txt" 2>&1
echo "kod: $?"

echo "### TEST 7: import na zajety projekt Z -overwrite ###"
time ghidra-headless projekty trwaly -import "$SRC/prosty" -overwrite \
  > "$OUT/log-test7-overwrite.txt" 2>&1
echo "kod: $?"

echo "### TEST 8: -noanalysis przy imporcie (szybki import bez pelnej analizy) ###"
time ghidra-headless projekty szybki -import "$SRC/prosty" -noanalysis -deleteProject \
  > "$OUT/log-test8-noanalysis.txt" 2>&1
echo "kod: $?"

echo "### TEST 9: -readOnly (bez zapisu zmian do projektu) ###"
time ghidra-headless projekty readonly-test -import "$SRC/prosty" -readOnly -deleteProject \
  > "$OUT/log-test9-readonly.txt" 2>&1
echo "kod: $?"

echo "### TEST 10: -max-cpu 2 (ograniczenie watkow analizy) ###"
time ghidra-headless projekty maxcpu-test -import "$SRC/prosty" -max-cpu 2 -deleteProject \
  > "$OUT/log-test10-maxcpu.txt" 2>&1
echo "kod: $?"

echo "### TEST 11: -analysisTimeoutPerFile 60 ###"
time ghidra-headless projekty timeout-test -import "$SRC/prosty" -analysisTimeoutPerFile 60 -deleteProject \
  > "$OUT/log-test11-analysistimeout.txt" 2>&1
echo "kod: $?"

echo "### TEST 12: binarka bez symboli (stripped) - jakosc dekompilacji bez DWARF ###"
time ghidra-headless projekty stripped-test -import "$SRC/prosty-strip" \
  -scriptPath "$SCRIPTS" -postScript EksportDekompilacji.java "$OUT/dekompilacja-stripped.txt" \
  -deleteProject > "$OUT/log-test12-stripped.txt" 2>&1
echo "kod: $?"

echo "### TEST 13: biblioteka dzielona .so ###"
time ghidra-headless projekty so-test -import "$SRC/libprosta.so" \
  -scriptPath "$SCRIPTS" -postScript ListaFunkcji.java "$OUT/funkcje-libprosta.tsv" \
  -deleteProject > "$OUT/log-test13-so.txt" 2>&1
echo "kod: $?"

echo "### TEST 14: wbudowany ExportFunctionInfoScript.java (askFile w trybie headless) ###"
time ghidra-headless projekty askfile-test -import "$SRC/prosty" \
  -postScript ExportFunctionInfoScript.java "$OUT/funkcje-askfile.json" \
  -deleteProject > "$OUT/log-test14-askfile.txt" 2>&1
echo "kod: $?"

echo "### TEST 15: nieistniejacy skrypt postScript (blad typowy) ###"
time ghidra-headless projekty blad-skrypt -import "$SRC/prosty" \
  -postScript NieIstniejacySkrypt.java -deleteProject \
  > "$OUT/log-test15-zly-skrypt.txt" 2>&1
echo "kod: $?"

echo "### TEST 16: caly katalog src/ za jednym razem (-import katalog) ###"
time ghidra-headless projekty katalog-test -import "$SRC" -deleteProject \
  > "$OUT/log-test16-katalog.txt" 2>&1
echo "kod: $?"

echo "=== KONIEC BATCHA ==="
