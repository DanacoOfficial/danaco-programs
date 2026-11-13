---
skill: dpkg
danaco-id: danaco-id-1216
program: dpkg
plik: references/stany-i-zapytania.md
temat: "Stany pakietów w bazie dpkg, zapytania dpkg-query z formatem własnym, wyszukiwanie właściciela pliku i listy plików pakietu"
---

# Stany pakietów i zapytania do bazy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy czytasz kolumnę stanu w `dpkg -l`, budujesz zapytanie `dpkg-query` do
raportu albo skryptu, szukasz pakietu, do którego należy plik, albo listy plików pakietu. Przykłady
sprawdzono na danaco-nexus 09.10.2026.

## 1. Trzy litery stanu

Nagłówek `dpkg -l` (z `LC_ALL=C`):

```text
+-- Desired=Unknown/Install/Remove/Purge/Hold
|+- Status=Not/Inst/Conf-files/Unpacked/halF-conf/Half-inst/trig-aWait/Trig-pend
||+ Err?=(none)/Reinst-required (Status,Err: uppercase=bad)
```

| Pozycja | Litera | Znaczenie |
|---|---|---|
| 1 (stan żądany) | `u` | nieznany |
| | `i` | do zainstalowania |
| | `r` | do usunięcia (konfiguracja zostaje) |
| | `p` | do usunięcia z konfiguracją |
| | `h` | wstrzymany (hold) |
| 2 (stan faktyczny) | `n` | niezainstalowany |
| | `i` | zainstalowany |
| | `c` | tylko pliki konfiguracyjne |
| | `U` | rozpakowany, nieskonfigurowany |
| | `F` | konfiguracja przerwana błędem |
| | `H` | instalacja przerwana w połowie |
| | `W` | czeka na wyzwalacz innego pakietu |
| | `t` | wyzwalacz oczekuje |
| 3 (błąd) | spacja | brak |
| | `R` | wymaga ponownej instalacji |

Wielkie litery na pozycji 2 i 3 oznaczają problem. Na danaco-nexus są tylko `ii` (2795) i `rc` (3);
na danaco-kvm-gra2 `ii` (1362) i jeden `ic`.

## 2. Pola `dpkg-query -W -f`

| Pole | Przykład | Uwagi |
|---|---|---|
| `${Package}` | `smartmontools` | nazwa |
| `${binary:Package}` | `libvtk9.5:amd64` | nazwa z architekturą, gdy potrzebna |
| `${Version}` | `7.5-2` | wersja |
| `${Architecture}` | `amd64` | |
| `${Status}` | `install ok installed` | trzy słowa: żądany, błąd, faktyczny |
| `${db:Status-Abbrev}` | `ii ` | skrót jak w `dpkg -l` (z końcową spacją) |
| `${Installed-Size}` | `282451` | w KiB |
| `${Maintainer}` | `Ubuntu Developers <...>` | opiekun |
| `${Conffiles}` | lista z sumami | pliki konfiguracyjne |
| `${binary:Summary}` | jednowierszowy opis | |

Przykłady:

```bash
dpkg-query -W -f='${binary:Package}\t${Installed-Size}\n' | sort -k2 -n -r | head -5
dpkg-query -W -f='${db:Status-Abbrev} ${Package}\n' | grep -v '^ii '
dpkg-query -W -f='${Version}\n' veeam
```

Największe pakiety na danaco-nexus: `libvtk9.5:amd64` (282 451 KiB), `openjdk-25-jre-headless:amd64`
(239 483 KiB), `libqt6webenginecore6:amd64` (202 646 KiB).

## 3. `dpkg -s`: pełny rekord pakietu

`LC_ALL=C dpkg -s veeam` (fragment):

```text
Package: veeam
Status: install ok installed
Version: 13.1.1.4
Depends: libfuse2, ..., veeamsnap (= 13.1.1.4) | blksnap (= 13.1.1.4), libmagic1, veeam-libs (= 13.1.1.4)
Conffiles:
 /etc/veeam/veeam.ini 37fd7a0170fbe89c531b101a242bee11
```

Sekcja `Conffiles` podaje sumę MD5 pliku konfiguracyjnego z chwili instalacji. Inna suma bieżąca
oznacza wiersz `??5?????? c /etc/veeam/veeam.ini` w `dpkg -V`.

## 4. Właściciel pliku: `dpkg -S`

| Wywołanie | Wynik |
|---|---|
| `dpkg -S /usr/sbin/smartctl` | `smartmontools: /usr/sbin/smartctl` |
| `dpkg -S /usr/bin/veeamconfig` | `veeam-libs: /usr/bin/veeamconfig` (nie pakiet `veeam`) |
| `dpkg -S /bin/ls` | `no path found matching pattern /bin/ls`, kod 1 |
| `dpkg -S /usr/bin/ls` | `coreutils-from-uutils: /usr/bin/ls` |
| `dpkg -S /danaco-nexus/danaco-programs/bin/dpkg` | brak, kod 1 (dowiązanie Danaco, nie plik pakietu) |
| `dpkg -S smartctl` | wszystkie ścieżki zawierające `smartctl` (wzorzec) |

Dla dowiązań i ścieżek przez `/bin` najpierw `realpath`, potem `dpkg -S`. Program spoza pakietów
daje kod 1 — to też informacja diagnostyczna (plik dodany ręcznie).

## 5. Lista plików: `dpkg -L`

`dpkg -L nvme-cli` wypisuje katalogi i pliki pakietu, w tym `/etc/nvme/discovery.conf` i
`/usr/sbin/nvme`. Lista pochodzi z `/var/lib/dpkg/info/nvme-cli.list`; sumy plików z
`nvme-cli.md5sums`, pliki konfiguracyjne z `nvme-cli.conffiles`. Pliki tworzone przez skrypty
pakietu po instalacji (np. `/etc/nvme/hostnqn`) nie są na liście.

## 6. Kody wyjścia

| Polecenie | Kod 0 | Kod 1 |
|---|---|---|
| `dpkg -l wzorzec` | znaleziono | `no packages found matching ...` |
| `dpkg -S ścieżka` | znaleziono | brak pakietu |
| `dpkg -s pakiet` | pakiet znany | brak pakietu |
| `dpkg --compare-versions A op B` | relacja prawdziwa | relacja fałszywa |
| `dpkg -V` | zawsze, gdy baza czytelna | — |
| `dpkg -i` bez roota | — | kod 2: `requested operation requires superuser privilege` |

## 7. Lokalizacja

Przy `LANG=pl_PL.UTF-8` nagłówek `dpkg -l` ma `Nazwa`, `Wersja`, `Architektura`, `Opis`, a brak
wersji to `<brak>`; komunikaty `dpkg-query` są po polsku (`nie znaleziono ścieżki pasującej do
wzorca`). W skryptach i przepisach używaj `LC_ALL=C` albo formatu własnego `dpkg-query`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dpkg` · danaco-id-1216 · plik `references/stany-i-zapytania.md`
