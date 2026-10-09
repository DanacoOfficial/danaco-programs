---
name: apt
description: "apt 3.2.0 (Ubuntu 26.04) w trybie diagnostyki serwera: lista aktualizacji do zainstalowania (apt list --upgradable), symulacja bez zmian (apt-get -s upgrade) z rozpoznaniem poprawek bezpieczeństwa, pakietów odroczonych (phasing) i wstrzymanych, wersje i źródła (apt-cache policy, madison), wstrzymane pakiety (apt-mark showhold), historia zmian (apt history-list, /var/log/apt/history.log), powód instalacji (apt why). Wszystko to działa bez sudo; apt update i apt-get check bez roota kończą się kodem 100. Nowe instalacje blokuje straż pakietów (/etc/danaco/pakiety-dozwolone) — skill opisuje ją i nie instaluje. Sięgaj po ten skill przy zleceniach: jakie aktualizacje czekają, czy są poprawki bezpieczeństwa, kiedy zaktualizowano pakiet, dlaczego pakiet się nie aktualizuje, wersja pakietu na danaco-nexus i danaco-server."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program apt: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie apt (apt-get, apt-cache, apt-mark w /usr/bin), odczyt bez sudo; danaco-server: /usr/bin/apt 3.2.0 przez ssh danaco-server; na obu serwerach nowe instalacje blokuje straż pakietów"
metadata:
  danaco-id: danaco-id-1215
  program: apt
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.2.0"
---

# apt — stan pakietów i aktualizacji (tylko odczyt)

`apt` to menedżer pakietów Debiana i Ubuntu. W tym skillu służy wyłącznie do diagnozy: co jest
zainstalowane, jakie aktualizacje czekają, które z nich to poprawki bezpieczeństwa, dlaczego pakiet się
nie aktualizuje, kiedy i przez kogo został zmieniony. Rodzina poleceń: `apt` (dla człowieka),
`apt-get` i `apt-cache` (stabilny format do skryptów), `apt-mark` (oznaczenia pakietów).

Najważniejsza wiedza:

- Odczyt działa bez `sudo`: `apt list --upgradable`, `apt-get -s upgrade`, `apt-cache policy`,
  `apt-mark showhold`, `apt history-list`, `/var/log/apt/history.log`. Bez roota nie działają
  `apt update` i `apt-get check` (kod 100, `Could not open lock file`).
- **Nowych pakietów nie instalujesz.** Straż pakietów (`/etc/apt/apt.conf.d/05danaco-straz-pakietow`,
  `/etc/dpkg/dpkg.cfg.d/danaco-straz-pakietow`) odrzuca każdą nową instalację spoza
  `/etc/danaco/pakiety-dozwolone`. Pakiet zatwierdza wyłącznie właściciel w swoim terminalu:
  `sudo danaco-zatwierdz-pakiet <pakiet>`. Asystent przekazuje mu nazwę i uzasadnienie.
- Aktualizacje instaluje nocą `unattended-upgrades`; ręczna aktualizacja i usuwanie pakietów to zmiana
  systemu, wykonywana tylko na polecenie właściciela.

Ten plik jest rdzeniem paczki. Szczegóły w plikach z sekcji „Pliki paczki”.

## 1. Do czego służy `apt` w diagnostyce

- Jakie aktualizacje czekają: `apt list --upgradable`.
- Co zrobiłaby aktualizacja (bez zmian): `apt-get -s upgrade`.
- Czy są poprawki bezpieczeństwa: pochodzenie `-security` w symulacji.
- Dlaczego pakiet się nie aktualizuje: `apt-cache policy` (phasing, pinning, wstrzymanie).
- Kiedy i kto zmienił pakiet: `apt history-list`, `apt history-info`, `history.log`.
- Dlaczego pakiet jest zainstalowany: `apt why`.

## 2. Kiedy inny program zamiast `apt`

