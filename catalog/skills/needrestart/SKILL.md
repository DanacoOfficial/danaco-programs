---
name: needrestart
description: "needrestart 3.11: sprawdza po aktualizacji pakietów, czy serwer Linux wymaga restartu usług, sesji, kontenerów albo całego systemu (nowe jądro, mikrokod). Tryb wsadowy -b daje wiersze NEEDRESTART-KSTA (stan jądra), NEEDRESTART-UCSTA (mikrokod) i NEEDRESTART-SVC (usługi do restartu); -r l tylko wypisuje, nie restartuje; -p daje wynik w stylu Nagios, -o OpenMetrics. Pełny wynik wymaga sudo: bez roota -b pokazuje tylko wersję, a -k podaje fałszywy stan jądra, bo pliki /boot/vmlinuz-* są nieczytelne. Sięgaj po ten skill przy zleceniach: czy po aktualizacji trzeba restartować usługi, czy serwer wymaga rebootu, które usługi działają na starych bibliotekach, czy jądro jest aktualne, stan po unattended-upgrades na danaco-nexus i danaco-kvm-gra2."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie needrestart, pełny wynik przez sudo; danaco-kvm-gra2: /usr/sbin/needrestart 3.11 przez ssh danaco-kvm-gra2 i sudo -n"
metadata:
  danaco-id: danaco-id-1206
  program: needrestart
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "3.11"
---

# needrestart — co wymaga restartu po aktualizacji

`needrestart` porównuje to, co działa, z tym, co jest zainstalowane: procesy używające usuniętych albo
podmienionych bibliotek i programów (po `apt upgrade`), uruchomione jądro z najnowszym w `/boot` oraz
załadowany mikrokod procesora z dostępnym. Odpowiada na pytanie „czy aktualizacja naprawdę działa, czy
trzeba jeszcze zrestartować usługi albo cały serwer”.

Najważniejsza wiedza:

- Asystent diagnostyki używa wyłącznie trybu wsadowego `needrestart -b` (najlepiej z `-r l`): w trybie
  wsadowym program **nigdy niczego nie restartuje** ani nie pyta (dokumentacja `README.batch.md`).
- Pełny wynik wymaga roota: `sudo needrestart -b -r l`. Bez roota `-b` wypisuje tylko
  `NEEDRESTART-VER: 3.11` (kod 0, co wygląda jak „nic do zrobienia”), a `-b -k` podaje fałszywe
  `NEEDRESTART-KSTA: 2`, bo `/boot/vmlinuz-*` ma prawa `0600`.
- Ubuntu od 24.04 po każdym `apt upgrade` i po `unattended-upgrades` uruchamia `needrestart` w trybie
  automatycznym i sam restartuje usługi, poza wyłączonymi w `$nrconf{override_rc}` (m.in. `docker`,
  `dbus`, `systemd-logind`, `unattended-upgrades.service`). To, co zostaje, pokazuje `-b`.

Ten plik jest rdzeniem paczki. Szczegóły w plikach z sekcji „Pliki paczki”.

## 1. Do czego służy `needrestart`

- Czy po aktualizacji trzeba restartować usługi: wiersze `NEEDRESTART-SVC`.
- Czy serwer wymaga ponownego rozruchu: `NEEDRESTART-KSTA` 2 albo 3, `NEEDRESTART-UCSTA` 2.
- Które sesje użytkowników działają na starych programach: `NEEDRESTART-SESS`.
- Które kontenery wymagają restartu: `NEEDRESTART-CONT`.
- Stan do monitoringu: `-p` (Nagios, kody 0–3) albo `-o` (OpenMetrics).

## 2. Kiedy inny program zamiast `needrestart`

