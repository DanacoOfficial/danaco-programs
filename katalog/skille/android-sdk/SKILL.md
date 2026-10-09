---
name: android-sdk
description: Android SDK w /danaco-nexus/danaco-programs/kod/android/sdk — build-tools 35.0.0/36.0.0 (aapt2, d8, aidl, apksigner, zipalign), platforms/android-36, NDK 28.2.13676358, CMake 3.22.1 (budowa natywna React Native/Expo, NDK), cmdline-tools (avdmanager, apkanalyzer, lint, sdkmanager). To SDK do BUDOWY aplikacji; emulator strefy android ma osobne SDK (/danaco-nexus/danaco-programs/kod/android-emulator/program/sdk). Sięgaj po ten skill, gdy trzeba skompilować interfejs AIDL do Javy (`aidl`), przekompilować bajtkod .class do .dex (`d8`), przeanalizować rozmiar/zawartość APK (`apkanalyzer`), sprawdzić jakość kodu Android (`lint`), albo ustalić poprawne `ANDROID_HOME`/wersje zainstalowanych komponentów dla `gradle`/`flutter`/`fastlane`. Do `adb`, `apksigner`, `zipalign`, `aapt2 dump badging` i podpisywania/diagnostyki APK sięgaj po skill **`sdk`** — ten skill go NIE powtarza, tylko wskazuje.
---

# android-sdk — Android SDK: build-tools, platforms, cmdline-tools (bez adb — patrz `sdk`)

## 1. Do czego służy, mocne strony, kiedy NIE używać

`/danaco-nexus/danaco-programs/kod/android/sdk` to standardowa instalacja Android SDK od Google: **build-tools** w
dwóch wersjach (**35.0.0** i **36.0.0**), **platforms/android-36** (biblioteki `android.jar` do kompilacji
kodu Java/Kotlin pod konkretne API), **platform-tools** (adb, fastboot — opisane w skillu `sdk`, nie tutaj)
i **cmdline-tools/latest** (`sdkmanager`, `avdmanager`, `apkanalyzer`, `lint`, `d8`, `r8`, `retrace`,
`profgen`, `resourceshrinker`, `screenshot2`). To jest ODRĘBNA instalacja od `android-emulator` (który ma
własne, samodzielne SDK z systemem obrazu — patrz ten skill) — nie miesza obu katalogów.

**Mocne strony konkretnie istotne dla pracy agenta na Danaco:**
- **`aidl`** — kompiluje plik interfejsu `.aidl` (Android Interface Definition Language, używany do
  komunikacji między procesami/usługami Android) do gotowego kodu Java ze stubami klienta/serwera —
  sprawdzone w próbie: prosty interfejs z jedną metodą (`dodaj(int,int)`) skompilowany w < 1 s do
  kompletnej klasy Java z `Stub`, `Proxy`, obsługą `Parcel`/`Binder`.
- **`d8`** — kompiluje bajtkod JVM (`.class`) do formatu `.dex` używanego przez Android Runtime —
  sprawdzone: `javac` prostej klasy + `d8 --output . Proba.class` → `classes.dex` (712 B) w < 1 s; to
  ostatni krok przed spakowaniem klas do APK (za `d8` idzie `aapt2`/`apksigner`/`zipalign` — skill `sdk`).
- **`avdmanager`** — tworzenie/listowanie profili urządzeń wirtualnych (AVD) używanych przez emulator
  (skill `android-emulator`); `list device`/`list target` DZIAŁAJĄ bez pobierania niczego (czysto lokalny
  spis profili sprzętowych i zainstalowanych platform) — sprawdzone: `list target` pokazuje
  `android-36` (API 36.0, extension level 17) już zainstalowane, `list device` wypisuje kilkadziesiąt
  predefiniowanych profili urządzeń Google (Pixel, Automotive, Wear, TV...) bez sieci.
- **`lint`** (9.4.0-rc01, sprawdzone `lint --version`) — statyczna analiza projektu Android (zasoby
  nieużywane, problemy dostępności, wersje API) — działa na PROJEKCIE (katalog z `build.gradle`), nie na
  pojedynczym pliku; nie testowano na realnym projekcie (poza zakresem tej próby — brak projektu Android
  na serwerze do analizy).