| Pytanie | Program | Dlaczego |
|---|---|---|
| czy po aktualizacji trzeba restartować usługi | `needrestart` | `apt` nie wie, co działa w pamięci |
| do jakiego pakietu należy plik | `dpkg -S /ścieżka` | baza dpkg |
| czy pliki pakietu są nienaruszone | `dpkg -V pakiet` | sumy kontrolne plików |
| lista plików pakietu | `dpkg -L pakiet` | baza dpkg |
| programy Danaco (nie systemowe) | `/danaco-nexus/danaco-programs`, serwer MCP `danaco-programy` | programy dla agentów nie są pakietami systemu |
| błędy aktualizacji w dzienniku | `journalctl -u unattended-upgrades`, `/var/log/unattended-upgrades/` (root) | szczegóły przebiegu |

## 3. Instalacja i ścieżki

| Rzecz | danaco-nexus | danaco-server |
|---|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/apt` (dowiązanie do `/usr/bin/apt`) | `/usr/bin/apt` |
| wersja | apt 3.2.0 (amd64) | apt 3.2.0 (amd64) |
| `apt-get`, `apt-cache`, `apt-mark` | `/usr/bin/` (bez dowiązań w `bin/` katalogu programów) | `/usr/bin/` |
| system | Ubuntu 26.04.1 LTS (`resolute`) | Ubuntu 26.04.1 LTS |
| źródła | `nova.clouds.archive.ubuntu.com` (`resolute`, `-updates`), `security.ubuntu.com` (`-security`) | jak obok |
| historia | `/var/log/apt/history.log` (czytelny dla wszystkich), `term.log` (grupa `adm`) | jak obok |
| straż pakietów | tak; odmowy w `journalctl -t danaco-straz-pakietow` | tak (`05danaco-straz-pakietow`) |
| automatyczne aktualizacje | `APT::Periodic::Unattended-Upgrade "1"` | tak |

## 4. Uprawnienia: co działa bez sudo (zmierzone 09.10.2026)

| Wywołanie (konto admin) | Wynik |
|---|---|
| `apt list --upgradable` | lista, kod 0; na stderr `WARNING: apt does not have a stable CLI interface` |
| `apt-get -s upgrade` | symulacja, kod 0, z uwagą `NOTE: This is only a simulation!` |
| `apt-cache policy PAKIET` | wersje i źródła, kod 0 |
| `apt-mark showhold` | lista wstrzymanych (pusta), kod 0 |
| `apt history-list`, `apt history-info N` | historia transakcji, kod 0 |
| `apt why PAKIET` | łańcuch zależności, kod 0 |
| `apt update` | `Błąd: Nie udało się zablokować katalogu /var/lib/apt/lists/`, kod 100 |
| `apt-get check` | `E: Could not open lock file /var/lib/dpkg/lock-frontend`, kod 100 |
| `ls /var/log/unattended-upgrades/` | `Permission denied` |

Lista aktualizacji jest tak świeża jak ostatnie `apt update`; na danaco-nexus odświeża ją automat
(`/var/lib/apt/periodic/update-success-stamp`, 09.10.2026 06:19 UTC). Szczegóły:
`references/uprawnienia-i-straz-pakietow.md`.

## 5. Najważniejsze polecenia

| Polecenie | Znaczenie |
|---|---|
| `apt list --upgradable` | pakiety z nowszą wersją kandydującą |
| `apt list --installed` | zainstalowane (z oznaczeniem `automatic`) |
| `apt-get -s upgrade` | symulacja aktualizacji bez instalowania nowych pakietów |
| `apt-get -s dist-upgrade` | symulacja z instalacją i usuwaniem zależności |
| `apt-cache policy PAKIET` | zainstalowana, kandydująca, tabela wersji z priorytetami |
| `apt-cache madison PAKIET` | wszystkie wersje w źródłach w jednym wierszu każda |
| `apt show PAKIET` | opis, wersja, źródło, rozmiar |
| `apt-mark showhold`, `showmanual`, `showauto` | wstrzymane, ręcznie i automatycznie zainstalowane |
| `apt history-list`, `apt history-info N` | historia transakcji (apt 3.2) |
| `apt why PAKIET`, `apt why-not PAKIET` | dlaczego pakiet jest albo nie jest wybrany |
| `apt-cache rdepends --installed PAKIET` | które zainstalowane pakiety od niego zależą |

Pełne opisy, formaty i przykłady wyników: `references/polecenia-odczytu.md`.

## 6. Szybki start

```bash
apt -qq list --upgradable 2>/dev/null  # opcja-spoza-pomocy: --upgradable — apt(8), podpolecenie list
LC_ALL=C apt-get -s upgrade | bash $SKILL_DIR/scripts/podsumuj-symulacje.sh
LC_ALL=C apt-cache policy openssh-server
apt history-list 2>/dev/null | tail -n 5
```

Pierwsze polecenie daje listę, drugie podsumowanie (liczby, bezpieczeństwo, odroczone, wstrzymane),
trzecie wyjaśnia stan jednego pakietu, czwarte ostatnie transakcje. Na danaco-server to samo przez SSH:

```bash
ssh -o BatchMode=yes danaco-server 'LC_ALL=C apt-get -s upgrade' | bash $SKILL_DIR/scripts/podsumuj-symulacje.sh
```

## 7. Przepisy sprawdzalne

Przepisy działają bez `sudo` i niczego nie zmieniają. Do odczytu przez skrypty ustawiają `LC_ALL=C`,
bo komunikaty `apt` są tłumaczone. Zmienna `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja

```bash przepis
# opcja-spoza-pomocy: --version — apt(8), wypisuje wersję i architekturę
apt --version
# oczekiwane: apt 3.2.0
```

### Przepis 2: lista aktualizacji bez roota

```bash przepis
# opcja-spoza-pomocy: --upgradable — apt(8), podpolecenie list
LC_ALL=C apt -qq list --upgradable 2>/dev/null > lista.txt
echo "kod=$? aktualizacji: $(wc -l < lista.txt)"
# oczekiwane: kod=0
```

### Przepis 3: symulacja aktualizacji i podsumowanie

```bash przepis
LC_ALL=C apt-get -s upgrade | bash $SKILL_DIR/scripts/podsumuj-symulacje.sh
# oczekiwane: poprawki bezpieczeństwa:
# oczekiwane: odroczone (phasing):
```

### Przepis 4: wersje i źródła pakietu

```bash przepis
LC_ALL=C apt-cache policy apt | sed -n 1,3p
# oczekiwane: Installed: 3.2.0
```

### Przepis 5: wstrzymane pakiety

```bash przepis
apt-mark showhold > wstrzymane.txt
echo "wstrzymanych: $(wc -l < wstrzymane.txt)"
# oczekiwane: wstrzymanych:
```

### Przepis 6: historia pakietu z pliku logu

Skrypt czyta katalog z plikami `history.log`; tu przykładowy log z dwiema transakcjami.

```bash przepis
mkdir logi
printf 'Start-Date: 2026-10-09  06:42:13\nCommandline: /usr/bin/unattended-upgrade\nUpgrade: libxml2-16:amd64 (2.15.2+dfsg-0.1ubuntu0.2, 2.15.2+dfsg-0.1ubuntu0.3), libxml2-dev:amd64 (2.15.2+dfsg-0.1ubuntu0.2, 2.15.2+dfsg-0.1ubuntu0.3)\nEnd-Date: 2026-10-09  06:42:14\n\n' > logi/history.log
bash $SKILL_DIR/scripts/historia-pakietu.sh libxml2-16 logi
# oczekiwane: 2026-10-09 06:42:13  Upgrade  2.15.2+dfsg-0.1ubuntu0.2, 2.15.2+dfsg-0.1ubuntu0.3  [/usr/bin/unattended-upgrade]
```

### Przepis 7: historia transakcji apt 3.2

```bash przepis
LC_ALL=C apt history-list 2>/dev/null | sed -n 1p
# oczekiwane: Command line
```

### Przepis 8: operacje wymagające blokady kończą się kodem 100

```bash przepis
LC_ALL=C apt-get check > wynik.txt 2>&1 || echo "kod=$?"
grep -m1 'lock' wynik.txt
# oczekiwane: kod=100
# oczekiwane: Could not open lock file
```

