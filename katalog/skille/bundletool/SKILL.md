---
name: bundletool
description: "bundletool 1.18.3 (Google, JDK 21) pracuje z pakietami Android App Bundle: waliduje AAB, pokazuje manifest i konfigurację, buduje z niego zestaw APK (.apks) albo podpisany uniwersalny APK do instalacji, liczy rozmiar pobrania, a z modułów składa AAB (build-bundle). Używaj zawsze, gdy AAB trzeba sprawdzić przed wysłaniem do Google Play, zamienić na APK do testów lub przekazania klientowi, albo gdy zestaw APK nie daje się zainstalować (brak podpisu, hasło bez prefiksu pass: lub file:)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0934
  program: bundletool
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "1.18.3"
---

# bundletool

Android App Bundle (AAB) to format wysyłki do Google Play, którego nie da się zainstalować wprost na
telefonie. `bundletool` zamienia go na APK i sprawdza, czy sklep go przyjmie. Dwa błędy kosztują
najwięcej: zestaw APK bez podpisu (powstaje bez błędu, ale nie da się go zainstalować) i hasło klucza
w złym zapisie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `bundletool` → `/danaco-nexus/danaco-programs/bin/bundletool`, wersja 1.18.3, JDK 21 |
| `aapt2`, `android.jar` | `/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0/aapt2`, `…/platforms/android-36/android.jar` |
| urządzenie | brak; `install-apks`, `get-device-spec` i `--connected-device` wymagają `adb` i telefonu |
| błędy | komunikat `[BT:1.18.3] Error: …` i ślad stosu Javy; kod wyjścia niezerowy |

## Podstawowe polecenia

| Zadanie | Polecenie |
|---|---|
| sprawdzenie AAB | `bundletool validate --bundle=app.aab` |
| manifest z AAB | `bundletool dump manifest --bundle=app.aab` |
| konfiguracja i zasoby | `bundletool dump config` / `dump resources --bundle=app.aab` |
| zestaw APK dla każdego urządzenia | `bundletool build-apks --bundle=app.aab --output=app.apks --mode=universal --ks=… ` |
| rozmiar pobrania | `bundletool get-size total --apks=app.apks` (CSV `MIN,MAX` w bajtach) |
| AAB z modułów | `bundletool build-bundle --modules=baza.zip --output=app.aab` |

## Przepisy

### Wersja

```bash przepis
bundletool version
# oczekiwane: 1.18.3
```

### Próbny AAB, walidacja i manifest

```bash przepis
bash "$SKILL_DIR/scripts/probny-aab.sh" proba.aab pl.danaco.proba
bundletool validate --bundle=proba.aab | grep -o 'Feature module: base'
bundletool dump manifest --bundle=proba.aab | grep -o 'package="pl.danaco.proba"'
# oczekiwane: Feature module: base
# oczekiwane: package="pl.danaco.proba"
```

### AAB na podpisany uniwersalny APK z kontrolą

```bash przepis
export HASLO=$(head -c 12 /dev/urandom | od -An -tx1 | tr -d ' \n')
keytool -genkeypair -keystore klucz.keystore -alias klucz -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass:env HASLO -keypass:env HASLO -dname "CN=Proba, O=Danaco, C=PL" > /dev/null 2>&1
bash "$SKILL_DIR/scripts/probny-aab.sh" proba.aab pl.danaco.proba
bash "$SKILL_DIR/scripts/aab-na-apk.sh" proba.aab klucz.keystore klucz
# oczekiwane: walidacja: poprawny AAB
# oczekiwane: podpis: zgodny
# oczekiwane: rozmiar pobrania
```

### Zestaw APK bez podpisu to pułapka

```bash przepis
bash "$SKILL_DIR/scripts/probny-aab.sh" proba.aab pl.danaco.proba
bundletool build-apks --bundle=proba.aab --output=n.apks --mode=universal 2>&1 | grep -o "won't be signed"
bundletool build-apks --bundle=proba.aab --output=n.apks --mode=universal 2>&1 | grep -o 'already exists' || true
# oczekiwane: won't be signed
# oczekiwane: already exists
```

Ostrzeżenie `WARNING … won't be signed` nie zmienia kodu wyjścia; ponowne zapisanie do istniejącego pliku wymaga `--overwrite`.

### Hasło klucza wymaga prefiksu pass: lub file:

```bash przepis
bash "$SKILL_DIR/scripts/probny-aab.sh" proba.aab pl.danaco.proba
export HASLO=$(head -c 12 /dev/urandom | od -An -tx1 | tr -d ' \n')
keytool -genkeypair -keystore klucz.keystore -alias klucz -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass:env HASLO -keypass:env HASLO -dname "CN=Proba, O=Danaco, C=PL" > /dev/null 2>&1
bundletool build-apks --bundle=proba.aab --output=z.apks --ks=klucz.keystore --ks-key-alias=klucz \
  --ks-pass=env:HASLO --key-pass=env:HASLO 2>&1 | grep -o 'prefixed with "pass:" or "file:"' | head -1 || true
# oczekiwane: prefixed with "pass:" or "file:"
```

W odróżnieniu od `keytool` i `bubblewrap` (zmienne środowiskowe) bundletool przyjmuje hasło tylko jako
`pass:TEKST` albo `file:ŚCIEŻKA`; plik z hasłem trzymaj z prawami 0600 (`references/aab-i-apks.md`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| APK się nie instaluje | `build-apks` bez `--ks` | podpis kluczem: `scripts/aab-na-apk.sh` |
| `Passwords must be prefixed` | `env:` lub goły tekst | `--ks-pass=file:plik` |
| `File '….apks' already exists` | istniejący wynik | `--overwrite` |
| tryb domyślny daje kilka plików APK | `--mode` domyślny to podział na warianty | `--mode=universal` do jednego pliku |
| `validate` zgłasza brak modułu | zły układ zip modułu | w module `manifest/AndroidManifest.xml` (proto) |
| `get-device-spec` i `install-apks` kończą się błędem | brak `adb` i telefonu | test na urządzeniu lub emulatorze |
| ślad stosu Javy przy błędzie użycia | zwykły sposób raportowania | czytaj pierwszy wiersz `[BT:…] Error:` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/aab-i-apks.md` | tryby `build-apks`, podpis, rozmiar, wyodrębnienie APK, poprawny układ modułu |
| `references/test-na-urzadzeniu.md` | instalacja z AAB na telefonie lub emulatorze: specyfikacja urządzenia, `install-apks` |
| `scripts/probny-aab.sh` | minimalny poprawny AAB bez Gradle, do prób i testów skryptów |
| `scripts/aab-na-apk.sh` | walidacja, podpisany uniwersalny APK, kontrola podpisu i rozmiar pobrania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bundletool` · danaco-id-0934 · plik `SKILL.md`
