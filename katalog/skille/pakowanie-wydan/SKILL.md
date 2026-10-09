---
name: pakowanie-wydan
description: "Budowa i podpisywanie paczek wydań oprogramowania — nfpm (buduje .deb, .rpm, .apk, archlinux i msix z jednego pliku YAML, bez rpmbuild/dpkg), rpm (podgląd, budowa i podpisywanie GPG paczek RPM) i osslsigncode (podpis Authenticode plików .exe/.msi certyfikatem klienta, ze znacznikiem czasu, z Linuksa). Sięgaj po ten skill, gdy trzeba spakować gotowy program/skrypt klienta do formatu instalowalnego przez menedżer pakietów systemu (Debian/Ubuntu, Fedora/RHEL, Alpine, Arch) albo podpisać plik wykonywalny Windows tak, by system nie ostrzegał przed „niezaufanym wydawcą”."
license: nfpm — MIT. rpm — GPLv2+/LGPLv2+ (narzędzia RPM same w sobie wolne, bez ograniczeń komercyjnych użycia do budowy własnych paczek). osslsigncode — GPLv3. Wszystkie trzy bez ograniczeń użycia komercyjnego dla paczek/podpisów WŁASNEGO oprogramowania klienta.
---

# pakowanie-wydan — nfpm, rpm, osslsigncode

## 1. Do czego służy i kiedy sięgać

Ten skill obejmuje trzy programy pokrywające ostatni etap przygotowania wydania oprogramowania —
spakowanie w format, który system docelowy umie zainstalować/zweryfikować bez ostrzeżeń: **`nfpm`**
(buduje `.deb`/`.rpm`/`.apk`/paczkę Arch Linux/`.msix` z JEDNEGO pliku `nfpm.yaml`, bez potrzeby
uczenia się osobno `dpkg-deb`, `rpmbuild` i `makepkg`), **`rpm`** (podgląd zawartości/metadanych
paczek RPM bez instalacji oraz podpisywanie ich kluczem GPG wydawcy) i **`osslsigncode`** (podpis
Authenticode plików Windows `.exe`/`.msi` certyfikatem klienta, z serwera Linux, bez maszyny
Windows).

**Mocne strony (potwierdzone testem na serwerze Nexusa):**
- **nfpm: JEDEN plik YAML → cztery formaty paczek jednym poleceniem każdy** — potwierdzone
  przepisami 2–7: dokładnie ten sam `nfpm.yaml` (metadane, pliki, skrypt poinstalacyjny)
  wyprodukował poprawny `.deb`, `.rpm`, `.apk` (Alpine) i paczkę Arch Linux (`.pkg.tar.zst`) —
  zero osobnej nauki składni `debian/control`/`.spec`/`PKGBUILD`.
- **Metadane i skrypty faktycznie trafiają do paczki, nie tylko deklaracja w YAML** — potwierdzone
  przepisem 3 (`dpkg-deb --contents` pokazujący plik oznaczony jako `conffile`, skrypt `postinst`
  osadzony) i przepisem 4 (`rpm -qp --scripts` wypisujący DOKŁADNIE ten sam skrypt poinstalacyjny).
- **`rpm -qp`/`-qlp`/`--scripts` działają BEZ instalacji i bez roota** — potwierdzone przepisem 4:
  pełny podgląd metadanych, listy plików i skryptów paczki `.rpm` z samego pliku, mimo że
  jednocześnie pojawia się (nieszkodliwe) ostrzeżenie o braku dostępu do prawdziwej bazy RPM
  systemu.
- **osslsigncode: pełny cykl podpisu Authenticode ze znacznikiem czasu z prawdziwego, zewnętrznego
  TSA** — potwierdzone przepisem 12: `osslsigncode sign -t http://timestamp.digicert.com` zakończone
  `Succeeded` — dokładnie to, czego oczekuje Windows SmartScreen do zaufania podpisowi także PO
  wygaśnięciu certyfikatu.
- **Podpisywanie RPM kluczem GPG własnego wydania — pełny cykl działający** — potwierdzone
  przepisem 15 PO poprawce (sekcja 5): `rpm --checksig` → `digests signatures OK`.

**Kiedy NIE używać i czym zastąpić:**
- **Budowa PEŁNEGO instalatora Windows (kreator, EULA, wpisy w rejestrze)** → `osslsigncode`
  TYLKO PODPISUJE gotowy plik `.exe`/`.msi` — sam instalator buduje się innym narzędziem
  (poza zakresem tego skilla).
