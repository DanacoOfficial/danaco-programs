---
name: pakowanie-aplikacji
description: "Dwa narzędzia pakowania aplikacji do dystrybucji: `briefcase` (BeeWare 0.4.5 — aplikacje Python do natywnych formatów Linux/Windows/macOS/Android/iOS/web) i `flatpak-builder` (1.4.8 — buduje pakiet Flatpak z manifestu YAML/JSON dla dowolnego języka). Użyj tego skilla, gdy zadanie klienta wymaga przygotowania dystrybucyjnego pakietu aplikacji: szkielet nowego projektu Python do spakowania, manifest Flatpak dla istniejącej aplikacji, albo diagnozy błędu budowy pakietu. Pełna budowa końcowego pakietu (AppImage/Flatpak/deb z prawdziwym środowiskiem uruchomieniowym) zwykle wymaga pobrania sporych zależności systemowych — ten skill pokazuje uczciwie, co da się zrobić w piaskownicy agenta Nexusa (szkielet, manifest, walidacja, diagnostyka), a co wymaga dokończenia poza nią."
license: >
  Briefcase (BeeWare) — BSD-3-Clause. flatpak-builder — LGPL-2.1-or-later (biblioteka i narzędzie).
  Szablon domyślny `briefcase-template` — BSD-3-Clause. Aplikacje spakowane tymi narzędziami zachowują
  własną, niezależną licencję kodu klienta — pakowanie nie zmienia licencji zawartości.
---

# pakowanie-aplikacji — briefcase (Python) i flatpak-builder (Flatpak)

## 1. Do czego służy i kiedy sięgać

`briefcase` i `flatpak-builder` odpowiadają na to samo pytanie klienta — „jak dać komuś gotową,
instalowalną aplikację" — ale z różnych stron: `briefcase` bierze PROJEKT PYTHONA i opakowuje go w
format natywny dla docelowej platformy (deb/AppImage/Flatpak na Linuksie, MSI na Windows, .app/.dmg
na macOS, APK na Androida), `flatpak-builder` bierze DOWOLNY projekt (nie tylko Python) opisany
manifestem i buduje z niego pakiet Flatpak — uniwersalny, sandboxowany format instalacji dla Linuksa.

**Mocne strony:**
- `briefcase new` generuje kompletny, działający szkielet projektu (struktura katalogów, `pyproject.
  toml` z metadanymi, testy, licencja) w niecałe 3 sekundy — dobry start dla klienta bez własnego
  szablonu.
- `briefcase` sam potrafi wywołać `flatpak-builder` jako jeden z trzech obsługiwanych formatów
  linuksowych (`appimage`, `flatpak`, `system`) — dla projektu Python nie trzeba pisać manifestu
  Flatpak ręcznie.
- `flatpak-builder --show-manifest`/`--show-deps` waliduje strukturę manifestu i listę źródeł BEZ
  pobierania czegokolwiek — szybka pętla diagnostyczna przed jakąkolwiek ciężką operacją.
- Sandboxowanie Flatpak (`finish-args`) daje klientowi kontrolę nad tym, do czego aplikacja ma dostęp
  (sieć, pliki, IPC) — dobry argument sprzedażowy przy dystrybucji aplikacji desktopowej.

**Kiedy NIE używać (i uczciwe ograniczenie tej piaskownicy):**
- **Pełna budowa Flatpak z prawdziwym środowiskiem (`org.freedesktop.Platform`/`Sdk`) wymaga pobrania
  Software Development Kit rzędu setek MB do ponad 1 GB z Flathub** — NIE rób tego w piaskownicy
  agenta ani na tym współdzielonym serwerze produkcyjnym (limit czasu 600-3600 s, ograniczone miejsce
  na dysku dzielone z dziesięcioma innymi autorami). Sekcja 3 i przepis 8 pokazują dokładnie, gdzie
  jest granica tego, co agent może zrobić samodzielnie.
- Aplikacja z pełnym interfejsem graficznym testowanym END-TO-END → `briefcase dev`/`run` na tym
  serwerze headless najpewniej napotka brakujące zależności systemowe biblioteki GUI (patrz przepis 4
  — potwierdzone empirycznie dla domyślnego szablonu Toga) — agent przygotowuje kod i konfigurację,
  pełny test interaktywny robi klient na własnej maszynie z pełnym środowiskiem graficznym.
