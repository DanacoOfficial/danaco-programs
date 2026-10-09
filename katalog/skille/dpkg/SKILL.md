---
name: dpkg
description: "dpkg (1.23.7): odczyt bazy pakietów Debiana i Ubuntu w diagnostyce serwera - lista pakietów ze stanem (ii, rc, iU, hi), do którego pakietu należy plik (-S), jakie pliki ma pakiet (-L), szczegóły i wersja (-s, dpkg-query -W -f), weryfikacja sum MD5 plików pakietów zamiast debsums (-V), pakiety uszkodzone lub niedokończone (--audit). Tylko odczyt: instalację nowych pakietów blokuje straż pakietów, a usuwanie i konfiguracja pakietów to zmiana systemu poza diagnostyką. Sięgaj po ten skill przy zleceniach: jaka wersja pakietu jest zainstalowana, skąd pochodzi plik albo program, czy pliki systemowe zostały zmienione, które pakiety są uszkodzone albo zostały po nich pliki konfiguracyjne, porównanie pakietów między serwerami."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dpkg: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie dpkg (odczyt bez roota, pełna weryfikacja -V przez sudo); danaco-server: /usr/bin/dpkg 1.23.7 przez ssh danaco-server"
metadata:
  danaco-id: danaco-id-1216
  program: dpkg
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.23.7"
---

# dpkg — baza pakietów i weryfikacja plików systemu

`dpkg` to niskopoziomowy menedżer pakietów Debiana i Ubuntu. Prowadzi bazę zainstalowanych pakietów
w `/var/lib/dpkg`: stan każdego pakietu, wersję, listę plików i ich sumy MD5. W diagnostyce serwera
służy do odczytu: co jest zainstalowane, do którego pakietu należy plik, czy pliki pakietów zostały
zmienione i czy w bazie są pakiety uszkodzone.

Najważniejsza wiedza: odczyt bazy (`-l`, `-S`, `-L`, `-s`, `--audit`, `dpkg-query`) działa bez
roota. Weryfikacja sum (`-V`) też działa bez roota, ale pliki nieczytelne dla konta (`/etc/sudoers`,
`/boot/vmlinuz-*`) zgłasza jako niesprawdzone albo `missing ... (Brak dostępu)` — wiarygodny wynik
daje dopiero `sudo dpkg -V`. Instalacja, usuwanie i konfiguracja pakietów nie należą do diagnostyki.

Ten plik jest rdzeniem paczki. Pliki tematyczne są wymienione w sekcji „Pliki paczki”.

## 1. Do czego służy `dpkg` w diagnostyce

- Wersja i stan pakietu: `dpkg -l nazwa`, `dpkg -s nazwa`, `dpkg-query -W -f`.
- Właściciel pliku: `dpkg -S /usr/sbin/smartctl` → `smartmontools: /usr/sbin/smartctl`.
- Pliki pakietu: `dpkg -L nvme-cli`.
- Weryfikacja sum MD5 plików wszystkich pakietów albo wybranych: `dpkg -V`.
- Pakiety uszkodzone, rozpakowane bez konfiguracji, z błędami: `dpkg --audit`.
- Pozostałości po usuniętych pakietach (stan `rc`): `dpkg -l | awk '$1=="rc"'`.
- Porównanie wersji: `dpkg --compare-versions 7.5-2 gt 7.4-1`.

## 2. Kiedy inny program zamiast `dpkg`

| Pytanie | Pierwszy wybór | Kiedy `dpkg` |
|---|---|---|
| jakie aktualizacje są dostępne | `apt list --upgradable` | nigdy, `dpkg` nie zna repozytoriów |
| skąd (z jakiego repozytorium) pochodzi wersja | `apt-cache policy nazwa` | — |
| zależności do doinstalowania | `apt-cache depends` | — |
| pakiet nie jest zainstalowany, a szukasz pliku | `apt-file search` (jeśli jest) | `dpkg -S` widzi tylko zainstalowane |
| czy pliki systemu są nienaruszone | — | `dpkg -V` (zastępuje `debsums`, którego nie ma) |
| które usługi trzeba zrestartować po aktualizacji | `needrestart` | — |
| program spoza pakietów (`/danaco-nexus/danaco-programs`) | katalog programów, `ls -l` | `dpkg -S` zwróci brak pakietu |

