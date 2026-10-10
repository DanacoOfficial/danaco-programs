---
name: apktool
description: "Rozpakowuje gotowy plik APK do czytelnego AndroidManifest.xml, zasobów res/ i kodu smali, a po zmianach składa go z powrotem (Apktool 3.0.3, działa offline z wbudowanym frameworkiem Androida). Używaj zawsze, gdy zadanie brzmi: pokaż manifest albo uprawnienia tej aplikacji, podmień tekst, ikonę lub zasób w APK, przetłumacz aplikację bez źródeł, złóż APK po poprawce, sprawdź, co zawiera APK klienta, zmień nazwę wyświetlaną aplikacji, także gdy użytkownik nie wymienia apktool. Czytelny kod Java z APK daje jadx, nie apktool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0932
  program: apktool
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "3.0.3"
---

# apktool — rozpakowanie i ponowne złożenie APK

Apktool dekoduje binarny manifest i tabelę zasobów do zwykłego XML, kod DEX do asemblera smali,
a polecenie `b` buduje z tego katalogu nowy APK. To narzędzie do zmian w gotowej aplikacji; do
czytania logiki w Javie służy `jadx`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `apktool` → JDK 21 + `/danaco-nexus/danaco-programs/kod/apktool/program/apktool_3.0.3.jar` |
| smali/baksmali | 3.0.9-dev |
| framework Androida | wbudowany w JAR, rozpakowywany do katalogu `-p` przy pierwszym użyciu (bez sieci) |
| aapt2 do budowy | wbudowany w JAR |
| wynik `b` | APK **niepodpisany** — przed instalacją `zipalign` i `apksigner` (skill `adb`) |

## Kiedy apktool, a kiedy inny program

- **apktool** — zmiana zasobów, manifestu lub smali i ponowne złożenie; czytelny manifest cudzego APK.
- **jadx** — zrozumienie logiki: dekompilacja do Javy (bez składania z powrotem).
- **aapt2** (alias `adb`) — szybkie metadane i uprawnienia bez rozpakowania (`aapt2 dump badging`).
- **bundletool** — pliki AAB i zestawy APK.
- **ghidra-headless** — biblioteki natywne `.so`.

## Zasady pracy

1. **Zawsze `-p <katalog>`** przy `d`, `b` i `lf`. Bez tego framework trafia do `XDG_DATA_HOME`
   konta; w piaskownicy Nexusa ten katalog jest tylko do odczytu, a JVM ignoruje zmianę `HOME`.
2. **Katalog wyjściowy nie może istnieć** — `d` bez `-f` kończy się kodem 1 i komunikatem
   `Destination directory … already exists`.
3. **Nie zmieniaj podpisu w miejscu**: złożony APK ma inny skrót, więc stary podpis z `META-INF/`
   jest nieważny. Podpisz nowym kluczem — telefon odrzuci aktualizację aplikacji podpisanej innym
   kluczem (`INSTALL_FAILED_UPDATE_INCOMPATIBLE`).
4. Duże APK: `-j 4` (serwer jest współdzielony) i `-s` lub `-r`, gdy potrzebna tylko jedna część.

## Przepisy

Materiał wejściowy tworzy `$SKILL_DIR/scripts/apk-z-kodem.sh` (manifest z etykietą `@string/…`,
uprawnienie INTERNET, jedna klasa w `classes.dex`).

### Rozpakowanie: manifest, zasoby, smali

```bash przepis
"$SKILL_DIR/scripts/apk-z-kodem.sh" wejscie >/dev/null
apktool d -p ./ramki -o rozp wejscie/test-android.apk >/dev/null
grep -o 'android:label="[^"]*"' rozp/AndroidManifest.xml
grep -o 'Testowy Nexus' rozp/res/values/strings.xml
grep -m1 -o '.method public zwiekszLicznik()I' rozp/smali/pl/danaco/testowy/GlownaAktywnosc.smali
# oczekiwane: android:label="@string/nazwa_aplikacji"
# oczekiwane: Testowy Nexus
# oczekiwane: .method public zwiekszLicznik()I
```

