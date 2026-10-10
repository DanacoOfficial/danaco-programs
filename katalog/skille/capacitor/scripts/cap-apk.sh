#!/bin/sh
# skill: capacitor · danaco-id: danaco-id-1248 · program: capacitor · plik: scripts/cap-apk.sh
# Buduje APK z katalogu android/ projektu Capacitor przez Gradle Wrapper ze zmiennymi serwera
# (SDK, JDK 21, GRADLE_USER_HOME konta) i najwyżej 4 wątkami, bo serwer dzielą równoległe zadania.
set -eu
projekt="${1:?użycie: cap-apk.sh <katalog projektu> [debug|release]}"
wariant="${2:-debug}"
[ -x "$projekt/android/gradlew" ] || { echo "brak $projekt/android/gradlew - najpierw capacitor add android" >&2; exit 1; }
. /danaco-nexus/danaco-programs/bin/.zapis-konta.sh
export ANDROID_HOME="${ANDROID_HOME:-/danaco-nexus/danaco-programs/kod/android/sdk}"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
export JAVA_HOME="${JAVA_HOME:-/danaco-nexus/danaco-programs/kod/java/jdk-21}"
case "$wariant" in
  debug) zadanie=assembleDebug ;;
  release) zadanie=assembleRelease ;;
  *) echo "wariant: debug albo release" >&2; exit 2 ;;
esac
cd "$projekt/android"
nice -n 10 ./gradlew "$zadanie" --max-workers=4 --no-daemon -q
find app/build/outputs/apk -name '*.apk' -print
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
