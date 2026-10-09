#!/bin/bash
# Buduje najprostszy mozliwy APK recznie narzedziami android-sdk (bez Gradle, bez podpisu),
# wylacznie do celow testowych apktool/jadx. Nie jest instalowalny na urzadzeniu (brak podpisu),
# ale ma poprawna strukture (manifest, zasoby, jeden plik DEX) do zdekodowania i ponownego
# zlozenia - przydatne, gdy klient nie dostarczyl wlasnego APK do analizy/demonstracji.
#
# Uzycie: buduj-apk.sh [katalog_roboczy]
# Wynik: <katalog_roboczy>/test-android.apk
set -e

WORK="${1:-./apk-testowy}"
SDK=/danaco-nexus/danaco-programs/kod/android/sdk
BT=$SDK/build-tools/36.0.0
JAVAC=/danaco-nexus/danaco-programs/kod/java/jdk-21/bin/javac
ANDROID_JAR=$SDK/platforms/android-36/android.jar

mkdir -p "$WORK/res/values"
WORK="$(readlink -f "$WORK")"   # sciezka bezwzgledna - ponizej nastepuje "cd", a WORK jest
                                 # jeszcze uzywany na koncu skryptu do wypisania wyniku
cd "$WORK"

cat > AndroidManifest.xml << 'EOF'
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="pl.danaco.testowy"
    android:versionCode="1"
    android:versionName="1.0">
    <uses-sdk android:minSdkVersion="21" android:targetSdkVersion="34" />
    <application android:label="@string/nazwa_aplikacji">
        <activity android:name=".GlownaAktywnosc" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
EOF

cat > res/values/strings.xml << 'EOF'
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="nazwa_aplikacji">Testowy Nexus</string>
</resources>
EOF

# Prosta klasa bez zaleznosci od API Androida - wystarczy jako material do dekompilacji,
# nie musi dziedziczyc po Activity, bo APK nigdy nie bedzie instalowany ani uruchamiany.
cat > GlownaAktywnosc.java << 'EOF'
package pl.danaco.testowy;

public class GlownaAktywnosc {
    private int licznik = 0;

    public int zwiekszLicznik() {
        licznik = licznik + 1;
        return licznik;
    }

    public static String opis() {
        return "Material testowy do apktool/jadx";
    }
}
EOF

echo "== kompilacja klasy =="
mkdir -p klasy
"$JAVAC" -d klasy GlownaAktywnosc.java

echo "== dex (d8) =="
"$BT/d8" --output . klasy/pl/danaco/testowy/GlownaAktywnosc.class

echo "== aapt2 compile zasobow =="
mkdir -p skompilowane
"$BT/aapt2" compile --dir res -o skompilowane

echo "== aapt2 link =="
"$BT/aapt2" link -o niepodpisany.apk \
  --manifest AndroidManifest.xml \
  -I "$ANDROID_JAR" \
  skompilowane/*.flat \
  --auto-add-overlay

echo "== dolozenie classes.dex do archiwum apk =="
cp niepodpisany.apk test-android.apk
zip -j test-android.apk classes.dex

echo "== wynik =="
ls -la "$WORK/test-android.apk"
unzip -l "$WORK/test-android.apk"