- **`apkanalyzer`** — rozkłada istniejący plik `.apk`/`.aab` na rozmiary sekcji (DEX, zasoby, natywne
  biblioteki), manifest, listę metod — sprawdzone tylko `--help` (brak pliku `.apk` na tym serwerze do
  analizy w tej próbie — jeśli klient dostarczy APK do przeglądu rozmiaru/zawartości, to jest właściwe
  narzędzie: `apkanalyzer apk summary plik.apk`, `apkanalyzer dex packages plik.apk`).

**Kiedy NIE używać / czym zastąpić:**
- **`adb`, `apksigner`, `zipalign`, `aapt2 dump badging`** — to zakres skilla **`sdk`**, ma już
  udokumentowane, przetestowane przepisy na realnym APK Danaco; nie duplikuj tej pracy tutaj.
- **Do uruchomienia emulatora** — sam SDK nie ma obrazu systemowego (sprawdzone: brak katalogu
  `system-images` w tej instalacji) — do emulacji użyj skilla **`android-emulator`**, który ma WŁASNY,
  samodzielny SDK z obrazem już na dysku.
- **`sdkmanager` do sprawdzenia/instalacji pakietów** — DEPRECATED; przy każdym wywołaniu (nawet
  `--help`) sięga po nowe narzędzie „Android CLI” i pobiera je (ok. 160–250 MB, z JRE) do
  `$ANDROID_USER_HOME/cli/` (nakładka: `$DANACO_KONTO/android`, czyli `/danaco-nexus/danaco-cache/konta/<konto>/android`;
  sprawdzone 02.10.2026: 160 MB u `admin`). `sdkmanager --list_installed` działa od 02.10.2026 na każdym
  koncie i w piaskownicy Nexusa: Android CLI dostaje **katalog cieniowy konta**
  (`$DANACO_KONTO/android-sdk-cien` — własne `.sdk`, `.temp`, `.knownPackages`, reszta to dowiązania do SDK
  tylko do odczytu), więc SDK się nie zmienia. Najszybszy spis bez sieci: `ls`/`source.properties`
  (przepis 4); instalację składnika zleca się administratorowi.
- **Do budowy pełnej aplikacji Gradle/Flutter od zera** — to inne skille (`gradle`, `flutter`), które SAME
  wywołują potrzebne narzędzia z tego SDK w tle przez `ANDROID_HOME`.

## 2. Uruchamianie na serwerze Nexusa

```
export ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk
export ANDROID_SDK_ROOT="$ANDROID_HOME"     # starsza zmienna, niektóre narzędzia (np. fastlane) czytają obie
```
Sam katalog `android-sdk` NIE jest jednym poleceniem w PATH — to zbiór narzędzi pod różnymi ścieżkami:

| Narzędzie | Ścieżka |
|---|---|
| `aidl`, `d8`, `aapt2`, `apksigner`, `zipalign` | `$ANDROID_HOME/build-tools/36.0.0/` (albo `35.0.0/`) |
| `avdmanager`, `apkanalyzer`, `lint`, `sdkmanager`, `r8`, `retrace`, `profgen` | `$ANDROID_HOME/cmdline-tools/latest/bin/` |
| `adb`, `fastboot` | `$ANDROID_HOME/platform-tools/` (opisane w skillu `sdk`) |
| `android.jar` (do kompilacji przeciw API) | `$ANDROID_HOME/platforms/android-36/android.jar` |
| `cmake`, `ninja` (budowa natywna AGP: React Native/Expo, `externalNativeBuild`) | `$ANDROID_HOME/cmake/3.22.1/bin/` (od 03.10.2026) |

**Dwa SDK na serwerze.** To SDK służy do budowy aplikacji (Gradle/AGP, Flutter, React Native). Strefa
`android` (skill `android-emulator`) uruchamia urządzenia z **osobnego** SDK emulatora
`/danaco-nexus/danaco-programs/kod/android-emulator/program/sdk` (emulator, obraz `android-35;google_apis;x86_64`,
własne platform-tools) — obrazów systemu ani emulatora tu nie ma i nie dokłada się ich.

