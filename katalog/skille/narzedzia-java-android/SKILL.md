---
name: narzedzia-java-android
description: Komplet narzędzi do budowy i dystrybucji aplikacji Java/Kotlin/Android — mvn (Apache Maven, klasyczna budowa projektów Java/Spring poprzez pom.xml), gradle (Gradle 9.8 na JDK 21, budowa Java/Kotlin/Android, szybszy dzięki demonowi i cache przyrostowemu), bundletool (oficjalne narzędzie Google do pracy z Android App Bundle — .aab do instalowalnych .apk, walidacja pod kątem Google Play) i scrcpy (podgląd/sterowanie/nagrywanie ekranu prawdziwego urządzenia Android przez adb, także bez okna). Sięgaj po ten skill przy budowaniu/testowaniu projektu Java lub Kotlin, przygotowaniu paczki .aab/.apk do publikacji albo przekazania klientowi, oraz przy potrzebie podglądu/nagrania ekranu prawdziwego urządzenia Android klienta podłączonego przez USB/Wi-Fi.
license: Apache Maven — Apache License 2.0. Gradle — Apache License 2.0. bundletool — Apache License 2.0 (projekt Google, github.com/google/bundletool). scrcpy — Apache License 2.0 (Genymobile). Wszystkie cztery bez ograniczeń użycia komercyjnego.
---

# narzedzia-java-android — mvn, gradle, bundletool, scrcpy

## 1. Do czego służy i kiedy sięgać

Ten skill obejmuje cztery programy pokrywające pełny cykl pracy z kodem Java/Kotlin/Android na
serwerze Nexusa: **`mvn`** (Apache Maven — klasyczny, deklaratywny build Java przez XML `pom.xml`,
standard w świecie Spring/Java korporacyjnej), **`gradle`** (nowszy, szybszy build Java/Kotlin/
Android z demonem w tle i przyrostowym cache — standard dla Androida), **`bundletool`**
(OFICJALNE narzędzie Google do przekształcania Android App Bundle `.aab` w instalowalne `.apk` i
walidacji pod kątem wymagań Google Play) oraz **`scrcpy`** (podgląd, sterowanie i nagrywanie
ekranu PRAWDZIWEGO urządzenia Android przez `adb`, może działać bez okna — do nagrań
demonstracyjnych albo automatyzacji bez fizycznego dostępu do ekranu).

**Mocne strony (potwierdzone testem na serwerze Nexusa):**
- **Pełny cykl Maven (kompilacja → testy JUnit 5 → pakowanie) działa od razu, z JDK 21**
  — potwierdzone przepisami 1–4: kompilacja, testy przez `surefire`, spakowanie do `.jar`, wszystko
  bez dodatkowej konfiguracji poza wskazaniem lokalnego repozytorium.
- **Gradle: drugi build tego samego projektu ponad 15× szybszy dzięki demonowi i cache** —
  potwierdzone pomiarem: pierwszy `build` 4,8 s (7 zadań wykonanych), drugi `build` **300 ms** (7
  zadań `UP-TO-DATE`, `Configuration cache entry reused`) — przepisy 8–9.
- **`gradle init` tworzy kompletny, działający szkielet projektu jednym nieinteraktywnym
  poleceniem** — potwierdzone przepisem 7: aplikacja Java z testami JUnit 5, wrapperem Gradle i
  katalogiem wersji zależności (`libs.versions.toml`) gotowa w 2,4 s.
- **bundletool: pełny cykl .aab → .apk instalowalny, podpisany, z wyliczonym rozmiarem pobrania**
  — potwierdzone przepisami 11–15: zbudowanie paczki bundle od podstaw (przez `aapt2`), walidacja,
  odczyt manifestu, wygenerowanie uniwersalnego APK i — po dodaniu magazynu kluczy — APK faktycznie
  PODPISANEGO i instalowalnego, z wyliczeniem `bundletool get-size total`.
- **scrcpy: czytelny, natychmiastowy błąd zamiast zawieszenia, gdy nie ma podłączonego
  urządzenia** — potwierdzone przepisem 16: `ERROR: Could not find any ADB device` — łatwe do
  wykrycia programowo w skrypcie automatyzującym, bez potrzeby zgadywania timeoutu.

**Kiedy NIE używać i czym zastąpić:**
- **Zarządzanie samym urządzeniem Android (instalacja APK, logi, shell)** → `adb` (skill osobny,
  bezpośrednio) — `scrcpy` UŻYWA `adb` pod spodem, ale służy do OBRAZU ekranu, nie do zarządzania.