- **Publikacja paczki w prawdziwym repozytorium APT/YUM/AUR dla klientów** → ten skill kończy się
  na WYTWORZENIU poprawnej, podpisanej paczki — hosting repozytorium (np. przez `caddy` + strukturę
  plików `Packages`/`repodata`) to osobny temat.
- **Podpisywanie kodu macOS (notarization, codesign)** → poza zakresem tych trzech programów —
  wymaga narzędzi Apple, niedostępnych z Linuksa.
- **Zwykła kompresja/dystrybucja plików bez formatu menedżera pakietów** → zwykłe `tar`/`zip`
  (skille systemowe) prostsze, gdy odbiorca nie używa menedżera pakietów systemu.

**Zamienniki na serwerze:** `7z`/`tar`/`gzip` (proste archiwa bez integracji z menedżerem
pakietów), `gpg` (bezpośrednie podpisywanie dowolnego pliku, gdy nie potrzeba formatu RPM), `caddy`
(hosting gotowego repozytorium paczek).

## 2. Uruchamianie na serwerze Nexusa

```
nfpm --version
# nfpm: ... GitVersion: 2.47.0
rpm --version
# RPM version 6.0.1
osslsigncode --version
# osslsigncode 2.13, using OpenSSL 3.5.4/3.5.5
```
Potwierdzone ścieżki: `nfpm` → `/danaco-nexus/danaco-programs/bin/nfpm`, `rpm` → `/danaco-nexus/danaco-programs/bin/rpm`,
`osslsigncode` → `/danaco-nexus/danaco-programs/bin/osslsigncode`. Towarzyszące narzędzia użyte w przepisach:
`dpkg-deb`/`dpkg` (`/usr/bin/`, do inspekcji `.deb` — nfpm sam NIE weryfikuje swojego wyjścia,
warto sprawdzić niezależnym narzędziem), `openssl` (`/usr/bin/openssl`, generowanie certyfikatu
testowego), `gpg` (`/usr/bin/gpg`, klucz do podpisywania RPM).

**RPM 6.0.1 na tym serwerze to WERSJA NOWSZA niż większość dostępnych w internecie poradników
(pisanych pod RPM 4.x)** — potwierdzone realną rozbieżnością w przepisie 15: nazwa makra tożsamości
klucza podpisującego to w RPM 6.x `%_openpgp_sign_id`, NIE `%_gpg_name` z klasycznych poradników
RPM 4.x, a domyślne `%__gpg_sign_cmd` (widoczne przez `rpm --showrc | grep gpg_sign_cmd`) już
działa poprawnie — NIE trzeba (i nie należy) go nadpisywać ręcznie makrem ze starych poradników,
bo różni się wywołaniem parametrów i skończy się błędem `gpg: Uwaga: "--batch" nie jest uznane za
opcję`.

**Skąd rpm i gpg czytają, dokąd piszą (stan 02.10.2026).** Nakładki `rpm`, `rpmbuild`, `rpmkeys`,
`rpmsign` (wersja przenosna z `kod/pakowanie-linux/program`) wczytują pomocnik
`bin/.zapis-konta.sh` i dodają `--define "_dbpath $DANACO_KONTO/rpm/db"` oraz `_topdir
$DANACO_KONTO/rpm/rpmbuild` (`RPM_TOPDIR` zmienia drzewo budowy). `DANACO_KONTO` to
`/danaco-nexus/danaco-cache/konta/<konto>`, a gdy ten katalog nie przyjmuje zapisu (piaskownica Nexusa) —
`$HOME/.cache/danaco-konto` w katalogu zadania. `gpg` bez `GNUPGHOME` używa `$DANACO_KONTO/gnupg`.
Skutek: `/var/lib/rpm` i `~/.gnupg` nie są już dotykane, ale baza i pęk kluczy są **wspólne dla
wszystkich zadań konta** — klucz zaimportowany przy jednym kliencie zostaje dla następnego.
Dla wydania klienta izoluj oba w katalogu zadania:
```
export GNUPGHOME=$(pwd)/gpg-home          # pęk kluczy tylko tego wydania
rpmkeys --dbpath $(pwd)/rpm-baza <polecenie>   # baza zaufanych kluczy tylko tego wydania
```
**`rpm --import`, `rpm --addsign`, `rpm -K` nie działają** (sprawdzone 02.10.2026, admin i agent):
`rpm: /usr/bin/rpmkeys: Nie ma takiego pliku ani katalogu` — przenośny `rpm` szuka pomocników
w `/usr/bin`, a tam ich nie ma. Używaj wprost nakładek `rpmkeys --import`, `rpmsign --addsign`,
`rpmkeys -K` (przepisy 13–15). Zapytania o plik (`rpm -qip/-qlp`) działają.