**Skąd czyta, dokąd pisze (stan 02.10.2026).** SDK (`/danaco-nexus/danaco-programs/kod/android/sdk`) należy do
`root` i jest w całości tylko do odczytu, także `.sdk` (zapis grupowy `.sdk/refs` z poprawki P2 wycofany —
zasada właściciela: programy jak `/usr`, bez zapisu przy pracy). Android CLI (`sdkmanager`) przy każdym
wywołaniu otwiera do zapisu `<sdk>/.sdk/lock` i odświeża indeks w `.sdk/refs` i `.sdk/objects`, dlatego
nakładka `bin/sdkmanager` przekazuje mu `--sdk_root=$DANACO_KONTO/android-sdk-cien` (katalog cieniowy,
odświeżany przy każdym wywołaniu; `--sdk_root` wskazujący SDK programów też tam trafia). Stan narzędzi (`debug.keystore`, Android CLI, profile AVD) idzie do
`ANDROID_USER_HOME`: nakładki `sdkmanager`, `avdmanager`, `adb` ustawiają go na `$DANACO_KONTO/android`
(pomocnik `bin/.zapis-konta.sh`: `/danaco-nexus/danaco-cache/konta/<konto>`, a w piaskownicy Nexusa, gdzie
`/danaco-nexus/danaco-cache` jest tylko do odczytu — katalog domowy zadania). Pamięć Gradle — przepis 10. Każdy
składnik, którego brakuje (inna platforma, NDK, build-tools), AGP próbuje dociągnąć do SDK i kończy się
`The SDK directory is not writable` — to sygnał do administratora, nie do obchodzenia.

## 3. Przegląd opcji istotnych w praktyce

**`aidl`** (build-tools) — najczęściej używane flagi (z `--help`, sprawdzone):
- `--lang={java|cpp|ndk|rust}` — docelowy język (domyślnie Java bez flagi, w trybie prostym).
- `-I DIR` — ścieżka bazowa wyszukiwania pakietów `import`; **musi obejmować katalog nadrzędny wobec
  struktury pakietu** pliku wejściowego (patrz pułapka 1).
- `-o DIR` — katalog wyjściowy dla wygenerowanych plików.
- `--checkapi={compatible|equal}` — porównanie dwóch zrzutów API (kontrola zgodności wstecznej interfejsu).

**`d8`** — najczęściej: `--output DIR plik1.class plik2.class ...` (albo `.jar`); `--release`/`--debug`
(domyślnie debug — więcej informacji diagnostycznych w `.dex`), `--min-api N` (docelowe minimalne API,
wpływa na to, jakie konstrukcje językowe są desugarowane).

**`avdmanager`** — `list target` (zainstalowane platformy), `list device` (predefiniowane profile
sprzętowe — bez pobierania), `list avd` (utworzone profile urządzeń), `create avd -n NAZWA -k PAKIET`
(tworzy profil — wymaga zainstalowanego `system-images;android-XX;...`, którego W TEJ instalacji SDK
NIE MA — patrz sekcja 1, użyj `android-emulator` do emulacji).

**`apkanalyzer`** — czasowniki: `apk` (summary, file-size, download-size), `dex` (packages, references),
`manifest` (application-id, version-name, min-sdk), `resources`, `files`. Przykład:
`apkanalyzer apk summary aplikacja.apk` → nazwa pakietu, kod i nazwa wersji w jednej linii.

## 4. Przetestowane przepisy

Próby w `/danaco/nexus/skille-robocze/android-sdk/proby/`.

### Przepis 1 — kompilacja interfejsu AIDL do Javy
```bash
mkdir -p pl/danaco/proba
cat > pl/danaco/proba/IProba.aidl << 'EOF'
package pl.danaco.proba;
interface IProba {
    int dodaj(int a, int b);
}
EOF
/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0/aidl -I. -o. pl/danaco/proba/IProba.aidl
```
**Wynik próby:** wygenerowany `pl/danaco/proba/IProba.java` (ok. 80 linii) w < 1 s — kompletna klasa
z `IProba.Stub` (implementacja serwera), `IProba.Stub.Proxy` (klient), obsługą `Parcel`/`Binder` i
transakcji AIDL. Sprawdź: plik zawiera `TRANSACTION_dodaj` i metodę `dodaj` w interfejsie oraz w `Proxy`.

### Przepis 2 — kompilacja .class do .dex
```bash
javac Proba.java                                    # zwykla kompilacja JVM
/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0/d8 --output . Proba.class
```
**Wynik próby:** `classes.dex` (712 B) w < 1 s dla jednej trywialnej klasy. Sprawdź: plik istnieje i ma
rozmiar > 0; przy większej liczbie klas `d8` przyjmuje wiele plików `.class`/`.jar` naraz i scala je w
jeden `classes.dex` (albo więcej, przy przekroczeniu limitu metod na plik DEX — multidex).

