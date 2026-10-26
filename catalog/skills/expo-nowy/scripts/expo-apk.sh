#!/bin/sh
# skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: scripts/expo-apk.sh
# Lokalna budowa APK z projektu Expo: prebuild android (gdy brak), NDK zainstalowany na serwerze zamiast
# domyślnego 27.1 (SDK tylko do odczytu), Gradle z 4 wątkami. Release jest podpisany kluczem debug z szablonu.
set -eu
projekt="${1:?użycie: expo-apk.sh <katalog projektu> [architektura, np. x86_64 lub arm64-v8a]}"
arch="${2:-arm64-v8a}"
SDK=/danaco-nexus/danaco-programs/code/android/sdk
. /danaco-nexus/danaco-programs/bin/.zapis-konta.sh
export ANDROID_HOME="$SDK" ANDROID_SDK_ROOT="$SDK"
export JAVA_HOME="${JAVA_HOME:-/danaco-nexus/danaco-programs/code/java/jdk-21}"
export __UNSAFE_EXPO_HOME_DIRECTORY="${__UNSAFE_EXPO_HOME_DIRECTORY:-$DANACO_KONTO/expo-dom}"
export EXPO_NO_TELEMETRY=1 CI=1 NODE_ENV=production
mkdir -p "$__UNSAFE_EXPO_HOME_DIRECTORY"
cd "$projekt"
[ -d android ] || ./node_modules/.bin/expo prebuild --platform android --no-install >&2
ndk=$(ls "$SDK/ndk" | sort -V | tail -1)
grep -q '^ndkVersion=' android/gradle.properties || printf '\nndkVersion=%s\n' "$ndk" >> android/gradle.properties
cd android
log=build-expo-apk.log
if ! nice -n 10 ./gradlew assembleRelease --max-workers=4 --no-daemon -q -PreactNativeArchitectures="$arch" > "$log" 2>&1; then
  grep -v '^w:' "$log" | tail -20 >&2; exit 1
fi
apk=app/build/outputs/apk/release/app-release.apk
echo "$(pwd)/$apk"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `expo-nowy` · danaco-id-1250 · plik `scripts/expo-apk.sh`