- Podpisywanie gotowego pakietu macOS/Windows → to osobne narzędzia (`rcodesign` dla Apple, poza
  zakresem tego skilla dla Windows).

## 2. Uruchamianie na serwerze Nexusa

`briefcase` w PATH (środowisko `/danaco-nexus/danaco-programs/kod/briefcase/srodowisko/`, Python 3.14.4 wewnątrz),
wersja **0.4.5** (sprawdzone `briefcase --version`). `flatpak-builder` w PATH, wersja
**flatpak-builder-1.4.8** (sprawdzone `flatpak-builder --version`); silnik Flatpak systemowy —
**Flatpak 1.16.6** (`flatpak --version`) — na tym serwerze **BEZ skonfigurowanego zdalnego źródła**
(sprawdzone `flatpak remotes` → pusty wynik, brak Flathub).

## 3. Wybór formatu – decyzja przed narzędziem

| Odbiorca i sytuacja | Format | Narzędzie (skill) |
|---|---|---|
| serwer/komputer z tą samą dystrybucją, instalacja przez `apt` | `.deb`/`.rpm` (pakiet systemowy) | `briefcase … linux system` (4a) albo `nfpm` (`pakowanie-wydan`) |
| dowolny Linux desktop, bez instalacji, jeden plik | AppImage | `appimage-budowanie` (`linuxdeploy`, `appimagetool`) |
| Linux desktop przez sklep (Flathub, GNOME Software), z piaskownicą uprawnień | Flatpak | `flatpak-builder` (5) – wymaga runtime SDK |
| narzędzie CLI w Pythonie dla programistów | wheel / `uv tool install` / `pipx` | `uv` |
| jeden plik wykonywalny bez Pythona u odbiorcy | binarka | `pyinstaller`, `nuitka` |
| aplikacja Python wieloplatformowa (Windows MSI, macOS .app, Android APK) z jednego projektu | natywne formaty | `briefcase` |
| usługa sieciowa | obraz kontenera | Docker (skille kontenerów) |

Decyduje: (1) **kto instaluje** – administrator (pakiet systemowy), użytkownik bez uprawnień
(AppImage/Flatpak), programista (wheel); (2) **czy zależności systemowe mają przyjść z dystrybucji**
(`.deb`: mały plik, zależny od wersji systemu) czy razem z aplikacją (AppImage/Flatpak/PyInstaller:
duży plik, niezależny); (3) **aktualizacje** – repozytorium apt/Flathub aktualizuje samo, AppImage nie.

**Kryteria dobrej paczki (sprawdzaj każdą):** poprawne metadane (nazwa, wersja, opiekun z prawdziwym
adresem, opis bez szablonowego „My first application”), licencja w paczce, zależności jawne i minimalne,
brak plików z katalogu budowy (`.git`, `__pycache__`, testy), uruchamia się na czystym systemie
docelowym, odinstalowuje się bez śladów, rozmiar uzasadniony.

## 3a. Stan serwera (02.10.2026)

- `briefcase new` korzysta z zbuforowanego szablonu (`Using existing template`, 0,7 s); szablony
  `linux-system` też są w buforze. Konto admin ma dostęp do sieci (PyPI, GitHub); zadania bez sieci –
  tylko z buforu.
- `flatpak remotes` – pusto (brak Flathub): pełna budowa Flatpak wymaga pobrania runtime
  `org.freedesktop.Platform`+`Sdk` (≈ 1 GB) – tylko za zgodą właściciela.
- Pakiety systemowe dla GUI (GTK do Toga) nie są zainstalowane i ich nie instalujemy (straż pakietów).
- Docker działa (używa go `briefcase --target` do budowy pod inną dystrybucję – pobiera obraz bazowy).
- Do kontroli paczek: `dpkg-deb`, `lintian` (systemowe).

## 4. Przegląd opcji istotnych w praktyce