| Pytanie | Program | Dlaczego |
|---|---|---|
| jakie aktualizacje czekają | `apt list --upgradable`, `apt-get -s upgrade` | `needrestart` patrzy na zainstalowane, nie dostępne |
| co zaktualizowano i kiedy | `apt history-list`, `/var/log/apt/history.log` | historia zmian |
| dlaczego usługa padła po restarcie | `journalctl -u` | dziennik usługi |
| czy usługa działa teraz | `systemctl status` | stan bieżący |
| plik `/run/reboot-required` | `ls /run/reboot-required*` | znacznik pakietów Ubuntu; `needrestart` sprawdza jądro sam |

## 3. Instalacja i ścieżki

| Rzecz | danaco-nexus | danaco-kvm-gra2 |
|---|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/needrestart` (dowiązanie do `/usr/sbin/needrestart`) | `/usr/sbin/needrestart` |
| wersja | 3.11 (pakiet `3.11-1ubuntu2`) | 3.11 |
| konfiguracja | `/etc/needrestart/needrestart.conf`, `/etc/needrestart/conf.d/` | to samo |
| hak apt | `/etc/apt/apt.conf.d/99needrestart` → `/usr/lib/needrestart/apt-pinvoke -m u` | to samo |
| dokumentacja | `/usr/share/doc/needrestart/README.batch.md`, `README.Ubuntu`, `README.nagios.md` | to samo |
| bez roota | `-b` tylko wersja; `-p` → `UNKN`, kod 3 | `-b` wersja i własne procesy (`NEEDRESTART-PID`) |
| z sudo | pełny wynik | pełny wynik (`sudo -n`) |

## 4. Uprawnienia: co działa bez sudo (zmierzone 09.10.2026)

| Wywołanie (konto `danaco-official`) | Wynik |
|---|---|
| `needrestart --version` | wersja, kod 0 |
| `needrestart -b` | `NEEDRESTART-VER: 3.11`, ewentualnie `NEEDRESTART-PID` własnych procesów; usług i jądra brak |
| `needrestart -b -k` | `NEEDRESTART-KSTA: 2` mimo aktualnego jądra (z `sudo`: 1) — wynik niewiarygodny |
| `needrestart -b -w` | mikrokod poprawnie: `NEEDRESTART-UCSTA: 1` |
| `needrestart -p` | `UNKN - This plugin needs to be run as root!`, kod 3 |
| `sudo needrestart -b -r l` | pełny wynik |

Przyczyna błędnego stanu jądra: w trybie `-v` widać
`[Kernel/Linux] Could not open linux image (/boot/vmlinuz-7.0.0-38-generic): Permission denied`. Program
porównuje wtedy tylko nazwy plików i myli się. Szczegóły: `references/uprawnienia-i-tryby.md`.

## 5. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-b` | tryb wsadowy: wiersze `NEEDRESTART-*`, bez pytań i bez restartów |
| `-r l` | tryb restartu: tylko lista (`l`); `i` pyta, `a` restartuje automatycznie |
| `-k`, `-l`, `-w` | tylko jądro, tylko biblioteki, tylko mikrokod |
| `-p` | wtyczka Nagios: jeden wiersz `OK`/`WARN`/`CRIT`/`UNKN`, kod 0–3 |
| `-o` | OpenMetrics (Prometheus), włącza tryb wsadowy |
| `-v`, `-q` | więcej szczegółów (na stderr), mniej komunikatów |
| `-m e`, `-m a` | tryb prosty albo zaawansowany (opisy dla człowieka) |
| `-n` | domyślna odpowiedź „nie” w trybie interaktywnym |
| `-c plik` | inny plik konfiguracji |
| `-t sekundy` | tolerancja czasu startu interpreterów |
| `-x` | nie pytaj, gdy nic nie jest zaznaczone domyślnie |

Asystent nie używa `-r a` ani `-r i`. Restart usług to zmiana systemu, wykonywana na polecenie
właściciela poleceniem `systemctl restart`, nie przez `needrestart`.

## 6. Szybki start

```bash
sudo needrestart -b -r l
sudo needrestart -b -r l | bash $SKILL_DIR/scripts/podsumuj-wynik.sh
sudo needrestart -p
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n needrestart -b -r l'
```

