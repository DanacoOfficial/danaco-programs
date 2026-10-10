#!/usr/bin/env bash
# skill: verthor
# danaco-id: danaco-id-1174
# program: verthor
# plik: scripts/rolka.sh
# Kadruje film poziomy do pionu programem verthor z ograniczeniem obciążenia i oceną jakości śledzenia.
# Użycie: rolka.sh WEJŚCIE.mp4 WYJŚCIE.mp4 [opcje verthor ...]
# Wypisuje liczbę klatek, klatek z obiektem i przełączeń obiektu; werdykt: sledzenie-ok albo sledzenie-slabe (kod 3,
# gdy mniej niż 80% klatek miało obiekt albo przełączeń jest więcej niż 5 — wtedy obejrzyj podgląd i dostrój).
# Domyślnie dokłada --conf 0.2 (domyślne 0,30 gubi osoby w szerokich ujęciach).
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: rolka.sh WEJŚCIE WYJŚCIE [opcje verthor]" >&2; exit 2; }
wejscie=$1; wyjscie=$2; shift 2
[ -f "$wejscie" ] || { echo "brak pliku wejściowego: $wejscie" >&2; exit 2; }
opcje=("$@")
case " ${opcje[*]:-} " in *" --conf "*) ;; *) opcje=(--conf 0.2 "${opcje[@]:-}") ;; esac
log=$(mktemp); trap 'rm -f "$log"' EXIT
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4} MKL_NUM_THREADS=${MKL_NUM_THREADS:-4} OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-4}
rm -f "$wyjscie"
nice -n 10 timeout "${LIMIT_S:-3600}" verthor "$wejscie" "$wyjscie" --log-level INFO "${opcje[@]}" >"$log" 2>&1 \
  || { tail -5 "$log" >&2; echo "verthor zakończył się błędem" >&2; exit 1; }
[ -s "$wyjscie" ] || { echo "verthor nie utworzył pliku $wyjscie" >&2; tail -3 "$log" >&2; exit 1; }
python3 - "$log" <<'PY'
import json, re, sys
tekst = open(sys.argv[1], encoding="utf-8", errors="replace").read()
trafienie = re.findall(r"Summary: (\{.*\})", tekst)
if not trafienie:
    print("brak podsumowania w dzienniku verthor")
    sys.exit(1)
d = json.loads(trafienie[-1])
udzial = d["frames_with_subject"] / max(d["frames_processed"], 1)
print(f"klatki {d['frames_processed']} z-obiektem {d['frames_with_subject']} ({udzial:.0%}) przelaczenia {d['subject_switches']} sceny {d['scene_resets']} wyjscie {d['output_width']}x{d['output_height']}")
if udzial < 0.8 or d["subject_switches"] > 5:
    print("sledzenie-slabe")
    sys.exit(3)
print("sledzenie-ok")
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `verthor` · danaco-id-1174 · plik `scripts/rolka.sh`