**briefcase:**
- `new --no-input -Q klucz=wartość` — tworzenie projektu bez interakcji, wszystkie pola przez `-Q`.
  **Pułapka:** pole `license` wymaga DOKŁADNEGO klucza SPDX z ustalonej listy (`BSD-3-Clause`, `MIT`,
  `Apache-2.0`, `GPL-2.0`, `GPL-2.0+`, `GPL-3.0`, `GPL-3.0+`, `LicenseRef-Proprietary`,
  `LicenseRef-Other`), NIE opisowej etykiety jak „BSD license" — patrz przepis 2 (błąd) i 3 (poprawka).
- `dev` — uruchamia aplikację w wirtualnym środowisku deweloperskim (tworzy `venv-dev`, instaluje
  zależności) — najszybszy sposób sprawdzenia czy kod się w ogóle importuje/startuje.
- `build <platforma> <format>` / `package <platforma> <format>` — pełna budowa/spakowanie; dla Linuksa
  formaty to `appimage`, `flatpak`, `system` (`system` = pakiet natywny dystrybucji: `.deb`/`.rpm`).
- `-C klucz=wartość` — nadpisanie pojedynczej wartości konfiguracji aplikacji (w `pyproject.toml`) przy
  wywołaniu, bez edycji pliku.

**flatpak-builder:**
- `--show-manifest <plik>` — parsuje manifest (YAML albo JSON) i wypisuje znormalizowany JSON —
  czysta walidacja składni bez dotykania sieci/dysku poza samym plikiem.
- `--show-deps <plik>` — lista nazw źródeł (`sources`) zadeklarowanych w manifeście.
- `--disable-download` — nie próbuj pobierać NICZEGO (źródeł ani SDK) — użyj tego ZAWSZE przy testach
  w piaskownicy, żeby mieć pewność, że polecenie nie zacznie ściągać SDK w tle.
- `runtime`/`sdk`/`runtime-version` w manifeście — dokładnie determinują, JAKIE środowisko trzeba by
  pobrać z Flathub do pełnej budowy — im mniejszy/węższy runtime (np. `org.freedesktop.Sdk` zamiast
  pełnego `org.gnome.Sdk`), tym mniej danych do pobrania na docelowej maszynie klienta.
- `finish-args` — deklaracja sandboxa końcowej aplikacji (`--share=network`, `--filesystem=home`,
  `--socket=wayland` itd.) — to, co użytkownik końcowy zobaczy jako uprawnienia aplikacji przy
  instalacji.

## 5. Przepisy krok po kroku (przetestowane 28.09.2026)

### briefcase (7 przetestowanych kroków)

**1. Sprawdzenie wersji i listy poleceń/platform:**
```
briefcase --version
briefcase --help
```
Wynik: `0.4.5`, pełna lista poleceń (`new`, `dev`, `create`, `build`, `run`, `package`, `publish`,
`upgrade`) i platform (`android, iOS, linux, macOS, web, windows`).

**2. Błąd typowy — nieprawidłowa wartość `license` w trybie `--no-input`:**
```
briefcase new --no-input -Q formal_name="Aplikacja Testowa" -Q app_name="aplikacja_testowa" \
  -Q bundle="pl.danaco" -Q license="BSD license" [...]
```
Wynik: `InputDisabled("'BSD license'")` / `Invalid override value for Project License` — `--no-input`
NIE pozwala programowi dopytać o poprawną wartość (bo interakcja jest wyłączona), więc błędna wartość
override kończy całe polecenie błędem zamiast zapytania. Prawidłowe klucze SPDX są wymienione w
sekcji 4 wyżej.

**3. Poprawne utworzenie projektu (klucz SPDX `BSD-3-Clause`):**
```
briefcase new --no-input -Q formal_name="Aplikacja Testowa" -Q app_name="aplikacja_testowa" \
  -Q bundle="pl.danaco" -Q project_name="Projekt Testowy" \
  -Q description="Aplikacja testowa Nexusa" -Q author="Danaco" \
  -Q author_email="test@danaco-group.pl" -Q url="https://danaco-group.pl" \
  -Q license="BSD-3-Clause"
```
Wynik: sukces w **2,3 s** — `Using app template: https://github.com/beeware/briefcase-template,
branch v0.4.5` (szablon był już zbuforowany lokalnie — `Using existing template`), wygenerowany
kompletny projekt: `pyproject.toml` (metadane), `src/aplikacja_testowa/app.py` (szkielet aplikacji
Toga), `tests/`, `LICENSE`, `README.md`, `CHANGELOG`.