## 3. Kto może uruchomić: stan na danaco-nexus (09.10.2026)

| Polecenie | Bez roota | Przez `sudo` |
|---|---|---|
| `dpkg -l`, `-s`, `-L`, `-S`, `-p` | działa | działa |
| `dpkg-query -W -f '...'` | działa | działa |
| `dpkg --audit` | działa, pusty wynik i kod 0 | działa |
| `dpkg -V` | działa ok. 23 s; 24 wiersze, z tego 13 to fałszywe braki z braku uprawnień | 11 wierszy, wynik wiarygodny |
| `dpkg -i`, `-r`, `-P`, `--configure` | odmowa (brak zapisu w `/var/lib/dpkg`) | zmiana systemu — poza diagnostyką |

Nowe instalacje pakietów blokuje straż pakietów (hooki apt i dpkg); usuwanie i przeinstalowanie
przechodzą, więc nie są przez nią chronione. Szczegóły: `references/bezpieczenstwo-i-straz-pakietow.md`.

## 4. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `dpkg`, dowiązanie `/danaco-nexus/danaco-programs/bin/dpkg` do `/usr/bin/dpkg` |
| Pakiet | `dpkg` 1.23.7ubuntu1 (pakiet systemowy, `Essential: yes`) |
| Wersja | `dpkg --version`: `1.23.7 (amd64)`, komunikat po polsku przy `LANG=pl_PL.UTF-8` |
| Program pomocniczy | `dpkg-query` (`/usr/bin/dpkg-query`), wywoływany też przez `dpkg -l`, `-S`, `-L`, `-s` |
| Baza | `/var/lib/dpkg/status`, `/var/lib/dpkg/info/<pakiet>.list` i `<pakiet>.md5sums` |
| Dziennik | `/var/log/dpkg.log` |
| Dział | devops |
| Powiązane | `apt`, `needrestart`, `dpkg-query` |

## 5. Stan pakietów na serwerach (09.10.2026)

| Serwer | `ii` | `rc` | inne | `dpkg --audit` |
|---|---|---|---|---|
| danaco-nexus | 2795 | 3 (`linux-image-7.0.0-31-generic`, `linux-modules-7.0.0-31-generic`, `linux-main-modules-zfs-7.0.0-31-generic`) | — | pusto, kod 0 |
| danaco-server | 1362 | — | 1 `ic` (`linux-main-modules-zfs-7.0.0-31-generic`) | pusto, kod 0 |

Pakiety programów diagnostycznych: `smartmontools` 7.5-2, `nvme-cli` 2.16-1, `veeam` 13.1.1.4,
`veeam-libs` 13.1.1.4 (właściciel `/usr/bin/veeamconfig`), `blksnap` 13.1.1.4, `veeamma` 9.3.0.35057.

## 6. Szybki start

```bash
dpkg -l smartmontools
dpkg -S /usr/sbin/smartctl
dpkg-query -W -f='${Package} ${Version} ${Status}\n' smartmontools nvme-cli veeam
sudo dpkg -V > weryfikacja.txt; python3 $SKILL_DIR/scripts/ocen-weryfikacje.py --pakiety weryfikacja.txt
```

Pierwsze trzy działają bez roota. Czwarte sprawdza sumy wszystkich pakietów i klasyfikuje wynik
skryptem paczki (zmienione pliki programów, braki, zmienione konfiguracje).

## 7. Stany pakietów w `dpkg -l`

Dwie pierwsze litery wiersza to stan żądany i stan faktyczny, trzecia — błąd.

