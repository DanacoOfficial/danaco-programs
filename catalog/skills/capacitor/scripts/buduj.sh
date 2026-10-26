#!/bin/bash
# skill: capacitor
# danaco-id: danaco-id-1248
# program: capacitor
# plik: scripts/buduj.sh
# Buduje z projektu Capacitor APK debug, AAB release i APK release (podpis z KS_PLIK, KS_HASLO, KS_ALIAS albo kluczem
# próbnym tworzonym w $TMPDIR) i wypisuje tabelę: wariant, czas, rozmiar, ścieżka. Ciężka próba: puszczaj przez ciezka-proba.sh.
# Użycie: buduj.sh KATALOG_PROJEKTU [debug|aab|apk-release|wszystko]   (domyślnie debug)
set -euo pipefail
PROJEKT="$(cd "${1:?użycie: buduj.sh KATALOG_PROJEKTU [debug|aab|apk-release|wszystko]}" && pwd)"
CO="${2:-debug}"
[ -x "$PROJEKT/android/gradlew" ] || { echo "brak $PROJEKT/android/gradlew - najpierw capacitor add android" >&2; exit 1; }
. /danaco-nexus/danaco-programs/bin/.zapis-konta.sh
export ANDROID_HOME="${ANDROID_HOME:-/danaco-nexus/danaco-programs/code/android/sdk}"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
export JAVA_HOME="${JAVA_HOME:-/danaco-nexus/danaco-programs/code/java/jdk-21}"

if [ "$CO" != "debug" ] && [ -z "${KS_PLIK:-}" ]; then
  KAT_KLUCZA="$(mktemp -d "${TMPDIR:-/tmp}/klucz-proby.XXXXXX")"
  trap 'rm -rf "$KAT_KLUCZA"' EXIT
  export KS_PLIK="$KAT_KLUCZA/proba.p12" KS_ALIAS=proba
  KS_HASLO="$(head -c 18 /dev/urandom | od -An -tx1 | tr -d ' \n')"; export KS_HASLO
  keytool -genkeypair -keystore "$KS_PLIK" -alias "$KS_ALIAS" -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=Klucz probny, O=Danaco, C=PL" -storepass:env KS_HASLO -keypass:env KS_HASLO >/dev/null 2>&1
  echo "klucz próbny: $KS_PLIK (usunięty po budowie; do sklepu użyj klucza przesyłania)" >&2
fi

cd "$PROJEKT/android"
mierz() {
  local nazwa="$1" zadanie="$2" wzorzec="$3" start koniec plik
  start=$(date +%s)
  nice -n 10 ./gradlew "$zadanie" --max-workers=4 --no-daemon -q >/dev/null 2>"${TMPDIR:-/tmp}/buduj-$$.log" \
    || { tail -n 25 "${TMPDIR:-/tmp}/buduj-$$.log" >&2; rm -f "${TMPDIR:-/tmp}/buduj-$$.log"; echo "budowa $nazwa nieudana" >&2; exit 1; }
  koniec=$(date +%s)
  rm -f "${TMPDIR:-/tmp}/buduj-$$.log"
  plik="$(find app/build/outputs -path "$wzorzec" -newer gradlew | head -n 1)"
  printf '%s\t%s s\t%s\t%s\n' "$nazwa" "$((koniec - start))" "$(du -b "$plik" | awk '{printf "%.2f MB", $1/1048576}')" "android/$plik"
}
printf 'wariant\tczas\trozmiar\tplik\n'
case "$CO" in
  debug) mierz "apk-debug" assembleDebug '*/debug/*.apk' ;;
  aab) mierz "aab-release" bundleRelease '*/release/*.aab' ;;
  apk-release) mierz "apk-release" assembleRelease '*/release/*.apk' ;;
  wszystko)
    mierz "apk-debug" assembleDebug '*/debug/*.apk'
    mierz "aab-release" bundleRelease '*/release/*.aab'
    mierz "apk-release" assembleRelease '*/release/*.apk' ;;
  *) echo "wariant: debug, aab, apk-release albo wszystko" >&2; exit 2 ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `capacitor` · danaco-id-1248 · plik `scripts/buduj.sh`
