---
name: fastlane
description: "fastlane 2.240.1 na serwerze Danaco: automatyzacja budowy i wydań aplikacji Android z pliku Fastfile (Ruby), czyli lane'y z parametrami, 273 akcje (gradle, adb, supply do Google Play, screengrab, akcje gita), pliki .env i --env, haki before_all i error, raport JUnit report.xml, fastlane run i fastlane action. Zawiera pułapki serwera: lane działa w katalogu fastlane/, akcja gradle wymaga bezwzględnego project_dir, adb wymaga ANDROID_HOME i przekierowanego HOME (zamknięty ~). iOS tylko na macOS. Sięgaj, gdy pada: fastlane, Fastfile, wydanie Androida, publikacja w Google Play, automatyzacja budowy APK/AAB."
---

# fastlane 2.240.1 — automatyzacja budowy i wydań aplikacji Android

fastlane to narzędzie w Ruby do opisywania potoków wydań aplikacji mobilnych. Plik `fastlane/Fastfile`
definiuje **lane'y**, czyli nazwane sekwencje kroków, a każdy krok to **akcja** z wbudowanej biblioteki.
Na serwerze jest ich 273: `gradle`, `adb`, `supply` (Google Play), `screengrab`, akcje gita, `sh` i
inne. Fastfile to zwykły Ruby, więc działają w nim warunki, pętle, zmienne środowiskowe i obsługa
błędów. Na tym serwerze (Linux) działa tylko część androidowa: akcje iOS (`gym`, `match`, `pilot`)
wymagają macOS.

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`) w projekcie
testowym `$TMPDIR/rozb/fl/projekt` (repozytorium git z dwoma commitami, `fastlane/Fastfile`, `.env`,
minimalny `build.gradle.kts`).

## Do czego służy i kiedy sięgać

- powtarzalny potok wydania Androida: numer wersji → budowa APK/AAB (`gradle`) → testy (`sh` z
  `maestro`) → publikacja (`supply`);
- numer wersji z historii gita (`number_of_commits`, `git_branch`, tagi);
- konfiguracje środowisk (`.env`, `.env.produkcja`, `--env`);
- zrzuty ekranu do sklepu (`screengrab`, wymaga urządzenia lub emulatora);
- jednolite polecenie wydania dla zespołu i CI (`fastlane wydanie`) zamiast listy kroków w README.

### Kiedy nie używać i czym zastąpić

| Potrzeba | Narzędzie | Różnica |
|---|---|---|
| jednorazowa budowa | `gradle` / `./gradlew assembleRelease` | fastlane ma sens przy wielu krokach i powtarzalności |
| iOS (budowa, podpis, TestFlight) | macOS z Xcode | na Linuksie niemożliwe |
| testy UI aplikacji | `maestro`, `appium` | fastlane je tylko wywołuje przez `sh` |
| budowa i testy aplikacji Flutter | skill `flutter` | fastlane może opakować `flutter build appbundle` w lane |
| ogólne CI | GitHub Actions (skill `actionlint`), `make` | fastlane to warstwa mobilna, którą CI wywołuje |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/fastlane`: nakładka `sh` uruchamiająca Ruby 3.4.11 z `/danaco-nexus/danaco-programs/kod/fastlane/program/mise/installs/ruby/3.4.11` i gemy z `…/fastlane/program/gems` |
| Wersja | `fastlane --version` → `fastlane 2.240.1`; start trwa około 1,2 s |
| Zmienne ustawiane przez nakładkę | `FASTLANE_SKIP_UPDATE_CHECK=1`, `FASTLANE_OPT_OUT_USAGE=1` (bez telemetrii), `FASTLANE_HIDE_CHANGELOG=1`, `LC_ALL`/`LANG=C.UTF-8`, jeśli nie są ustawione |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/mobilne.json`, status „dziala”, zweryfikowano 2026-09-29, wywołanie `fastlane wydanie` |
| Otoczenie Androida | `/danaco-nexus/danaco-programs/kod/android/sdk` (ustaw `ANDROID_HOME`), `adb` i `gradle` w `/danaco-nexus/danaco-programs/bin`, Java 21 (`/danaco-nexus/danaco-programs/kod/java/jdk-21`), `GRADLE_USER_HOME=/danaco-nexus/danaco-cache/konta/<konto>/gradle` i `GRADLE_RO_DEP_CACHE=/danaco-nexus/danaco-cache/gradle/caches` (od 02.10.2026; `pam_env.conf`, `/etc/profile.d/51-danaco-cache.sh`, nakładka `gradle`) |

## Pliki tymczasowe, wyniki i sekrety

- Po każdym przebiegu fastlane zapisuje w `fastlane/` plik `README.md` (spis lane'ów) i `report.xml`
  (raport kroków w formacie JUnit dla CI). Dopisz `fastlane/report.xml` do `.gitignore`.
- W katalogu domowym nie powstał `~/.fastlane`, bo nakładka wyłącza telemetrię i sprawdzanie
  aktualizacji. Pamięć Gradle: prywatna dla konta w `GRADLE_USER_HOME=/danaco-nexus/danaco-cache/konta/<konto>/gradle`
  (demony, dystrybucja z wrappera, ok. 1,9 GB przy pierwszej budowie Fluttera — zmierzone 02.10.2026),
  wspólne zależności tylko do odczytu z `GRADLE_RO_DEP_CACHE`. Wspólnego `/danaco-nexus/danaco-cache/gradle` nie ustawiaj
  jako `GRADLE_USER_HOME` — drugie konto dostaje `IOException: Permission denied` na `daemon/<wersja>`.
- **Sekrety** (hasła keystore, klucz JSON konta Google Play) czytaj z `ENV[...]` albo z plików poza
  repozytorium (np. `~/.sekrety/`). Nie wpisuj ich do Fastfile ani do `.env` w gicie. Kroki `sh` z
  wrażliwymi danymi uruchamiaj z `log: false`.

## Przegląd poleceń i konstrukcji Fastfile

| Polecenie | Działanie |
|---|---|
| `fastlane LANE [klucz:wartość …]` | uruchamia lane z domyślnej platformy z parametrami (`options[:klucz]`) |
| `fastlane android LANE` | lane z bloku `platform :android` |
| `fastlane LANE --env NAZWA` | wczytuje `fastlane/.env.NAZWA` (po `fastlane/.env`) |
| `fastlane lanes` | lista lane'ów z opisami `desc` |
| `fastlane actions` (273 akcje), `fastlane action NAZWA` | lista i pełny opis akcji (opcje, zmienne środowiskowe) |
| `fastlane run AKCJA [opcja:wartość]` | pojedyncza akcja bez Fastfile |
| `fastlane docs` | ręczna regeneracja `fastlane/README.md` (robi się też sama) |
| `fastlane init`, `fastlane new_action`, `fastlane add_plugin` | szkielet projektu, własna akcja, wtyczka |

| Konstrukcja Fastfile | Działanie |
|---|---|
| `default_platform(:android)`, `platform :android do … end` | platforma i jej lane'y |
| `desc "…"` + `lane :nazwa do \|options\| … end` | lane z opisem i parametrami |
| `before_all`, `after_all`, `error do \|lane, exception\|` | haki wokół każdego lane'a i obsługa błędów |
| `lane_context[:KLUCZ]`, `ENV["…"]` | przekazywanie wartości między krokami |
| `UI.message`, `UI.success`, `UI.error`, `UI.user_error!` | log i przerwanie z czytelnym komunikatem |
| `sh("polecenie", log: false)` | dowolne polecenie; wynik jako tekst |

### Kody wyjścia (sprawdzone)

`0` oznacza sukces (`fastlane.tools finished successfully 🎉`). `1` oznacza błąd kroku albo
`UI.user_error!` (`fastlane finished with errors`, `[!] komunikat`).

## Przepisy krok po kroku

Na początku ustaw środowisko:

```bash
. /danaco-nexus/danaco-programs/katalog/sciezki.sh && . /etc/profile.d/51-danaco-cache.sh
export ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk
```

Lane'y zawsze uruchamiaj z katalogu projektu, czyli tego, w którym leży `fastlane/`.

### 1. Lane z parametrami, numerem wersji z gita i `.env`

```ruby
default_platform(:android)

