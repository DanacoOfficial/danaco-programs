---
name: fastlane
description: "Automatyzuje budowę i wydania aplikacji Android plikiem Fastfile (fastlane 2.240.1, Ruby): lane'y z parametrami, numer wersji z historii gita, pliki .env i --env, akcje gradle, adb, git, wysyłka do Google Play (supply), haki before_all i error, raport JUnit dla CI, pojedyncze akcje przez fastlane run. Używaj zawsze, gdy zadanie brzmi: zautomatyzuj wydanie aplikacji Android, jedno polecenie do budowy i publikacji w Google Play, numer wersji z gita, potok wydań mobilnych w CI, Fastfile, także gdy użytkownik nie wymienia fastlane. Akcje iOS (gym, match, pilot) wymagają macOS — na tym serwerze iOS buduje eas."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom. Wysyłka do Google Play wymaga klucza konta usługi."
metadata:
  danaco-id: danaco-id-0939
  program: fastlane
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "2.240.1"
---

# fastlane — potok wydań aplikacji Android

`fastlane/Fastfile` (zwykły Ruby) definiuje lane'y, czyli nazwane sekwencje akcji. Biblioteka ma
273 akcje: `gradle`, `adb`, `supply` (Google Play), `screengrab`, akcje gita, `sh`. Na Linuksie
działa część androidowa; akcje iOS wymagają macOS.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fastlane` → Ruby 3.4.11 i gemy w `/danaco-nexus/danaco-programs/kod/fastlane/program` |
| zmienne nakładki | `FASTLANE_SKIP_UPDATE_CHECK=1`, `FASTLANE_OPT_OUT_USAGE=1` (bez telemetrii), `FASTLANE_HIDE_CHANGELOG=1`, `LANG=C.UTF-8` |
| start | ok. 1,5 s; prosty lane podobnie |
| wyniki przebiegu | `fastlane/README.md` (spis lane'ów) i `fastlane/report.xml` (JUnit) — dopisz `report.xml` do `.gitignore` |
| Android | `ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk`, Gradle z pamięcią konta |

## Kiedy fastlane, a kiedy inny program

| Potrzeba | Wybór |
|---|---|
| powtarzalny potok: wersja → budowa AAB → testy → Google Play | **fastlane** |
| jednorazowa budowa | `./gradlew bundleRelease`, `flutter build appbundle` |
| aplikacja Expo: budowa w chmurze i sklepy, także iOS | `eas` |
| testy UI | `maestro`, `appium` (fastlane wywołuje je przez `sh`) |
| ogólne CI | GitHub Actions, `make`; fastlane to warstwa mobilna wołana z CI |

## Zasady pracy

1. **Uruchamiaj z katalogu projektu** (tego, w którym leży `fastlane/`), ale pamiętaj, że lane działa
   w `fastlane/` — `Dir.pwd` i `sh` widzą ten katalog. Pliki projektu wskazuj przez `../` albo
   `File.expand_path("..")`.
2. **`project_dir` akcji `gradle` zawsze bezwzględny** (`File.expand_path("..")`) — względne `..`
   kończy się błędem „root directory should contain … settings files”.
3. **`adb_path: "/danaco-nexus/danaco-programs/bin/adb"`** w akcjach `adb`, `adb_devices`, `screengrab`.
   Domyślnie akcja woła `adb` z SDK wprost, a ten pada na `Cannot mkdir '…/.android': Permission denied`
   (dom konta jest zamknięty); nakładka przestawia `HOME` adb na katalog konta.
4. **Sekrety tylko z `ENV`** (hasła magazynu kluczy, klucz JSON Google Play), pliki poza repozytorium,
   `sh(…, log: false)` przy poleceniach z hasłem.
5. **`supply` ma domyślnie `track: production`** — zawsze ustawiaj `track: "internal"` i
   `release_status: "draft"`.

## Przepisy

### Lane z parametrami, numerem wersji z gita i `.env`

```bash przepis
git init -q . && git -c user.email=a@b -c user.name=a commit -q --allow-empty -m a && git -c user.email=a@b -c user.name=a commit -q --allow-empty -m b
mkdir fastlane
cp "$SKILL_DIR/assets/Fastfile-info" fastlane/Fastfile
printf 'DANACO_SRODOWISKO=testowe\n' > fastlane/.env.testy
FASTLANE_DISABLE_COLORS=1 fastlane info wersja:1.2.3 --env testy 2>&1 | grep -oE 'Parametr wersja: .*|versionCode: .*|Środowisko: .*|Katalog: .*|finished successfully'
# oczekiwane: Parametr wersja: 1.2.3
# oczekiwane: versionCode: 2
# oczekiwane: Środowisko: testowe
# oczekiwane: Katalog: fastlane
# oczekiwane: finished successfully
```

Parametry `klucz:wartość` trafiają do `options[:klucz]`; `--env NAZWA` wczytuje `fastlane/.env.NAZWA`
po `fastlane/.env`. Wartości między krokami przekazuj przez `lane_context[:KLUCZ]`.

### Przerwanie z komunikatem i hak `error`

```bash przepis
mkdir fastlane
cp "$SKILL_DIR/assets/Fastfile-kontrola" fastlane/Fastfile
if FASTLANE_DISABLE_COLORS=1 fastlane kontrola > log.txt 2>&1; then echo "kod 0"; else echo "kod $?"; fi
grep -oE 'Obsłużono błąd w kontrola: .*|\[!\] .*' log.txt
# oczekiwane: kod 1
# oczekiwane: Obsłużono błąd w kontrola: Brak pliku keystore
# oczekiwane: [!] Brak pliku keystore
```

W bloku `error` powiadamiaj zespół albo sprzątaj pliki robocze; kod 1 zatrzymuje krok CI.

### Pojedyncza akcja, spis lane'ów i raport JUnit

```bash przepis
git init -q . && git -c user.email=a@b -c user.name=a commit -q --allow-empty -m a
mkdir fastlane
printf 'default_platform(:android)\nplatform :android do\n  desc "Pierwszy"\n  lane :pierwszy do\n    UI.message("ok")\n  end\nend\n' > fastlane/Fastfile
FASTLANE_DISABLE_COLORS=1 fastlane run number_of_commits 2>&1 | grep -o 'Result: 1'
FASTLANE_DISABLE_COLORS=1 fastlane lanes 2>&1 | grep -o 'fastlane android pierwszy'
FASTLANE_DISABLE_COLORS=1 fastlane pierwszy >/dev/null 2>&1
grep -o '<testsuite name="fastlane.lanes"' fastlane/report.xml
# oczekiwane: Result: 1
# oczekiwane: fastlane android pierwszy
# oczekiwane: <testsuite name="fastlane.lanes"
```

`fastlane run AKCJA opcja:wartość` sprawdza akcję przed wpisaniem do Fastfile; `fastlane action NAZWA`
pokazuje wszystkie opcje i zmienne środowiskowe bez sieci.

## Konstrukcje Fastfile

| Konstrukcja | Działanie |
|---|---|
| `default_platform(:android)`, `platform :android do … end` | platforma i jej lane'y |
| `desc "…"` + `lane :nazwa do \|options\| … end` | lane z opisem i parametrami |
| `private_lane` | wspólny krok niewidoczny w `fastlane lanes` |
| `before_all`, `after_all`, `error do \|lane, exception\|` | haki wokół każdego lane'a |
| `UI.message`, `UI.important`, `UI.user_error!` | log i przerwanie z czytelnym komunikatem |
| `sh("polecenie", log: false, error_callback: ->(r) { … })` | polecenie powłoki; `error_callback` obsługuje kod różny od 0 |
| `ensure_git_status_clean`, `number_of_commits`, `git_branch`, `add_git_tag` | wersja i tagi z gita |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Errno::ENOENT … /projekt/adb` | akcja nie zna SDK | `ANDROID_HOME` albo `adb_path` |
| `Cannot mkdir '…/.android': Permission denied` | `adb` z SDK z pominięciem nakładki | `adb_path: "/danaco-nexus/danaco-programs/bin/adb"` |
| „A Gradle build's root directory should contain … settings files” | względny `project_dir` | `File.expand_path("..")` |
| `./gradlew: not found` w `sh` | lane działa w `fastlane/` | `sh("cd .. && ./gradlew …")` |
| wydanie trafiło na produkcję | domyślne `track: production` | `track: "internal"`, `release_status: "draft"` |
| bez `fastlane/` pyta o konfigurację i pada | `fastlane init` jest interaktywny | utwórz `fastlane/Fastfile` ręcznie |
| `gym`, `match`, `pilot` nie działają | Linux | iOS przez `eas` |

Gradle i serwer adb zatrzymuj po pracy (`gradle --stop`, `adb kill-server`) — serwer jest współdzielony.

## Pliki paczki

- `assets/Fastfile-info` — Fastfile z lane'em parametrów, wersji z gita i `.env`; wzór początku własnego Fastfile.
- `assets/Fastfile-kontrola` — Fastfile z `UI.user_error!` i hakiem `error`; wzór kontroli warunków przed wydaniem.
- `references/google-play.md` — czytaj, gdy piszesz lane wydania do Google Play, potrzebujesz opcji
  `gradle` i `supply` ze zmiennymi środowiskowymi, własnych akcji albo raportu `fastlane env`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastlane` · danaco-id-0939 · plik `SKILL.md`
