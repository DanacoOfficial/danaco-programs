#!/usr/bin/env bash
# skill: hurl
# danaco-id: danaco-id-1023
# program: hurl
# plik: scripts/kontrola-api.sh
# Kontrola testów API: (opcjonalnie) uruchamia serwer, czeka na gotowość, wykonuje `hurl --test`
# na plikach .hurl, zapisuje raporty JUnit/HTML/JSON, podsumowuje porażki (plik:linia, oczekiwane/
# otrzymane) i zawsze zatrzymuje serwer po PID.
# Użycie:
#   kontrola-api.sh KATALOG_TESTOW [--env plik.env] [--sekrety plik.env] [--serwer 'polecenie']
#                 [--zdrowie URL] [--wyniki KATALOG] [--jobs N] [--root KATALOG_PLIKOW] [args hurl…]
# Kody wyjścia (jak hurl): 0 zielono, 1 zła opcja, 2 błąd składni pliku, 3 błąd połączenia/wykonania,
# 4 asercja nie przeszła; 5 serwer nie wstał.
set -uo pipefail
TESTY="${1:?podaj katalog z plikami .hurl}"; shift
ENV=""; SEKRETY=""; SERWER=""; ZDROWIE=""; WYNIKI="wyniki/hurl"; JOBS=4; ROOT=""; EXTRA=()
while [ $# -gt 0 ]; do case "$1" in
  --env) ENV="$2"; shift 2;; --sekrety) SEKRETY="$2"; shift 2;; --serwer) SERWER="$2"; shift 2;;
  --zdrowie) ZDROWIE="$2"; shift 2;; --wyniki) WYNIKI="$2"; shift 2;; --jobs) JOBS="$2"; shift 2;;
  --root) ROOT="$2"; shift 2;; *) EXTRA+=("$1"); shift;; esac; done
mkdir -p "$WYNIKI"
PID=""
sprzatnij() { [ -n "$PID" ] && kill "$PID" 2>/dev/null && wait "$PID" 2>/dev/null; }
trap sprzatnij EXIT
if [ -n "$SERWER" ]; then
  bash -c "exec $SERWER" > "$WYNIKI/serwer.log" 2>&1 &
  PID=$!
  for _ in $(seq 1 50); do
    curl -sf -o /dev/null "${ZDROWIE:?przy --serwer podaj --zdrowie URL}" && break
    kill -0 "$PID" 2>/dev/null || { echo "KONTROLA: serwer zakończył się – $WYNIKI/serwer.log:"; tail -5 "$WYNIKI/serwer.log"; exit 5; }
    sleep 0.2
  done
  curl -sf -o /dev/null "$ZDROWIE" || { echo "KONTROLA: serwer nie odpowiada na $ZDROWIE po 10 s"; exit 5; }
fi
ARGS=(--test --jobs "$JOBS" --error-format long --no-color
      --report-junit "$WYNIKI/junit.xml" --report-html "$WYNIKI/html" --report-json "$WYNIKI/json")
[ -n "$ENV" ] && ARGS+=(--variables-file "$ENV")
[ -n "$SEKRETY" ] && ARGS+=(--secrets-file "$SEKRETY")
[ -n "$ROOT" ] && ARGS+=(--file-root "$ROOT")
mapfile -t PLIKI < <(find "$TESTY" -name '*.hurl' | sort)
[ "${#PLIKI[@]}" -gt 0 ] || { echo "KONTROLA: brak plików .hurl w $TESTY"; exit 2; }
hurl "${ARGS[@]}" "${EXTRA[@]}" "${PLIKI[@]}" > "$WYNIKI/hurl.log" 2>&1
KOD=$?
python3 - "$WYNIKI" "$KOD" <<'PY'
import json, re, sys, os
wyn, kod = sys.argv[1], int(sys.argv[2])
log = open(f"{wyn}/hurl.log", encoding="utf-8", errors="replace").read()
pliki = re.findall(r"^(Success|Failure) (\S+) \((\d+) request", log, re.M)
ok = sum(1 for s, *_ in pliki if s == "Success"); zle = [p for s, p, _ in pliki if s == "Failure"]
zad = sum(int(n) for *_, n in pliki)
print(f"KONTROLA API: pliki={len(pliki)} zielone={ok} czerwone={len(zle)} żądania={zad} kod_hurl={kod}")
for blok in re.split(r"\n(?=error: )", log):
    if not blok.startswith("error: "): continue
    rodzaj = blok.splitlines()[0][7:]
    miejsce = re.search(r"--> (\S+):(\d+):", blok)
    linia = re.search(r"^\s*\d+ \| (.+)$", blok, re.M)
    akt = re.search(r"actual:\s+(.+)", blok); ocz = re.search(r"expected:\s+(.+)", blok)
    gdzie = f"{os.path.basename(miejsce.group(1))}:{miejsce.group(2)}" if miejsce else "?"
    print(f"  [{rodzaj}] {gdzie}  {linia.group(1).strip() if linia else ''}")
    if akt or ocz: print(f"      otrzymano {akt.group(1) if akt else '?'} | oczekiwano {ocz.group(1) if ocz else '?'}")
print(f"  raporty: {wyn}/junit.xml, {wyn}/html/index.html, {wyn}/json/report.json, log {wyn}/hurl.log")
PY
exit $KOD

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hurl` · danaco-id-1023 · plik `scripts/kontrola-api.sh`