platform :android do
  before_all do |lane, options|
    UI.message("before_all: #{lane}")
  end

  desc "Pokazuje parametry, katalog i numer wersji z liczby commitów"
  lane :info do |options|
    UI.message("Katalog roboczy: #{Dir.pwd}")
    UI.message("Parametr wersja: #{options[:wersja] || 'brak'}")
    kod = number_of_commits
    UI.message("versionCode z commitów: #{kod}")
    UI.message("Gałąź: #{git_branch}")
    UI.message("Zmienna ze .env: #{ENV['DANACO_SRODOWISKO'] || 'brak'}")
    lane_context[:KOD_WERSJI] = kod
  end
end
```

```bash
printf 'DANACO_SRODOWISKO=domyslne\n'  > fastlane/.env
printf 'DANACO_SRODOWISKO=produkcja\n' > fastlane/.env.produkcja
fastlane info wersja:1.2.3
fastlane info --env produkcja
```

Wynik (1,26 s):

- `before_all: info`;
- `Katalog roboczy: …/projekt/fastlane`;
- `Parametr wersja: 1.2.3`;
- `versionCode z commitów: 2`;
- `Gałąź: master`;
- `Zmienna ze .env: domyslne`, a z `--env produkcja`: `produkcja`.

Na końcu wypisana jest tabela kroków i `fastlane.tools finished successfully 🎉`.

### 2. Katalog roboczy lane'a to `fastlane/`

Przepis 1 pokazał `Dir.pwd` = `…/projekt/fastlane`. Dotyczy to też `sh`. Pliki projektu wskazuj przez
`../` albo `File.expand_path("..")`. `./gradlew` bez prefiksu nie zostanie znaleziony.

### 3. Akcja `gradle`: tylko bezwzględny `project_dir`

```ruby
lane :gradle_proba do
  gradle(task: "wersja", project_dir: File.expand_path(".."), gradle_path: "/danaco-nexus/danaco-programs/bin/gradle",
         properties: { "wersja" => "1.2.3" }, flags: "--no-daemon -q")
