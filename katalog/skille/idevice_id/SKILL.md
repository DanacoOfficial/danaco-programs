---
name: idevice_id
description: "Rodzina narzędzi libimobiledevice do obsługi iPhone'a/iPada przez USB — idevice_id (lista podłączonych urządzeń), ideviceinfo (informacje o urządzeniu), idevicepair (parowanie), idevicebackup2 (kopia zapasowa/przywracanie), idevicesyslog (dziennik na żywo), ifuse (montowanie systemu plików urządzenia), idevicecrashreport, idevicediagnostics, idevicedate, ideviceimagemounter. Sięgaj po ten skill przy każdym zadaniu wymagającym fizycznego iPhone'a/iPada podłączonego do serwera — diagnostyka przed testem aplikacji mobilnej klienta, wyciąganie logów/crashy, kopia zapasowa przed testem niszczącym. WYMAGA fizycznego urządzenia I działającej usługi systemowej usbmuxd — żadne z nich nie jest dostępne w piaskownicy testowej tej partii (sekcja 3, ustalone wprost testem), więc traktuj tę wiedzę jako przygotowanie do środowiska, gdzie oba warunki są spełnione."
---

# idevice_id — rodzina libimobiledevice (USB, iPhone/iPad)

## 1. Do czego to służy i kiedy sięgać

**O nazwie tego skilla**: mimo że `idevice_id` to tylko jedno z dziesięciu poleceń rodziny, to ono
nadaje nazwę całemu skillowi (zgodnie z konwencją nazewnictwa tej partii — identyfikator skilla
odpowiada nazwie wiodącego polecenia z wpisu rejestru), bo to naturalny **pierwszy krok** każdego
skryptu korzystającego z tej rodziny: zanim cokolwiek innego, sprawdź, co w ogóle jest podłączone.

`libimobiledevice` to zestaw niezależnych narzędzi wiersza poleceń do rozmowy z iPhone'em/iPadem
podłączonym przez USB, bez potrzeby macOS/Xcode/iTunes. Każde narzędzie robi jedną rzecz:

- **`idevice_id`** — lista UDID podłączonych urządzeń (USB `-l` albo sieć `-n`) albo nazwa
  konkretnego urządzenia po UDID — pierwszy krok w każdym skrypcie: "czy w ogóle coś jest podłączone".
- **`ideviceinfo`** — pełny zrzut właściwości urządzenia (model, wersja iOS, pojemność dysku,
  bateria...), z filtrowaniem po domenie/kluczu (`-q com.apple.mobile.battery`) albo eksportem XML
  (`-x`, format `.plist` gotowy do dalszego parsowania).
- **`idevicepair`** — zarządzanie zaufaniem host↔urządzenie (`pair`/`unpair`/`validate`/`list`) —
  warunek wstępny większości innych operacji (urządzenie musi "zaufać temu komputerowi").
- **`idevicebackup2`** — pełna kopia zapasowa/przywracanie (ten sam format co iTunes/Finder),
  `info`/`list`/`unback` do inspekcji istniejącej kopii bez przywracania.
- **`idevicesyslog`** — przekierowanie dziennika systemowego urządzenia na żywo — diagnostyka awarii
  aplikacji w czasie rzeczywistym.
- **`ifuse`** — montowanie katalogu `Documents`/sandboxa konkretnej aplikacji (po `APPID`) jako
  zwykły katalog systemu plików Linux (przez FUSE) — kopiowanie plików bez iTunes.
- **`idevicecrashreport`** — ściąganie zapisanych raportów awarii aplikacji z urządzenia.
- **`idevicediagnostics`** — diagnostyka sprzętowa (WiFi, bateria, NAND), restart/uśpienie urządzenia.
- **`idevicedate`** — odczyt/ustawienie zegara urządzenia.
- **`ideviceimagemounter`** — montowanie obrazu dyskowego dewelopera (wymagane np. do niektórych
  operacji deweloperskich na starszych iOS).

**Dlaczego jeden skill dla dziesięciu poleceń**: wszystkie dzielą dokładnie ten sam warunek wstępny
(działający `usbmuxd` + podłączone urządzenie), tę samą bibliotekę komunikacyjną i — jak pokazuje
sekcja 6 — te same klasy pułapek (niespójne kody wyjścia, część poleceń bardziej krucha niż inne).
Rozdzielanie ich na dziesięć osobnych, cienkich skilli powtarzałoby identyczny opis środowiska
dziesięć razy bez żadnej dodatkowej wartości.