| Kod | Znaczenie | Ocena |
|---|---|---|
| `ii` | zainstalowany i skonfigurowany | norma |
| `rc` | usunięty, zostały pliki konfiguracyjne | porządek: do usunięcia `purge` decyzją właściciela |
| `ic` | żądana instalacja, zostały tylko pliki konfiguracyjne | niespójność, sprawdź historię w `/var/log/dpkg.log` |
| `iU` | rozpakowany, nieskonfigurowany | przerwana instalacja, `--audit` |
| `iF` | konfiguracja się nie powiodła | błąd skryptu pakietu, `--audit` i dziennik |
| `iH` | instalacja przerwana w połowie | błąd, `--audit` |
| `hi` | zainstalowany i wstrzymany (hold) | aktualizacje go pomijają, sprawdź powód |
| `un` | nieznany, niezainstalowany | wpis z wzorca bez pakietu |
| `iR`, `iiR` | trzecia litera `R`: wymaga ponownej instalacji | błąd |

Wielka litera w stanie lub błędzie oznacza problem (legenda w nagłówku `dpkg -l`). Pełny opis:
`references/stany-i-zapytania.md`.

## 8. Najważniejsze polecenia odczytu

| Polecenie | Wynik |
|---|---|
| `dpkg -l [wzorzec]` | lista pakietów ze stanem, wersją, architekturą, opisem |
| `dpkg -s pakiet` | pełny rekord: stan, wersja, zależności, pliki konfiguracyjne (`Conffiles`) |
| `dpkg -L pakiet` | pliki i katalogi pakietu |
| `dpkg -S ścieżka` | pakiet, do którego należy plik (wzorzec albo ścieżka) |
| `dpkg -V [pakiet]` | pliki, których suma, prawa lub obecność różnią się od bazy |
| `dpkg --audit` | pakiety w stanie niespójnym, z podpowiedzią naprawy |
| `dpkg --get-selections` | wybór każdego pakietu (`install`, `hold`, `deinstall`) |
| `dpkg --print-architecture` | architektura (`amd64`) |
| `dpkg --compare-versions A op B` | porównanie wersji (kod 0 = prawda) |
| `dpkg-query -W -f='format'` | dowolny format z polami `${Package}`, `${Version}`, `${Status}`, `${db:Status-Abbrev}`, `${Installed-Size}` |

## 9. Weryfikacja `dpkg -V`

Format wiersza (rpm): 9 znaków wyniku kontroli, spacja, `c` dla pliku konfiguracyjnego, ścieżka.
Znak `5` na trzeciej pozycji to różna suma MD5, `?` — kontrola niewykonana, `missing` — brak pliku
albo jego metadanych.

| Wiersz | Znaczenie | Ocena |
|---|---|---|
| `??5?????? c /etc/logrotate.conf` | zmieniony plik konfiguracyjny | zwykle zamierzona zmiana administratora |
| `??5??????   /opt/.../openssl.cnf` | zmieniony plik programu (bez `c`) | do wyjaśnienia |
| `missing     /usr/lib/modules/.../initrd` | brak pliku pakietu | sprawdź, czy to katalog roboczy pakietu |
| `missing   c /etc/sudoers.d/zfs (Brak dostępu)` | brak uprawnień, nie brak pliku | powtórz przez `sudo` |
| `????????? c /etc/sudoers` | nie odczytano pliku | powtórz przez `sudo` |

Kod wyjścia `dpkg -V` jest 0 także wtedy, gdy wypisze różnice — oceniaj wyjście, nie kod. Wynik
pełnej weryfikacji na obu serwerach i jego interpretacja: `references/weryfikacja-plikow.md`.

## 10. Przepisy

Przepisy uruchamiane nie używają roota. Pracują na prawdziwej bazie pakietów serwera albo na danych
przykładowych w formacie `dpkg -V`. Część z `LC_ALL=C`, żeby wynik nie zależał od lokalizacji.

### Przepis 1: wersja programu

```bash przepis
LC_ALL=C dpkg --version | head -1
# oczekiwane: version 1.23.7 (amd64)
```

### Przepis 2: stan i wersja pakietu

```bash przepis
LC_ALL=C dpkg -l smartmontools nvme-cli | tail -2
# oczekiwane: ii  nvme-cli
# oczekiwane: ii  smartmontools
```

### Przepis 3: do którego pakietu należy plik