end
```

Wynik: polecenie `$ /danaco-nexus/danaco-programs/bin/gradle wersja -p /…/projekt -Pwersja=1.2.3 --no-daemon -q`, log
`▸ Budowa wersji: 1.2.3` i sukces w 16,6 s (serwer mocno obciążony). Z `project_dir: ".."` Gradle
dostał błędną ścieżkę i zgłosił „A Gradle build's root directory should contain one of the possible
settings files…”, a lane zakończył się kodem 1. **Podawaj `project_dir` jako ścieżkę bezwzględną.**
W projekcie z wrapperem pomiń `gradle_path`, a akcja użyje `./gradlew`. `properties` przekazuje
`-Pklucz=wartość` (np. dane podpisu z `ENV`).

### 4. Obsługa błędów i przerwanie z komunikatem

```ruby
lane :blad do
  UI.user_error!("Brak pliku keystore")
end

error do |lane, exception|
  UI.error("Obsłużono błąd w #{lane}: #{exception.message}")
end
```

`fastlane blad` zakończył się kodem 1: `Obsłużono błąd w blad: Brak pliku keystore`, wskazanie linii
Fastfile, `fastlane finished with errors` i `[!] Brak pliku keystore`. W bloku `error` powiadamiaj
zespół (Slack, e-mail) albo sprzątaj pliki robocze.

### 5. Pojedyncza akcja z wiersza poleceń

```bash
fastlane run number_of_commits          # Result: 2
fastlane action supply | less           # opcje: package_name, json_key, track, aab, apk…
```

`fastlane run` wygodnie sprawdza działanie akcji, zanim trafi do Fastfile. `fastlane action NAZWA` pokazuje
wszystkie opcje i odpowiadające im zmienne środowiskowe, bez sieci.

### 6. `adb` wymaga `ANDROID_HOME` i zapisywalnego katalogu domowego

```ruby
lane :diagnostyka do
  devices = adb_devices
  UI.message("Liczba urzadzen adb: #{devices.length}")