- **Budowa PEŁNEJ aplikacji Android (z zasobami, kodem Kotlin, Android Gradle Plugin)** → to
  wymaga pełnej konfiguracji Android Gradle Plugin i pobrania platformy z internetu — poza zakresem
  testów w tym skillu (który demonstruje mechanikę `gradle`/`bundletool` na minimalnych,
  kontrolowanych przykładach); dla realnego projektu klienta z pełnym Android Studio/Gradle Android
  Plugin licz się ze znacznie dłuższym pierwszym budowaniem (pobranie SDK, platformy, zależności
  AndroidX) niż w przepisach tego skilla.
- **Testowanie interakcji z prawdziwym ekranem/dotykiem urządzenia w TEJ piaskownicy** →
  **niemożliwe bez fizycznego urządzenia albo emulatora** — `adb devices` w tej sesji testowej
  zwrócił pustą listę (sekcja 5) — `scrcpy` w tym skillu udokumentowany na podstawie zachowania
  BEZ urządzenia i publicznego zestawu opcji, nie na podstawie faktycznego nagrania ekranu.
- **Projekt WYŁĄCZNIE Kotlin bez Androida, bez potrzeby Gradle** → `kotlinc` (jeśli dostępny w
  katalogu programów) prościej dla pojedynczego pliku; `gradle`/`mvn` mają sens od poziomu
  prawdziwego, wieloplikowego projektu z zależnościami.

**Zamienniki na serwerze:** `adb` (zarządzanie urządzeniem bezpośrednio, bez warstwy obrazu
ekranu), `android-sdk`/`sdkmanager` (pobieranie platform i narzędzi budowania Androida — używane
pośrednio przez `gradle`/`bundletool` przy pełnym projekcie Android).

## 2. Uruchamianie na serwerze Nexusa

```
mvn --version
# Apache Maven 3.9.12, Java version: 21.0.12.1 (Eclipse Adoptium)
gradle --version
# Gradle 9.8.0, Kotlin 2.4.10, Groovy 4.0.33
bundletool version
# 1.18.3
scrcpy --version
# scrcpy 3.3.4
```
Potwierdzone ścieżki: `mvn` → `/danaco-nexus/danaco-programs/bin/mvn`, `gradle` → `/danaco-nexus/danaco-programs/bin/gradle`,
`bundletool` → `/danaco-nexus/danaco-programs/bin/bundletool`, `scrcpy` → `/danaco-nexus/danaco-programs/bin/scrcpy`. Oba narzędzia
budujące (Maven i Gradle) używają JDK 21 (Eclipse Adoptium, `/danaco-nexus/danaco-programs/kod/java/jdk-21` w
tej instalacji) — potwierdzone w wypisach `--version` obu. Android SDK (build-tools z `aapt2`,
platformy z `android.jar`) obecny w instalacji serwera — potwierdzone przepisem 11, ścieżka
zawiera numer wersji build-tools (np. `.../build-tools/36.0.0/aapt2`) — sprawdź `find` po
faktyczną, aktualną ścieżkę zamiast zakładać stały numer wersji, bo build-tools bywają
aktualizowane.

**Skąd czytają, dokąd piszą (stan 02.10.2026, nakładki `bin/mvn`, `bin/gradle` z pomocnikiem
`bin/.zapis-konta.sh`):**

| Program | Domyślnie na koncie (`admin`, `agent`) | Gdy wspólny katalog nie przyjmuje zapisu (piaskownica Nexusa: `/danaco-nexus/danaco-cache` tylko do odczytu) |
|---|---|---|
| `mvn` | `MAVEN_OPTS=-Dmaven.repo.local=/danaco-nexus/danaco-cache/maven` — wspólne repozytorium, zapisywalne dla grupy `programy-zapis` | prywatne `$DANACO_KONTO/maven` + `-Dmaven.repo.local.tail=/danaco-nexus/danaco-cache/maven` (wspólne tylko do odczytu, Maven ≥ 3.9) |
| `gradle` | `GRADLE_USER_HOME=/danaco-nexus/danaco-cache/konta/<konto>/gradle` (prywatny: demony 0700, dystrybucje) + `GRADLE_RO_DEP_CACHE=/danaco-nexus/danaco-cache/gradle/caches` (wspólne zależności tylko do odczytu) | to samo, z `$DANACO_KONTO` w katalogu zadania |