## 2. Kiedy NIE używać i czym zastąpić

- **Android** → `adb`/`android-sdk` (zupełnie inny ekosystem, inny protokół) — `idevice_id` i cała
  rodzina dotyczą **wyłącznie** urządzeń Apple (iOS/iPadOS).
- **Praca bez fizycznego urządzenia i bez usługi `usbmuxd`** → **niemożliwe** — sekcja 3 pokazuje
  potwierdzone testem zachowanie tej rodziny narzędzi w takim środowisku (zawsze błąd, czasem
  awaria programu). Nie trać czasu szukając flagi "tryb symulacji" — nie istnieje w tych narzędziach.
- **Automatyzacja testów UI aplikacji mobilnej** (nie tylko dostęp do plików/logów) → `appium` (inny
  skill w tym rejestrze) — `libimobiledevice` daje dostęp niskopoziomowy (pliki, logi, informacje),
  nie sterowanie interfejsem aplikacji.
- **Zarządzanie flotą wielu urządzeń firmowych (MDM)** → poza zakresem tych narzędzi, potrzebne
  dedykowane rozwiązanie MDM.

## 3. Uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka | Wersja potwierdzona |
|---|---|---|
| `idevice_id` | `/usr/bin/idevice_id` | 1.4.0 |
| `ideviceinfo`, `idevicepair`, `idevicebackup2`, `idevicesyslog`, `ifuse`, `idevicecrashreport`, `idevicediagnostics`, `idevicedate`, `ideviceimagemounter` | `/usr/bin/*` | ta sama dystrybucja libimobiledevice co `idevice_id` |

**USTALENIE KLUCZOWE, POTWIERDZONE TESTEM BEZPOŚREDNIM**: cała rodzina narzędzi komunikuje się z
urządzeniem **wyłącznie** przez demon systemowy **`usbmuxd`** (pośrednik USB↔gniazdo Unix). Na
serwerze testowym tej partii (ns341156) `usbmuxd`:
- **nie działa** (`ps aux | grep usbmux` — brak procesu),
- **nie ma gniazda** (`/var/run/usbmuxd` nie istnieje),
- **nie da się uruchomić bez roota** (`usbmuxd -f -v` kończy się `Could not open lockfile` —
  wymaga uprawnień systemowych do zablokowania pliku blokady; zgodnie z zasadami tej partii **nie
  próbowano** obejścia przez sudo).