**Sieć.** `nfpm`/`rpm -qp` (inspekcja lokalnego pliku) NIE wymagają sieci. `osslsigncode sign -t
<url>` (znacznik czasu) łączy się z zewnętrznym serwerem TSA przez HTTP/HTTPS — w piaskownicy
agenta ustaw `https_proxy`/`http_proxy` na `http://127.0.0.1:3128` przed takim wywołaniem (adres
publiczny, port 80 lub 443 — zgodne z regułami pośrednika piaskownicy; potwierdzone w tej sesji
testowej działającym `http://timestamp.digicert.com`, port 80).

**Procesor.** Wszystkie trzy programy to lekkie operacje na plikach (pakowanie, podpis
kryptograficzny) — rząd pojedynczych sekund nawet przy kilku formatach naraz (przepisy 2–7),
żaden nie wymaga wrappera dla procesów ciężkich obliczeniowo.

**Brak interfejsu graficznego, bez sudo** — wszystkie trzy programy czysto tekstowe, działają w
pełni na koncie zwykłego użytkownika przy poprawnych przekierowaniach ścieżek opisanych powyżej.

## 3. Przegląd opcji istotnych w praktyce

**nfpm:** `package -f nfpm.yaml -p <apk|archlinux|deb|ipk|msix|rpm|srpm> -t <cel>` (jedyne
polecenie właściwie potrzebne do budowy); plik `nfpm.yaml`: `name`/`version`/`release`/`arch`
(metadane), `contents` (lista plików źródło→cel, `type: config` oznacza plik konfiguracyjny NIE
nadpisywany przy aktualizacji, `file_info.mode` uprawnienia), `scripts.preinstall`/`postinstall`/
`preremove`/`postremove` (skrypty cyklu życia pakietu), `depends`/`conflicts`/`replaces`
(zależności między pakietami).

**rpm:** `-qip plik.rpm` (metadane bez instalacji, `-p` = z PLIKU, nie z bazy zainstalowanych),
`-qlp plik.rpm` (lista plików), `-qp --scripts plik.rpm` (skrypty poinstalacyjne); `rpmkeys
--import klucz.asc` (dodanie klucza publicznego do zaufanych), `rpmsign --addsign plik.rpm`
(podpisanie kluczem GPG; makra przez `--define`, nie `~/.rpmmacros`), `rpmkeys -K plik.rpm`
(weryfikacja sum kontrolnych i podpisu), `--dbpath ŚCIEŻKA` (baza tylko tego zadania — sekcja 2).

**osslsigncode:** `sign -pkcs12 cert.p12 -pass HASŁO -n "Nazwa" -i URL -in wejście.exe -out
wyjście.exe` (podstawowy podpis; `-n`/`-i` to opisowa nazwa i adres widoczne użytkownikowi
Windows przy podpisie), `-t URL` (znacznik czasu RFC 3161 z zewnętrznego TSA — bez tego podpis
traci ważność po wygaśnięciu certyfikatu), `-nest` (dodanie KOLEJNEGO podpisu obok istniejącego,
zamiast go zastępować — przydatne przy podwójnym podpisie SHA1+SHA256 wymaganym przez starsze
Windows), `verify -in plik.exe` (sprawdzenie podpisu — patrz pułapka self-signed w sekcji 5).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

**Przepis 1 — wersje trzech programów.**
```
nfpm --version
rpm --version
osslsigncode --version
```
Wynik prob: potwierdzono `nfpm` GitVersion `2.47.0` (obsługa `apk|archlinux|deb|ipk|msix|rpm|
srpm`), `RPM version 6.0.1`, `osslsigncode 2.13` z OpenSSL 3.5.4/3.5.5.

**Przepis 2 — budowa `.deb` z `nfpm.yaml`.**
```
nfpm package -f nfpm.yaml -p deb -t .
```
(plik `nfpm.yaml` z `contents` wskazującym binarkę do `/usr/bin/` i plik konfiguracyjny do
`/etc/`, plus `scripts.postinstall`). Wynik prob: potwierdzono `created package: danaco-
demo_1.2.3-1_amd64.deb` w **4 ms** i plik 924 B. **Pułapka nazewnictwa:** nfpm wstawia `release`
BEZPOŚREDNIO po wersji ze znakiem `-` (`1.2.3-1`, nie osobno) — skrypt automatyzujący
odwołujący się do nazwy pliku musi to uwzględnić, inaczej `dpkg-deb`/kolejny krok potokowy nie
znajdzie pliku pod zgadywaną nazwą.

