---
name: tauri
description: "Tauri CLI 2.11 — buduje lekkie aplikacje desktopowe/mobilne z frontendu web (HTML/CSS/JS/React/Vue) i rdzenia w Ruście, znacznie mniejsze i szczuplejsze pamięciowo niż Electron (bo używa systemowego silnika webowego zamiast pakować własny Chromium). Sięgaj po ten skill, gdy zadanie dotyczy zbudowania aplikacji desktopowej Danaco (Tauri to podstawa klienta Danaco Console — cienka instalacja PWA we własnym oknie), generowania kompletu ikon aplikacji ze źródłowego logo, inicjalizacji projektu Tauri nad istniejącym frontendem, albo diagnozowania środowiska budowania (Rust/Node/WebKit). NA TYM SERWERZE UNIKAJ `tauri build`/`cargo build` bez wyraźnej potrzeby — pełna kompilacja Rusta zajmuje setki MB–GB w katalogu `target/` na dysku już zajętym w 91–92%; do samej struktury projektu, konfiguracji i ikon wystarczą `tauri init`/`tauri icon`/`tauri info`, które NIE kompilują niczego."
---

# tauri — lekkie aplikacje desktopowe/mobilne (frontend web + rdzeń Rust)

## 1. Do czego służy, mocne strony, kiedy NIE używać

Tauri to framework do budowy aplikacji desktopowych (Windows/macOS/Linux) i mobilnych (Android/iOS) z
interfejsem napisanym w technologiach webowych (dowolny frontend — czysty HTML/JS, React, Vue, Svelte),
renderowanym przez SYSTEMOWY silnik webowy (WebKitGTK na Linuksie — sprawdzone: `webkit2gtk-4.1 2.52.6`
zainstalowany na serwerze), a logikę natywną/backendową pisze się w Ruście. Wersja CLI na serwerze:
**tauri-cli 2.11.5**, z pełnym łańcuchem narzędzi Rust gotowym (`rustc`/`cargo` 1.98.1, `rustup` 1.29.1).

**Mocne strony:**
- **Znacznie mniejszy rozmiar dystrybucji niż Electron** — bo NIE pakuje własnej kopii Chromium (jak
  robi Electron), tylko korzysta z silnika już obecnego w systemie operacyjnym użytkownika — kluczowe
  dla modelu wdrożenia Danaco: „klient = cienka instalacja PWA we własnym oknie”.
- **Rdzeń w Ruście** — bezpieczeństwo pamięci, wydajność, dostęp do pełnego API systemowego przez
  polecenia Tauri (Rust ↔ JS) bez potrzeby Node.js w produkcie finalnym.
- **`tauri icon` generuje KOMPLET ikon ze źródłowego jednego obrazu** — sprawdzone w próbie: z
  pojedynczego PNG 512×512 wygenerowano w niecałą sekundę pełny zestaw dla desktop (32×32 do 128×128@2x,
  `.ico`, `.icns`), iOS (AppIcon w wielu rozdzielczościach) i Android (mipmap hdpi–xxxhdpi, wersje
  okrągłe) — bez ręcznego eksportowania dziesiątek plików osobno w edytorze grafiki.
- **`tauri init` osadza szkielet projektu Tauri nad ISTNIEJĄCYM frontendem** — nie wymusza własnej
  struktury frontendu; sprawdzone: działa nad prostym `package.json`+`index.html` bez frameworka.
- **Aplikacje mobilne z tego samego kodu** (`tauri android`/`tauri ios` — obecne w liście podkomend) —
  ten sam frontend web, ten sam rdzeń Rust, na telefon zamiast na desktop.
- **Klucze podpisywania aktualizacji wbudowane** (`tauri signer generate`) — mechanizm bezpiecznych
  aktualizacji automatycznych bez zewnętrznego narzędzia.

**Kiedy NIE używać / czym zastąpić:**
- **Gdy aplikacja MUSI mieć identyczny silnik renderowania na każdej platformie** (piksel w piksel) —
  Tauri używa RÓŻNYCH silników systemowych (WebKit na Linux/macOS, WebView2/Edge na Windows) — drobne
  różnice renderowania CSS między platformami są możliwe, w odróżnieniu od Electrona (zawsze ten sam
  Chromium wszędzie). Jeśli to krytyczne dla produktu, rozważ `electron` (osobny skill) mimo większego
  rozmiaru dystrybucji.