Pierwsze polecenie daje surowy wynik, drugie podsumowanie po polsku z kodem wyjścia (0 nic, 1 restart
usług lub sesji, 2 ponowny rozruch, 3 brak danych), trzecie jeden wiersz do monitoringu, czwarte to
samo na danaco-kvm-gra2.

## 7. Odczyt wyniku wsadowego

```text
NEEDRESTART-VER: 3.11
NEEDRESTART-KCUR: 7.0.0-38-generic
NEEDRESTART-KEXP: 7.0.0-38-generic
NEEDRESTART-KSTA: 1
NEEDRESTART-UCSTA: 1
NEEDRESTART-UCCUR: 0x0b404035
NEEDRESTART-UCEXP: 0x0b404035
NEEDRESTART-SVC: unattended-upgrades.service
```

| Wiersz | Znaczenie |
|---|---|
| `KCUR`, `KEXP` | jądro uruchomione i najnowsze zainstalowane |
| `KSTA` | 0 nieznany, 1 aktualne, 2 czeka aktualizacja zgodna z ABI, 3 czeka nowa wersja jądra |
| `UCSTA` | 0 nieznany, 1 aktualny, 2 przestarzały mikrokod |
| `UCCUR`, `UCEXP` | mikrokod załadowany i dostępny w pakiecie |
| `SVC` | usługa systemd do restartu |
| `CONT` | kontener (np. `LXC web1`) do restartu |
| `SESS` | sesja użytkownika na starych programach (`danaco-official @ session #1192`) |
| `PID` | bez roota: własne procesy konta ze starymi bibliotekami (`nazwa=pid,pid`) |

`KSTA` 2 i 3 oraz `UCSTA` 2 wymagają ponownego rozruchu serwera; `SVC` — restartu usługi; `SESS` —
ponownego zalogowania. Pełny opis: `references/wynik-wsadowy-i-monitoring.md`.

## 8. Przepisy sprawdzalne