`DANACO_KONTO` = `/danaco-nexus/danaco-cache/konta/<konto>`, a gdy ten nie przyjmuje zapisu — `$HOME/.cache/danaco-konto`.
Sprawdzone 02.10.2026: `mvn -q dependency:resolve` (commons-text 1.11.0) i `gradle -q help` — kod 0 jako
`admin` i `agent`; w symulacji piaskownicy (`bwrap`, `/danaco-nexus/danaco-cache` i `/danaco-nexus/danaco-programs` tylko do odczytu)
nakładka sama ustawiła prywatne repozytorium z ogonem i `mvn` zakończył się kodem 0. Starej wartości
`GRADLE_USER_HOME=/danaco-nexus/danaco-cache/gradle` (sesje sprzed 02.10) nakładka nie używa — przestawia ją na konto,
bo wspólny katalog dawał drugiemu kontu `IOException: Permission denied` na `daemon/<wersja>`.

**Izolacja zadania klienta (zalecana, gdy wynik ma być powtarzalny i bez śladów w pamięci konta):**
```
# Maven — lokalne repozytorium zależności (domyslnie ~/.m2/repository)
mvn -Dmaven.repo.local=$(pwd)/m2-repo <cel>

# Gradle — cache zależności, dystrybucje, demon (domyslnie ~/.gradle)
export GRADLE_USER_HOME=$(pwd)/gradle-home
```
Wynik prob (przepisy 2 i 7): oba przekierowania działają — cały stan (zależności, cache konfiguracji,
dystrybucja Gradle) w katalogu roboczym zadania, gotowy do usunięcia. Koszt: każde zadanie pobiera
zależności od nowa (pełny projekt Android: ok. 1,4 GB); bez izolacji Gradle bierze je ze wspólnej
pamięci tylko do odczytu.

**Gradle uruchamia DEMONA w tle — zawsze zatrzymaj go przed końcem zadania.** Potwierdzone
przepisem 7 (log `Starting a Gradle Daemon`) — demon Javy zostaje aktywny w tle MIĘDZY
poleceniami `gradle` dla przyspieszenia kolejnych budowań (przepis 9). Przed zakończeniem zadania
ZAWSZE:
```
gradle --stop
```
Wynik prob (przepis 10): potwierdzono `Stopping Daemon(s)` / `1 Daemon stopped` — bez tego
polecenia proces Javy demona pozostałby uruchomiony w tle po zakończeniu zadania agenta.

**Sieć — pobieranie zależności przez pośrednika piaskownicy.** Zarówno `mvn`, jak i `gradle`
pobierają zależności z Maven Central przez HTTPS — w piaskownicy agenta ustaw przed budową:
```
export MAVEN_OPTS="-Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=3128 -Dhttp.proxyHost=127.0.0.1 -Dhttp.proxyPort=3128"
export GRADLE_OPTS="-Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=3128 -Dhttp.proxyHost=127.0.0.1 -Dhttp.proxyPort=3128"
```
(Nie przetestowano NA TYM hoście — ns341156 ma pełny bezpośredni dostęp do internetu, więc samego
pośrednika nie było czym zweryfikować; oba narzędzia to standardowe programy JVM, które
respektują systemowe własności `https.proxyHost`/`https.proxyPort` przekazane przez
`MAVEN_OPTS`/`GRADLE_OPTS` — to udokumentowany, ogólny mechanizm JVM, nie specyficzny hak, ale w
PRAWDZIWEJ piaskownicy zweryfikuj to pierwszym, małym `mvn dependency:get`/`gradle build`
zanim oprzesz na tym dłuższy proces.)

**Procesor.** Budowanie kodu Java/Kotlin to praca na CPU — potwierdzone czasy (przepisy 2–3, 8–9)
mieszczą się w pojedynczych sekundach dla małych projektów demonstracyjnych; REALNY projekt
klienta (setki plików, pełny Spring/Android Gradle Plugin) będzie proporcjonalnie dłuższy —
zaplanuj odpowiednio dłuższy `limit_s` w `run_program` dla pierwszego budowania dużego projektu
(pobranie wszystkich zależności) i krótszy dla kolejnych (cache już wypełniony, potwierdzone
przyspieszenie w przepisie 9).

**Brak interfejsu graficznego** — `mvn`/`gradle`/`bundletool` są czysto tekstowe. `scrcpy`
normalnie otwiera okno podglądu (SDL) — w piaskownicy BEZ ekranu używaj `--no-window` (nagrywanie
bez wyświetlania, patrz sekcja 3) zamiast `xvfb-run` — to WŁAŚCIWY, udokumentowany tryb scrcpy do
pracy bez wyświetlacza, nie substytut typu Xvfb.