- **Do prostej strony WWW/PWA bez potrzeby natywnego okna/API systemowego** — zwykła strona serwowana
  przez `caddy`/`frankenphp` jest prostsza; Tauri ma sens, gdy potrzebny jest natywny proces desktopowy
  (dostęp do plików, tacka systemowa, natywne okno) zgodnie z modelem wdrożenia Danaco.
- **Do pełnej kompilacji/wydania na tym serwerze bez wyraźnej potrzeby** — patrz ostrzeżenie we
  frontmatterze; `cargo build`/`tauri build` tworzy katalog `target/` liczący setki MB do kilku GB
  (zależnie od liczby zależności Rust) — realne ryzyko na dysku zajętym w 91–92%.
- **Do backendu serwerowego** — logika Rust w Tauri działa WEWNĄTRZ aplikacji desktopowej klienta, nie
  jako serwer; do API serwerowego Danaco używane są inne technologie (poza zakresem tego skilla).

## 2. Uruchamianie na serwerze Nexusa

```
/danaco-nexus/danaco-programs/bin/tauri --version   # tauri-cli 2.11.5
/danaco-nexus/danaco-programs/bin/tauri info
```
Polecenie jest w PATH jako `tauri`. Pozycja w rejestrze programów jako `uzupelnienie` bez
udokumentowanego osobnego katalogu instalacyjnego poza PATH — samo polecenie `tauri` z PATH jest
stabilnym punktem wejścia.

**Wynik `tauri info` na tym serwerze (sprawdzone):** środowisko `[✔]` w pełni gotowe —
`webkit2gtk-4.1 2.52.6`, `rsvg2 2.61.3`, `rustc`/`cargo` 1.98.1, `node` 26.8.2, `pnpm` 12.4.2, `npm`
11.19.1, `bun` 1.4.2, `deno` 2.9.7 — wszystkie narzędzia frontendowe I backendowe potrzebne do pełnego
cyklu budowania są obecne. Uruchom `tauri info` jako PIERWSZY krok przy diagnozowaniu jakiegokolwiek
problemu ze środowiskiem budowania (brakująca zależność systemowa objawia się tu znakiem `[✘]`/brakiem
wersji zamiast `[✔]`).

**Praca bez okna, tylko CPU, piaskownica:** `tauri init`/`tauri icon`/`tauri info`/`tauri signer` nie
wymagają wyświetlacza ani sieci (poza ewentualnym pobraniem zależności Rust/npm przy pierwszym
`cargo build`/`npm install`, które idzie przez pośrednika piaskownicy). `tauri dev`/`tauri build` w
pełnym trybie próbują uruchomić/skompilować cały rdzeń Rust — na serwerze bez okna i z ograniczonym
dyskiem traktuj je jako operacje wymagające `nice -n 19 ionice -c3 timeout` i świadomej zgody, nie jako
rutynowy krok weryfikacji.

## 3. Przegląd podkomend istotnych w praktyce

