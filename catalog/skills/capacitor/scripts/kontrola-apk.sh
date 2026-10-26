#!/bin/bash
# skill: capacitor
# danaco-id: danaco-id-1248
# program: capacitor
# plik: scripts/kontrola-apk.sh
# Kontrola APK aplikacji Capacitor: pakiet, wersje, SDK, uprawnienia wobec listy dozwolonych, debuggable, ruch jawny,
# strona w pakiecie, rozmiar pliku i pobrania, największe pozycje. Kod: 0 bez błędów, 1 błędy.
# Użycie: kontrola-apk.sh plik.apk [--dozwolone UPR1,UPR2] [--limit-mb N] [--wydanie]
set -uo pipefail
APK="${1:?użycie: kontrola-apk.sh plik.apk [--dozwolone UPR,UPR] [--limit-mb N] [--wydanie]}"; shift
DOZWOLONE="INTERNET,POST_NOTIFICATIONS,RECEIVE_BOOT_COMPLETED,WAKE_LOCK,DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"
LIMIT=12; WYDANIE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dozwolone) DOZWOLONE="$2"; shift 2 ;;
    --limit-mb) LIMIT="$2"; shift 2 ;;
    --wydanie) WYDANIE=1; shift ;;
    *) echo "nieznana opcja: $1" >&2; exit 2 ;;
  esac
done
[ -s "$APK" ] || { echo "brak pliku $APK" >&2; exit 2; }
SDK=/danaco-nexus/danaco-programs/code/android/sdk
export JAVA_HOME=/danaco-nexus/danaco-programs/code/java/jdk-21
blad=0
odznacz() { printf 'BŁĄD: %s\n' "$1"; blad=1; }

odznaki="$("$SDK/build-tools/36.0.0/aapt2" dump badging "$APK" 2>/dev/null)"
[ -n "$odznaki" ] || { echo "aapt2 nie odczytał pliku (czy to APK, a nie AAB?)" >&2; exit 2; }
pole() { printf '%s\n' "$odznaki" | sed -n "s/^$1:'\([^']*\)'.*/\1/p" | head -n 1; }
pakiet="$(printf '%s\n' "$odznaki" | sed -n "s/^package: name='\([^']*\)'.*/\1/p")" 
echo "pakiet:   $(printf '%s\n' "$odznaki" | sed -n "s/^package: name='\([^']*\)' versionCode='\([^']*\)' versionName='\([^']*\)'.*/\1  kod \2  wersja \3/p")"
minsdk="$(pole minSdkVersion)"; [ -n "$minsdk" ] || minsdk="$(pole sdkVersion)"; cel="$(pole targetSdkVersion)"
echo "sdk:      minSdk $minsdk, targetSdk $cel"
[ "${cel:-0}" -ge 35 ] || odznacz "targetSdk $cel < 35: sklep odrzuca aktualizacje aplikacji z niskim docelowym SDK"

uprawnienia="$(printf '%s\n' "$odznaki" | sed -n "s/^uses-permission: name='android.permission.\([^']*\)'.*/\1/p;s/^uses-permission: name='\([^']*\)'.*/\1/p" | sort -u)"
echo "uprawnienia: $(printf '%s' "$uprawnienia" | tr '\n' ' ')"
for u in $uprawnienia; do
  case "$u" in "$pakiet".*) continue ;; esac
  case ",$DOZWOLONE," in *",$u,"*) ;; *) odznacz "uprawnienie spoza listy dozwolonych: $u (dodaj świadomie przez --dozwolone albo usuń z manifestu)" ;; esac
done
grep -qx 'SCHEDULE_EXACT_ALARM' <<<"$uprawnienia" && odznacz "SCHEDULE_EXACT_ALARM dociągnięte przez wtyczkę powiadomień: sklep wymaga uzasadnienia, usuń tools:node=\"remove\" w manifeście"

if grep -q '^application-debuggable' <<<"$odznaki"; then
  [ "$WYDANIE" = 1 ] && odznacz "application-debuggable w pakiecie wydania" || echo "uwaga:    pakiet debuggable (poprawne tylko dla wariantu debug)"
fi
manifest="$("$SDK/cmdline-tools/latest/bin/apkanalyzer" manifest print "$APK" 2>/dev/null)"
grep -q 'usesCleartextTraffic="true"' <<<"$manifest" && odznacz "usesCleartextTraffic=true: ruch http dozwolony w aplikacji"
grep -q 'allowBackup="true"' <<<"$manifest" && echo "uwaga:    allowBackup=true: dane aplikacji trafiają do kopii Google (ustaw false, jeśli są poufne)"

zawartosc="$(unzip -l "$APK")"
grep -q 'assets/public/index.html' <<<"$zawartosc" && echo "strona:   assets/public/index.html w pakiecie" || odznacz "brak assets/public/index.html: pakiet bez strony (nie zrobiono sync)"
grep -qE 'assets/public/.*\.map$' <<<"$zawartosc" && echo "uwaga:    mapy źródeł (.map) w pakiecie: wytnij z dist przed sync"

rozmiar="$(du -b "$APK" | awk '{printf "%.2f", $1/1048576}')"
pobranie="$("$SDK/cmdline-tools/latest/bin/apkanalyzer" apk download-size "$APK" 2>/dev/null | awk '{printf "%.2f", $1/1048576}')"
echo "rozmiar:  $rozmiar MB, pobranie ok. ${pobranie:-?} MB, limit kontroli $LIMIT MB"
awk -v r="$rozmiar" -v l="$LIMIT" 'BEGIN{exit !(r>l)}' && odznacz "rozmiar $rozmiar MB powyżej limitu $LIMIT MB"
echo "największe pozycje:"
printf '%s\n' "$zawartosc" | awk '$1 ~ /^[0-9]+$/ && $4 != "" {print $1, $4}' | sort -rn | head -n 5 | awk '{printf "  %8.1f KB  %s\n", $1/1024, $2}'
[ "$blad" = 0 ] && echo "wynik: bez błędów" || echo "wynik: są błędy"
exit "$blad"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `capacitor` · danaco-id-1248 · plik `scripts/kontrola-apk.sh`