Przepisy nie używają `sudo`. Wynik pełny (wymagający roota) jest w nich podany jako przykład zapisany z
danaco-kvm-gra2 09.10.2026 i przetwarzany skryptem paczki. Zmienna `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja

```bash przepis
needrestart --version | grep -m1 'needrestart'
# oczekiwane: needrestart 3.11
```

### Przepis 2: tryb wsadowy bez roota daje tylko wersję

```bash przepis
needrestart -b | tee wynik.txt
echo "wiersze uslug: $(grep -c '^NEEDRESTART-SVC' wynik.txt || true)"
# oczekiwane: NEEDRESTART-VER: 3.11
# oczekiwane: wiersze uslug: 0
```

### Przepis 3: wtyczka Nagios bez roota zwraca UNKN

```bash przepis
needrestart -p || echo "kod=$?"
# oczekiwane: UNKN - This plugin needs to be run as root!
# oczekiwane: kod=3
```

### Przepis 4: podsumowanie wyniku z usługami i sesją

```bash przepis
cat > wynik.txt <<'KONIEC'
NEEDRESTART-VER: 3.11
NEEDRESTART-KCUR: 7.0.0-38-generic
NEEDRESTART-KEXP: 7.0.0-38-generic
NEEDRESTART-KSTA: 1
NEEDRESTART-UCSTA: 1
NEEDRESTART-SVC: danaco-ekran.service
NEEDRESTART-SVC: networkd-dispatcher.service
NEEDRESTART-SVC: unattended-upgrades.service
NEEDRESTART-SESS: danaco-official @ session #1192
KONIEC
bash $SKILL_DIR/scripts/podsumuj-wynik.sh < wynik.txt || echo "kod=$?"
# oczekiwane: usługi do restartu: 3
# oczekiwane: kod=1
```

### Przepis 5: nowe jądro wymaga rozruchu

```bash przepis
printf 'NEEDRESTART-VER: 3.11\nNEEDRESTART-KCUR: 7.0.0-34-generic\nNEEDRESTART-KEXP: 7.0.0-38-generic\nNEEDRESTART-KSTA: 3\n' > wynik.txt
bash $SKILL_DIR/scripts/podsumuj-wynik.sh < wynik.txt || echo "kod=$?"
# oczekiwane: czeka nowa wersja jądra
# oczekiwane: kod=2
```

### Przepis 6: wszystko aktualne

```bash przepis
printf 'NEEDRESTART-VER: 3.11\nNEEDRESTART-KCUR: 7.0.0-38-generic\nNEEDRESTART-KEXP: 7.0.0-38-generic\nNEEDRESTART-KSTA: 1\nNEEDRESTART-UCSTA: 1\n' > wynik.txt
bash $SKILL_DIR/scripts/podsumuj-wynik.sh < wynik.txt
# oczekiwane: wynik: nic nie wymaga restartu
```

### Przepis 7: wynik bez roota rozpoznany jako brak danych

Bez roota program może dopisać wiersze `NEEDRESTART-PID` własnych procesów konta (np. po aktualizacji
programu, który właśnie działa); bez nich wynik nie ma żadnych danych o jądrze i usługach.

```bash przepis
needrestart -b | grep -v '^NEEDRESTART-PID' | bash $SKILL_DIR/scripts/podsumuj-wynik.sh || echo "kod=$?"
# oczekiwane: kod=3
```

### Przepis 8: stan jądra bez roota jest niewiarygodny

Wiersz `KSTA` pojawia się, ale program nie mógł otworzyć obrazów jądra.

```bash przepis
needrestart -b -k -v 2>&1 | grep -E 'NEEDRESTART-KSTA|Permission denied' | sed -n 1,3p
# oczekiwane: Permission denied
```

### Przepis 9: mikrokod sprawdza się bez roota

```bash przepis
needrestart -b -w | grep '^NEEDRESTART-UCSTA'
# oczekiwane: NEEDRESTART-UCSTA:
```

### Przepis 10: usługi wyłączone z automatycznego restartu

```bash przepis
grep -oP 'qr\(\^\K[^)]*(?=\) => 0)' /etc/needrestart/needrestart.conf | grep -E '^(docker|dbus|unattended)'
# oczekiwane: docker
# oczekiwane: unattended-upgrades
```

### Przepis 11: wersja w wyniku --version

```bash przepis
needrestart --version | grep -c 'needrestart 3.11'
# oczekiwane: 1
```

### Przepis 12: wiersze jądra w wyniku przykładowym

`awk` wyjmuje pary klucz–wartość z wyniku wsadowego, co przydaje się w raportach.

```bash przepis
printf 'NEEDRESTART-VER: 3.11\nNEEDRESTART-KCUR: 7.0.0-38-generic\nNEEDRESTART-KEXP: 7.0.0-38-generic\nNEEDRESTART-KSTA: 1\n' > wynik.txt
awk -F': ' '/^NEEDRESTART-K/ { sub("NEEDRESTART-", "", $1); print $1 "=" $2 }' wynik.txt
# oczekiwane: KSTA=1
```

### Przepisy wymagające roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); bez niego wynik zawiera tylko wersję
sudo needrestart -b -r l | bash $SKILL_DIR/scripts/podsumuj-wynik.sh
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo needrestart -p
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo needrestart -o | grep -v '^#'
```

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-kvm-gra2 i sudo na nim
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n needrestart -b -r l' | bash $SKILL_DIR/scripts/podsumuj-wynik.sh
```

## 9. Pułapki

1. **Bez roota „cisza” wygląda jak „wszystko w porządku”.** `needrestart -b` bez `sudo` kończy się kodem
   0 z samym wierszem wersji. Zawsze `sudo needrestart -b -r l`.
2. **`-k` bez roota kłamie.** `KSTA: 2` przy aktualnym jądrze; z `sudo` — `KSTA: 1`.
3. **Domyślny tryb nie jest „tylko lista”.** Bez `-b` i bez `-r l` program w terminalu pyta, a w haku apt
   na Ubuntu restartuje automatycznie. Asystent zawsze podaje `-b -r l`.
4. **Wyłączone usługi zostają na liście.** `unattended-upgrades.service`, `docker`, `dbus` i inne z
   `override_rc` nie są restartowane automatycznie, więc po każdej aktualizacji wracają w `SVC`.
5. **Restart `dbus`, `systemd-logind` albo `docker` przerywa pracę** (sesje, kontenery). Takie usługi
   zgłasza się właścicielowi z opisem skutków.
6. **Bez terminala tryb tekstowy (bez `-b`) zalewa stderr komunikatami `debconf`** o nakładkach.
7. **`-l` z `-b` nie wypisuje stanu jądra.** Do pełnego obrazu `-b` bez ograniczeń.
8. **Procesy interpreterów** (Python, Perl, Ruby) są sprawdzane po plikach źródłowych; komunikaty
   `source file not found, skipping` w `-v` to normalne pominięcia.
9. **`KEXP` to najnowsze jądro w `/boot`, nie w repozytorium.** Dostępne aktualizacje jądra pokazuje
   `apt list --upgradable`.
10. **Kontenery Docker są pomijane** (`README.Cont.md`: obrazów Docker nie aktualizuje się w miejscu);
    `NEEDRESTART-CONT` dotyczy LXC i LXD. Kontener Docker na starym obrazie wymaga przebudowy obrazu,
    czego `needrestart` nie pokaże.

## 10. Wzorce użycia

| Chcę | Zapis |
|---|---|
| pełny stan | `sudo needrestart -b -r l` |
| podsumowanie z kodem | `sudo needrestart -b -r l \| bash $SKILL_DIR/scripts/podsumuj-wynik.sh` |
| tylko jądro | `sudo needrestart -b -k` |
| tylko mikrokod | `needrestart -b -w` (działa bez roota) |
| tylko usługi | `sudo needrestart -b -l` |
| szczegóły, dlaczego usługa | `sudo needrestart -b -v 2>&1 \| grep -B3 'nazwa'` |
| monitoring | `sudo needrestart -p` |
| Prometheus | `sudo needrestart -o` |
| drugi serwer | `ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n needrestart -b -r l'` |