| Podkomenda | Działanie |
|---|---|
| `tauri info` | Diagnostyka środowiska — wersje Rust/Node/WebKit i wykryte pakiety/wtyczki/konfigurację istniejącego projektu. Bezkosztowe, zawsze bezpieczne do uruchomienia. |
| `tauri init [opcje]` | Zakłada szkielet `src-tauri/` (Rust) nad istniejącym katalogiem frontendu. Kluczowe flagi: `--ci` (bez pytań interaktywnych — wymagane w pracy bez terminala), `--app-name`, `--window-title`, `--frontend-dist ŚCIEŻKA` (gdzie leży zbudowany frontend), `--dev-url ADRES` (adres serwera deweloperskiego frontendu), `--before-dev-command`/`--before-build-command` (polecenie budujące frontend przed uruchomieniem Tauri, np. `npm run build`). |
| `tauri icon PLIK-ŹRÓDŁOWY [-o KATALOG]` | Generuje komplet ikon dla wszystkich platform z jednego obrazu źródłowego (zalecane min. 1024×1024, format PNG z przezroczystością). |
| `tauri dev` | Uruchamia aplikację w trybie deweloperskim z hot-reload — wymaga wyświetlacza (okno WebKit), NIE działa bez środowiska graficznego na serwerze bez okna. |
| `tauri build` | Pełna kompilacja wydania (release) + generowanie instalatorów. Ciężka operacja — patrz ostrzeżenia. |
| `tauri signer generate -w PLIK -p HASŁO` | Generuje parę kluczy (prywatny/publiczny) do podpisywania aktualizacji automatycznych. |
| `tauri add NAZWA-WTYCZKI` | Dodaje oficjalną wtyczkę Tauri (np. `fs`, `notification`, `updater`) do projektu — modyfikuje `Cargo.toml`/`tauri.conf.json`. |
| `tauri capability`/`tauri permission` | Zarządzanie modelem uprawnień Tauri 2 (jawne przyznawanie dostępu do API systemowego oknom/wtyczkom — model bezpieczeństwa „domyślnie zablokowane”). |
| `tauri inspect wix-upgrade-code` | Narzędzie pomocnicze specyficzne dla instalatora Windows (MSI) — pokazuje domyślny kod aktualizacji wyliczony z nazwy produktu. |
| `tauri migrate` | Migracja konfiguracji projektu z Tauri v1 do v2 (przydatne przy pracy z istniejącym, starszym projektem klienta). |
| `tauri completions` | Generuje uzupełnianie poleceń dla powłoki (Bash/Zsh/Fish/PowerShell). |

## 4. Przepisy krok po kroku (przetestowane na serwerze, minimalny projekt próbny)

### Przepis 1 — sprawdzić gotowość środowiska przed jakąkolwiek pracą

```bash
tauri info
```
Wynik próby: pełne `[✔]` dla WebKit, Rust, Node i menedżerów pakietów (szczegóły w sekcji 2). Zawsze
pierwszy krok — jeśli klient/projekt zgłasza błąd budowania, ten raport często od razu wskazuje brakujący
składnik środowiska zanim zacznie się analizować sam kod aplikacji.

### Przepis 2 — osadzić Tauri nad istniejącym frontendem (bez frameworka)

```bash
mkdir -p aplikacja/src && cd aplikacja
echo '{"name":"proba","version":"0.1.0"}' > package.json
echo '<html><body><h1>Danaco</h1></body></html>' > src/index.html
tauri init --ci --app-name proba-danaco --window-title "Danaco Proba" \
  --frontend-dist ../dist --dev-url http://localhost:1420 \
  --before-dev-command "" --before-build-command ""
```
Wynik próby: utworzony `src-tauri/` z `tauri.conf.json`, `Cargo.toml`, `build.rs`, `src/main.rs`,
`src/lib.rs`, `capabilities/default.json` i pełnym zestawem domyślnych ikon placeholder. **Pułapka
sprawdzona:** flaga nazywa się `--frontend-dist`, NIE `--dist-dir` (błąd `unexpected argument` przy
błędnej nazwie — sprawdź `tauri init --help` przy niepewności co do dokładnej nazwy flagi w danej wersji).
`--ci` jest OBOWIĄZKOWE przy pracy bez terminala interaktywnego — bez niej polecenie czeka na odpowiedzi.

### Przepis 3 — wygenerować komplet ikon aplikacji z jednego logo

```bash
magick -size 512x512 xc:"#6366F1" -gravity center -fill white -pointsize 200 -annotate 0 "N" logo.png
tauri icon logo.png -o src-tauri/icons
```
Wynik próby: `real 0m0.981s` — wygenerowane WSZYSTKIE warianty desktop (`32x32.png` … `128x128@2x.png`,
`icon.ico`, `icon.icns`), iOS (`AppIcon-*.png` w wielu rozdzielczościach) i Android (`mipmap-*/
ic_launcher*.png`, wersje okrągłe) z jednego źródłowego pliku 512×512. Cały katalog `src-tauri` po tej
operacji waży zaledwie **396 KB** — zero ryzyka dla dysku. **Zalecenie jakości studyjnej:** źródłowe
logo powinno być min. 1024×1024 (nie 512×512 jak w tej próbie minimalnej) dla najostrzejszych dużych
wariantów (np. `StoreLogo.png` Windows Store, `Square310x310Logo.png`) — mniejsze źródło działa, ale
duże warianty będą powiększone/wygładzone zamiast ostre.