**Przepis 3 — inspekcja `.deb` bez instalacji.**
```
dpkg-deb --info danaco-demo_1.2.3-1_amd64.deb
dpkg-deb --contents danaco-demo_1.2.3-1_amd64.deb
```
Wynik prob: potwierdzono w `--info` pełne metadane (`Package: danaco-demo`, `Version: 1.2.3-1`,
skrypt `postinst` 47 bajtów osadzony), w `--contents` DOKŁADNĄ ścieżkę `/etc/danaco-demo/
wersja.txt` i `/usr/bin/danaco-demo` z prawami `-rwxr-xr-x` — deklaracja z `nfpm.yaml`
(`file_info.mode: 0755`) faktycznie trafiła do paczki, nie tylko do metadanych.

**Przepis 4 — budowa i inspekcja `.rpm`.**
```
nfpm package -f nfpm.yaml -p rpm -t .
rpm -qip danaco-demo-1.2.3-1.x86_64.rpm
rpm -qlp danaco-demo-1.2.3-1.x86_64.rpm
rpm -qp --scripts danaco-demo-1.2.3-1.x86_64.rpm
```
Wynik prob: potwierdzono utworzenie `danaco-demo-1.2.3-1.x86_64.rpm` (1888 B — DWA razy większy
niż odpowiadający `.deb` dla TEJ SAMEJ zawartości, format RPM ma większy narzut nagłówka);
`-qip` wypisał kompletne metadane (`License: MIT`, `Vendor: Danaco`, `Build Host: danaco-nexus`);
`-qlp` poprawną listę dwóch plików; `--scripts` DOKŁADNIE ten sam skrypt `postinstall` co w
`nfpm.yaml`. (Ostrzeżenie `can't create transaction lock on /var/lib/rpm/.rpm.lock` z prób
01.10.2026 już nie występuje — nakładka kieruje bazę do `$DANACO_KONTO/rpm/db`; sprawdzone 02.10.2026.)

**Przepis 5 — budowa `.apk` (Alpine) i paczki Arch Linux z TEGO SAMEGO pliku YAML.**
```
nfpm package -f nfpm.yaml -p apk -t .
nfpm package -f nfpm.yaml -p archlinux -t .
```
Wynik prob: potwierdzono `danaco-demo_1.2.3-r1_x86_64.apk` (985 B — zwróć uwagę na format wersji
Alpine `1.2.3-r1`, INNY niż `1.2.3-1` z `.deb`/`.rpm`, nfpm sam dostosowuje konwencję do formatu
docelowego) i `danaco-demo-1.2.3-1-x86_64.pkg.tar.zst` (1043 B) — CZTERY formaty paczek z
JEDNEGO pliku źródłowego, bez żadnej zmiany w `nfpm.yaml` między wywołaniami.

**Przepis 6 — prawdziwy plik PE do testu podpisu (kopia, bez modyfikacji oryginału).**
```
file niepodpisany.exe
```
Wynik prob: potwierdzono `PE32 executable for MS Windows 6.00 (console), Intel i386, 5 sections`
— użyto kopii istniejącego, małego pliku wykonywalnego (11776 B) z jednej z zainstalowanych
bibliotek na serwerze, WYŁĄCZNIE do odczytu jako materiał testowy — oryginał nietknięty.

**Przepis 7 — certyfikat testowy i podpis Authenticode.**
```
openssl req -x509 -newkey rsa:2048 -keyout klucz.pem -out cert.pem -days 365 -nodes \
  -subj "/C=PL/O=Danaco/CN=Danaco Code Signing Test"
openssl pkcs12 -export -out cert.p12 -inkey klucz.pem -in cert.pem -passout pass:test1234
osslsigncode sign -pkcs12 cert.p12 -pass test1234 \
  -n "Danaco Demo" -i https://example.invalid \
  -in niepodpisany.exe -out podpisany.exe
```
Wynik prob: potwierdzono `Succeeded`, kod wyjścia `0`, rozmiar pliku wzrósł z 11776 B do **13416
B** (podpis dodaje ok. 1,6 KB). Ciąg znaków `.+++...` na wyjściu `openssl req`/`pkcs12` to
NORMALNY wskaźnik postępu generowania liczb pierwszych klucza RSA, nie błąd.