### Podmiana zasobu i ponowne złożenie

```bash przepis
"$SKILL_DIR/scripts/apk-z-kodem.sh" wejscie >/dev/null
apktool d -p ./ramki -o rozp wejscie/test-android.apk >/dev/null
sed -i 's/Testowy Nexus/Sklep Danaco/' rozp/res/values/strings.xml
apktool b -p ./ramki -o zlozony.apk rozp 2>&1 | grep -o 'Built apk into: zlozony.apk'
aapt2 dump badging zlozony.apk | grep application-label:
# oczekiwane: Built apk into: zlozony.apk
# oczekiwane: application-label:'Sklep Danaco'
```

Po złożeniu: `zipalign -f -P 16 4 zlozony.apk wyr.apk`, potem `apksigner sign` (skill `adb`).
Kontrolę logiki po zmianie smali zrób `jadx -d kontrola zlozony.apk`.

### Sam manifest i istniejący katalog wyjściowy

```bash przepis
"$SKILL_DIR/scripts/apk-z-kodem.sh" wejscie >/dev/null
apktool d -p ./ramki --only-manifest -o manifest wejscie/test-android.apk >/dev/null 2>&1
grep -o 'android.permission.INTERNET' manifest/AndroidManifest.xml
if apktool d -p ./ramki -o manifest wejscie/test-android.apk > blad.txt 2>&1; then echo nadpisano; else echo "kod $?"; fi
grep -o 'already exists' blad.txt
apktool lf -p ./ramki | grep -o '1.apk'
# oczekiwane: android.permission.INTERNET
# oczekiwane: kod 1
# oczekiwane: already exists
# oczekiwane: 1.apk
```

`--only-manifest` nie rozwiązuje własnych zasobów aplikacji: `android:label` zostaje surową wartością
szesnastkową (ostrzeżenie `W: Could not decode attribute value`). Wystarcza do uprawnień, pakietu
i komponentów.

## Opcje warte zapamiętania

| Opcja | Działanie |
|---|---|
| `d -s` / `--no-src` | bez smali (kopiuje surowy `classes.dex`) — szybko, gdy zmieniasz tylko zasoby |
| `d -r` / `--no-res` | bez dekodowania zasobów — tylko smali |
| `d --keep-broken-res` | dekoduje mimo błędnych zasobów (trzeba je poprawić przed `b`) |
| `d --match-original` | pliki jak najbliżej oryginału, ale blokuje ponowną budowę |
| `b --debuggable` | ustawia `android:debuggable="true"` (debugowanie cudzej aplikacji na emulatorze) |
| `b --net-sec-conf` | dodaje konfigurację bezpieczeństwa sieci (zaufanie certyfikatom użytkownika do analizy ruchu) |
| `b --no-apk` | tylko pliki pośrednie w `build/`, bez pliku `.apk` |
| `if <framework-res.apk>` | framework producenta — dla aplikacji systemowych z zasobami OEM |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `already exists. Use -f` | katalog wyjściowy istnieje | `-f` albo nowa nazwa |
| `INSTALL_PARSE_FAILED_NO_CERTIFICATES` | złożony APK jest niepodpisany | `zipalign`, potem `apksigner` |
| `Could not decode attribute value` | `--only-manifest` albo brak frameworka OEM | pełne `d` albo `apktool if` |
| błąd zapisu frameworka w piaskownicy | brak `-p` | `-p ./ramki` w katalogu zadania |
| po `b` brak pliku `.apk` | użyto `--no-apk` | uruchom `b` bez tej flagi |

Typowe zastosowania: analiza aplikacji, przegląd bezpieczeństwa, podmiana tekstów, ikon i zasobów.

## Pliki paczki

- `scripts/apk-z-kodem.sh` — buduje mały, niepodpisany APK z zasobem i klasą; użyj, gdy potrzebny
  materiał do próby, a nie masz APK.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `apktool` · danaco-id-0932 · plik `SKILL.md`