```bash przepis
dpkg -S /usr/sbin/smartctl /usr/sbin/nvme /usr/bin/veeamconfig
# oczekiwane: smartmontools: /usr/sbin/smartctl
# oczekiwane: veeam-libs: /usr/bin/veeamconfig
```

### Przepis 4: ścieżka przez dowiązanie /bin nie jest w bazie

Na systemie z połączonym `/usr` (`/bin` → `usr/bin`) baza zna tylko ścieżki `/usr/...`.

```bash przepis
LC_ALL=C dpkg -S /bin/ls || echo "kod-$?"
dpkg -S /usr/bin/ls
# oczekiwane: no path found matching pattern /bin/ls
# oczekiwane: kod-1
# oczekiwane: : /usr/bin/ls
```

### Przepis 5: pliki pakietu

```bash przepis
dpkg -L nvme-cli | grep -E '^/usr/sbin/nvme$|^/etc/nvme/'
# oczekiwane: /usr/sbin/nvme
```

### Przepis 6: format własny dpkg-query

```bash przepis
dpkg-query -W -f='${Package} ${Version} ${Status}\n' smartmontools veeam
# oczekiwane: smartmontools 7.5-2 install ok installed
# oczekiwane: veeam 13.1.1.4 install ok installed
```

### Przepis 7: liczba pakietów w każdym stanie

```bash przepis
dpkg-query -W -f='${db:Status-Abbrev}\n' | sort | uniq -c
# oczekiwane: ii
```

### Przepis 8: audyt bazy i weryfikacja jednego pakietu

```bash przepis
dpkg --audit; echo "audyt-kod-$?"
dpkg -V nvme-cli; echo "weryfikacja-kod-$?"
# oczekiwane: audyt-kod-0
# oczekiwane: weryfikacja-kod-0
```

### Przepis 9: klasyfikacja wyniku `dpkg -V` (dane jak na danaco-nexus)

```bash przepis
cat > wynik.txt <<'TXT'
??5?????? c /etc/logrotate.conf
missing     /usr/lib/modules/7.0.0-38-generic/initrd
??5??????   /opt/veeam/veeamagentforlinux/openssl_fips_redistributable/3.1.2/ssl/openssl.cnf
missing   c /etc/sudoers.d/zfs (Brak dostępu)
????????? c /etc/sudoers
TXT
python3 $SKILL_DIR/scripts/ocen-weryfikacje.py wynik.txt || echo "kod-$?"
# oczekiwane: ALARM: zmieniony plik programu (nie konfiguracja): 1
# oczekiwane: nie sprawdzono: brak uprawnień do odczytu (powtórz z roota): 2
# oczekiwane: kod-2
```

### Przepis 10: porównanie wersji

```bash przepis
dpkg --compare-versions 7.5-2 gt 7.4-1 && echo "7.5-2 nowsza"
dpkg --compare-versions 1.0~rc1 lt 1.0 && echo "tylda przed wydaniem"
# oczekiwane: 7.5-2 nowsza
# oczekiwane: tylda przed wydaniem
```

### Przepis 11: pełna weryfikacja bez roota

Wynik zawiera wiersze niesprawdzone z braku uprawnień; skrypt je odróżnia.

```bash przepis
# limit: 300
dpkg -V > pelna.txt
python3 $SKILL_DIR/scripts/ocen-weryfikacje.py pelna.txt || echo "kod-$?"
# oczekiwane: podsumowanie:
```

### Przepis 12: pełna weryfikacja z roota i nazwy pakietów

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo dpkg -V > "$TMPDIR/weryfikacja.txt"
python3 $SKILL_DIR/scripts/ocen-weryfikacje.py --pakiety "$TMPDIR/weryfikacja.txt"
```

### Przepis 13: ten sam odczyt na danaco-server

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z innym serwerem
ssh -o BatchMode=yes danaco-server 'dpkg-query -W -f="\${db:Status-Abbrev} \${Package} \${Version}\n" | grep -v "^ii "'
```

## 11. Polecenia zmieniające system: poza diagnostyką