### Przepis 9: symulacja nowej instalacji nie dotyka systemu

Symulacja tylko liczy zależności; straż pakietów działa dopiero przy prawdziwej instalacji.

```bash przepis
LC_ALL=C apt-get -s install sl | grep '^Inst' | bash $SKILL_DIR/scripts/podsumuj-symulacje.sh
# oczekiwane: nowe pakiety: 1
```

### Przepis 10: dlaczego pakiet jest zainstalowany

```bash przepis
LC_ALL=C apt why needrestart 2>/dev/null
# oczekiwane: needrestart:amd64 is selected for install because:
```

### Przepis 11: liczba zainstalowanych pakietów

```bash przepis
# opcja-spoza-pomocy: --installed — apt(8), podpolecenie list
echo "zainstalowanych: $(LC_ALL=C apt list --installed 2>/dev/null | grep -c '\[installed')"
# oczekiwane: zainstalowanych:
```

### Przepis 12: lista wzorców dozwolonych przez straż pakietów

```bash przepis
grep -v '^#' /etc/danaco/pakiety-dozwolone | grep . | sed 's/ *#.*//' | sort
# oczekiwane: linux-*
```

### Przepis 13: wszystkie wersje pakietu w źródłach

Jeden wiersz na wersję i źródło; ta sama wersja może być w kilku kieszeniach.

```bash przepis
apt-cache madison apt
# oczekiwane: apt |      3.2.0 |
```

### Przepisy wymagające roota albo zmieniające system

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); odświeża listy pakietów z sieci
sudo apt-get update -q
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); dziennik straży pakietów jest w dzienniku systemowym
sudo journalctl -q -t danaco-straz-pakietow -n 20 -o short-iso --no-pager
```

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server
ssh -o BatchMode=yes danaco-server 'LC_ALL=C apt-get -s upgrade' | bash $SKILL_DIR/scripts/podsumuj-symulacje.sh
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); dziennik przebiegów automatycznych aktualizacji
sudo tail -n 50 /var/log/unattended-upgrades/unattended-upgrades.log
```

## 8. Poprawki bezpieczeństwa

Ubuntu publikuje poprawki w kieszeni `resolute-security` (serwer `security.ubuntu.com`) i kopiuje je do
`resolute-updates`. W symulacji pakiet z poprawką ma w nawiasie źródło z `-security`, np.
`Inst openssl [3.5.0-1] (3.5.0-1ubuntu0.1 Ubuntu:26.04/resolute-updates, Ubuntu:26.04/resolute-security [amd64])`.
Skrypt `podsumuj-symulacje.sh` liczy takie wiersze w polu „poprawki bezpieczeństwa”.

Szybki licznik Ubuntu: `/usr/lib/update-notifier/apt-check` wypisuje na stderr `wszystkie;bezpieczeństwa`
(09.10.2026 na danaco-nexus `8;0`, na danaco-server `0;0`), a z `--human-readable` — zdania po polsku.
Poprawki bezpieczeństwa instaluje nocą `unattended-upgrades`, więc zwykle lista bezpieczeństwa jest
pusta; niepusta po 06:42 UTC znaczy, że automat się nie powiódł albo poprawka jest odroczona.

## 9. Odczyt wiersza symulacji

```text
Inst alsa-ucm-conf [1.2.15.3-1ubuntu1.5] (1.2.15.3-1ubuntu1.7 Ubuntu:26.04/resolute-updates [all])
Conf alsa-ucm-conf (1.2.15.3-1ubuntu1.7 Ubuntu:26.04/resolute-updates [all])
Inst sl (5.02-1build1 Ubuntu:26.04/resolute [amd64])
```

| Element | Znaczenie |
|---|---|
| `Inst` | rozpakowanie pakietu (aktualizacja albo nowa instalacja) |
| `Conf` | konfiguracja pakietu po rozpakowaniu |
| `Remv` | usunięcie pakietu |
| `[1.2.15.3-1ubuntu1.5]` | wersja zainstalowana; brak nawiasu kwadratowego to nowy pakiet |
| `(1.2.15.3-1ubuntu1.7 ...)` | wersja docelowa i źródło (`wydanie/kieszeń`) |
| `[all]`, `[amd64]` | architektura |