**Bez sudo** — wszystkie cztery programy działają na koncie zwykłego użytkownika; `scrcpy`/`adb`
łączą się z urządzeniem przez USB/sieć bez uprawnień administracyjnych na serwerze (uprawnienia
`USB debugging` nadaje się PO STRONIE urządzenia Android, nie serwera).

## 3. Przegląd opcji istotnych w praktyce

**Maven (`mvn`):** cykl życia `compile` → `test` → `package` → `install` (każdy kolejny etap
wykonuje też wszystkie poprzednie); `-D klucz=wartość` (własności systemowe, w tym
`maven.repo.local` — sekcja 2); `-q` (tryb cichy, tylko błędy); `-o` (offline, bez sieci — przydatne
po pierwszym pobraniu zależności, jeśli kolejne zadanie ma pracować na tym samym `m2-repo`);
`dependency:tree` (wizualizacja drzewa zależności, pomocne przy konfliktach wersji).

**Gradle (`gradle`):** `init` (szkielet nowego projektu, flagi `--type`/`--dsl`/`--test-framework`/
`--package`/`--project-name` dla trybu w pełni nieinteraktywnego — BEZ nich `init` pyta
interaktywnie, co zawiesza skrypt automatyzujący bez TTY); `build` (pełny cykl: kompilacja, testy,
pakowanie); `run` (uruchomienie aplikacji, tylko dla typu `application`); `tasks` (lista dostępnych
zadań projektu); `--stop` (zatrzymanie demona, sekcja 2 — OBOWIĄZKOWE przed końcem zadania);
`--offline` (jak `mvn -o`, praca bez sieci na już pobranym cache).

**bundletool:** `build-bundle --modules=a.zip,b.zip --output=x.aab` (złożenie `.aab` z gotowych
modułów — moduły przygotowuje zwykle `gradle`/Android Gradle Plugin, tu w przepisie 11
przygotowane ręcznie przez `aapt2` dla celów demonstracji mechaniki); `validate --bundle=x.aab`
(sprawdzenie poprawności); `dump manifest|resources|config --bundle=x.aab` (odczyt zawartości bez
rozpakowywania ręcznie); `build-apks --bundle=x.aab --output=x.apks --mode=universal|default`
(generowanie `.apk` — `universal` jeden plik dla każdego urządzenia, `default` — zestaw
podzielonych APK per konfiguracja urządzenia, mniejsze pojedynczo); `--ks`/`--ks-pass`/
`--ks-key-alias`/`--key-pass` (podpisywanie — BEZ tego APK powstaje, ale NIE jest instalowalny,
przepis 13); `get-size total --apks=x.apks` (szacowany rozmiar pobrania w bajtach); `install-apks
--apks=x.apks` (instalacja na podłączonym urządzeniu przez `adb` — wymaga faktycznego urządzenia,
nieprzetestowane w tej sesji z braku takiego).

**scrcpy:** `-s/--serial=ID` (wybór urządzenia, gdy podłączonych jest więcej niż jedno);
`--tcpip[=ip:port]` (połączenie bezprzewodowe z urządzeniem klienta przez Wi-Fi zamiast kabla USB
— praktyczne, gdy urządzenie klienta jest zdalne/niewygodne fizycznie); `-N/--no-playback`
(wyłączenie podglądu/odtwarzania na komputerze — kluczowe do pracy bez ekranu); `--no-window` (bez
otwierania okna); `-r/--record=plik.mp4` (nagranie do pliku); `--record-format`/
`--record-orientation` (format/orientacja nagrania); `-m/--max-size=wartość` (ograniczenie
rozdzielczości — mniejszy plik/mniej CPU do kodowania).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

**Przepis 1 — wersje czterech programów.**
```
mvn --version
gradle --version
bundletool version
scrcpy --version
```
Wynik prob: potwierdzono `Apache Maven 3.9.12` (Java 21.0.12.1), `Gradle 9.8.0` (Kotlin 2.4.10,
Groovy 4.0.33, Daemon JVM = JDK 21), `bundletool` `1.18.3`, `scrcpy 3.3.4` (z SDL 2.32.10,
libavcodec/libavformat/libavutil dla kodowania nagrań).

