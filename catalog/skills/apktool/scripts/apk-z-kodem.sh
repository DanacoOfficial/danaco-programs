#!/bin/sh
# skill: apktool · danaco-id: danaco-id-0932 · program: apktool · plik: scripts/apk-z-kodem.sh
# Buduje niepodpisany APK z manifestem, zasobem tekstowym i klasą w classes.dex (aapt2, d8, javac z SDK),
# jako materiał do prób apktool, gdy nie ma APK klienta. Wynik: <katalog>/test-android.apk.
set -eu
WORK="${1:-./apk-testowy}"
SDK=/danaco-nexus/danaco-programs/code/android/sdk
BT=$SDK/build-tools/36.0.0
JDK=/danaco-nexus/danaco-programs/code/java/jdk-21
mkdir -p "$WORK/res/values" "$WORK/klasy" "$WORK/flat"
cd "$WORK"
cat > AndroidManifest.xml <<'MANIFEST'
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="pl.danaco.testowy" android:versionCode="1" android:versionName="1.0">
    <uses-sdk android:minSdkVersion="24" android:targetSdkVersion="36" />
    <uses-permission android:name="android.permission.INTERNET" />
    <application android:label="@string/nazwa_aplikacji">
        <activity android:name=".GlownaAktywnosc" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
MANIFEST
printf '<?xml version="1.0" encoding="utf-8"?>\n<resources><string name="nazwa_aplikacji">Testowy Nexus</string></resources>\n' > res/values/strings.xml
mkdir -p zrodla/pl/danaco/testowy
printf 'package pl.danaco.testowy;\npublic class GlownaAktywnosc {\n    private int licznik = 0;\n    public int zwiekszLicznik() { return ++licznik; }\n}\n' > zrodla/pl/danaco/testowy/GlownaAktywnosc.java
"$JDK/bin/javac" --release 17 -d klasy zrodla/pl/danaco/testowy/GlownaAktywnosc.java
JAVA_HOME=$JDK "$BT/d8" --min-api 24 --output . klasy/pl/danaco/testowy/GlownaAktywnosc.class
"$BT/aapt2" compile --dir res -o flat
"$BT/aapt2" link -o test-android.apk --manifest AndroidManifest.xml -I "$SDK/platforms/android-36/android.jar" flat/*.flat
zip -qj test-android.apk classes.dex
echo "$(pwd)/test-android.apk"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