**Przepis 8 — weryfikacja podpisu (i pułapka certyfikatu samopodpisanego).**
```
osslsigncode verify -in podpisany.exe
```
Wynik prob: potwierdzono `Current message digest` DOKŁADNIE równy `Calculated message digest`
(SHA256, potwierdzenie że plik nie został zmieniony po podpisaniu i sam mechanizm podpisu
działa poprawnie) ORAZ `Signature verification: failed` z powodu `Verify error: self-signed
certificate` — dla certyfikatu TESTOWEGO to oczekiwane (brak łańcucha do zaufanego urzędu
certyfikacji); w PRODUKCJI z prawdziwym, kupionym certyfikatem code-signing łańcuch zweryfikuje
się w pełni. Patrz przy tym NA TREŚĆ (zgodność sum kontrolnych), nie tylko na ogólny werdykt
„Failed"/„Succeeded".

**Przepis 9 — kontrola: weryfikacja pliku NIEPODPISANEGO.**
```
osslsigncode verify -in niepodpisany.exe
```
Wynik prob: potwierdzono `No signature found` / `Unable to extract existing signature`, kod
wyjścia **1** — czyste, jednoznaczne rozróżnienie od pliku podpisanego (przepis 8), dobra bramka
automatyczna (`$?` faktycznie różny między oboma przypadkami).

**Przepis 10 — znacznik czasu z prawdziwego serwera TSA.**
```
osslsigncode sign -pkcs12 cert.p12 -pass test1234 \
  -n "Danaco Demo" -i https://example.invalid \
  -t http://timestamp.digicert.com \
  -in niepodpisany.exe -out podpisany-ze-znacznikiem.exe
```
Wynik prob: potwierdzono `Connecting to http://timestamp.digicert.com` → `Succeeded`, plik
wynikowy **19152 B** (największy z wariantów — znacznik czasu RFC 3161 dokłada najwięcej danych).
Znacznik czasu sprawia, że podpis pozostaje uznawany za ważny PO wygaśnięciu certyfikatu
podpisującego — pomiń tę flagę tylko przy czysto tymczasowych/testowych podpisach.

**Przepis 11 — drugi, zagnieżdżony podpis (`-nest`).**
```
osslsigncode sign -pkcs12 cert.p12 -pass test1234 -nest \
  -n "Danaco Demo Drugi Podpis" -i https://example.invalid \
  -in podpisany.exe -out podpisany-podwojnie.exe
```
Wynik prob: potwierdzono `Succeeded`, plik wynikowy 15104 B z DWOMA niezależnymi podpisami
osadzonymi (weryfikacja pokazuje `Signature Index: 0` i kolejny indeks dla drugiego) — wzorzec
używany w realnych wydaniach do podpisu jednocześnie SHA1 (starsze Windows) i SHA256 (nowsze).

**Przepis 12 — klucz GPG do podpisywania RPM.**
```
export GNUPGHOME=$(pwd)/gpg-home
gpg --batch --gen-key keyparams.txt
gpg --export -a "Danaco Wydania" > danaco-release.asc
```
(`keyparams.txt` z `%no-protection`, `Key-Type: RSA`, `Key-Length: 2048`, `Name-Real`,
`Name-Email`, `Expire-Date: 1y`, `%commit`). Wynik prob: potwierdzono utworzenie pęku kluczy w
katalogu przekierowanym `GNUPGHOME` (nie w prawdziwym `~/.gnupg`) i eksport klucza publicznego do
pliku `.asc` gotowego do dystrybucji użytkownikom paczki.

**Przepis 13 — import klucza do bazy RPM tego wydania.**
```
rpmkeys --dbpath $(pwd)/rpm-baza --import danaco-release.asc
```
Sprawdzone 02.10.2026 (admin i agent): kod 0. Bez `--dbpath` klucz trafia do bazy konta
(`$DANACO_KONTO/rpm/db`) i zostaje tam dla kolejnych zadań. `rpm --import` kończy się
`/usr/bin/rpmkeys: Nie ma takiego pliku` — tylko `rpmkeys`.