**Przepis 2 — Maven: kompilacja z przekierowanym repozytorium lokalnym.**
```
mvn -Dmaven.repo.local=$(pwd)/m2-repo -q compile
```
(projekt: minimalne `pom.xml` z `maven.compiler.source/target=21`, jedna klasa `Kalkulator`).
Wynik prob: potwierdzono **4,46 s** (pierwsze pobranie zależności kompilatora/pluginów) i kod
wyjścia `0` — kompilacja przeszła bez błędów, zero zapisu do prawdziwego `~/.m2`.

**Przepis 3 — Maven: testy JUnit 5 przez surefire.**
```
mvn -Dmaven.repo.local=$(pwd)/m2-repo test
```
Wynik prob: potwierdzono pobranie prowidera `surefire-junit-platform` i `junit-platform-launcher`,
wykonanie testu `KalkulatorTest.dodajDziala`, wynik `Tests run: 1, Failures: 0, Errors: 0`,
`BUILD SUCCESS` w **5,77 s** — pełny cykl kompilacja+testy automatycznie w jednym poleceniu (`test`
zależy od `compile`).

**Przepis 4 — Maven: pakowanie i ponowne, ciepłe uruchomienie.**
```
mvn -Dmaven.repo.local=$(pwd)/m2-repo -q package -DskipTests
time mvn -Dmaven.repo.local=$(pwd)/m2-repo -q compile
```
Wynik prob: potwierdzono utworzenie `target/demo.jar` (2079 B); DRUGIE uruchomienie `compile` (po
wypełnieniu lokalnego repozytorium) skróciło czas do **0,65 s** wobec 4,46 s za pierwszym razem —
realna, mierzalna różnica z cache zależności. Rozmiar `m2-repo` po tych operacjach: **19 MB**.

**Przepis 5 — Gradle: `init` w pełni nieinteraktywnie.**
```
gradle init --type java-application --dsl groovy --test-framework junit-jupiter \
  --package pl.danaco.demo --project-name demo --no-split-project --java-version 21
```
Wynik prob: potwierdzono `BUILD SUCCESSFUL in 2s` i utworzenie kompletnej struktury: `app/
build.gradle`, `gradle/libs.versions.toml` (katalog wersji zależności), `gradlew`/`gradlew.bat`
(wrapper), `settings.gradle` — WSZYSTKIE flagi konieczne do uniknięcia trybu interaktywnego (bez
nich `gradle init` w skrypcie bez TTY zawiesiłby się na pytaniu o typ projektu).

**Przepis 6 — Gradle: pierwszy build (zimny).**
```
gradle build
```
Wynik prob: potwierdzono pełny łańcuch zadań (`compileJava`→`classes`→`jar`→`compileTestJava`→
`testClasses`→`test`→`check`→`assemble`→`build`), `BUILD SUCCESSFUL in 4s`, `7 actionable tasks:
7 executed`, `Configuration cache entry stored` — pierwszy build zawsze wykonuje WSZYSTKO od
zera.

**Przepis 7 — Gradle: drugi build (ciepły, demon i cache) — pomiar przyspieszenia.**
```
time gradle build
```
Wynik prob: potwierdzono `BUILD SUCCESSFUL in 300ms`, `7 actionable tasks: 7 up-to-date`,
`Configuration cache entry reused` — **z 4,8 s na 0,3 s**, ponad 15× szybciej, bez ŻADNEJ zmiany w
kodzie źródłowym — to jest właśnie powód, dla którego Gradle (w odróżnieniu od Maven) tak mocno
polega na trwałym demonie między wywołaniami w tej samej sesji.

**Przepis 8 — Gradle: uruchomienie aplikacji.**
```
gradle run
```
Wynik prob: potwierdzono `Hello World!` na wyjściu (domyślny szablon z `gradle init`) i
`BUILD SUCCESSFUL in 342ms` — potwierdza, że cały łańcuch (kompilacja → classpath → uruchomienie
`main`) działa spójnie od razu po `init`.

**Przepis 9 — Gradle: zatrzymanie demona i rozmiar cache.**
```
gradle --stop
du -sh "$GRADLE_USER_HOME"
```
Wynik prob: potwierdzono `Stopping Daemon(s)` / `1 Daemon stopped`; rozmiar `GRADLE_USER_HOME` po
całym cyklu init+build+run — **9,5 MB**.