**4. `briefcase dev` — uruchomienie w środowisku deweloperskim (uczciwie udokumentowana granica
piaskownicy):**
```
cd aplikacja_testowa
briefcase dev --no-input
```
Wynik: tworzy `venv-dev` (osobne środowisko wirtualne dla trybu dev), instaluje zależności Python
(Toga), po czym: `Unable to build aplikacja_testowa due to missing system dependencies. Run: sudo apt
install libcanberra-gtk3-module`. **To oczekiwany, uczciwy wynik** — domyślny szablon Briefcase
tworzy aplikację GUI (Toga na GTK3), a serwer Nexusa nie ma zainstalowanych bibliotek systemowych GTK
ani uprawnień `sudo` do ich dogrania. Agent w tym miejscu **kończy z jasnym komunikatem błędu**
(dosłownie tym powyżej) zamiast zgadywać dalej — komunikat wprost mówi klientowi/Operatorowi, jakiego
pakietu systemowego brakuje.

**5. Przegląd formatów budowy/pakowania dla Linuksa:**
```
briefcase build --help
briefcase package --help
```
Wynik: oba potwierdzają 3 wspierane formaty linuksowe: `appimage, flatpak, system` (`system` =
natywny pakiet dystrybucji: `deb`/`rpm`/`pkg` przez opcję `-p`). Ważne połączenie z drugą częścią tego
skilla: **`briefcase package linux flatpak` wewnętrznie używa `flatpak-builder`** — dla projektu
Python NIE trzeba pisać manifestu Flatpak ręcznie, Briefcase go wygeneruje automatycznie z
`pyproject.toml`.

**6. Inspekcja wygenerowanej struktury projektu (weryfikacja, że metadane trafiły we właściwe
miejsca):**
```
cat pyproject.toml
```
Wynik: `[tool.briefcase]` z `project_name`, `bundle`, `license = "BSD-3-Clause"`, `author`,
`author_email`, `url` — DOKŁADNIE wartości podane przez `-Q` w przepisie 3, potwierdzające poprawne
przejście danych z wiersza poleceń do pliku konfiguracyjnego projektu.

### flatpak-builder (5 przetestowanych kroków)

Manifest testowy `manifest.yaml` — trywialna „aplikacja" to skrypt powłoki wypisujący tekst (pełny
plik w `proby/test-manifest.yaml`).

**7. Walidacja struktury manifestu (parsowanie YAML→JSON, bez sieci/budowy):**
```
flatpak-builder --show-manifest manifest.yaml
```
Wynik: poprawny, znormalizowany JSON z polami `id`, `runtime`, `runtime-version`, `sdk`, `command`,
`modules` — potwierdza, że YAML jest składniowo poprawny i zawiera oczekiwaną strukturę, ZANIM
cokolwiek zostanie pobrane czy zbudowane.

**8. Lista zależności/źródeł manifestu:**
```
flatpak-builder --show-deps manifest.yaml
```
Wynik: `uruchom.sh` (jedyne zadeklarowane źródło typu `file`) — szybki sposób sprawdzenia, ile i
jakich plików źródłowych manifest faktycznie odwołuje, przed próbą budowy.

**9. Próba budowy BEZ pobierania czegokolwiek — czysty, oczekiwany błąd braku SDK:**
```
flatpak-builder --disable-download build-dir manifest.yaml
```
Wynik: `error: org.freedesktop.Sdk/x86_64/23.08 not installed` / `Failed to init: Unable to find sdk
org.freedesktop.Sdk version 23.08` — **DOKŁADNIE oczekiwany wynik** w piaskownicy bez skonfigurowanego
Flathub: manifest jest poprawny, `flatpak-builder` poprawnie próbuje zweryfikować dostępność SDK i
kończy jasnym błędem zamiast rozpoczynać pobieranie. To jest wzorcowy sposób sprawdzenia manifestu bez
ryzyka nieplanowanego, długiego pobierania na współdzielonym serwerze.