Podsumowanie na końcu (`8 upgraded, 0 newly installed, 0 to remove and 8 not upgraded.`) liczy
pakiety; „not upgraded” obejmuje odroczone i wstrzymane.

## 10. Priorytety źródeł i pinning

`apt-cache policy` pokazuje przy każdej wersji priorytet: `500` dla zwykłych źródeł, `100` dla
`/var/lib/dpkg/status` (wersja zainstalowana), `***` przy wersji zainstalowanej. Kandydatem jest wersja z
najwyższym priorytetem, a przy równym — najnowsza. Pliki `/etc/apt/preferences.d/` zmieniają priorytety;
na danaco-nexus są tam `ubuntu-pro-esm-apps` i `ubuntu-pro-esm-infra` (priorytet 510 dla źródeł Ubuntu
Pro), które bez włączonego Ubuntu Pro nic nie zmieniają. Dopisek `(phased 20%)` przy wersji oznacza
stopniowe udostępnianie.

## 11. Pułapki

1. **`apt` w skryptach ostrzega o niestabilnym interfejsie** (`WARNING: apt does not have a stable CLI
   interface`) na stderr. Do skryptów `apt-get`, `apt-cache`, `apt-mark`, a stderr `apt` kieruj do
   `/dev/null`.
2. **Komunikaty są po polsku.** `możliwa aktualizacja z:`, `Zainstalowana:`, `[zainstalowany,automatyczny]`.
   Przy parsowaniu zawsze `LC_ALL=C`.
3. **`apt list` wypisuje wiersz `Wypisywanie...` (`Listing...`) na stdout.** `wc -l` liczy go jako pakiet;
   dodaj `-qq`.
4. **Phasing.** Ubuntu udostępnia część aktualizacji stopniowo (`phased 20%` w `apt-cache policy`).
   Takie pakiety są na liście `--upgradable`, ale `upgrade` ich nie instaluje (`deferred due to
   phasing`). To nie błąd; 09.10.2026 dotyczyło to m.in. `openssh-server`.
5. **`upgrade` a `dist-upgrade`.** `upgrade` nie instaluje nowych zależności ani nie usuwa pakietów;
   pakiety, które tego wymagają, są „wstrzymane” (`kept back`) — typowo nowe jądro.
6. **Lista nieświeża.** Bez `apt update` wynik opisuje stan z ostatniego odświeżenia; sprawdź
   `update-success-stamp`.
7. **Bez roota `apt update` się nie uda**, ale zostawia ostrzeżenia o `/var/cache/apt/*.bin`; nie
   uruchamiaj go bez `sudo`.
8. **Nowa instalacja jest blokowana.** `apt install` pakietu spoza listy kończy się odmową straży; nie
   próbuj, nie obchodź, przekaż właścicielowi.
9. **`apt-mark showhold` pusta nie znaczy „nic nie blokuje”.** Pakiet mogą zatrzymać też pinning
   (`/etc/apt/preferences.d/`) i phasing — sprawdź `apt-cache policy`.
10. **Historia po rotacji jest w `history.log.N.gz`.** `apt history-list` czyta je sama; `grep` po
    samym `history.log` widzi tylko bieżący miesiąc.

## 12. Wzorce użycia

| Chcę | Zapis |
|---|---|
| liczba aktualizacji | `apt -qq list --upgradable 2>/dev/null \| wc -l` |
| podsumowanie z bezpieczeństwem | `LC_ALL=C apt-get -s upgrade \| bash $SKILL_DIR/scripts/podsumuj-symulacje.sh` |
| szybki licznik Ubuntu | `/usr/lib/update-notifier/apt-check` |
| stan jednego pakietu | `LC_ALL=C apt-cache policy PAKIET` |
| wszystkie wersje w źródłach | `apt-cache madison PAKIET` |
| kiedy zmieniono pakiet | `bash $SKILL_DIR/scripts/historia-pakietu.sh PAKIET` |
| ostatnie transakcje | `apt history-list 2>/dev/null \| tail -n 10` |
| szczegóły transakcji | `apt history-info NUMER 2>/dev/null` |
| wstrzymane | `apt-mark showhold` |
| dlaczego zainstalowany | `apt why PAKIET 2>/dev/null` |
| odmowy straży | `sudo journalctl -q -t danaco-straz-pakietow -n 20` |
| drugi serwer | `ssh -o BatchMode=yes danaco-server 'LC_ALL=C apt-get -s upgrade'` |