| Polecenie | Skutek | Straż pakietów |
|---|---|---|
| `dpkg -i plik.deb` | instalacja | nowy pakiet spoza listy: odmowa |
| `dpkg -r pakiet` | usunięcie, zostają konfiguracje (`rc`) | przechodzi |
| `dpkg -P pakiet` | usunięcie z konfiguracją | przechodzi |
| `dpkg --configure -a` | dokończenie konfiguracji | przechodzi |
| `dpkg --set-selections`, `--clear-selections` | zmiana wyboru pakietów | przechodzi |
| `dpkg --add-architecture` | nowa architektura pakietów | przechodzi |

Tych poleceń asystent diagnostyczny nie wykonuje. Rekomendację (np. `dpkg -P` dla pakietów `rc`,
`--configure -a` przy `iU`) przekazuje właścicielowi w raporcie. Pakiet systemowy zatwierdza wyłącznie
właściciel poleceniem `sudo danaco-zatwierdz-pakiet <pakiet>` w swoim terminalu.

## 12. Serwer danaco-server

| Rzecz | Stan (09.10.2026) |
|---|---|
| `dpkg` | `/usr/bin/dpkg`, `Debian 'dpkg' package management program version 1.23.7 (amd64).` |
| `dpkg-query` | `/usr/bin/dpkg-query` |
| system | Ubuntu 26.04.1 LTS, `LANG=C.UTF-8` (komunikaty po angielsku) |
| `debsums` | brak (tak samo na danaco-nexus) — zastępuje go `dpkg -V` |
| `sudo dpkg -V` | 12 wierszy, m.in. zmieniony `/usr/lib/tmpfiles.d/home.conf` (pakiet `systemd`, nie plik konfiguracyjny) i `missing /home` |

Polecenia uruchamiasz przez `ssh -o BatchMode=yes danaco-server '...'`; `sudo -n` działa tam bez
hasła na koncie `admin`.

## 13. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `dpkg -S /bin/ls`: brak pakietu | połączony `/usr`, baza zna `/usr/bin/ls` | szukaj po ścieżce `/usr/...` albo `realpath` |
| `missing ... (Brak dostępu)` w `-V` | brak uprawnień, plik istnieje | `sudo dpkg -V` |
| `?????????` w `-V` | pliku nie dało się odczytać | `sudo dpkg -V` |
| `dpkg -V` kod 0 mimo różnic | kod nie mówi o różnicach | oceniaj wyjście |
| nagłówek `dpkg -l` po polsku, `<brak>` zamiast `<none>` | lokalizacja `pl_PL.UTF-8` | `LC_ALL=C` w skryptach |
| obcięte nazwy w `dpkg -l` | szerokość kolumn zależy od terminala | `dpkg-query -W -f` |
| `dpkg -l` otwiera pager | wyjście na terminal | `--no-pager` albo potok |
| `dpkg -S nazwa` zwraca dziesiątki trafień | argument bez `/` to wzorzec | podaj pełną ścieżkę |
| plik programu Danaco bez pakietu | `/danaco-nexus/danaco-programs` nie jest z pakietów | sprawdź `readlink -f` dowiązania |
| `dpkg -r` przeszedł mimo straży | straż blokuje tylko nowe instalacje | nie usuwaj pakietów w diagnostyce |

## 14. Weryfikacja wyniku

1. Wersje i stany pochodzą z `dpkg-query` z `LC_ALL=C` albo z formatem własnym, nie z obciętej
   tabeli `dpkg -l`.
2. Wynik `dpkg -V` oceniany jest z roota; wiersze z `Brak dostępu` i `?????????` nie są raportowane
   jako zmiany.
3. Każdy zmieniony plik programu ma ustalony pakiet (`--pakiety`) i wyjaśnienie (aktualizacja,
   zmiana administratora, instalator producenta).