## 11. Stan zmierzony (danaco-nexus 09.10.2026, danaco-kvm-gra2 13.11.2026)

| Serwer | Jądro | Mikrokod | Usługi do restartu | Sesje |
|---|---|---|---|---|
| danaco-nexus | 7.0.0-38-generic, `KSTA: 1` | `0x0b404035`, `UCSTA: 1` | `unattended-upgrades.service` | brak |
| danaco-kvm-gra2 | 7.0.0-43-generic, `KSTA: 1` | `0x0b404035` działa i w pakiecie, `UCSTA: 1` | `dbus.service` | brak |

Na danaco-kvm-gra2 `UCSTA: 1` oznacza zgodność załadowanego mikrokodu z mikrokodem z pakietu (`0x0b404035`). Zapis `-p` na danaco-kvm-gra2
(13.11.2026) wylicza dodatkowo 19 kontenerów Incus (`Containers: 19 (!)`), których needrestart nie restartuje, a kod wyjścia to 1. `sudo needrestart -p` na danaco-nexus dał
`WARN - Kernel: 7.0.0-38-generic, Microcode: CURRENT, Services: 1 (!), Containers: none, Sessions: none`
i kod 1.

## 12. Lista kontrolna przed raportem

1. Oba serwery z zlecenia sprawdzone tym samym poleceniem.
2. Kod `podsumuj-wynik.sh` zapisany w raporcie.
3. Usługi z listy opisane: wyłączona z automatycznego restartu czy nie, skutek restartu.
4. Informacja, czy potrzebny jest ponowny rozruch, i od kiedy (data instalacji jądra z historii apt).
5. Pliki pośrednie (zapisany wynik) w `$TMPDIR` albo katalogu projektu, nie w `~`.

