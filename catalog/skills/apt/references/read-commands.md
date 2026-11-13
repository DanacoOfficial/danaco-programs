---
skill: apt
danaco-id: danaco-id-1215
program: apt
plik: references/read-commands.md
temat: "Polecenia odczytu apt, apt-get -s, apt-cache, apt-mark i historii apt 3.2: składnia, format wyniku w locale C i po polsku, kody wyjścia"
---

# Polecenia odczytu: apt, apt-get, apt-cache, apt-mark

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebujesz dokładnej składni albo formatu wyniku polecenia odczytu: listy
pakietów, symulacji, polityki wersji, oznaczeń, historii transakcji. Każdy przykład sprawdzono
09.10.2026 na danaco-nexus (apt 3.2.0, Ubuntu 26.04.1) na koncie `danaco-official` bez `sudo`. Żadne z tych
poleceń nie zmienia systemu.

## 1. `apt list`

| Wywołanie | Wynik |
|---|---|
| `apt list --upgradable` | `pakiet/kieszeń nowa architektura [możliwa aktualizacja z: stara]` |
| `apt list --installed` | `pakiet/kieszeń,now wersja architektura [zainstalowany,automatyczny]` |
| `apt list --installed needrestart` | jeden pakiet |
| `apt list --all-versions PAKIET` | wszystkie wersje w źródłach |
| `apt list --manual-installed` | zainstalowane ręcznie |

W locale C napisy brzmią `[upgradable from: ...]`, `[installed,automatic]`. Pierwszy wiersz wyniku to
`Listing...` (`Wypisywanie...`) na stdout — `-qq` go usuwa. Ostrzeżenie o niestabilnym interfejsie
idzie na stderr. Przykład:

```text
alsa-ucm-conf/resolute-updates 1.2.15.3-1ubuntu1.7 all [możliwa aktualizacja z: 1.2.15.3-1ubuntu1.5]
needrestart/resolute,now 3.11-1ubuntu2 all [zainstalowany,automatyczny]
```

Opcje `--upgradable`, `--installed`, `--manual-installed`, `--all-versions` opisuje `apt(8)`; `apt --help`
ich nie wymienia.

## 2. Symulacja: `apt-get -s`

| Wywołanie | Co symuluje |
|---|---|
| `apt-get -s upgrade` | aktualizację bez nowych pakietów i bez usuwania |
| `apt-get -s dist-upgrade` | pełną aktualizację z nowymi zależnościami i usunięciami |
| `apt-get -s install PAKIET` | instalację (tylko rachunek zależności, straż nie jest wywoływana) |
| `apt-get -s remove PAKIET` | usunięcie i pakiety, które pociągnie |
| `apt-get -s autoremove` | sprzątanie zbędnych zależności |

Bez roota wynik zaczyna się od `NOTE: This is only a simulation!` i uwagi, że blokada jest wyłączona,
więc stan może się zmienić w trakcie. Kod wyjścia 0, także gdy nic nie ma do zrobienia. Wiersze
`Inst`, `Conf`, `Remv` opisuje `SKILL.md`, sekcja „Odczyt wiersza symulacji”. Sekcje tekstowe w
locale C:

| Nagłówek | Znaczenie |
|---|---|
| `The following upgrades have been deferred due to phasing:` | odroczone przez stopniowe udostępnianie |
| `The following packages have been kept back:` | wstrzymane: wymagają nowych zależności albo usunięć |
| `The following packages will be upgraded:` | do aktualizacji |
| `The following NEW packages will be installed:` | nowe pakiety |
| `The following packages will be REMOVED:` | do usunięcia |
| `The following packages were automatically installed and are no longer required:` | kandydaci do `autoremove` |

## 3. `apt-cache`

```text
$ LC_ALL=C apt-cache policy openssh-server
openssh-server:
  Installed: 1:10.2p1-2ubuntu3.6
  Candidate: 1:10.2p1-2ubuntu3.7
  Version table:
     1:10.2p1-2ubuntu3.7 500 (phased 20%)
        500 http://nova.clouds.archive.ubuntu.com/ubuntu resolute-updates/main amd64 Packages
```

| Wywołanie | Wynik |
|---|---|
| `apt-cache policy PAKIET` | zainstalowana, kandydat, wersje z priorytetami i phasing |
| `apt-cache policy` | lista źródeł z priorytetami i polami `release` (`a=resolute-security`) |
| `apt-cache madison PAKIET` | `pakiet \| wersja \| źródło` dla każdej wersji |
| `apt-cache show PAKIET` | pełne pola pakietu (opis, zależności, rozmiar, `SHA256`) |
| `apt-cache depends PAKIET` | zależności |
| `apt-cache rdepends --installed PAKIET` | zainstalowane pakiety zależne od pakietu |
| `apt-cache search WZORZEC` | szukanie w nazwach i opisach |

`apt-cache madison openssh-server` pokazał trzy wiersze: 3.7 z `resolute-updates`, 3.6 z
`resolute-security` (zainstalowana) i 3 z `resolute`. Gdy kandydat ma `phased`, zwykle zainstalowana jest
ostatnia wersja z `-security`.

## 4. `apt-mark`

| Wywołanie | Wynik na danaco-nexus |
|---|---|
| `apt-mark showhold` | pusto (brak wstrzymanych) |
| `apt-mark showmanual \| wc -l` | 580 |
| `apt-mark showauto \| wc -l` | 2215 |

Zmiany oznaczeń (`hold`, `unhold`, `manual`, `auto`) wymagają roota i zmieniają zachowanie aktualizacji
— tylko na polecenie właściciela.

## 5. Historia: `apt history-list` i `apt history-info`

Polecenia nowe w apt 3.x. Czytają `history.log` i pliki po rotacji, działają bez roota.

```text
$ LC_ALL=C apt history-list 2>/dev/null | head -n 3
ID   Command line             Date and Time          Action    Changes
0    apt-get install --no-... 2026-09-28  03:18:30   Install   7
```

Kolumna polecenia jest skracana; pełne polecenie i listę zmian daje `apt history-info ID`:

```text
Transaction ID: 125
Start time: 2026-10-09  06:42:15
Command line: /usr/bin/unattended-upgrade
Packages changed:
    Upgrade libbluetooth-dev:amd64 (5.85-4ubuntu0.2 -> 5.85-4ubuntu0.3)
```

Polecenia `history-undo`, `history-redo`, `history-rollback` zmieniają system — nie używać.
Plik źródłowy `/var/log/apt/history.log` ma bloki `Start-Date`, `Commandline`, `Requested-By`,
`Install`/`Upgrade`/`Remove`, `End-Date`; skrypt `historia-pakietu.sh` wyszukuje w nich jeden pakiet.

## 6. `apt why` i `apt why-not`

```text
$ LC_ALL=C apt why needrestart
needrestart:amd64 is selected for install because:
1. ubuntu-server:amd64 is selected for install
2. ubuntu-server:amd64 Recommends needrestart
```

`why-not PAKIET` wyjaśnia, dlaczego pakiet nie jest wybrany; dla niezainstalowanego pakietu bez
zależności od innych wynik brzmi `sl:amd64 is undecided`.

## 7. Kody wyjścia

| Sytuacja | Kod |
|---|---|
| odczyt udany, także pusty wynik | 0 |
| operacja wymagająca blokady bez roota (`update`, `check`, prawdziwa instalacja) | 100 |
| nieznany pakiet w `apt-cache policy` | 0 i pusty wynik |
| nieznany pakiet w `apt-get -s install` | 100 (`E: Unable to locate package`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `apt` · danaco-id-1215 · plik `references/read-commands.md`