4. Pakiety `rc`, `ic`, `iU` są wymienione z rekomendacją, bez wykonania zmiany.
5. Raport podaje datę i serwer, bo stan bazy zmienia się przy każdej aktualizacji.

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Jaka wersja X jest zainstalowana?” | `dpkg-query -W -f='${Version}\n' X` |
| „Skąd jest ten program?” | `realpath $(command -v prog)`, potem `dpkg -S` |
| „Czy ktoś zmieniał pliki systemu?” | `sudo dpkg -V`, `ocen-weryfikacje.py --pakiety`, dziennik `/var/log/dpkg.log` |
| „Czy baza pakietów jest spójna?” | `dpkg --audit`, liczba stanów z `dpkg-query` |
| „Co zostało po starych jądrach?” | `dpkg -l 'linux-*' | awk '$1=="rc"'` |
| „Porównaj pakiety nexus i server” | `dpkg-query -W` na obu, `diff` posortowanych list |
| „Zainstaluj pakiet” | poza diagnostyką; nazwa i uzasadnienie dla właściciela |

## 16. Raport z diagnozy

Raport zawiera: serwer i datę, liczbę pakietów w każdym stanie, pakiety niespójne z `--audit`,
wynik `sudo dpkg -V` podzielony na kategorie skryptu (z pakietami), wyjaśnienie każdego zmienionego
pliku programu, listę pakietów `rc` i `ic` oraz rekomendacje dla właściciela.

## 17. Pytania i odpowiedzi

**Czy `dpkg -V` zastępuje `debsums`?** Tak dla sum MD5 plików z `md5sums` pakietu. `debsums` nie
jest zainstalowany na żadnym z serwerów.

**Dlaczego `dpkg -V` bez roota pokazuje 24 wiersze, a z roota 11?** 13 wierszy to pliki, których
konto nie może odczytać (`/etc/sudoers`, `/boot/vmlinuz-*`, `/var/cache/lighttpd/*`).

**Czy zmieniony plik konfiguracyjny to problem?** Zwykle nie — pliki z `c` administrator zmienia
celowo (`/etc/security/pam_env.conf` zmienia sam właściciel serwera). Problemem jest zmieniony plik
programu bez `c`.

**Czym różni się `rc` od `ic`?** `rc`: pakiet usunięty, konfiguracja została. `ic`: system chce mieć
pakiet zainstalowany, a są tylko pliki konfiguracyjne — niespójność do wyjaśnienia.

**Czy mogę naprawić stan pakietu?** Nie w ramach diagnostyki. Rekomendację przekazujesz właścicielowi.

**Dlaczego `dpkg -S` nie znajduje programu Danaco?** Programy w `/danaco-nexus/danaco-programs`
nie pochodzą z pakietów; `dpkg -S` znajduje dopiero cel dowiązania w `/usr`.

## 18. Dziennik `/var/log/dpkg.log`

Dziennik zapisuje każdą operację dpkg z datą; czyta go każde konto (`-rw-r--r-- root root`).
Poprzedni okres jest w `/var/log/dpkg.log.1`.

| Wpis | Znaczenie |
|---|---|
| `install pakiet:arch <none> wersja` | pierwsza instalacja |
| `upgrade pakiet:arch stara nowa` | aktualizacja |
| `remove`, `purge` | usunięcie, usunięcie z konfiguracją |
| `status half-configured ...` | etap konfiguracji (normalny w trakcie operacji) |
| `status installed ...` | operacja zakończona |
| `trigproc ...` | wyzwalacz pakietu (np. `man-db`, `libc-bin`) |

Przykład z danaco-nexus: `2026-10-09 06:42:13 upgrade libxml2-16:amd64 2.15.2+dfsg-0.1ubuntu0.2
2.15.2+dfsg-0.1ubuntu0.3`. Ostatnie aktualizacje:

```bash
grep -E ' (install|upgrade|remove|purge) ' /var/log/dpkg.log | tail -20
```

Zmieniony plik z `dpkg -V` porównuj z datą ostatniej aktualizacji pakietu w dzienniku i z
`ls -l --time-style=full-iso` pliku: zmiana po aktualizacji wskazuje na ręczną edycję.

## 19. Diagnoza krok po kroku: dwa przykłady

### 19.1. „Program zachowuje się inaczej niż wczoraj”