## 13. Weryfikacja wyniku

1. Wywołanie miało `sudo` (albo `sudo -n` na danaco-kvm-gra2) i `-b`.
2. Wynik zawiera `KSTA` i `UCSTA` — bez nich to nie jest pełny przegląd.
3. Dla każdej usługi z `SVC` sprawdzono, czy jest na liście wyłączeń (`override_rc`) i jakie skutki ma
   jej restart.
4. `KSTA` 2 lub 3 porównano z `uname -r` i `ls /boot/vmlinuz-*`.
5. Raport rozróżnia: restart usług, ponowne logowanie, ponowny rozruch.

## 14. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Czy po aktualizacji trzeba coś restartować?” | `sudo needrestart -b -r l \| podsumuj-wynik.sh` |
| „Czy serwer wymaga rebootu?” | `KSTA`, `UCSTA`; dodatkowo `ls /run/reboot-required*` |
| „Które usługi działają na starych bibliotekach?” | lista `SVC`, szczegóły `-v` |
| „Sprawdź oba serwery” | lokalnie i przez `ssh danaco-kvm-gra2 'sudo -n needrestart -b -r l'` |
| „Zrestartuj, co trzeba” | przedstaw listę i skutki; restart tylko na polecenie właściciela (`sudo systemctl restart X`) |

Scenariusze krok po kroku: `references/scenariusze-i-konfiguracja.md`.

## 15. Polecenia zmieniające system (tylko ilustracja)

```bash
sudo needrestart -r a
sudo systemctl restart networkd-dispatcher.service
sudo reboot
```

Pierwsze restartuje automatycznie wszystkie usługi spoza wyłączeń, drugie jedną usługę, trzecie cały
serwer. Asystent diagnostyki ich nie uruchamia; podaje je właścicielowi z listą skutków (przerwane
sesje SSH, kontenery, połączenia z bazą).

## 16. Raport z użycia

Raport zawiera: serwer, polecenie, stan jądra (`KCUR`, `KEXP`, `KSTA`) i mikrokodu, listę usług do
restartu z oceną skutków, sesje, kontenery, wynik `podsumuj-wynik.sh` (kod 0–3) i rekomendację: nic,
restart wybranych usług w oknie serwisowym albo ponowny rozruch.

## 17. Czego nie robić

- Nie uruchamiaj `needrestart` bez `-b` (pytania, restarty w trybie Ubuntu).
- Nie używaj `-r a` ani `-r i`.
- Nie oceniaj stanu bez `sudo`.
- Nie restartuj usług z listy samodzielnie.
- Nie zmieniaj `/etc/needrestart/needrestart.conf` w ramach diagnozy.

## 18. Kolejność działań

1. `sudo needrestart -b -r l` na każdym serwerze z zlecenia.
2. Podsumowanie skryptem i kod wyjścia.
3. Przy `SVC`: sprawdzenie wyłączeń i skutków restartu.
4. Przy `KSTA` 2/3 albo `UCSTA` 2: porównanie z `uname -r` i historią apt (kiedy przyszło jądro).
5. Raport z rekomendacją; decyzja o restarcie należy do właściciela.

## 19. Pytania i odpowiedzi

**Dlaczego `unattended-upgrades.service` jest stale na liście?** Jest w `override_rc` z wartością 0,
więc automatyczny restart go pomija. Usługa to proces `/usr/bin/python3.14` ze skryptem
`/usr/share/unattended-upgrades/unattended-upgrade-shutdown` (widać to w `sudo needrestart -b -v`); po
aktualizacji Pythona albo jego bibliotek działa na starych plikach. Restart jest bezpieczny poza
godzinami aktualizacji.

**Jak ustalić, dlaczego usługa jest na liście?** `sudo needrestart -b -v 2>&1 | grep -B6 'is X.service'`
pokazuje numer procesu, program i plik, który wskazał przestarzałe biblioteki.