**Przepis 14 — podpisanie RPM (pułapka makra RPM 6.x i poprawka).**
Pierwsza próba z klasycznym makrem RPM 4.x (`%_gpg_name`, ręcznie nadpisane
`%__gpg_sign_cmd`) zakończyła się błędem `gpg: Uwaga: "--batch" nie jest uznane za opcję` —
domyślne makro RPM 6.x wywołuje `gpg` z INNYMI parametrami niż zakładało ręczne nadpisanie
skopiowane ze starszej dokumentacji. Poprawka (sprawdzona przez `rpm --showrc | grep
gpg_sign_cmd`, ujawniające, że domyślne makro już działa i oczekuje `%_openpgp_sign_id`, nie
`%_gpg_name`). Makra podawaj w wywołaniu — `~/.rpmmacros` nie powstanie (dom konta zamknięty do
zapisu), a w piaskownicy byłby w katalogu zadania i znikał:
```
rpmsign --dbpath $(pwd)/rpm-baza --define "_gpg_path $(pwd)/gpg-home" \
  --define "_openpgp_sign_id Danaco Wydania" --addsign danaco-demo-1.2.3-1.x86_64.rpm
```
Sprawdzone 02.10.2026 (admin i agent): kod 0, jedynie nieszkodliwe ostrzeżenie `Could not set
GPG_TTY` przy braku terminala.

**Przepis 15 — weryfikacja podpisanego RPM.**
```
rpmkeys --dbpath $(pwd)/rpm-baza -K danaco-demo-1.2.3-1.x86_64.rpm
```
Sprawdzone 02.10.2026: `danaco-demo-1.2.3-1.x86_64.rpm: digests signatures OK`. Wynik prob 01.10: potwierdzono `danaco-demo-1.2.3-1.x86_64.rpm: digests signatures OK` — SŁOWO
„signatures" (liczba mnoga z „digests") obecne oznacza, że i suma kontrolna, I podpis GPG
zweryfikowane poprawnie. Z bazą bez klucza wydawcy (sprawdzone 02.10.2026, pusty `--dbpath`):
`digests SIGNATURES NOT OK` i kod 1 — to znaczy „nie znam klucza”, nie „plik zepsuty”; zaimportuj
klucz (przepis 13) do tej samej bazy i powtórz.

## 4a. Jakość paczki `.deb`: lintian i test cyklu życia w kontenerze (sprawdzone 02.10.2026)

Paczka, która „się buduje”, to dopiero początek. Dobra paczka: przechodzi `lintian` bez błędów,
deklaruje zależności, zachowuje zmienioną konfigurację przy aktualizacji/usunięciu, a po `purge`
nie zostawia śmieci.

**Przepis 16 — lintian na paczce z nfpm.** Minimalny `nfpm.yaml` (binarka, plik konfiguracyjny
`type: config`, `depends: [curl]`, `postinstall`) → `lintian --tag-display-limit 0 *.deb`:
```
E: danaco-demo: extended-description-is-empty
E: danaco-demo: no-changelog usr/share/doc/danaco-demo/changelog.Debian.gz (non-native package)
E: danaco-demo: no-copyright-file
W: danaco-demo: empty-field Section
W: danaco-demo: maintainer-script-ignores-errors [postinst]
W: danaco-demo: no-manual-page [usr/bin/danaco-demo]
W: danaco-demo: non-standard-file-perm 0664 != 0644 [etc/danaco-demo/demo.conf]
```
Poprawki w `nfpm.yaml`: `section: utils`, `priority: optional`, opis wielowierszowy
(`description: |-`), plik `/usr/share/doc/<paczka>/copyright` (0644), `changelog: ./changelog.yml`,
`file_info: { mode: 0644 }` dla konfiguracji, `set -e` w skryptach. Po poprawkach zostały 2
ostrzeżenia: `no-manual-page` i `syntax-error-in-debian-changelog` (changelog generowany przez nfpm
nie jest w pełni w formacie Debiana — do zaakceptowania albo własny `changelog.Debian.gz`).

**Przepis 17 — instalacja, usunięcie i purge w czystym Debianie (bez sieci).**
```bash
podman run --rm --network=none -v "$PWD:/p:ro,Z" docker.io/library/debian:trixie sh -c '
  dpkg -i /p/danaco-demo_1.2.3-1_amd64.deb; echo rc=$?
  dpkg -i --force-depends /p/danaco-demo_1.2.3-1_amd64.deb; danaco-demo
  echo "port=9090" > /etc/danaco-demo/demo.conf
  dpkg -r danaco-demo; cat /etc/danaco-demo/demo.conf
  dpkg -P danaco-demo; ls /etc/danaco-demo; ls -d /var/lib/danaco-demo'
```
Wyniki: `dpkg -i` → kod 1, `danaco-demo depends on curl; however:` (zależność zadeklarowana
poprawnie — w obrazie nie ma curl); po wymuszeniu program działa (`danaco-demo 1.2.3`); po `remove`
zmieniona konfiguracja **zostaje** (`port=9090` — tak ma być dla `type: config`); po `purge`
`/etc/danaco-demo` znika, ale **`/var/lib/danaco-demo` utworzony w `postinst` zostaje**. Naprawa:
skrypt `postremove` z obsługą `purge`:
```sh
#!/bin/sh
set -e
if [ "$1" = "purge" ]; then rm -rf /var/lib/danaco-demo; fi
```
(w `nfpm.yaml`: `scripts: { postremove: ./postrm.sh }`) — sprawdzone: po `dpkg -P` katalog
`/var/lib/danaco-demo` już nie istnieje. Ten sam test w kontenerze (`rockylinux`,
`alpine`) dla `.rpm`/`.apk` — obraz trzeba pobrać; lokalnie jest `debian:trixie`.

