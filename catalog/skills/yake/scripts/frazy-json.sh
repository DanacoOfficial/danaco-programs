#!/usr/bin/env bash
# skill: yake · danaco-id: danaco-id-1120 · program: yake · plik: scripts/frazy-json.sh
# Frazy kluczowe YAKE z wynikiem liczbowym jako JSON, z polską listą słów stopu uzupełnioną o plik z assets/.
# Użycie: frazy-json.sh <plik.txt> [n-gram=2] [liczba=10] [plik-słów-stopu]
set -euo pipefail
PLIK="${1:?użycie: frazy-json.sh <plik.txt> [n-gram] [liczba] [plik-słów-stopu]}"
NGRAM="${2:-2}"
LICZBA="${3:-10}"
KATALOG_SKRYPTU="$(cd "$(dirname "$0")" && pwd)"
STOP="${4:-$KATALOG_SKRYPTU/../assets/stop-pl-uzupelnienie.txt}"
# Nakładka yake wskazuje środowisko programu; jego Python ma bibliotekę yake.
PY="$(sed -n 's|^exec \(.*\)/yake .*|\1/python|p' "$(command -v yake)")"
[ -x "$PY" ] || { echo "nie znaleziono Pythona środowiska yake" >&2; exit 1; }
"$PY" - "$PLIK" "$NGRAM" "$LICZBA" "$STOP" <<'PYTHON'
import json, os, sys
import yake

plik, ngram, liczba, stop = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
lista = os.path.join(os.path.dirname(yake.__file__), "core", "StopwordsList", "stopwords_pl.txt")
with open(lista, encoding="utf-8") as f:
    slowa = set(f.read().split())
if os.path.isfile(stop):
    with open(stop, encoding="utf-8") as f:
        slowa |= {w.strip() for w in f if w.strip() and not w.startswith("#")}
with open(plik, encoding="utf-8") as f:
    tekst = f.read()
ekstraktor = yake.KeywordExtractor(lan="pl", n=ngram, top=liczba, stopwords=slowa)
wynik = [{"fraza": fraza, "wynik": round(w, 6)} for fraza, w in ekstraktor.extract_keywords(tekst)]
json.dump(wynik, sys.stdout, ensure_ascii=False, indent=1)
print()
PYTHON
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `yake` · danaco-id-1120 · plik `scripts/frazy-json.sh`