end
```

```bash
fastlane diagnostyka                                                                  # błąd 1
ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk fastlane diagnostyka                    # błąd 2
```
Działający wariant (sprawdzone 02.10.2026): w Fastfile `adb_devices(adb_path: "/danaco-nexus/danaco-programs/bin/adb")`
— nakładka `adb` sama podstawia `HOME=$ANDROID_USER_HOME/adb-dom`; wynik `Liczba urzadzen adb: 0`, bez
żadnych zmiennych przed `fastlane`. Ten sam `adb_path` podawaj akcjom `adb`, `adb_devices`, `screengrab`.

Wyniki:

- **Błąd 1:** bez `ANDROID_HOME` akcja szukała `adb` w katalogu roboczym:
  `No such file or directory - …/projekt/adb (Errno::ENOENT)`.
- **Błąd 2:** z `ANDROID_HOME` samo `adb` (platform-tools 37.0.1) kończy się
  `Cannot mkdir '/danaco-nexus/danaco-user/admin/.android': Permission denied`, bo od 29.09.2026 `~` jest
  zamknięty. Zdarza się to nawet przy `adb version`. Zmienne `ANDROID_USER_HOME` (ustawiana przez serwer
  na `/danaco-nexus/danaco-cache/konta/$USER/android`) i `ANDROID_SDK_HOME` nie pomagają, bo adb ich nie używa.
- **Błąd 2 nadal występuje 02.10.2026**, gdy akcja woła `$ANDROID_HOME/platform-tools/adb` wprost
  (domyślnie tak robi). Naprawa: `adb_path: "/danaco-nexus/danaco-programs/bin/adb"` (wyżej) — nakładka `adb`
  ustawia `HOME` na `/danaco-nexus/danaco-cache/konta/<konto>/android/adb-dom` (w piaskownicy Nexusa: katalog zadania).

Serwer adb zostaje w tle (`adb -L tcp:5037 fork-server`), więc po pracy zatrzymaj go przez
`adb kill-server` (nakładka).

### 7. Raport dla CI i dokumentacja lane'ów

```bash
fastlane lanes                   # --------- android--------- / fastlane android info / fastlane android blad
cat fastlane/report.xml          # <testsuites><testsuite name="fastlane.lanes"><testcase name="0: default_platform" …
cat fastlane/README.md           # opisy desc wygenerowane automatycznie
```

`report.xml` w formacie JUnit CI pokaże jako wynik testów, więc każdy krok jest osobną pozycją.
`README.md` odświeża się przy każdym przebiegu („you don't need to run `fastlane docs` manually”).

### 8. Wzorzec lane'a wydania (Google Play)

```ruby
desc "Budowa AAB i wysyłka na tor wewnętrzny"
lane :wydanie do
  ensure_git_status_clean
  kod = number_of_commits
  gradle(task: "bundle", build_type: "Release", project_dir: File.expand_path(".."),
         properties: {
           "android.injected.version.code" => kod,
           "android.injected.signing.store.file" => ENV["KEYSTORE_PATH"],
           "android.injected.signing.store.password" => ENV["KEYSTORE_PASSWORD"],
           "android.injected.signing.key.alias" => ENV["KEY_ALIAS"],
           "android.injected.signing.key.password" => ENV["KEY_PASSWORD"],
         })
  sh("maestro test ../.maestro/", log: true)
  supply(track: "internal", release_status: "draft",
         aab: lane_context[SharedValues::GRADLE_AAB_OUTPUT_PATH], json_key: ENV["PLAY_JSON_KEY"])
  add_git_tag(tag: "v#{kod}")
end
```

Wzorzec złożony z opcji udokumentowanych w `fastlane action gradle` i `fastlane action supply`. **Wysyłki
nie testowano**, bo wymaga klucza konta serwisowego Google Play, a sekretów w zadaniach się nie używa.
Budowa z podpisem wymaga projektu Android i keystore. Sprawdź ją najpierw na torze `internal`.

### 9. Własna akcja, lane prywatny, Appfile i błędy `sh`

```ruby
# fastlane/actions/danaco_wersja.rb (wczytywana automatycznie)
module Fastlane
  module Actions
    class DanacoWersjaAction < Action
      def self.run(params)
        "#{params[:przedrostek]}-#{Actions.sh('git rev-list --count HEAD', log: false).strip}"
      end
      def self.description
        "Nazwa wersji Danaco z liczby commitów"
      end
      def self.available_options
        [FastlaneCore::ConfigItem.new(key: :przedrostek, description: "Przedrostek", default_value: "v")]
      end
      def self.is_supported?(platform)
        true
      end
    end
  end
end
```

```ruby
# fastlane/Appfile
package_name("pl.danaco.demo")
```

```ruby
platform :android do
  private_lane :wspolny_krok do |options|
    UI.message("Wspólny krok dla: #{options[:dla]}")
  end
  lane :zlozony do
    wspolny_krok(dla: "zlozony")
    UI.message("Własna akcja: #{danaco_wersja(przedrostek: 'demo')}")
    UI.message("Pakiet z Appfile: #{CredentialsManager::AppfileConfig.try_fetch_value(:package_name)}")
    sh("exit 3", error_callback: ->(r) { UI.important("sh zakończone błędem, obsłużone") })
    UI.message("Po sh z error_callback")
  end