**Czy restart usługi z listy jest bezpieczny?** Zależy od usługi: `networkd-dispatcher` i
`unattended-upgrades` — tak; `ssh` — tak, bieżące sesje zostają; `dbus`, `systemd-logind`, `docker`,
baza danych — przerwa w działaniu, tylko w oknie serwisowym i na polecenie właściciela.

**Czy `needrestart` sam coś restartuje na serwerach Danaco?** Tak, w haku apt (`apt-pinvoke -m u`) po
`apt upgrade` i `unattended-upgrades` — usługi spoza wyłączeń. Wywołanie ręczne z `-b` niczego nie
restartuje.

**Czym różni się `KSTA` 2 od 3?** 2 — nowa kompilacja tej samej wersji jądra (zgodna z ABI), 3 — nowa
wersja. Obie wymagają rozruchu, żeby zadziałały.

## 20. Jak `needrestart` wykrywa, co restartować

1. Przegląda procesy w `/proc` i ich mapy pamięci (`/proc/PID/maps`): plik oznaczony `(deleted)` albo
   podmieniony (inny i-węzeł niż na dysku) oznacza starą bibliotekę albo program.
2. Interpretery (Python, Perl, Ruby) sprawdza po plikach źródłowych skryptów i modułów.
3. Proces przypisuje do jednostki systemd po grupie cgroup (`/system.slice/X.service`), sesji
   użytkownika albo kontenera.
4. Jądro: porównuje `uname -r` i wersję zapisaną w obrazach `/boot/vmlinuz-*` (stąd potrzeba roota).
5. Mikrokod: porównuje rewizję z `/proc/cpuinfo` z plikami pakietu (`amd64-microcode`,
   `intel-microcode`).

Bez roota widzi tylko procesy własnego konta, dlatego wypisuje wtedy wiersze `NEEDRESTART-PID`, a nie
usługi.

## 21. `needrestart` w cyklu aktualizacji

| Krok | Co się dzieje |
|---|---|
| `unattended-upgrades` albo `apt upgrade` | instaluje pakiety |
| hak `DPkg::Post-Invoke` z `99needrestart` | uruchamia `apt-pinvoke -m u` (tryb Ubuntu) |
| tryb Ubuntu | restartuje automatycznie usługi spoza `override_rc`, bez pytań |
| po aktualizacji | `sudo needrestart -b -r l` pokazuje to, co zostało: wyłączone usługi, sesje, jądro |

Godziny ostatnich aktualizacji: `apt history-list` (danaco-nexus 09.10.2026: 06:42 UTC przez
`unattended-upgrade`).

## 22. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| przestarzała biblioteka | plik `.so` podmieniony na dysku, a stara wersja wciąż w pamięci procesu |
| ABI | zgodność binarna jądra; `KSTA: 2` to nowa kompilacja zgodna z ABI |
| mikrokod | poprawki procesora ładowane przy rozruchu |
| `override_rc` | lista usług wyłączonych z automatycznego restartu w konfiguracji |
| tryb wsadowy | `-b`: wynik do skryptów, bez pytań i restartów |

## 23. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/wynik-wsadowy-i-monitoring.md](references/wynik-wsadowy-i-monitoring.md) | gdy odczytujesz wiersze `NEEDRESTART-*`, wynik `-p` albo `-o` |
| [references/uprawnienia-i-tryby.md](references/uprawnienia-i-tryby.md) | gdy wynik bez `sudo` wygląda podejrzanie albo wybierasz tryb (`-b`, `-r`, `-m`) |
| [references/scenariusze-i-konfiguracja.md](references/scenariusze-i-konfiguracja.md) | gdy prowadzisz przegląd po aktualizacji, oceniasz skutki restartu albo czytasz konfigurację |
| [scripts/podsumuj-wynik.sh](scripts/podsumuj-wynik.sh) | gdy chcesz podsumowanie po polsku i kod wyjścia z wyniku `needrestart -b` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `needrestart` · danaco-id-1206 · plik `SKILL.md`