### Przepis 3 — spis profili urządzeń i platform bez pobierania
```bash
export ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk
PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
avdmanager list target
avdmanager list device | head -30
```
**Wynik próby:** `list target` → `android-36` (API 36.0, extension level 17) — jedyna zainstalowana
platforma; `list device` → kilkadziesiąt profili (`Pixel`, `Automotive`, `Wear`, `TV`...) bez śladu
pobierania sieciowego (czysto lokalna baza definicji sprzętowych dołączona do `cmdline-tools`).
`avdmanager list avd` → puste (brak utworzonych profili — normalne, ta instalacja SDK nie ma obrazu
systemowego, więc `create avd` tu i tak by zawiodło, patrz sekcja 1).

### Przepis 4 — spis zainstalowanych komponentów BEZ `sdkmanager` (bezpieczne, bez pobierania)
```bash
ls /danaco-nexus/danaco-programs/kod/android/sdk/build-tools/       # 35.0.0  36.0.0
ls /danaco-nexus/danaco-programs/kod/android/sdk/platforms/          # android-36
ls /danaco-nexus/danaco-programs/kod/android/sdk/ndk/                # 28.2.13676358 (od 02.10.2026, dla Fluttera 3.47)
ls /danaco-nexus/danaco-programs/kod/android/sdk/cmake/              # 3.22.1 (od 03.10.2026: cmake, ninja, ctest, cpack)
grep Pkg.Revision /danaco-nexus/danaco-programs/kod/android/sdk/ndk/*/source.properties
cat /danaco-nexus/danaco-programs/kod/android/sdk/platforms/android-36/build.prop | head -5
```
**Wynik próby:** natychmiastowa, dokładna lista bez żadnego ryzyka pobrania — to jest ZALECANY sposób
sprawdzenia „co jest zainstalowane” na tym serwerze (patrz pułapka 3 poniżej — kontrast z `sdkmanager`).

### Przepis 5 — diagnostyka pułapki `sdkmanager` (dokumentacja problemu, nie do powtarzania bez potrzeby)
```bash
du -sh "$ANDROID_USER_HOME/cli" 2>&1   # PRZED
sdkmanager --help                       # albo --list, --version - KAŻDE wywołanie może pobrać
du -sh "$ANDROID_USER_HOME/cli" 2>&1   # PO
```
**Wynik próby 01.10.2026:** pobranie Android CLI (`cli/bundles/.../main.jar` + JRE) ok. 248 MB po samym
`--help` — ostrzeżenie „`sdkmanager` deprecated, użyte zostanie Android CLI” w stderr poprzedza pobranie.
Od 01.10.2026 nakładka kieruje to do `$ANDROID_USER_HOME` (nie do `~`). **02.10.2026:** `sdkmanager
--list_installed` działa przez katalog cieniowy konta (próby: `agent`, `danaco-nexus`, piaskownica Nexusa;
0 zmian w `/danaco-nexus/danaco-programs`). Wołaj go wyłącznie z `bin` — `cmdline-tools/latest/bin/sdkmanager` wprost
kończy się `.sdk/lock: Read-only file system`.

### Przepis 6 — `lint --version` (kontrola dostępności, bez projektu)
```bash
timeout 20 /danaco-nexus/danaco-programs/kod/android/sdk/cmdline-tools/latest/bin/lint --version
```
**Wynik próby:** `lint: version 9.4.0-rc01 [16111833]` w kilka sekund (JVM start). Pełna analiza wymaga
realnego projektu Android z `build.gradle`/modułami — nie testowano na tym serwerze (brak takiego
projektu w zakresie tej próby); gdy projekt jest dostępny: `lint --check UnusedResources
sciezka/do/projektu`.

### Przepis 7 — kompletne APK bez Gradle: zasoby, Java, DEX (sprawdzone 01.10.2026)