end
```

`FASTLANE_DISABLE_COLORS=1 fastlane zlozony` wypisał `Wspólny krok dla: zlozony`, `Własna akcja: demo-2`,
`Pakiet z Appfile: pl.danaco.demo`, `sh zakończone błędem, obsłużone` i `Po sh z error_callback`, po czym
zakończył się kodem 0. Wnioski:

- `private_lane` nie pojawia się w `fastlane lanes`, więc nadaje się na wspólne kroki;
- akcje z `fastlane/actions/` działają bez wtyczek i gemów;
- `error_callback` pozwala obsłużyć błąd polecenia zamiast przerywać lane;
- `FASTLANE_DISABLE_COLORS=1` usuwa kolory, co ułatwia czytanie logów CI.

### 10. Diagnostyka środowiska przed zgłoszeniem problemu

```bash
fastlane env > fastlane-env.md
```

Raport (259 linii, Markdown) zawiera m.in.:

- sekcję `### Stack`: `OS | debian_based forky/sid`, `Ruby | 3.4.11`, `Bundler? | false`;
- ustawienia locale;
- listę gemów i wtyczek;
- **pełną treść `Fastfile` i `Appfile`** (`### fastlane files:`).

Przed wklejeniem raportu do zgłoszenia albo czatu usuń z niego dane klienta i sekrety.

### 11. Opcje przez zmienne środowiskowe i domyślny tor `supply`

`COLUMNS=300 fastlane action supply` i `… action gradle` pokazują pełne nazwy zmiennych, którymi można
ustawić każdą opcję bez zmiany Fastfile:

| Akcja | Opcja (zmienna) | Uwagi |
|---|---|---|
| `supply` | `track` (`SUPPLY_TRACK`) | **domyślnie `production`**; zawsze ustawiaj jawnie `internal`, `alpha` albo `beta` |
| `supply` | `package_name` (`SUPPLY_PACKAGE_NAME`) | domyślnie z `Appfile` (wyświetlone jako `pl.danaco.demo`) |
| `supply` | `json_key` / `json_key_data` (`SUPPLY_JSON_KEY`, `SUPPLY_JSON_KEY_DATA`) | klucz konta serwisowego, plik albo treść |
| `supply` | `aab`, `apk` (`SUPPLY_AAB`, `SUPPLY_APK`) | pliki do wysyłki |
| `supply` | `release_status` (`SUPPLY_RELEASE_STATUS`) | domyślnie `completed`; `draft` zostawia wydanie do ręcznego zatwierdzenia |
| `supply` | `validate_only` (`SUPPLY_VALIDATE_ONLY`) | walidacja w Google Play bez publikacji (nadal wymaga klucza) |
| `supply` | `skip_upload_metadata/_images/_screenshots` | wysyłka samego pliku bez opisów sklepu |
| `gradle` | `task`, `flavor`, `build_type` (`FL_GRADLE_TASK`, `FL_GRADLE_FLAVOR`, `FL_GRADLE_BUILD_TYPE`) | nazwa zadania powstaje z trzech części, np. `bundleProdukcjaRelease` |
| `gradle` | `project_dir` (`FL_GRADLE_PROJECT_DIR`), `gradle_path` (`FL_GRADLE_PATH`) | domyślnie `.`, czyli `fastlane/`; stąd przepis 3 |
| `gradle` | `properties` (`FL_GRADLE_PROPERTIES`), `flags` (`FL_GRADLE_FLAGS`) | `-P…`, dodatkowe przełączniki |

Najbezpieczniej jest ustawić w lane'ie wydania `track: "internal"` i `release_status: "draft"`, a
awans na produkcję zrobić osobnym lane'em (`SUPPLY_TRACK_PROMOTE_TO`). Zmienne z `.env.NAZWA` pozwalają
mieć jedną definicję lane'a dla kilku aplikacji albo klientów.

## Integracja z innymi programami serwera

- **gradle i Android SDK:** akcja `gradle` i zmienna `ANDROID_HOME`. Pamięć Gradle — prywatna dla konta (sekcja „Pliki tymczasowe…”).
- **flutter:** `flutter build appbundle --release` działa od 02.10.2026; podpis kluczem przesyłania przez `key.properties` — skill `flutter`, przepis 5.3; `supply` wysyła gotowy AAB.
- **maestro, appium:** testy UI jako krok `sh` przed publikacją.
- **android-emulator:** urządzenie dla `screengrab` i testów instrumentalnych. Od 02.10.2026 konto `admin`
  jest w grupie `kvm` (rozruch 35 s, instalacja APK i zrzut 1080×2400 sprawdzone); konta bez `kvm`
  (np. `agent`) — fizyczne urządzenie albo CI z KVM.