**Lista kontrolna wydania paczki:** `lintian` bez `E:` → test instalacji w czystym kontenerze →
program działa → `remove` zachowuje konfigurację → `purge` czyści wszystko → aktualizacja z
poprzedniej wersji (`dpkg -i stara.deb && dpkg -i nowa.deb`) zachowuje zmienioną konfigurację →
podpis (przepisy 12–15) i sumy `sha256sum`.

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny:** dla `osslsigncode` w produkcji ZAWSZE prawdziwy certyfikat code-signing od
  zaufanego urzędu (nie `openssl req -x509` samopodpisany jak w przepisie 7) ORAZ znacznik czasu
  (przepis 10, nigdy nie pomijaj `-t` w wydaniu produkcyjnym); dla `rpm`/`nfpm` — paczki wydania
  klienta zawsze podpisane kluczem GPG wydania (przepisy 12–15), nie tylko zbudowane.
- **Wydajność:** wszystkie operacje pakowania i podpisywania — pojedyncze sekundy albo mniej
  (przepis 2: 4 ms dla `.deb`) — żaden z trzech programów nie wymaga specjalnego planowania czasu
  poza typowym `run_program`.
- **Pułapka nazewnictwa plików nfpm** (przepis 2) — `release` sklejony z `version` przez `-` w
  nazwie pliku wynikowego różni się od samej wartości `version` w YAML — nie zgaduj nazwy pliku,
  odczytaj ją z komunikatu `created package: ...` albo `ls` po budowie.
- **Pułapka formatu wersji między formatami paczek** (przepis 5) — konwencja numeru wersji Alpine
  (`1.2.3-r1`, litera `r` przed numerem release) różni się od Debiana/RPM (`1.2.3-1`) — nfpm
  dostosowuje to automatycznie przy budowie, ale przy PARSOWANIU nazwy pliku wynikowego w skrypcie
  uwzględnij różnicę formatu między formatami docelowymi.
- **Pułapka `--dbpath` dla WSZYSTKICH operacji `rpm` dotykających bazy** (przepisy 13–15) —
  `rpmkeys --import`, `rpmsign --addsign` i `rpmkeys -K` z
  kluczem muszą używać SPÓJNEGO `--dbpath` — niespójność (jedna operacja z przekierowaniem, druga
  bez) daje mylące „klucz nieznaleziony" zamiast faktycznego wyniku weryfikacji.
- **Pułapka makr RPM 6.x kontra dokumentacja RPM 4.x w internecie** (przepis 14) — większość
  poradników GPG+RPM w sieci pisana jest pod RPM 4.x (`%_gpg_name`, ręczne `%__gpg_sign_cmd`) —
  na RPM 6.0.1 (ten serwer) to nadpisanie PSUJE działający domyślny mechanizm; sprawdź `rpm
  --showrc | grep gpg_sign_cmd` PRZED kopiowaniem gotowej konfiguracji z internetu.
- **Pułapka weryfikacji certyfikatu samopodpisanego** (przepis 8) — `osslsigncode verify` zawsze
  zwróci ogólny werdykt „Failed" dla certyfikatu bez łańcucha do zaufanego CA, NAWET gdy sam
  mechanizm podpisu (zgodność skrótów) jest w pełni poprawny — do testowania mechaniki wystarczy
  sprawdzić zgodność `Current`/`Calculated message digest`, nie ogólny werdykt.
- **Limit sieciowy piaskownicy** — wyłącznie `osslsigncode sign -t <url>` (znacznik czasu) wymaga
  sieci; `nfpm`, `rpm -qp`, podpis BEZ znacznika czasu i podpisywanie RPM kluczem lokalnym działają
  w pełni offline.