**Przepis 10 — bundletool: budowa modułu `.aab` od podstaw przez `aapt2` (bez pełnego Gradle
Android).**
```
AAPT2=/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0/aapt2
ANDROIDJAR=/danaco-nexus/danaco-programs/kod/android/sdk/platforms/android-36/android.jar
$AAPT2 link --proto-format -o base-raw.zip --manifest AndroidManifest.xml \
  -I "$ANDROIDJAR" --min-sdk-version 24 --target-sdk-version 36
# przebudowa ukladu: AndroidManifest.xml -> manifest/AndroidManifest.xml (wymog bundletool)
bundletool build-bundle --modules=base.zip --output=demo.aab
```
Wynik prob: potwierdzono kod wyjścia `0` na każdym etapie i plik `demo.aab` (1091 B) — pełny,
poprawny Android App Bundle zbudowany BEZ pełnego projektu Gradle Android/pobierania Android
Gradle Plugin — przydatne, gdy trzeba szybko zademonstrować/przetestować sam mechanizm
bundletool, nie budować prawdziwej aplikacji.

**Przepis 11 — bundletool: walidacja i odczyt manifestu.**
```
bundletool validate --bundle=demo.aab
bundletool dump manifest --bundle=demo.aab
```
Wynik prob: potwierdzono `App Bundle information` / `Feature module: base` (bundle poprawny) oraz
pełny, czytelny XML manifestu (`package="pl.danaco.demo"`, `versionCode="1"`,
`minSdkVersion="24"`) wyciągnięty BEZPOŚREDNIO z binarnego formatu proto wewnątrz `.aab`, bez
ręcznego rozpakowywania i dekodowania.

**Przepis 12 — bundletool: generowanie APK bez podpisu (pułapka — powstaje, ale nie jest
instalowalny).**
```
bundletool build-apks --bundle=demo.aab --output=demo.apks --mode=universal --overwrite
```
Wynik prob: potwierdzono kod wyjścia `0` i realny plik `.apks` (uniwersalny APK 1796 B wewnątrz),
ALE z ostrzeżeniem `WARNING: The APKs won't be signed and thus not installable unless you also
pass a keystore via the flag --ks` — bundletool NIE BLOKUJE operacji bez podpisu, tylko ostrzega —
łatwo przeoczyć w logu i dostarczyć klientowi paczkę, której nie da się zainstalować.

**Przepis 13 — bundletool: APK podpisany i instalowalny (poprawka).**
```
keytool -genkeypair -keystore debug.keystore -alias debugkey -storepass 123456 -keypass 123456 \
  -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Danaco Debug,O=Danaco,C=PL"
bundletool build-apks --bundle=demo.aab --output=demo-podpisany.apks --mode=universal \
  --ks=debug.keystore --ks-pass=pass:123456 --ks-key-alias=debugkey --key-pass=pass:123456 \
  --overwrite
```
Wynik prob: potwierdzono BRAK ostrzeżenia z przepisu 12, kod wyjścia `0`, plik APK wewnątrz
`.apks` wzrósł z 1796 B do **8404 B** (podpis + certyfikat) — realny, instalowalny (choć debugowy,
nie do publikacji) artefakt. Dla publikacji w Google Play zamiast klucza `debug` potrzebny
prawdziwy klucz wydawcy — przechowuj go jak każdy sekret (nigdy w repozytorium kodu).

**Przepis 14 — bundletool: szacowany rozmiar pobrania.**
```
bundletool get-size total --apks=demo-podpisany.apks
```
Wynik prob: potwierdzono wynik CSV `MIN,MAX` / `2733,2733` (bajtów) — dla tej minimalnej,
demonstracyjnej aplikacji jeden rozmiar (bez wariantów urządzeń w trybie `universal`);
przy `--mode=default` (podział na warianty konfiguracji) wartości MIN/MAX różniłyby się między
najmniejszym a największym wariantem urządzenia.

**Przepis 15 — scrcpy: zachowanie bez podłączonego urządzenia.**
```
scrcpy
```
Wynik prob: potwierdzono NATYCHMIASTOWY, czytelny błąd `ERROR: Could not find any ADB device` /
`ERROR: Server connection failed` (bez zawieszenia) — `adb devices` w tej samej sesji testowej
potwierdził pustą listę urządzeń (`List of devices attached` bez żadnego wiersza poniżej) — brak
sprzętu/emulatora w tym środowisku testowym uniemożliwił dalsze testy faktycznego podglądu/
nagrywania ekranu; nawet zapytanie o możliwości kodowania (`scrcpy --list-encoders`) wymaga
żywego połączenia z urządzeniem i zwróciło ten sam błąd.