Najmniejsza aplikacja (jedna aktywność z tekstem z zasobów) zbudowana samymi narzędziami SDK – dobre do
zrozumienia, co robi Gradle, do prostych aplikacji-narzędzi i diagnozy problemów budowy.
```bash
BT=/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0
JAR=/danaco-nexus/danaco-programs/kod/android/sdk/platforms/android-36/android.jar
# AndroidManifest.xml (package pl.danaco.witaj, minSdk 24, target 36, aktywność .Glowna z LAUNCHER),
# res/values/strings.xml (nazwa, tekst „Zażółć gęślą jaźń”), res/layout/glowna.xml (TextView),
# src/pl/danaco/witaj/Glowna.java (Activity, setContentView(R.layout.glowna))
aapt2 compile --dir res -o obj/res.zip                                   # zasoby → format pośredni
aapt2 link -I $JAR --manifest AndroidManifest.xml -o bin/niepodpisany.apk --java src obj/res.zip --auto-add-overlay
javac -source 17 -target 17 -classpath $JAR -d obj $(find src -name '*.java')      # Glowna + wygenerowane R
$BT/d8 --lib $JAR --min-api 24 --output bin $(find obj -name '*.class')  # 0,35 s → bin/classes.dex
(cd bin && zip -q -u niepodpisany.apk classes.dex)
unzip -l bin/niepodpisany.apk   # AndroidManifest.xml, res/layout/glowna.xml, resources.arsc, classes.dex
```
`aapt2 link --java src` generuje klasę `R` (identyfikatory zasobów) – musi powstać **przed** `javac`.
`d8` i `aidl` nie mają nakładek w `PATH` – wołaj je z `$BT/` (build-tools 36.0.0 albo 35.0.0).
Java 21 kompiluje z `-source 17 -target 17` (zgodne z D8); polskie znaki w `strings.xml` działają bez
dodatkowych ustawień (UTF-8).

### Przepis 8 — wyrównanie i podpis APK (v2 + v3) z hasłem z pliku

```bash
python3 -c "import secrets,os; os.umask(0o077); open('haslo-ks.txt','w').write(secrets.token_urlsafe(16))"
keytool -genkeypair -keystore podpis.jks -storepass:file haslo-ks.txt -keypass:file haslo-ks.txt \
  -alias danaco -keyalg RSA -keysize 3072 -validity 10000 -dname "CN=Danaco, O=Danaco, C=PL"
zipalign -f -P 16 4 bin/niepodpisany.apk bin/wyrownany.apk && zipalign -c -P 16 4 bin/wyrownany.apk   # OK
apksigner sign --ks podpis.jks --ks-pass file:haslo-ks.txt --ks-key-alias danaco --out bin/witaj.apk bin/wyrownany.apk
apksigner verify --verbose --print-certs bin/witaj.apk
# Verified using v2 scheme (APK Signature Scheme v2): true
# Verified using v3 scheme (APK Signature Scheme v3): true
# Number of signers: 1                                  → witaj.apk 12 778 B
```
Kolejność: **najpierw `zipalign`, potem `apksigner`** (podpis v2/v3 obejmuje cały plik – wyrównanie po
podpisie go unieważnia). `-P 16` wyrównuje biblioteki natywne do stron 16 kB (wymóg Androida 15+ dla
nowych aplikacji z kodem natywnym). Hasła magazynu kluczy – z pliku 600 (`:file`), nigdy w wierszu
poleceń. Klucz wydawniczy (`podpis.jks`) to najważniejszy sekret aplikacji – jego utrata uniemożliwia
aktualizacje w Google Play (poza Play App Signing); trzymaj kopię poza serwerem.

### Przepis 9 — kontrola gotowego APK

```bash
aapt2 dump badging bin/witaj.apk | head -4
# package: name='pl.danaco.witaj' versionCode='1' versionName='1.0' … compileSdkVersion='36'
# minSdkVersion:'24'  targetSdkVersion:'36'  application-label:'Witaj Danaco'
A=/danaco-nexus/danaco-programs/kod/android/sdk/cmdline-tools/latest/bin/apkanalyzer
$A apk summary bin/witaj.apk          # pl.danaco.witaj	1	1.0
$A apk download-size bin/witaj.apk    # 6640 (bajty po kompresji sklepu)
$A manifest print bin/witaj.apk       # pełny manifest po scaleniu
```
`apkanalyzer` nie ma nakładki w `PATH` – pełna ścieżka. Na serwerze **nie ma obrazów systemu
(`system-images`) ani emulatora** – aplikację uruchomisz na telefonie przez `adb install -r` (skill `sdk`)
albo w emulatorze na komputerze właściciela; pobranie obrazu systemu (ok. 1–2 GB) to decyzja właściciela.