- **Limit braku trwałości między zadaniami** — klucze GPG/certyfikaty testowe i zbudowane paczki
  znikają z katalogiem roboczym zadania; klucz PRODUKCYJNY wydania (GPG albo certyfikat
  code-signing) powinien być przechowywany trwale POZA piaskownicą (np. `/etc/danaco/klucze/`),
  nie generowany od nowa przy każdym zadaniu.

## 6. Łączenie z innymi programami serwera Nexusa i weryfikacja wyniku

- **`gpg`** — generowanie i eksport klucza wydania (przepis 12), fundament podpisywania RPM.
- **`openssl`** — certyfikat testowy do `osslsigncode` (przepis 7); w produkcji zamiast
  samopodpisanego certyfikatu — import prawdziwego certyfikatu code-signing klienta w tym samym
  formacie PKCS#12.
- **`gitleaks`** — sprawdzenie przed commitem, że prawdziwy klucz prywatny podpisujący (plik
  `.p12`/`.pem` z realnym certyfikatem klienta, nie testowy z przepisu 7) nie trafił do
  repozytorium kodu.
- **`caddy`** — hosting gotowego, podpisanego repozytorium paczek `.deb`/`.rpm` dla klientów
  (struktura katalogów `Packages`/`repodata` poza zakresem tego skilla, ale `caddy` jako serwer
  statyczny do ich wystawienia).
- **`docker`** — obrazy kontenerów czasem instalują WŁAŚNIE takie paczki `.deb`/`.rpm`
  zbudowane przez `nfpm` w wieloetapowym Dockerfile zamiast kompilować od zera w obrazie
  końcowym.

**Weryfikacja wyniku (bramki potwierdzające):** `dpkg-deb --info`/`--contents` i `rpm -qip`/
`-qlp` → metadane i lista plików ZGODNE z `nfpm.yaml` (nie tylko „plik powstał", ale „plik
zawiera to, co zamierzone", przepisy 3–4); `osslsigncode verify` → zgodność `Current`/`Calculated
message digest` (plik niezmieniony po podpisie, przepis 8), NIEZALEŻNIE od werdyktu łańcucha
zaufania certyfikatu testowego; kod wyjścia RÓŻNY między plikiem podpisanym i niepodpisanym
(przepisy 8–9, `0` kontra `1`) jako prosta bramka automatyczna; `rpm --checksig` → dosłowne słowo
`signatures` (liczba mnoga) w wyniku, nie tylko `digests OK` (przepis 15, potwierdzenie że klucz
GPG faktycznie zweryfikowany, nie tylko suma kontrolna).

**Łańcuch typowego zadania — przygotowanie podpisanego wydania dla klienta:** `nfpm.yaml` z
kompletem metadanych i skryptów cyklu życia → `nfpm package` dla KAŻDEGO docelowego formatu
(przepisy 2–5) → `dpkg-deb`/`rpm -qip` jako bramka „zawartość zgodna z zamiarem" przed dalszą
dystrybucją (przepisy 3–4) → dla RPM: import klucza wydania (`rpmkeys`) i `rpmsign --addsign` (przepisy 12–14,
UWAGA na pułapkę makr RPM 6.x) → `rpm --checksig` jako ostatnia bramka (przepis 15) → dla
plików Windows: `osslsigncode sign` z PRAWDZIWYM certyfikatem klienta i znacznikiem czasu
(przepisy 7 i 10, nigdy bez `-t` w produkcji) → `osslsigncode verify` jako bramka końcowa
(przepis 8, z prawdziwym certyfikatem łańcuch zweryfikuje się w pełni, nie tylko zgodność skrótów).

## 7. Licencja

**nfpm** — licencja **MIT**. **rpm** (narzędzia RPM) — **GPLv2+/LGPLv2+**, wolne oprogramowanie.
**osslsigncode** — **GPLv3**. Wszystkie trzy bez ograniczeń użycia komercyjnego do budowy,
podpisywania i dystrybucji WŁASNEGO oprogramowania klienta (albo oprogramowania, do którego klient
ma prawa) — te licencje dotyczą samych NARZĘDZI, nie nakładają żadnych warunków na paczki/pliki,
które nimi zbudujesz lub podpiszesz. Certyfikat code-signing i klucz GPG użyte w PRODUKCJI to
własność/licencja klienta (zakupiony certyfikat od urzędu certyfikacji, wygenerowany klucz GPG
wydania) — przechowuj je jak każdy sekret, nigdy w repozytorium kodu ani w logach zadania.