### Przepis 4 — wygenerować klucze do podpisywania aktualizacji automatycznych

```bash
tauri signer generate -w klucz-prywatny.key -p "silne-haslo-produkcyjne"
```
Wynik próby: para plików `klucz-prywatny.key` (prywatny) i `klucz-prywatny.key.pub` (publiczny), z
jasnym ostrzeżeniem „ATTENTION: If you lose your private key OR password, you'll not be able to sign
your update package”. **Klucz prywatny NIGDY nie trafia do repozytorium ani do żadnego materiału
publicznego** — przechowuj go poza gitem (analogicznie do magazynu kluczy Android, skill `sdk`), a
podpisywanie w CI/CD wykonuj przez zmienne środowiskowe `TAURI_SIGNING_PRIVATE_KEY`/
`TAURI_SIGNING_PRIVATE_KEY_PASSWORD`, nie przez wpisanie hasła wprost w skrypcie.

### Przepis 5 — sprawdzić konfigurację projektu bez kompilacji

```bash
cat src-tauri/tauri.conf.json
```
Wynik próby: pełny, czytelny JSON — `productName`, `identifier` (domyślnie `com.tauri.dev`, **ZAWSZE
zmień na docelowy identyfikator produktu Danaco** przed pierwszym wydaniem, bo trafia do systemu
operacyjnego jako trwały identyfikator aplikacji), `build.frontendDist`/`build.devUrl`, `app.windows`
(rozmiar, tytuł, zmienialność rozmiaru okna), `bundle.icon` (lista ścieżek do ikon z przepisu 3),
`bundle.targets: "all"` (wszystkie formaty instalatorów dla danej platformy — można zawęzić do
konkretnego, np. `"deb"`, żeby skrócić czas budowania na docelowej platformie).

### Przepis 6 — sprawdzić dostępne narzędzia diagnostyczne bez kompilacji

```bash
tauri inspect wix-upgrade-code
```
Wypisuje domyślny kod aktualizacji (Upgrade Code) dla instalatora Windows MSI, wyliczony deterministycznie
z `productName` — przydatne przy przygotowywaniu wydania dla Windows bez faktycznego budowania na tym
serwerze (kompilacja pod Windows i tak wymaga osobnego środowiska/CI z odpowiednim celem kompilacji).

### Przepis 7 — sprawdzić opcje `tauri build` PRZED jego uruchomieniem (planowanie, nie wykonanie)

```bash
tauri build --help
```
Kluczowe flagi widoczne w pomocy: `-d`/`--debug` (build debugowy, szybszy, większy plik — do testów, nie
do wydania), `-t`/`--target TRÓJKA` (kompilacja krzyżowa na inną platformę/architekturę — wymaga
zainstalowanego odpowiedniego celu Rust przez `rustup target add`), `-r`/`--runner` (zamiennik `cargo`,
rzadko potrzebne). **Świadomie NIE uruchomiono pełnego `tauri build` w tej sesji** — na serwerze
produkcyjnym z dyskiem zajętym w 91–92% i zasadą „bez pobierania dużych zależności bez potrzeby”, pełna
kompilacja Rust (dziesiątki–setki zależności `crates.io` pobierane i kompilowane do `target/`) jest
operacją do wykonania świadomie, z `nice`/`ionice`/`timeout` i po sprawdzeniu wolnego miejsca, nie
rutynowo przy każdej weryfikacji.

### Przepis 8 — jeśli `tauri build` jest faktycznie potrzebny: zasady bezpieczeństwa dysku