**10. Potwierdzenie braku skonfigurowanego źródła Flathub na tym serwerze (ponownie 02.10.2026 – nadal pusto):**
```
flatpak remotes -d
```
Wynik: pusty (brak jakichkolwiek zdalnych źródeł) — potwierdza, że NAWET GDYBY agent chciał pobrać
SDK, nie ma skonfigurowanego repozytorium do tego (`flatpak remote-add` musiałby to najpierw dodać —
czego również NIE rób w zadaniu agenta bez wyraźnej, świadomej zgody na pobranie dużych danych).

**11. Weryfikacja wersji silnika Flatpak (niezależnie od `flatpak-builder`):**
```
flatpak --version
```
Wynik: `Flatpak 1.16.6` — przydatne przy komunikowaniu klientowi minimalnej wersji Flatpak wymaganej
do zainstalowania gotowego pakietu na jego maszynie.

**12. `briefcase create android gradle` — próba realnego przygotowania projektu Android (koryguje
przepis z `references/`: Briefcase NIE używa wspólnego Android SDK serwera wprost):**
```
briefcase create android gradle --no-input
```
Wynik (11 s): Briefcase zgłasza `WARNING: Incompatible Command-Line Tools Version` — wspólny SDK
serwera pod `$ANDROID_HOME` ma za starą wersję Command-Line Tools (Briefcase wymaga dokładnie 19.0),
więc **Briefcase pobiera WŁASNĄ, odrębną instancję SDK** (`Downloading
commandlinetools-linux-13114758_latest.zip...`) do własnego katalogu danych — NIE dotyka
`/danaco-nexus/danaco-programs` (zgodne z zasadą nienaruszania współdzielonych programów serwera). Proces kończy
się na: `7 of 7 SDK package licenses not accepted` — Briefcase wymaga INTERAKTYWNEGO potwierdzenia
licencji Android SDK (`Review licenses... (y/N)?`), którego `--no-input` NIE automatyzuje dla tego
konkretnego kroku (w przeciwieństwie do pól projektu z przepisu 3). Polecenie kończy się komunikatem
`You did not accept the Android SDK licenses`. **Sprzątanie:** po nieudanym kroku żaden większy plik
nie pozostał na dysku (`du -sh` katalogu projektu: 224 KB, sprawdzono `find` w typowych katalogach
cache — brak śladu pobranego archiwum, Briefcase czyści niedokończoną instalację SDK przy przerwaniu).

**Wniosek koryguje wcześniejsze założenie:** budowa Android przez `briefcase` na tym serwerze wymaga
ALBO zaakceptowania licencji Android SDK w sposób nieinteraktywny (Briefcase/`sdkmanager` wspierają to
zwykle przez plik z góry zaakceptowanych hashy licencji w katalogu `licenses/` własnej instancji SDK
Briefcase — do przygotowania z wyprzedzeniem, jeśli zadanie klienta tego wymaga), ALBO wskazania
Briefcase'owi kompatybilnej wersji Command-Line Tools we wspólnym `$ANDROID_HOME`. Zgłoś to klientowi
wprost jako dodatkowy krok przygotowawczy, nie próbuj obejść interaktywnego promptu zgadywaniem.

Razem 12 przetestowanych kroków (7 briefcase + 5 flatpak-builder). Pełny log w
`proby/wynik-briefcase*.txt` i `proby/wynik-flatpak.txt`, przykładowy manifest w
`proby/test-manifest.yaml`, wygenerowany projekt w `proby/aplikacja_testowa-struktura.txt`.

## 4a. Aplikacja konsolowa → pakiet `.deb` (sprawdzone end-to-end 02.10.2026)

