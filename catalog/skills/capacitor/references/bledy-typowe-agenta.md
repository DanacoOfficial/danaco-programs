---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/bledy-typowe-agenta.md
temat: "Czego model nie robi albo robi źle przy Capacitor: lista z poprawkami i lista przed oddaniem"
---

# Błędy typowe agenta przy Capacitor

## Kiedy czytać ten plik

Po pierwszej wersji aplikacji, przed oddaniem. Każdy punkt to błąd, który model popełnia, bo kod i budowa przechodzą
bez ostrzeżenia, a wada wychodzi dopiero u użytkownika.

## Wygląd i zachowanie na telefonie

| # | Błąd | Dlaczego boli | Poprawka |
|---|---|---|---|
| 1 | brak `viewport-fit=cover` albo `cover` bez `env(safe-area-inset-*)` | tekst pod paskiem stanu albo tło w innym kolorze pod paskami | `wyglad-w-aplikacji.md`, `podglad-telefonu.mjs` zgłasza |
| 2 | przypięty dolny pasek bez odstępu na pasek gestów | przyciski pod paskiem gestów, nie da się ich dotknąć | `padding-bottom: var(--dol)` w pasku, dopełnienie treści |
| 3 | `100vh` w układzie pełnoekranowym | część ekranu pod paskami i klawiaturą | `100dvh` |
| 4 | tylko tryb jasny | telefon w trybie ciemnym daje białe błyski i jasną stronę w ciemnym oknie | para palet, `prefers-color-scheme`, `color-scheme` |
| 5 | akcent o kontraście 3,7:1 na białym | przycisk głównej akcji nieczytelny na słońcu | pomiar, ciemniejszy akcent (z `#e2570f` na `#c2410c`: 5,2:1) |
| 6 | cele dotyku 32–40 px, ikony bez etykiet | pudło w dotknięcie, brak dostępności | 48×48 px, tekst obok ikony |
| 7 | zaznaczanie tekstu na dotknięcie, szary błysk linku | strona zamiast aplikacji | `user-select: none`, `-webkit-tap-highlight-color` |
| 8 | brak obsługi przycisku wstecz | wstecz zamyka aplikację z drugiego ekranu | `App.addListener('backButton', …)` |
| 9 | nagłówek w jednym rozmiarze z resztą, wszystko `#333` na `#fff`, trzy jednakowe karty | ekran bez hierarchii i bez idei | koncepcja, jedna idea, akcent w jednym miejscu |
| 10 | emoji jako ikony, domyślny font systemowy bez decyzji | wygląd generatora | wektor w jednym stylu, krój osadzony w aplikacji (plik w `www/czcionki`) |
| 11 | tekst zastępczy w interfejsie, nazwa pakietu w interfejsie | niedokończony produkt | treść z domeny klienta |
| 12 | czcionki z sieci (Google Fonts) w aplikacji offline | bez sieci inna czcionka i migotanie | plik czcionki w pakiecie, `font-display: swap` |

## Konfiguracja i budowa

| # | Błąd | Dlaczego boli | Poprawka |
|---|---|---|---|
| 13 | `capacitor sync` pominięty po zmianie strony | stara strona w aplikacji, żadnego błędu | build strony → `sync` → `grep` w `assets/public` |
| 14 | wersje `@capacitor/*` inne niż CLI, `^` w `package.json` | `doctor` zgłasza niezgodność, budowa może paść w Gradle | `--save-exact`, ten sam numer |
| 15 | `appId` z myślnikiem albo wymyślony „na szybko” | zmiana po publikacji to nowa aplikacja | `pl.firma.aplikacja` ustalone z klientem przed `add android` |
| 16 | `server.url` zostawiony po pracy z serwerem dev | wydanie ładuje stronę z komputera dewelopera | `kontrola-projektu.py --wydanie` |
| 17 | ikona i splash domyślne | „niedokończona aplikacja” w pierwszym wrażeniu | `ikony-z-znaku.mjs` + `capacitor-assets`, obejrzenie |
| 18 | uprawnienia „na zapas” (`CAMERA`, `READ_EXTERNAL_STORAGE`), brak kontroli scalonego manifestu | dłuższa recenzja, utrata zaufania; `SCHEDULE_EXACT_ALARM` dociągnięte przez wtyczkę | `kontrola-apk.sh` z listą dozwolonych |
| 19 | `allowBackup="true"` przy danych poufnych | dane trafiają do kopii Google | `false` |
| 20 | klucz podpisu w repozytorium albo hasło w skrypcie | utrata kontroli nad aplikacją | klucz poza projektem, hasło z zmiennej (`KS_PLIK`, `KS_HASLO`) |
| 21 | wydanie podpisane kluczem debug | sklep odrzuca; aktualizacji nie da się wydać innym kluczem | `signingConfig` w `release`, `kontrola-apk.sh --wydanie` |
| 22 | `versionCode` bez zmiany | sklep odrzuca ten sam numer | zwiększaj przy każdym wydaniu |
| 23 | mapy źródeł i pliki testowe w `webDir` | większy pakiet, ujawnione źródła | `build.sourcemap: false`, kopia tylko potrzebnego |
| 24 | service worker w aplikacji z pakietem | stary cache pokazuje poprzednią wersję | w Capacitor nie rejestruj; pakiet już działa offline |
| 25 | `./gradlew` bez `ANDROID_HOME`/`JAVA_HOME`, zostawiony demon Gradle | `SDK location not found`, proces zajmuje pamięć | `scripts/buduj.sh` (`--no-daemon`) |

## Raportowanie

| # | Błąd | Poprawka |
|---|---|---|
| 26 | „zbudowano” bez rozmiaru i czasu | tabela z `buduj.sh` w raporcie |
| 27 | „przetestowano na telefonie”, choć serwer telefonu nie ma | napisz, co sprawdzono (podgląd web, aapt2, apksigner), a czego nie (urządzenie) |
| 28 | opis „działa” bez obejrzenia zrzutu | Read na arkusz i wniosek z tego, co widać |

## Lista przed oddaniem

1. `kontrola-projektu.py KATALOG --wydanie` — 0 błędów.
2. `podglad-telefonu.mjs` — 0 usterek, arkusz obejrzany, wnioski zapisane.
3. APK release: `kontrola-apk.sh app-release.apk --wydanie` — 0 błędów, uprawnienia zgodne z funkcjami.
4. AAB: `bundletool validate`, podpis kluczem przesyłania (nie próbnym), `versionCode` większy niż w sklepie.
5. Ikona i splash obejrzane; `appId` zgodny z ustaleniem.
6. W raporcie: rozmiary, czasy, co sprawdzono i czego nie (urządzenie, iOS).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/bledy-typowe-agenta.md`