```bash
df -h /danaco                              # sprawdź wolne miejsce PRZED
nice -n 19 ionice -c3 timeout 1800 tauri build -d   # -d: build debug, szybszy niż release
du -sh src-tauri/target                    # sprawdź realny koszt po
/bin/rm -rf src-tauri/target                # posprzątaj po zadaniu testowym (rm zwykły przenosi do kosza, nie zwalnia miejsca)
```
Wzorzec, gdy pełna kompilacja jest jednak nieunikniona (np. finalna weryfikacja przed wydaniem) —
zawsze `--debug` do samej weryfikacji „czy się kompiluje” (znacznie szybsze niż pełny release z
optymalizacją LTO), zawsze sprzątanie `target/` po zakończeniu na tym konkretnym, współdzielonym
serwerze (katalog `target/` typowego projektu Tauri to setki MB do kilku GB w zależności od liczby
zależności — nie zostawiaj go bez wyraźnej, trwałej potrzeby).

## 4a. Bezpieczeństwo aplikacji Tauri 2 — co sprawdzić przed oddaniem (sprawdzone 01.10.2026)

Tauri łączy WebView (treść HTML/JS) z kodem Rust, który ma dostęp do systemu. Jakość aplikacji to
przede wszystkim **wąski most** między nimi.

**Stan domyślny po `tauri init --ci` (tauri-cli 2.11.5):**
- `src-tauri/tauri.conf.json` → `app.security.csp` = **`null`** — brak Content Security Policy:
  wstrzyknięty skrypt w WebView może ładować zasoby z dowolnego źródła.
- `src-tauri/capabilities/default.json` → okno `main`, uprawnienia `["core:default"]` (tylko rdzeń,
  bez dostępu do plików, powłoki, sieci).
- `tauri permission ls` przed pierwszą budową: `permission file not found, please build your
  application once first` — lista uprawnień powstaje dopiero z `cargo build` (pliki `gen/schemas`).

**Zasady:**
1. Ustaw CSP w `tauri.conf.json`, np.
   `"security": { "csp": "default-src 'self'; img-src 'self' data:; connect-src 'self' https://api.klienta.pl" }`
   — bez `'unsafe-inline'`/`'unsafe-eval'`, bez `*`.
2. Uprawnienia w `capabilities/*.json` — tylko potrzebne, z zakresami (np. dostęp do plików tylko
   w `$APPDATA/**`), osobne capability dla okien o różnych rolach. `tauri add <plugin>` dopisuje
   domyślne uprawnienia wtyczki — przejrzyj je i zawęź.
3. Komendy Rust (`#[tauri::command]`) traktuj jak publiczne API: waliduj argumenty z frontendu,
   nie przyjmuj ścieżek ani poleceń powłoki w surowej postaci.
4. Aktualizacje automatyczne tylko podpisane (`tauri signer generate`, przepis 4); klucz prywatny
   poza repozytorium.
5. Kontrola przed wydaniem: `git diff` plików `tauri.conf.json` i `capabilities/` w każdej zmianie,
   `cargo audit`/`osv-scanner` na `Cargo.lock` i lockfile frontendu.

**Budowa na tym serwerze:** zależności Tauri nie są w lokalnym cache Cargo (`cargo fetch --offline`
kończy się błędem rozwiązywania) — pierwsza budowa pobiera setki skrzynek i kompiluje kilka minut;
planuj ją z `nice -n 19`, z `CARGO_TARGET_DIR` w `$TMPDIR` i przy niskim obciążeniu serwera.

## 5. Jakość, wydajność, limity i pułapki

- **Wydajność operacji lekkich (z prób):** `tauri icon` — 0,98 s dla kompletu wszystkich platform;
  `tauri init`/`tauri signer generate` — poniżej sekundy każda. Te operacje są bezpieczne do rutynowego
  używania bez specjalnych środków ostrożności.
- **KLUCZOWA ZASADA — unikaj pełnej kompilacji bez potrzeby.** Patrz przepisy 7–8. Największe ryzyko
  tego skilla na tym konkretnym serwerze to nie sam Tauri, tylko standardowy koszt kompilacji Rust
  (`cargo build`) na dysku bliskim zapełnienia.