```bash
briefcase new --no-input -Q formal_name="Licznik" -Q app_name=licznik -Q bundle=pl.danaco \
  -Q license="MIT" -Q bootstrap="Console" -Q author="Zespół Danaco" -Q author_email="biuro@example.com" \
  -Q description="Liczy słowa w plikach tekstowych" -Q url="https://example.com/licznik"
cd licznik            # kod w src/licznik/app.py, funkcja main()
# uzupełnij long_description w pyproject.toml (domyślnie szablonowe „More details about the app…”)
briefcase build linux system --no-input        # 1,1 s: venv, bootstrap (binarka C), man, licencja
briefcase package linux system --no-input      # 0,4 s → dist/licznik_0.0.1-1~ubuntu-resolute_amd64.deb (64 KB)
```
**Aplikacja bez GUI:** `-Q bootstrap="Console"` (w `pyproject.toml` pojawia się `console_app = true`,
znika Toga i problem GTK z przepisu 4). `-Q gui_framework="None"` **nie działa** – ostrzeżenie
„These project configuration overrides were not used”, a projekt i tak dostaje Toga.

**Kontrola paczki:**
```bash
dpkg-deb -f dist/*.deb Package Version Maintainer Depends Description   # metadane
dpkg-deb -c dist/*.deb                     # 48 wpisów: /usr/bin/licznik, /usr/lib/licznik/app/…, man, licencja
mkdir rozp && dpkg-deb -x dist/*.deb rozp && echo "ala ma kota i psa" | rozp/usr/bin/licznik    # → 5
lintian --tag-display-limit 0 dist/*.deb
```
Co wyszło w próbie i co z tym zrobić:
- bez `-Q author/author_email/description` paczka ma `Maintainer: Jane Developer <jane@danaco.pl>` i
  opis „My first application” – zawsze podawaj metadane albo popraw `pyproject.toml` przed `package`;
- `Depends: libc6 (>=2.43), libpython3.14` – paczka używa **systemowego** Pythona tej dystrybucji
  (Ubuntu „resolute”); na Debianie 12 czy starszym Ubuntu się nie zainstaluje. Pod inną dystrybucję:
  `briefcase package linux system --target debian:bookworm` (buduje w Dockerze, pobiera obraz);
- `lintian`: `extended-description-line-too-long` (długi opis w jednej linii – łam co ~80 znaków),
  `syntax-error-in-debian-changelog` (CHANGELOG z szablonu nie jest w formacie Debiana – dla paczek do
  repozytorium uzupełnij), ostrzeżenie groff o kroju `C` na stronie man (kosmetyczne).
- Test instalacji „na czysto” zrób w kontenerze docelowej dystrybucji (`docker run --rm -v $PWD/dist:/d
  ubuntu:… apt install /d/….deb`), nie na serwerze (`apt install` = zmiana systemu, straż pakietów).

## 6. Jakość, wydajność, pułapki

- **Wydajność:** `briefcase new` — 2,3 s (z zbuforowanym szablonem; pierwsze użycie z faktycznym
  `git clone` będzie wolniejsze, zależnie od sieci). `flatpak-builder --show-manifest`/`--show-deps` —
  natychmiastowe (parsowanie samego pliku). Pełna budowa Flatpak z rzeczywistym SDK — POZA zakresem
  tego, co rozsądnie zmierzyć w piaskownicy (typowo minuty do dziesiątek minut przy pierwszym
  pobraniu SDK, poza tym serwerem testowym).
- **Pułapka nr 1 — `-Q license` wymaga klucza SPDX, nie opisu:** patrz przepis 2. Ogólna zasada dla
  WSZYSTKICH override'ów `-Q`/`-C` w Briefcase: gdy pole ma ograniczony zbiór wartości (`license`,
  prawdopodobnie też `gui_framework` w niektórych szablonach), sprawdź NAJPIERW dokładne dozwolone
  klucze (źródło szablonu na GitHubie albo `briefcase new` bez `--no-input` żeby zobaczyć listę wyboru
  interaktywnie), zamiast zgadywać naturalny opis słowny.
- **Pułapka nr 2 — override niezgodny z polami szablonu jest CICHO ignorowany, nie błędem:** próba
  `-Q console_app=true -Q gui_framework=None` (nieistniejące w użytym szablonie klucze) dała tylko
  `WARNING: These project configuration overrides were not used`, projekt i tak powstał — sprawdzaj
  ostrzeżenia w wyjściu, nie tylko kod wyjścia 0/1, żeby wychwycić override, który nie trafił tam,
  gdzie zamierzałeś.