## 13. Stan zmierzony 09.10.2026

| Rzecz | danaco-nexus | danaco-server |
|---|---|---|
| `apt list --upgradable` | 16 pakietów | 7 pakietów |
| `apt-check` (wszystkie;bezpieczeństwa) | `8;0` | `0;0` |
| symulacja `upgrade` | 8 do aktualizacji, 8 odroczonych (phasing) | nie liczono |
| wstrzymane (`apt-mark showhold`) | brak | nie sprawdzano |
| ostatnia transakcja | 06:42 UTC, `unattended-upgrade` (`libbluetooth3`) | nie sprawdzano |
| zainstalowanych pakietów | 2795 | nie liczono |

Różnica między 16 na liście a 8 w `apt-check` to pakiety odroczone przez phasing — `apt-check` liczy
tylko te, które `upgrade` naprawdę zainstaluje.

## 14. Weryfikacja wyniku

1. Wiek listy pakietów sprawdzony (`ls -l --time-style=long-iso /var/lib/apt/periodic/update-success-stamp`).
2. Liczby z `LC_ALL=C` i bez wiersza `Listing...`.
3. Poprawki bezpieczeństwa rozpoznane po źródle `-security`, nie po nazwie pakietu.
4. Pakiety odroczone i wstrzymane opisane osobno, z przyczyną z `apt-cache policy`.
5. Dla obu serwerów te same polecenia.
6. Żadne polecenie nie zmieniło systemu (tylko `-s`, `list`, `policy`, `history`).

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Jakie aktualizacje czekają?” | symulacja ze skryptem; lista z wersjami |
| „Czy są poprawki bezpieczeństwa?” | pole „poprawki bezpieczeństwa”, `apt-check` |
| „Dlaczego X się nie aktualizuje?” | `apt-cache policy X`: phasing, pinning, wstrzymanie; `apt-mark showhold` |
| „Kiedy zaktualizowano X?” | `historia-pakietu.sh X`, `apt history-info` |
| „Zainstaluj X” | nie instaluj; przekaż właścicielowi nazwę i uzasadnienie (`sudo danaco-zatwierdz-pakiet X`) |
| „Zaktualizuj serwer” | przedstaw symulację i skutki; aktualizacja tylko na polecenie właściciela |

Scenariusze krok po kroku: `references/scenariusze-diagnostyczne.md`.

## 16. Polecenia zmieniające system (tylko ilustracja)

```bash
sudo apt-get update
sudo apt-get upgrade
sudo apt-mark hold PAKIET
```

Pierwsze odświeża listy, drugie aktualizuje, trzecie wstrzymuje pakiet. Wszystkie wykonuje się na
polecenie właściciela. Po aktualizacji hak `needrestart` restartuje część usług automatycznie.

## 17. Raport z użycia

Raport zawiera: serwer, wiek list pakietów, liczbę aktualizacji, poprawki bezpieczeństwa z nazwami i
wersjami, pakiety odroczone i wstrzymane z przyczyną, ostatnie transakcje i rekomendację (czekać na
automat, aktualizować w oknie serwisowym, zatwierdzić pakiet). Gdy zlecenie dotyczy instalacji,
raport podaje nazwę pakietu, uzasadnienie i polecenie zatwierdzenia dla właściciela.

## 18. Czego nie robić