- **Pułapka — `identifier` domyślny `com.tauri.dev`** — patrz przepis 5; zawsze zmień przed
  pierwszym wydaniem produktu Danaco na docelowy, unikalny identyfikator (wzorzec odwróconej domeny,
  np. `pl.danaco.nexus`, spójnie z konwencją widoczną w APK Danaco z skilla `sdk`).
- **Pułapka — `tauri dev` wymaga wyświetlacza** — nie próbuj uruchamiać go bezpośrednio na serwerze bez
  okna ani przez `xvfb-run` bez wyraźnej potrzeby (w odróżnieniu od Electrona/draw.io, tryb deweloperski
  Tauri renderuje realne natywne okno WebKit, nie ma trybu bezgłowego do podglądu w tym poleceniu).
- **Różnice silnika między platformami** — patrz sekcja 1; testuj krytyczny UI na docelowych platformach
  klienta, nie zakładaj identycznego renderowania z testu na jednej platformie.
- **Model uprawnień Tauri 2 jest domyślnie restrykcyjny** (`capabilities`/`permission`) — nowa
  funkcjonalność wymagająca dostępu do API systemowego (pliki, powiadomienia, sieć) NIE działa, dopóki
  nie zostanie jawnie dodana do pliku capability — częsta przyczyna „działa w dev, nie działa po
  zbudowaniu” przy pominięciu tego kroku.

## 6. Łączenie z innymi programami serwera

- **`node`/`bun`/`pnpm`/`npm`** — budowa/bundlowanie frontendu web przed/w trakcie `tauri build`
  (`beforeBuildCommand` w `tauri.conf.json`, przepis 2) — wszystkie cztery potwierdzone jako obecne i
  gotowe (`tauri info`, sekcja 2).
- **`magick`/Inkscape** — przygotowanie źródłowego logo (min. 1024×1024, PNG z przezroczystością) przed `tauri icon`.
- **`rustup`/`cargo`/`rustc`** — pełny łańcuch narzędzi Rust leżący pod `tauri build`/`tauri dev` —
  diagnostyka niskopoziomowych błędów kompilacji wykracza poza sam CLI Tauri.
- **`android-sdk`/`adb`** (skill `sdk`) — `tauri android` korzysta z tego samego Android SDK do budowy
  wariantu mobilnego aplikacji.
- **`electron`** — alternatywny framework aplikacji desktopowych z tej samej rodziny „frontend web +
  natywny rdzeń” — porównaj oba skille przy wyborze technologii dla konkretnego projektu klienta.

## 7. Weryfikacja wyniku

1. **`tauri info`** przed rozpoczęciem pracy — potwierdza gotowość środowiska (wszystkie `[✔]`).
2. **`cat src-tauri/tauri.conf.json`** po `tauri init`/zmianach konfiguracji — ręczna kontrola
   poprawności `identifier`, `productName`, ścieżek `frontendDist`/`devUrl`.
3. **Wizualna kontrola wygenerowanych ikon** — otwórz kilka plików z różnych rozmiarów/platform
   (`magick identify`/podgląd) przed uznaniem zestawu za gotowy — automatyczne skalowanie z małego
   źródła może dać rozmyte duże warianty (patrz przepis 3, zalecenie 1024×1024).
4. **Dla faktycznej kompilacji** (jeśli wykonana świadomie, przepis 8): kod wyjścia `tauri build`, plus
   obecność plików instalatorów w `src-tauri/target/release/bundle/` — sprawdź rozmiar i podstawowe
   metadane (`file`, `dpkg -I` dla `.deb`) przed przekazaniem dalej.
5. **Klucze podpisywania** — potwierdź istnienie PARY plików (`.key` i `.key.pub`) i że hasło zostało
   zapisane w bezpiecznym miejscu (menedżer haseł/sekretów), nie w plikach roboczych repozytorium.

## 8. Licencja

Tauri (CLI i framework rdzeniowy) jest udostępniony na podwójnej licencji **MIT / Apache License 2.0**
(do wyboru) — wolna, permisywna, bez ograniczeń komercyjnych. Bezpieczne do pełnego użycia produkcyjnego
w budowie klienta Danaco Console/Nexus bez zastrzeżeń licencyjnych.
