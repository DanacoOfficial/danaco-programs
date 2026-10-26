---
skill: fastlane
danaco-id: danaco-id-0939
program: fastlane
plik: references/google-play.md
temat: "Lane wydania do Google Play, opcje akcji gradle i supply, własne akcje, Appfile, raport fastlane env"
---

# fastlane: wydanie do Google Play i porządek w projekcie

Kiedy czytać ten plik: gdy piszesz lane budujący podpisany AAB i wysyłający go do Google Play,
gdy potrzebujesz opcji akcji `gradle` albo `supply` (w tym nazw zmiennych środowiskowych), gdy
dzielisz Fastfile na własne akcje i lane'y prywatne, oraz przed udostępnieniem raportu `fastlane env`.

## Wzorzec lane'a wydania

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

Wzorzec złożono z opcji opisanych w `fastlane action gradle` i `fastlane action supply`. Wysyłki
nie sprawdzono na serwerze: wymaga klucza konta usługi Google Play, który dostarcza właściciel konta
sklepu. Najpierw próbuj na torze `internal` z `release_status: "draft"`, a awans na produkcję rób
osobnym lane'em (`SUPPLY_TRACK_PROMOTE_TO`).

## Opcje przez zmienne środowiskowe

`COLUMNS=300 fastlane action <akcja>` pokazuje pełne nazwy zmiennych, którymi można ustawić każdą
opcję bez zmiany Fastfile.

| Akcja | Opcja (zmienna) | Uwagi |
|---|---|---|
| `supply` | `track` (`SUPPLY_TRACK`) | **domyślnie `production`** — zawsze ustawiaj jawnie `internal`, `alpha` albo `beta` |
| `supply` | `package_name` (`SUPPLY_PACKAGE_NAME`) | domyślnie z `fastlane/Appfile` |
| `supply` | `json_key` / `json_key_data` (`SUPPLY_JSON_KEY`, `SUPPLY_JSON_KEY_DATA`) | klucz konta usługi: ścieżka do pliku albo treść |
| `supply` | `aab`, `apk` (`SUPPLY_AAB`, `SUPPLY_APK`) | pliki do wysyłki |
| `supply` | `release_status` (`SUPPLY_RELEASE_STATUS`) | domyślnie `completed`; `draft` zostawia wydanie do ręcznego zatwierdzenia |
| `supply` | `validate_only` (`SUPPLY_VALIDATE_ONLY`) | sprawdzenie w Google Play bez publikacji (nadal wymaga klucza) |
| `supply` | `skip_upload_metadata`, `skip_upload_images`, `skip_upload_screenshots` | wysyłka samego pliku bez opisów sklepu |
| `gradle` | `task`, `flavor`, `build_type` (`FL_GRADLE_TASK`, `FL_GRADLE_FLAVOR`, `FL_GRADLE_BUILD_TYPE`) | nazwa zadania powstaje z trzech części, np. `bundleProdukcjaRelease` |
| `gradle` | `project_dir` (`FL_GRADLE_PROJECT_DIR`), `gradle_path` (`FL_GRADLE_PATH`) | domyślnie `.`, czyli katalog `fastlane/` — podawaj ścieżkę bezwzględną |
| `gradle` | `properties` (`FL_GRADLE_PROPERTIES`), `flags` (`FL_GRADLE_FLAGS`) | `-Pklucz=wartość`, dodatkowe przełączniki |

Plik `.env.NAZWA` z tymi zmiennymi pozwala mieć jedną definicję lane'a dla kilku aplikacji albo
klientów (`fastlane wydanie --env klient-a`).

## Akcja gradle — sprawdzone zachowanie

```ruby
lane :gradle_proba do
  gradle(task: "wersja", project_dir: File.expand_path(".."), gradle_path: "/danaco-nexus/danaco-programs/bin/gradle",
         properties: { "wersja" => "1.2.3" }, flags: "--no-daemon -q")
end
```

Z `project_dir: File.expand_path("..")` akcja wywołała `gradle wersja -p /…/projekt -Pwersja=1.2.3`
i zakończyła się sukcesem. Z `project_dir: ".."` Gradle dostał błędną ścieżkę („A Gradle build's root
directory should contain one of the possible settings files”), a lane zakończył się kodem 1.
W projekcie z wrapperem pomiń `gradle_path`, wtedy akcja użyje `./gradlew`.

## Własna akcja, lane prywatny, Appfile

```ruby
# fastlane/actions/danaco_wersja.rb (wczytywana automatycznie)
module Fastlane
  module Actions
    class DanacoWersjaAction < Action
      def self.run(params)
        "#{params[:przedrostek]}-#{Actions.sh('git rev-list --count HEAD', log: false).strip}"
      end
      def self.description
        "Nazwa wersji z liczby commitów"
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
  end
end
```

Sprawdzone: lane wypisał `Własna akcja: demo-2`, `Pakiet z Appfile: pl.danaco.demo` i zakończył się
kodem 0 mimo `exit 3`, bo `error_callback` obsłużył błąd. `private_lane` nie pojawia się w
`fastlane lanes`, więc nadaje się na wspólne kroki; akcje z `fastlane/actions/` działają bez wtyczek.

## Raport środowiska

`fastlane env > fastlane-env.md` tworzy raport w Markdown: system, Ruby 3.4.11, locale, gemy i
wtyczki, a także **pełną treść `Fastfile` i `Appfile`**. Przed wklejeniem raportu do zgłoszenia
usuń z niego dane klienta i sekrety.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastlane` · danaco-id-0939 · plik `references/google-play.md`