**Przepis 16 — scrcpy: opcje headless i bezprzewodowe potwierdzone w `--help` (bez wykonania —
wymaga prawdziwego urządzenia).**
```
scrcpy --help
```
Wynik prob: potwierdzono istnienie i dokładną treść opcji `-r, --record=file.mp4` (nagranie do
pliku), `-N, --no-playback` (wyłączenie podglądu na komputerze — kluczowe do pracy bez ekranu,
zamiast `xvfb-run`), `--no-window`, `--tcpip[=ip:port]` (połączenie Wi-Fi z urządzeniem klienta
bez kabla USB — po wcześniejszym `adb pair`/`adb connect` z tym samym urządzeniem), `-s/--serial`
(wybór konkretnego urządzenia przy kilku podłączonych naraz). Praktyczna kombinacja do nagrania
demonstracji bez okna: `scrcpy --no-playback --record=nagranie.mp4` (udokumentowana w oficjalnym
`--help`, NIE zweryfikowana w tej sesji faktycznym nagraniem z braku podłączonego urządzenia).

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny:** dla `bundletool` — ZAWSZE prawdziwy klucz wydawcy (nie `debug.keystore` z
  przepisu 13) przy paczce faktycznie przekazywanej do publikacji w Google Play; dla `gradle`/
  `mvn` — przypięte, dokładne wersje zależności w `pom.xml`/`build.gradle` (nie zakresy typu
  `[1.0,)`) dla odtwarzalności budowy identycznej jak u klienta.