1. `realpath $(command -v program)` i `dpkg -S` — ustal pakiet.
2. `grep pakiet /var/log/dpkg.log` — czy pakiet był wczoraj aktualizowany (`upgrade`).
3. `dpkg -V pakiet` (z roota) — czy pliki pakietu są nienaruszone.
4. `dpkg -s pakiet` — wersja i pliki konfiguracyjne; zmieniona konfiguracja z `c` w `-V`.
5. Raport: wersja przed i po, zmienione pliki, rekomendacja dla właściciela.

### 19.2. „Czy na serwerze coś podmieniono?”

1. `sudo dpkg -V > weryfikacja.txt` i `ocen-weryfikacje.py --pakiety`.
2. Każdy zmieniony plik programu (bez `c`): pakiet, data modyfikacji, porównanie z dziennikiem dpkg.
3. Pliki w `/usr/bin` i `/usr/sbin` spoza pakietów: `dpkg -S` z kodem 1 dla każdego.
4. Ten sam odczyt na drugim serwerze; zmiana obecna na obu po tej samej instalacji wskazuje na
   instalator producenta, nie na ingerencję.
5. Wynik dla właściciela; żadnych zmian w systemie w ramach diagnozy.

## 20. Porównanie pakietów między serwerami

```bash
dpkg-query -W -f='${Package} ${Version}\n' | sort > "$TMPDIR/nexus.txt"
ssh -o BatchMode=yes danaco-server "dpkg-query -W -f='\${Package} \${Version}\n'" | sort > "$TMPDIR/server.txt"
diff "$TMPDIR/nexus.txt" "$TMPDIR/server.txt" | grep -E '^[<>]' | head -40
```

Różnice wersji tego samego pakietu mówią, który serwer jest za aktualizacjami. Na 09.10.2026 oba
serwery mają ten sam `dpkg` 1.23.7ubuntu1 i `veeam` 13.1.1.4, ale na przykład `alsa-ucm-conf`
ma na danaco-nexus wersję 1.2.15.3-1ubuntu1.5, a na danaco-server 1.2.15.3-1ubuntu1.7.
Lista danaco-nexus liczy 2798 wierszy, danaco-server 1363.

## 21. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| pakiet | archiwum `.deb` z plikami, skryptami i metadanymi |
| plik konfiguracyjny (conffile) | plik z listy `Conffiles`, którego zmiany dpkg zachowuje przy aktualizacji |
| `md5sums` | lista sum MD5 plików pakietu w `/var/lib/dpkg/info/` |
| stan żądany | co administrator chce: `install`, `hold`, `deinstall`, `purge` |
| stan faktyczny | co jest: `installed`, `config-files`, `unpacked`, `half-configured` |
| połączony `/usr` | `/bin`, `/sbin`, `/lib` to dowiązania do katalogów w `/usr` |
| straż pakietów | hooki serwera blokujące nowe instalacje spoza listy dozwolonych |

## 22. Licencja programu

- `dpkg` 1.23.7: GNU General Public License w wersji 2 lub późniejszej (`GPL-2+` dla `Files: *`
  w `/usr/share/doc/dpkg/copyright`; pojedyncze pliki w domenie publicznej). Bez ograniczeń
  komercyjnych przy używaniu programu.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 23. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/stany-i-zapytania.md](references/stany-i-zapytania.md) | gdy czytasz stan pakietu, budujesz zapytanie `dpkg-query` albo szukasz właściciela pliku |
| [references/weryfikacja-plikow.md](references/weryfikacja-plikow.md) | gdy oceniasz wynik `dpkg -V` i porównujesz go z wynikiem serwerów |
| [references/bezpieczenstwo-i-straz-pakietow.md](references/bezpieczenstwo-i-straz-pakietow.md) | gdy zlecenie dotyczy instalacji, usuwania lub naprawy pakietu albo straży pakietów |
| [scripts/ocen-weryfikacje.py](scripts/ocen-weryfikacje.py) | gdy chcesz sklasyfikować wynik `dpkg -V` i ustalić pakiety zmienionych plików |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dpkg` · danaco-id-1216 · plik `SKILL.md`