### Przepis 10 — zmienne środowiska dla Gradle, Fluttera i narzędzi SDK

| Zmienna | Wartość na serwerze (konto admin) | Po co |
|---|---|---|
| `ANDROID_HOME`, `ANDROID_SDK_ROOT` | `/danaco-nexus/danaco-programs/kod/android/sdk` | Gradle/Flutter znajdują SDK |
| `ANDROID_USER_HOME` | `/danaco-nexus/danaco-cache/konta/admin/android` | `debug.keystore`, ustawienia AVD – poza zamkniętym `~` |
| `GRADLE_USER_HOME` | `/danaco-nexus/danaco-cache/konta/<konto>/gradle` (od 02.10.2026) | demony, dystrybucje i transformacje Gradle — prywatne dla konta |
| `GRADLE_RO_DEP_CACHE` | `/danaco-nexus/danaco-cache/gradle/caches` | wspólne zależności Maven/Google **tylko do odczytu**; brakujące Gradle pobiera do pamięci konta |
| `JAVA_HOME` | `/danaco-nexus/danaco-programs/kod/java/jdk-21` | JDK dla Gradle i `apksigner` |

Sesje uruchomione przez serwer aplikacji Claude mogą nie mieć tych zmiennych – wczytaj je:
`. /etc/profile.d/51-danaco-cache.sh` przed `gradle`/`flutter build apk` (nakładki `gradle`, `flutter`
i tak przestawiają starą wartość `GRADLE_USER_HOME=/danaco-nexus/danaco-cache/gradle` na katalog konta — wspólny
katalog dawał drugiemu kontu `IOException: Permission denied` na `daemon/<wersja>` z prawami 0700). Bez `ANDROID_USER_HOME` wtyczka Androida dla
Gradle sięga do `~/.android` (np. po `debug.keystore`), a dom konta jest zamknięty do zapisu – stąd
`Permission denied` przy pierwszej budowie (wniosek z konfiguracji serwera; nie powtarzano celowo).

## 5. Jakość, wydajność, limity

- **`aidl`/`d8` są natychmiastowe** dla małych plików (< 1 s) — sprawdzone; koszt rośnie z liczbą/
  rozmiarem klas przy `d8` na realnym projekcie (dziesiątki tysięcy metod → dłuższa desugaring/merge).
- **`sdkmanager` jest jedynym elementem tego SDK z realnym ryzykiem** (pobranie sieciowe, kilkaset MB
  do `$ANDROID_USER_HOME`, próba zapisu w SDK) — wszystkie inne narzędzia opisane tutaj są lokalne, deterministyczne, bez sieci.
- **`avdmanager list device`/`list target`** nie mają zauważalnego kosztu (ułamek sekundy, czysto lokalny
  odczyt plików XML dołączonych do `cmdline-tools`).

## 6. Pułapki i ich naprawa

1. **`aidl` wymaga, żeby ścieżka pliku pod `-I`/domyślnym katalogiem roboczym odpowiadała nazwie pakietu**
   — sprawdzone w tej próbie: plik `IProba.aidl` w bieżącym katalogu z `package pl.danaco.proba;` wewnątrz
   zawiódł („should be declared in a file called pl/danaco/proba/IProba.aidl”), dopóki plik nie został
   przeniesiony do `pl/danaco/proba/IProba.aidl` z `-I.` wskazującym na katalog NADRZĘDNY wobec `pl/`.
   **Naprawa:** zawsze twórz strukturę katalogów zgodną z pakietem PRZED wywołaniem `aidl`.
2. **`sdkmanager`/nowe „Android CLI” piszą do `ANDROID_USER_HOME` i do `<sdk>/.sdk`** — nakładka ustawia
   `ANDROID_USER_HOME=$DANACO_KONTO/android` (dom konta jest zamknięty) i katalog cieniowy SDK konta
   (`$DANACO_KONTO/android-sdk-cien`), więc indeks repozytorium i blokada trafiają do pamięci konta.
   Instalacja składnika przez katalog cieniowy kończy się błędem zapisu (dowiązania prowadzą do SDK
   `root`) — **brakujący składnik instaluje administrator** przy instalacji programu:
   `sudo env JAVA_HOME=… ANDROID_USER_HOME=/root/.android …/cmdline-tools/latest/bin/sdkmanager
   --sdk_root=/danaco-nexus/danaco-programs/kod/android/sdk '<pakiet>'`, potem `chown -R root:root`, `chmod -R go-w`.