- **git:** `number_of_commits`, `git_branch`, `ensure_git_status_clean`, `add_git_tag`,
  `commit_version_bump`.
- **CI:** `fastlane wydanie` jako jeden krok, `report.xml` jako raport JUnit. Workflow sprawdzaj
  `actionlint`.
- **flutter:** `sh("cd .. && flutter build appbundle")`, a potem `supply` z plikiem AAB.

## Wydajność

- Start fastlane trwa około 1,2 s (Ruby i gemy), a prosty lane 1,26 s.
- Czas zależy od narzędzi pod spodem: `gradle --no-daemon` z prostym zadaniem trwał 16,6 s przy
  obciążeniu serwera około 100. Budowa AAB trwa minuty.
- Przy wielu uruchomieniach Gradle bez `--no-daemon` demon skraca kolejne budowy. Na współdzielonym
  serwerze wyłączaj go po pracy (`gradle --stop`).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Errno::ENOENT … /projekt/adb` | brak `ANDROID_HOME` | `export ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk` |
| `Cannot mkdir '/danaco-nexus/danaco-user/…/.android': Permission denied` | akcja woła `adb` z SDK z pominięciem nakładki, a `~` jest zamknięty | `adb_path: "/danaco-nexus/danaco-programs/bin/adb"` w akcji (przepis 6) |
| „A Gradle build's root directory should contain … settings files” | względny `project_dir` | `File.expand_path("..")` (przepis 3) |
| `./gradlew: not found` w `sh` | lane działa w `fastlane/` | `sh("cd .. && ./gradlew …")` albo ścieżka bezwzględna |
| `[!] …`, kod 1 | `UI.user_error!` albo błąd akcji | czytaj linię Fastfile w logu; blok `error` |
| `Could not find action…` | literówka albo akcja z wtyczki | `fastlane actions`, `fastlane add_plugin` |
| iOS: `gym`/`match` nie działają | Linux | macOS |
| sekret w logu | `sh` z hasłem | `log: false`, dane z `ENV` |
| wydanie trafiło na produkcję | domyślne `track: production` w `supply` | zawsze `track: "internal"` i `release_status: "draft"` (przepis 11) |
| w zgłoszeniu problemu widać Fastfile klienta | `fastlane env` dołącza treść plików | przejrzyj raport przed wysłaniem (przepis 10) |
| zmienne z `.env` nie działają | plik w złym miejscu albo nazwa | `fastlane/.env`, `fastlane/.env.NAZWA`, `--env NAZWA` |

## Checklista

- [ ] Lane'y mają `desc`, dane podpisu pochodzą z `ENV`, a `.env` z sekretami nie trafia do gita.
- [ ] `ANDROID_HOME` jest ustawione, `HOME` dla adb przekierowany do pamięci konta, a `project_dir`
  bezwzględne.
- [ ] Lane wydania zaczyna się od `ensure_git_status_clean`, a numer wersji pochodzi z gita.
- [ ] `fastlane lanes` i `fastlane action …` sprawdzone przed pierwszym uruchomieniem.
- [ ] `supply` ma jawne `track: "internal"` (domyślnie jest `production`) i `release_status: "draft"`.
- [ ] `report.xml` trafia do CI, a Gradle i serwer adb po pracy są zatrzymane.
- [ ] Raport `fastlane env` przed udostępnieniem oczyszczony z treści Fastfile i Appfile.

## Ścieżka nauki

1. **Podstawy:** Fastfile, lane, `desc`, `UI.*`, `fastlane lanes` (przepisy 1, 7).
2. **Parametry i środowisko:** `options`, `.env`, `--env`, `lane_context`, katalog roboczy (przepisy 1–2).
3. **Akcje:** `gradle`, `adb_devices`, akcje gita, `fastlane run`, `fastlane action` (przepisy 3, 5–6).
4. **Niezawodność:** `before_all`, `error`, `UI.user_error!`, raport JUnit, `error_callback`, `fastlane env`
   (przepisy 4, 7, 9–10).
5. **Porządek w projekcie:** własne akcje w `fastlane/actions/`, `private_lane`, `Appfile` (przepis 9).
6. **Wydanie:** podpis, `supply`, tory Google Play, tagi (przepis 8), wtyczki (`fastlane add_plugin`).
   Dokumentacja: `https://docs.fastlane.tools`.

## Licencja

fastlane jest wydany na licencji **MIT**. Publikacja w Google Play podlega warunkom Google Play Console,
a nie licencji narzędzia.
