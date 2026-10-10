#!/bin/bash
# skill: flutter
# danaco-id: danaco-id-0940
# program: flutter
# plik: scripts/rozmiar-apk.sh
# Mierzy rozmiar wydania: buduje APK arm64 z --analyze-size, wypisuje rozbicie wagi (silnik, kod Dart, zasoby, dex)
# i porównuje z budżetem. Ciężka próba: puszczaj przez ciezka-proba.sh albo z nice.
# Użycie: rozmiar-apk.sh KATALOG_PROJEKTU [budzet_mb]   (domyślnie 25)
set -uo pipefail
KAT="${1:?podaj katalog projektu Flutter}"
BUDZET="${2:-25}"
cd "$KAT" || exit 2
LOG="$(mktemp "${TMPDIR:-/tmp}/rozmiar-apk.XXXXXX")"
trap 'rm -f "$LOG"' EXIT

nice -n 10 flutter --no-version-check build apk --release --analyze-size --target-platform android-arm64 >"$LOG" 2>&1
kod=$?
if [ $kod -ne 0 ]; then tail -n 20 "$LOG"; echo "budowa nieudana, kod $kod" >&2; exit "$kod"; fi

JSON="$(sed -n 's/^A summary of your APK analysis can be found at: //p' "$LOG" | tail -n 1)"
APK=build/app/outputs/flutter-apk/app-release.apk
[ -s "$JSON" ] || { echo "brak pliku analizy rozmiaru" >&2; exit 1; }

python3 -I - "$JSON" "$APK" "$BUDZET" <<'PY'
import json, os, sys

analiza, apk, budzet = sys.argv[1], sys.argv[2], float(sys.argv[3])
korzen = json.load(open(analiza, encoding="utf-8"))


def znajdz(wezel, nazwa):
    if wezel.get("n") == nazwa:
        return wezel
    for c in wezel.get("children", []):
        r = znajdz(c, nazwa)
        if r:
            return r
    return None


def suma(wezel):
    if wezel.get("value"):
        return wezel["value"]
    return sum(suma(c) for c in wezel.get("children", []))


def kb(b):
    return f"{b / 1024:,.0f} KB".replace(",", " ")


rozmiar_apk = os.path.getsize(apk) / 1e6
print(f"apk\t{rozmiar_apk:.1f} MB\tbudzet {budzet:g} MB\t{'W BUDZECIE' if rozmiar_apk <= budzet else 'PRZEKROCZONY'}")
for nazwa in ("libflutter.so (Flutter Engine)", "libapp.so (Dart AOT)"):
    w = znajdz(korzen, nazwa)
    if w:
        print(f"{nazwa}\t{kb(suma(w))}")
for nazwa in ("flutter_assets", "classes.dex"):
    w = znajdz(korzen, nazwa)
    if w:
        print(f"{nazwa}\t{kb(suma(w))}")
aot = znajdz(korzen, "libapp.so (Dart AOT)")
if aot:
    pakiety = sorted(aot.get("children", []), key=lambda c: -suma(c))[:5]
    for c in pakiety:
        print(f"  dart: {c['n']}\t{kb(suma(c))}")
sys.exit(0 if rozmiar_apk <= budzet else 3)
PY
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flutter` · danaco-id-0940 · plik `scripts/rozmiar-apk.sh`