- Nie instaluj, nie usuwaj i nie aktualizuj pakietów z własnej inicjatywy.
- Nie obchodź straży pakietów (`dpkg -i`, `--force-*`, edycja listy, pobieranie `.deb`).
- Nie zmieniaj źródeł (`/etc/apt/sources.list.d/`) ani pinningu.
- Nie parsuj tłumaczonego wyjścia; zawsze `LC_ALL=C`.
- Nie uruchamiaj `apt update` bez `sudo`.

## 19. Kolejność działań

1. Ustal serwery i pytanie (lista, bezpieczeństwo, konkretny pakiet, historia).
2. Sprawdź wiek list pakietów.
3. Symulacja ze skryptem na każdym serwerze.
4. Dla pakietów nietypowych (odroczone, wstrzymane) `apt-cache policy`.
5. Historia: `apt history-list`, `historia-pakietu.sh`, dziennik `unattended-upgrades` (z `sudo`).
6. Po aktualizacjach: `needrestart` (osobny skill).
7. Raport bez zmian w systemie.

## 20. Pytania i odpowiedzi

**Czy mogę zainstalować brakujący program do diagnozy?** Nie przez `apt`. Programy dla agentów są w
`/danaco-nexus/danaco-programs` (serwer MCP `danaco-programy`); pakiet systemowy zatwierdza właściciel
(`sudo danaco-zatwierdz-pakiet`).

**Dlaczego `openssh-server` jest na liście, a nocny automat go nie zaktualizował?** Wersja kandydująca
ma `phased 20%`; serwer nie wylosował się jeszcze do tej fazy. Automat dołączy go, gdy faza obejmie
serwer.

**Gdzie widać, co zrobił automat?** `apt history-list` (wiersz polecenia `/usr/bin/unattended-upgrade`) i
`sudo tail /var/log/unattended-upgrades/unattended-upgrades.log` (09.10.2026 06:42:
`Packages that will be upgraded: libbluetooth-dev libbluetooth3 libxml2-16 libxml2-dev`).

**Czym różni się `apt` od `apt-get`?** Ta sama biblioteka; `apt` ma czytelniejszy wynik dla człowieka i
nowe polecenia (`history-list`, `why`), `apt-get` i `apt-cache` mają stabilny format do skryptów.

## 21. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| kieszeń (pocket) | część archiwum: `resolute`, `resolute-updates`, `resolute-security` |
| kandydat | wersja, którą zainstalowałoby `apt install` albo `upgrade` |
| phasing | stopniowe udostępnianie aktualizacji części serwerów |
| kept back | pakiet wstrzymany przez `upgrade`, bo wymaga nowych zależności albo usunięć |
| hold | ręczne wstrzymanie pakietu (`apt-mark hold`) |
| straż pakietów | mechanizm Danaco blokujący nowe instalacje spoza listy dozwolonych |

## 22. Licencja programu

- `apt`: według `/usr/share/doc/apt/copyright` licencja `Files: *` to GPL-2+ (GPL-2.0-or-later);
  pojedyncze pliki źródłowe mają licencje dodatkowe (Expat, BSD-3-clause).
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 23. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/polecenia-odczytu.md](references/polecenia-odczytu.md) | gdy potrzebujesz formatu wyniku i opcji poleceń `apt list`, `apt-get -s`, `apt-cache`, `apt-mark`, historii |
| [references/uprawnienia-i-straz-pakietow.md](references/uprawnienia-i-straz-pakietow.md) | gdy polecenie kończy się kodem 100, zlecenie dotyczy instalacji albo sprawdzasz straż pakietów |
| [references/scenariusze-diagnostyczne.md](references/scenariusze-diagnostyczne.md) | gdy prowadzisz przegląd aktualizacji, bezpieczeństwa albo historii krok po kroku na obu serwerach |
| [scripts/podsumuj-symulacje.sh](scripts/podsumuj-symulacje.sh) | gdy chcesz liczby, poprawki bezpieczeństwa i odroczone pakiety z `apt-get -s upgrade` |
| [scripts/historia-pakietu.sh](scripts/historia-pakietu.sh) | gdy pytanie brzmi, kiedy pakiet zainstalowano, zaktualizowano albo usunięto |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `apt` · danaco-id-1215 · plik `SKILL.md`