**Wniosek praktyczny**: w tej piaskownicy testowej **żadne** polecenie z tej rodziny nie zadziała w
pełni, niezależnie od tego, czy fizyczne urządzenie byłoby fizycznie podłączone przez USB — brakujący
`usbmuxd` blokuje komunikację na poziomie wcześniejszym niż "czy jest telefon". Rejestr Nexusa wprost
zaznacza przy tym poleceniu "wymaga urządzenia przy serwerze" — sugeruje to, że na **produkcyjnym**
serwerze Nexusa (inna maszyna niż ns341156) `usbmuxd` może być uruchomiony jako usługa systemd z
realnym dostępem USB, dla konkretnego, powtarzającego się zadania klienta (np. cykliczne testy
aplikacji mobilnej na fizycznym egzemplarzu iPhone'a podłączonym na stałe do tamtego serwera). Ten
skill dokumentuje **dokładną, przetestowaną** składnię i zachowanie na wypadek pracy w takim
środowisku — z jasnym rozgraniczeniem, co zweryfikowano bezpośrednio (błędy/awarie bez demona) od
tego, co opisano na podstawie `--help` (pełne działanie z urządzeniem, nietestowane w tej partii z
przyczyn środowiskowych, nie zaniedbania).

## 4. Przegląd opcji istotnych w praktyce

Wspólne dla większości narzędzi: `-u`/`--udid UDID` (wybór konkretnego urządzenia, gdy podłączone
jest więcej niż jedno), `-n`/`--network` (połączenie przez WiFi zamiast USB, wymaga wcześniejszego
sparowania), `-d`/`--debug` (pełny log komunikacji protokołu — do diagnozowania **innych** problemów
niż brak `usbmuxd`), `-v`/`--version`.

**`ideviceinfo`**: `-q`/`--domain NAZWA` (np. `com.apple.disk_usage`, `com.apple.mobile.battery`)
zawęża zapytanie; `-k`/`--key NAZWA` pojedynczy klucz; `-x`/`--xml` format plist zamiast tekstu; `-s`/
`--simple` unika automatycznego parowania (przydatne do samego odczytu bez zmiany stanu zaufania).

**`idevicepair`**: podkomendy `systembuid` (identyfikator hosta usbmuxd), `hostid`, `pair`/`unpair`/
`validate`, `list` (**jedyne** polecenie w całej rodzinie, które w testach **nie zgłosiło błędu** bez
usbmuxd — czyta lokalne rekordy parowania z dysku, patrz sekcja 6).

**`idevicebackup2`**: `backup [--full]`, `restore [--system|--no-reboot|--copy|--settings|--remove|
--skip-apps|--password HASŁO]`, `info`/`list` (inspekcja **istniejącej** kopii bez przywracania),
`unback` (rozpakowanie do zwykłych plików), `encryption on|off`/`changepw` (szyfrowanie kopii).

**`ifuse`**: `--list-apps` (aplikacje z udostępnianiem plików), `--documents APPID`/`--container
APPID` (montowanie konkretnego katalogu aplikacji zamiast całego urządzenia), `--root` (cały system
plików — wymaga jailbreak, rzadki przypadek).

**`idevicediagnostics`**: podkomendy `diagnostics [All|WiFi|GasGauge|NAND]`, `ioreg`/`ioregentry`
(rejestr IORegistry, iOS 5+), `shutdown`/`restart`/`sleep` — **operacje niszczące/przerywające pracę
urządzenia**, używaj świadomie.

**`ideviceimagemounter`**: `mount PATH`/`list`/`unmount PATH`/`devmodestatus` (status trybu
deweloperskiego, iOS 16+); dla iOS 17+ `PATH` to katalog z `.dmg`+`BuildManifest.plist`+`Firmware/`,
dla starszych — sam plik `.dmg` z towarzyszącym `.dmg.signature`.

## 5. Przepisy krok po kroku (zachowanie potwierdzone testem na ns341156, 2026-09-28)

Wszystkie polecenia uruchomione bezpośrednio (`< /dev/null`, `timeout 3`) w środowisku **bez**
`usbmuxd` i **bez** fizycznego urządzenia — dokładnie potwierdzone kody wyjścia i treść komunikatów.
Pełny log w `proby/log-przebieg.txt`. Traktuj to jako "jak rozpoznać ten konkretny, potwierdzony stan"
— nie jako pełny test funkcjonalny (niemożliwy bez sprzętu, sekcja 3).

**1. Lista urządzeń — podstawowy test dostępności**
```bash
idevice_id -l
```
Wynik: `ERROR: Unable to retrieve device list!`, kod wyjścia `255`. **Najbezpieczniejsze pierwsze
polecenie** do sprawdzenia stanu środowiska — kod `255` tutaj oznacza jednoznacznie "usbmuxd
nieosiągalny", nie "brak urządzeń" (to dałoby pustą listę z kodem `0`, gdyby demon działał).

**2. To samo dla urządzeń sieciowych**
```bash
idevice_id -n
```
Wynik: identyczny błąd i kod `255` — flaga `-n` nie omija wymogu działającego `usbmuxd` (parowanie
sieciowe też przez niego przechodzi).

**3. Informacje o urządzeniu**
```bash
ideviceinfo
ideviceinfo -q com.apple.mobile.battery
```
Wynik obu: `ERROR: No device found!`, kod `255` — inny tekst komunikatu niż `idevice_id`, ten sam
rdzeń przyczyny.

**4. Lista parowań — jedyny "cichy" przypadek**
```bash
idevicepair list
```
Wynik: **pusta lista, kod wyjścia `0`** — **bez błędu**! To polecenie czyta lokalne rekordy parowania
zapisane na dysku (katalog `/var/lib/lockdown`, w tym teście nieistniejący → pusta, ale poprawna
lista), nie pyta żywego `usbmuxd` tak jak pozostałe. Nie interpretuj sukcesu tego JEDNEGO polecenia
jako dowodu, że reszta rodziny zadziała.

**5. Walidacja parowania**
```bash
idevicepair validate
```
Wynik: `No device found.`, kod wyjścia `1` (nie `255`! trzeci różny kod w tej rodzinie).

**6. Awaria programu, nie czysty błąd — pierwszy potwierdzony przypadek**
```bash
idevicepair systembuid
```
Wynik: **SIGSEGV** (naruszenie ochrony pamięci), kod wyjścia `139` (128+11). To **awaria samego
programu** przy braku `usbmuxd`, nie obsłużony, czysty komunikat błędu jak w przepisach 1–5.

**7. Druga potwierdzona awaria**
```bash
idevicediagnostics diagnostics
```
Wynik: identyczny SIGSEGV, kod `139`. **Dwa z dziesięciu przetestowanych poleceń crashują zamiast
zwrócić błąd** — traktuj kod `139` jako **informacyjnie równoważny** "brak urządzenia/demona" dla
tych dwóch konkretnych poleceń w skrypcie agenta, nie jako nieoczekiwaną usterkę wymagającą
dochodzenia.

**8. Data urządzenia**
```bash
idevicedate
```
Wynik: `No device found.`, kod `255`.

**9. Raporty awarii**
```bash
idevicecrashreport /tmp/crash-test
```
Wynik: `No device found.`, kod `255`.

**10. Dziennik systemowy — najbardziej opisowy komunikat błędu**
```bash
idevicesyslog
```
Wynik: `No device found. Plug in a device or pass UDID with -u to wait for device to become
available.`, kod `1` — jedyne polecenie w tej rodzinie, które **jawnie** sugeruje w komunikacie
oczekiwanie na podłączenie (zachowanie `idevicesyslog` bez urządzenia w normalnym środowisku to
**czekanie**, nie natychmiastowy błąd — w tym teście `timeout 3` przerwał oczekiwanie).

**11. Montowanie obrazu dyskowego**
```bash
ideviceimagemounter list
```
Wynik: `No device found.`, kod `1`.

**12. Montowanie systemu plików (FUSE)**
```bash
ifuse /tmp/mnt-test
```
Wynik: **dwuliniowy** komunikat — `Ensure that the device is connected and usbmuxd is properly
installed.` + `ERROR: No device found!`, kod `1`. Jedyne polecenie, które **wprost wymienia
`usbmuxd`** w komunikacie błędu, ułatwiając diagnozę tej konkretnej przyczyny bez wiedzy z tego
skilla.

### Pełne przepływy pracy — składnia potwierdzona z `--help`, wykonanie wymaga sprzętu (nie testowane w tej partii)

Poniższe przepisy opisują **dokładną, oficjalną** składnię (przepisaną z `--help` każdego narzędzia,
sekcja 4) dla scenariuszy wymagających prawdziwego urządzenia — jasno odróżnione od przepisów 1–12
powyżej (te faktycznie uruchomiono i potwierdzono ich zachowanie).

**13. Parowanie nowego urządzenia i pełna kopia zapasowa**
```bash
idevice_id -l                          # potwierdź UDID podłączonego urządzenia
idevicepair -u UDID pair                # urządzenie musi potwierdzić "Zaufaj temu komputerowi"
idevicepair -u UDID validate             # sprawdź, czy parowanie faktycznie przeszło
mkdir -p kopia-zapasowa
idevicebackup2 -u UDID backup --full kopia-zapasowa/
idevicebackup2 -u UDID info kopia-zapasowa/     # metadane ostatniej kopii bez przywracania
```
Typowy przypadek użycia: kopia zapasowa **przed** testem niszczącym aplikacji klienta na fizycznym
urządzeniu testowym — możliwość przywrócenia stanu sprzed testu.

**14. Wyciąganie plików konkretnej aplikacji bez iTunes**
```bash
ifuse --list-apps -u UDID                        # znajdź APPID interesującej aplikacji
mkdir -p /tmp/montaz-app
ifuse --documents com.klient.NazwaAplikacji /tmp/montaz-app -u UDID
cp -r /tmp/montaz-app/* ./wyciagniete-pliki/
fusermount -u /tmp/montaz-app                    # ZAWSZE odmontuj po skończonej pracy
```
Typowy przypadek: pobranie plików wygenerowanych przez aplikację (eksporty, logi zapisane w
sandboxie) bezpośrednio jako pliki Linuksa, bez pełnej kopii zapasowej całego urządzenia.

**15. Diagnostyka przed zgłoszeniem błędu klientowi**
```bash
idevice_id -l
ideviceinfo -u UDID -q com.apple.mobile.battery     # stan baterii - częsta przyczyna dziwnych błędów
idevicediagnostics -u UDID diagnostics WiFi          # diagnostyka konkretnego podsystemu
idevicesyslog -u UDID -o dziennik.log &              # zbieraj log w tle podczas reprodukcji błędu
PID=$!
# ... odtwórz błąd na urządzeniu ...
kill $PID
idevicecrashreport -u UDID --extract raporty-awarii/ # ściągnij raporty crashy, jeśli aplikacja padła
```
Typowy przypadek: przygotowanie kompletu diagnostycznego (bateria, log na żywo, raporty awarii)
przed eskalacją zgłoszonego przez klienta błędu aplikacji mobilnej.

## 6. Jakość, wydajność, limity, typowe pułapki

- **PUŁAPKA KRYTYCZNA POTWIERDZONA TESTEM — niespójne kody wyjścia w całej rodzinie**: trzy różne
  konwencje dla koncepcyjnie tej samej sytuacji "brak urządzenia/demona" — `255` (`idevice_id`,
  `ideviceinfo`, `idevicedate`, `idevicecrashreport`), `1` (`idevicepair validate`, `idevicesyslog`,
  `ideviceimagemounter`, `ifuse`), `0` (`idevicepair list` — patrz przepis 4), oraz **`139`
  (SIGSEGV)** dla `idevicepair systembuid`/`idevicediagnostics diagnostics`. **Nigdy nie pisz
  jednego uniwersalnego sprawdzenia `if [ $? -ne 0 ]` dla całej rodziny** — każde polecenie wymaga
  własnej, potwierdzonej interpretacji kodu wyjścia.
- **PUŁAPKA KRYTYCZNA POTWIERDZONA TESTEM — awarie programu (SIGSEGV)**: `idevicepair systembuid` i
  `idevicediagnostics diagnostics` **crashują** zamiast zwrócić czysty błąd, gdy `usbmuxd` jest
  nieosiągalny. Skrypt agenta wywołujący te dwa konkretne polecenia powinien traktować kod `139` jako
  spodziewany, nie jako sygnał do alarmu/debugowania niezwiązanej usterki.
- **Pułapka mylącej "ciszy" `idevicepair list`**: jedyne polecenie zwracające sukces (`0`) bez
  jakiegokolwiek urządzenia/demona — jeśli używasz go jako testu "czy środowisko jest gotowe",
  dostaniesz fałszywie pozytywny wynik. Do testu gotowości środowiska używaj `idevice_id -l`
  (przepis 1), nie `idevicepair list`.
- **Zero trybu symulacji/testowego**: żadne narzędzie tej rodziny nie ma flagi udającej podłączone
  urządzenie do celów testowych — cała rodzina jest **z definicji** zależna od prawdziwego sprzętu i
  usbmuxd, nie da się tego obejść konfiguracją.
- **Jakość na poziomie studia**: gdy zadanie faktycznie ma dostęp do sprzętu (produkcyjny serwer z
  usbmuxd działającym i urządzeniem podłączonym), zawsze zaczynaj skrypt od `idevice_id -l` (przepis
  1) jako bramki wejściowej, dopiero potem właściwe polecenia z `-u UDID` jawnie wskazanym (nie
  poleganie na "jedynym podłączonym urządzeniu" bez potwierdzenia, gdyby ktoś inny podłączył drugie
  w międzyczasie).
- **Limit środowiskowy**: ten skill nie mógł zweryfikować **żadnej** funkcji wymagającej faktycznej
  komunikacji z urządzeniem (odczyt informacji, kopia zapasowa, montowanie plików, dziennik na
  żywo) — składnia poleceń w sekcji 4 pochodzi z `--help` każdego narzędzia (pełne, oficjalne opisy
  opcji), nie z bezpośredniego uruchomienia z podłączonym sprzętem. Przy pierwszym użyciu na
  środowisku z rzeczywistym dostępem USB zweryfikuj krok po kroku, zanim polegniesz na tej
  dokumentacji dla zadania krytycznego dla klienta.

- **Cały test tej partii jako demonstracja metodyki**: nawet bez fizycznego sprzętu, systematyczne
  przejście przez **każde** narzędzie rodziny i zapisanie jego dokładnego, potwierdzonego zachowania w
  jednym, wspólnym stanie środowiska (sekcja 5) dało więcej praktycznej wiedzy niż przepisanie samego
  `--help` — ujawniło dwie prawdziwe awarie programu (SIGSEGV) i trzy niespójne konwencje kodów
  wyjścia, żadnej z tych informacji nie znajdziesz w dokumentacji oficjalnej `libimobiledevice`.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`idevicebackup2 unback` → dowolne narzędzie plikowe**: rozpakowana kopia zapasowa to zwykłe pliki
  (bazy SQLite, listy plist, pliki multimediów) — dalsze przetwarzanie zwykłymi narzędziami serwera
  (`sqlite3`, `plutil`/parsowanie plist przez `python-druk` itp.), poza zakresem samego
  `libimobiledevice`.
- **`ifuse --documents APPID` → `rsync`/`cp`**: po zamontowaniu katalogu aplikacji, zwykłe narzędzia
  kopiowania plików działają na nim jak na każdym innym katalogu systemu plików.
- **`idevicecrashreport` → analiza crashy**: surowe raporty `.crash`/`.ips` do dalszej analizy
  (symbolikacja, wyszukiwanie wzorców awarii) — poza zakresem samego narzędzia ściągającego.
- **Weryfikacja wyniku dla agenta**: **zawsze** zacznij od `idevice_id -l` i sprawdź **dokładnie**
  kod wyjścia `0` z niepustym wyjściem (prawdziwe urządzenie obecne) — dopiero to jest sygnał, że
  reszta rodziny ma szansę zadziałać. Dla `idevicepair systembuid`/`idevicediagnostics diagnostics`
  (przepisy 6–7) pamiętaj o akceptowaniu kodu `139` jako oczekiwanego przy braku urządzenia, nie
  tylko `0`/`1`/`255`.

- **Jak rozpoznać na nowym, nieznanym serwerze, czy `usbmuxd` w ogóle ma szansę zadziałać** — zanim
  poświęcisz czas na diagnozowanie "dlaczego nie widzi telefonu": `systemctl status usbmuxd` (jeśli
  dostępny, bez `sudo` do samego odczytu statusu zwykle wystarczy), `ls /var/run/usbmuxd` (istnienie
  gniazda), `lsusb | grep -i apple` (czy jądro w ogóle widzi urządzenie na magistrali USB — brak
  wpisu oznacza problem na poziomie kabla/portu/jądra, głębszy niż `usbmuxd`).

Brak modeli AI, brak zależności od sieci (poza opcjonalnym trybem `-n`/sieciowym samych narzędzi,
działającym w lokalnej sieci Wi-Fi urządzenia, nie przez internet).

## 8. Licencja

`libimobiledevice` (cała rodzina narzędzi w tym skillu) — GNU Lesser General Public License v2.1
(biblioteka) i GNU General Public License v2 (narzędzia CLI) — bez ograniczeń użycia komercyjnego dla
wywołania jako zewnętrzny proces (nie linkowanie biblioteki z własnym kodem zamkniętym, co
podlegałoby warunkom LGPL dotyczącym dynamicznego/statycznego łączenia). Projekt niezależny od Apple,
bez oficjalnego wsparcia producenta — kompatybilność z nowszymi wersjami iOS bywa opóźniona względem
premiery systemu, warto sprawdzić zgodność z konkretną wersją iOS urządzenia klienta przed
zaplanowaniem zadania na krytycznej ścieżce projektu — sprawdź `idevice_id`/`ideviceinfo --version`
i historię wydań projektu na GitHub względem daty premiery iOS urządzenia klienta, zwłaszcza tuż po
premierze nowej, dużej wersji systemu.