- **Wydajność:** Maven — bez trwałego demona, każde wywołanie płaci koszt startu JVM od nowa
  (rekompensowane cache'em `.m2`, przepis 4); Gradle — demon w tle daje ponad 15× przyspieszenie
  między kolejnymi budowami w TEJ SAMEJ sesji (przepis 7), ale wymaga pamiętania o `--stop`
  (sekcja 2) — inaczej zostaje osierocony po zadaniu; `bundletool`/`aapt2` — operacje rzędu
  pojedynczych sekund nawet z budową modułu od podstaw (przepis 10).
- **Pułapka `gradle init` bez pełnych flag** (przepis 5) — bez `--type`/`--dsl`/`--test-framework`/
  itd. polecenie pyta INTERAKTYWNIE, co w skrypcie bez TTY kończy się zawieszeniem do timeoutu
  `run_program`, nie czytelnym błędem — zawsze podawaj KOMPLET flag w automatyzacji.
- **Pułapka niepodpisanego APK z bundletool** (przepisy 12–13) — `build-apks` bez `--ks` NIE
  kończy się błędem, tylko ostrzeżeniem w logu, które łatwo przeoczyć — zawsze sprawdzaj obecność
  słowa `WARNING` w wyjściu, nie tylko kod wyjścia `0`.
- **Limit testowania scrcpy w tej piaskownicy** — brak fizycznego urządzenia Android i brak
  uruchomionego emulatora (`adb devices` pusty, sekcja 4 przepis 15) uniemożliwił jakikolwiek test
  FAKTYCZNEGO podglądu/nagrania ekranu — ten skill dokumentuje zachowanie bez urządzenia i
  potwierdzony zestaw opcji z `--help`, nie faktyczne nagranie. Realne użycie wymaga urządzenia
  klienta podłączonego przez USB (z włączonym „debugowaniem USB") albo przez `--tcpip` po
  wcześniejszym sparowaniu Wi-Fi.
- **Limit sieciowy piaskownicy** — pierwsze `mvn`/`gradle build` nowego projektu pobiera
  zależności z Maven Central — wymaga `MAVEN_OPTS`/`GRADLE_OPTS` z ustawieniami `https.proxyHost`/
  `https.proxyPort` na pośrednika (sekcja 2); pełny projekt Android Gradle Plugin dodatkowo pobiera
  narzędzia z `dl.google.com` — również przez ten sam pośrednik na porcie 443.
- **Limit braku trwałości między zadaniami** (przy izolacji w katalogu zadania i w piaskownicy
  Nexusa) — `m2-repo`, `GRADLE_USER_HOME`, zbudowane `.aab`/`.apks` znikają z katalogiem roboczym zadania; projekt klienta z zależnościami wymaga ponownego
  pobrania przy kolejnym zadaniu, chyba że katalog roboczy jest zachowywany między wywołaniami.
- **Ścieżki narzędzi Android SDK zależą od zainstalowanej wersji build-tools/platformy** —
  potwierdzone: `aapt2`/`android.jar` w tej instalacji pod numerem wersji `36.0.0`/`android-36` —
  sprawdzaj aktualną ścieżkę przez `find`/`ls` zamiast zakładać stały numer wersji w skrypcie.

## 6. Łączenie z innymi programami serwera Nexusa i weryfikacja wyniku

- **`adb`** — fundament dla `scrcpy` (obraz ekranu) i `bundletool install-apks` (instalacja na
  urządzeniu) — `adb devices` jako pierwsza bramka przed KAŻDĄ próbą użycia obu tych funkcji:
  pusta lista (jak w tej sesji testowej) oznacza, że dalsze kroki wymagające sprzętu są niemożliwe.
- **`android-sdk`/`sdkmanager`** — źródło `aapt2`/`android.jar` użytych w przepisie 10 oraz
  pełnych platform potrzebnych do prawdziwego projektu Android Gradle Plugin.
- **`java`/`keytool`** (JDK 21) — `keytool` użyty w przepisie 13 do wygenerowania magazynu kluczy
  podpisującego APK; ten sam JDK 21 uruchamia zarówno `mvn`, jak i `gradle` (potwierdzone w
  `--version` obu, sekcja 2).
- **`gitleaks`** — sprawdzenie przed commitem, czy prawdziwy klucz podpisujący wydania
  (`--ks` z przepisu 13, w wersji PRODUKCYJNEJ, nie debugowej) nie trafił przypadkiem do
  repozytorium kodu klienta.

**Weryfikacja wyniku (bramki potwierdzające):** `mvn test`/`gradle test` → `Tests run: N,
Failures: 0` w wyjściu (kod wyjścia `0` sam w sobie niewystarczający — sprawdź TREŚĆ, nie tylko
kod); `gradle build`/`mvn package` → obecność pliku wynikowego (`.jar`) o niezerowym rozmiarze;
`bundletool validate` → brak komunikatu błędu przed dalszą pracą z `.aab`; `bundletool dump
manifest` → poprawna nazwa pakietu/wersja w wypisanym XML (potwierdzenie, że bundle zawiera to,
co zamierzone, nie tylko że plik istnieje); BRAK słowa `WARNING` w wyjściu `bundletool
build-apks` (potwierdzenie, że APK jest faktycznie podpisany i instalowalny, nie tylko
wygenerowany); `adb devices` → niepusta lista PRZED jakąkolwiek próbą użycia `scrcpy`/
`install-apks`.

**Łańcuch typowego zadania — przygotowanie i sprawdzenie wydania aplikacji Android dla klienta:**
`gradle build` (pełny cykl kompilacji i testów projektu klienta, z `GRADLE_USER_HOME`
przekierowanym, sekcja 2) → wynikowy `.aab` (w realnym projekcie: zadanie `bundleRelease` Android
Gradle Plugin, tutaj zademonstrowane ręcznie przez `aapt2` w przepisie 10) → `bundletool validate`
jako pierwsza bramka (przepis 11) → `bundletool build-apks` z PRAWDZIWYM kluczem wydawcy klienta
(nie debugowym jak w przepisie 13) → `bundletool get-size total` jako informacja dla klienta o
rozmiarze pobrania w sklepie (przepis 14) → jeśli dostępne prawdziwe urządzenie testowe klienta:
`bundletool install-apks`/`adb install` plus `scrcpy` do nagrania demonstracji działania
(przepisy 15–16, niedostępne do faktycznego wykonania w tej piaskownicy testowej) → `gradle
--stop` na koniec (sekcja 2, obowiązkowe sprzątanie).

## 7. Licencja

**Apache Maven**, **Gradle**, **bundletool** i **scrcpy** — wszystkie cztery na licencji
**Apache License 2.0**, bez ograniczeń użycia komercyjnego, w tym budowania i dystrybuowania
oprogramowania klienta. `bundletool` to oficjalny projekt Google (`github.com/google/bundletool`);
`scrcpy` to projekt Genymobile (`github.com/Genymobile/scrcpy`). Zależności pobierane PRZEZ
`mvn`/`gradle` z Maven Central (np. `junit-jupiter` w przepisach tego skilla) mają WŁASNE,
niezależne licencje poszczególnych projektów — sprawdzaj indywidualnie przy dystrybucji gotowego
artefaktu (`.jar`/`.aab`) klientowi, szczególnie przy projektach zamkniętych/komercyjnych.