- **Pułapka nr 3 — domyślny szablon Briefcase to aplikacja GUI (Toga/GTK), nie konsolowa:** jeśli
  klient chce prostą aplikację BEZ interfejsu graficznego, sam `briefcase new` i tak wygeneruje
  szkielet Toga — trzeba albo wskazać inny szablon (`--template`), albo ręcznie usunąć zależność od
  Toga z `pyproject.toml`/`app.py`, żeby uniknąć bariery systemowej z przepisu 4.
- **Pułapka nr 4 — `flatpak-builder --disable-download` NIE zapobiega błędowi, tylko zapobiega
  POBIERANIU:** manifest z brakującym SDK i tak zakończy się błędem (przepis 9) — `--disable-download`
  gwarantuje tylko, że agent nie zacznie ŚCIĄGAĆ czegokolwiek próbując naprawić ten błąd automatycznie;
  nie jest to tryb „dry-run" bez błędów, to zabezpieczenie przed przypadkowym pobraniem.
- **Jakość:** dla klienta oczekującego DZIAŁAJĄCEGO pakietu na koniec, zawsze jasno rozdziel w
  odpowiedzi: (a) co agent przygotował i przetestował (szkielet projektu, manifest, konfiguracja),
  (b) jakiego kroku NIE dało się wykonać w tej piaskownicy i dlaczego (konkretny brakujący pakiet
  systemowy albo SDK, z dokładnym poleceniem które by to naprawiło na docelowej maszynie).

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`git`** (rejestr serwera) — `briefcase new` używa go wewnętrznie do sklonowania szablonu; jeśli
  klient ma WŁASNY szablon cookiecutter w prywatnym repozytorium, `--template <url>` podaje go wprost.
- **`rcodesign`** (osobny skill) — naturalny kolejny krok po `briefcase package macOS`/`iOS`: gotowy
  bundle `.app` trzeba podpisać przed dystrybucją poza Mac App Store.
- **`webassembly`**/inne skille kod — jeśli projekt Python ma trafić na `web` (Briefcase wspiera
  platformę `web` przez PyScript), to osobna ścieżka niezwiązana z Flatpakiem/natywnym pakietem.
- **Weryfikacja wyniku:** po `briefcase new` zawsze sprawdź `pyproject.toml` (przepis 6) — literówka w
  `-Q` nie zawsze daje błąd (pułapka nr 2), więc jedyny pewny dowód poprawności to odczyt
  wygenerowanego pliku. Po `flatpak-builder --show-manifest` porównaj pola wyjściowego JSON z
  zamierzonymi wartościami manifestu źródłowego — różnica (np. inaczej znormalizowana wersja
  `runtime-version`) czasem ujawnia subtelny błąd składni YAML (wcięcia, cudzysłowy), który sam parser
  YAML by przepuścił bez błędu, ale zinterpretował inaczej niż zamierzono.

## 8. Licencja

**Briefcase** (BeeWare) — **BSD-3-Clause**, w pełni permisywna. Domyślny szablon
`briefcase-template` — również **BSD-3-Clause**. **flatpak-builder** — **LGPL-2.1-or-later** (weak
copyleft na poziomie biblioteki/narzędzia, bez wpływu na licencję aplikacji klienta pakowanej tym
narzędziem). Aplikacja klienta zachowuje WŁASNĄ licencję kodu źródłowego niezależnie od licencji
narzędzi pakujących — `license = "..."` w `pyproject.toml` (przepis 3) czy licencja modułów w
manifeście Flatpak dotyczy TYLKO metadanych opisowych, nie zmienia rzeczywistych praw do kodu.

## 9. Materiały uzupełniające

`references/android-i-alternatywy.md` — połączenie briefcase z istniejącym Android SDK serwera
(`briefcase create/build/package android gradle`, realna szansa pełnej budowy dzięki brakowi bariery
GTK), jak uniknąć domyślnej zależności Toga/GTK dla projektów bez GUI, pełna zawartość wygenerowanego
`pyproject.toml`, oraz rekomendacja kiedy briefcase, kiedy czysty `flatpak-builder`.