3. **Ta instalacja SDK nie ma obrazów systemowych** — `avdmanager create avd` tutaj zawiedzie brakiem
   pakietu `system-images;android-XX;...`; do emulacji użyj **`android-emulator`** (osobny, samodzielny
   SDK z obrazem już zainstalowanym), nie próbuj instalować obrazu w TĘ instalację przez `sdkmanager`
   (kolejne niekontrolowane pobranie).
4. **Dwie równoległe wersje `build-tools`** (35.0.0 i 36.0.0) — jeśli projekt/Gradle wymaga konkretnej
   wersji `aapt2`/`d8`, podaj PEŁNĄ ścieżkę z numerem wersji, nie zakładaj, że „najnowsza” jest właściwa
   dla danego projektu (Gradle sam wybiera wersję z `build.gradle`, ale wywołania RĘCZNE tych narzędzi
   muszą wskazać konkretny katalog).

## 7. Łączenie z innymi programami serwera

- **`sdk`** — `adb`/`apksigner`/`zipalign`/`aapt2` na już zbudowanym/podpisanym APK; ten skill (`android-sdk`)
  dostarcza komponenty UŻYWANE PRZED tym etapem (kompilacja AIDL, `.class`→`.dex`) oraz narzędzia
  analityczne (`apkanalyzer`, `lint`) używane PO zbudowaniu.
- **`gradle`/`flutter`** — same wywołują `aapt2`/`d8`/`aidl` z tego SDK w tle przez `ANDROID_HOME` — ten
  skill przydaje się głównie do DIAGNOSTYKI („czym Gradle skompilował ten AIDL”) albo do RĘCZNYCH,
  pojedynczych operacji poza pełnym potokiem budowy.
- **`fastlane`** — akcja `gradle` w Fastfile korzysta z tego samego `ANDROID_HOME`; jeśli `fastlane`
  zgłasza brak `adb`, sprawdź czy `ANDROID_HOME` wskazuje na katalog z `platform-tools` (patrz skill
  `fastlane`, pułapka 1 — identyczny mechanizm).
- **`android-emulator`** — źródło obrazu systemowego, którego ta instalacja SDK nie ma.

## Checklista

- [ ] Wersje: build-tools 36.0.0 (albo 35.0.0), platforma `android-36`, Java 21 z `-source/-target 17`.
- [ ] Budowa: `aapt2 compile` → `aapt2 link --java` → `javac` → `d8` → dodanie `classes.dex` do APK.
- [ ] Publikacja: `zipalign -P 16 4` → `apksigner sign` → `apksigner verify` (v2/v3 true) → `aapt2 dump badging`.
- [ ] Magazyn kluczy z hasłem w pliku 600, kopia klucza wydawniczego poza serwerem.
- [ ] Projekty Gradle/Flutter (większość realnych aplikacji) – przez `gradle`/`flutter build apk` z
      `ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk`; ręczny łańcuch – do narzędzi i diagnozy.
- [ ] Nic nie pobierasz przez `sdkmanager` bez potrzeby (przepis 5); nowe komponenty – decyzja właściciela.

## Ścieżka nauki

1. Przepisy 3–4, 6 – co jest zainstalowane, bez pobierania.
2. Przepisy 1–2 – pojedyncze narzędzia (AIDL, D8).
3. Przepisy 7–10 – pełne APK, podpis, kontrola, zmienne dla Gradle/Fluttera (najważniejsze w praktyce).
4. Przepis 5 i sekcja 6 – pułapki `sdkmanager` i ich naprawa.

Zasada: APK jest gotowe dopiero po `zipalign` + `apksigner verify` – niepodpisanego pliku żaden telefon
nie zainstaluje, a podpisanego przed wyrównaniem – Google Play odrzuci.

## 8. Licencja

Android SDK (Google) — warunki licencji Android SDK (`licenses/android-sdk-license` w katalogu SDK) —
darmowe do użycia deweloperskiego i w produktach komercyjnych; ograniczenia dotyczą głównie
redystrybucji samego SDK jako osobnego produktu, nie użycia do budowy własnej aplikacji.
