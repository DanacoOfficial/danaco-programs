---
skill: needrestart
danaco-id: danaco-id-1206
program: needrestart
plik: references/scenariusze-i-konfiguracja.md
temat: "Przegląd po aktualizacji krok po kroku, ocena skutków restartu usług, konfiguracja needrestart na serwerach Danaco i wyłączenia z automatycznego restartu"
---

# Scenariusze i konfiguracja needrestart

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy prowadzisz przegląd serwerów po aktualizacji (ręcznej albo nocnej
`unattended-upgrades`), gdy trzeba ocenić skutki restartu usług z listy albo gdy pytanie dotyczy
konfiguracji: które usługi `needrestart` restartuje sam, a których nie. Stan konfiguracji opisano z
danaco-nexus 09.10.2026; danaco-kvm-gra2 ma ten sam pakiet i plik konfiguracji.

## 1. Przegląd po aktualizacji

1. Kiedy była aktualizacja i co objęła: `apt history-list | tail -n 5`, szczegóły
   `apt history-info NUMER`.
2. Stan restartów na obu serwerach:

   ```bash
   sudo needrestart -b -r l > $TMPDIR/nr-danaco-nexus.txt
   ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n needrestart -b -r l' > $TMPDIR/nr-danaco-kvm-gra2.txt
   for f in $TMPDIR/nr-danaco-*.txt; do echo "== $f"; bash $SKILL_DIR/scripts/podsumuj-wynik.sh < "$f"; done
   ```

3. Dla każdej usługi z listy: czy jest w wyłączeniach (sekcja 4) i jaki ma skutek restart (sekcja 3).
4. Dla `KSTA` 2/3: kiedy zainstalowano nowe jądro (`grep linux-image /var/log/apt/history.log`) i od
   kiedy serwer działa na starym (`uptime -s`).
5. Raport z rekomendacją. Restart usług i ponowny rozruch wykonuje się na polecenie właściciela.

## 2. „Czy serwer wymaga rebootu?”

| Sygnał | Źródło | Znaczenie |
|---|---|---|
| `NEEDRESTART-KSTA: 2` lub `3` | `sudo needrestart -b -k` | nowe jądro czeka na rozruch |
| `NEEDRESTART-UCSTA: 2` | `needrestart -b -w` | nowy mikrokod czeka na rozruch |
| `/run/reboot-required` | pakiety Ubuntu | któryś pakiet prosi o rozruch; lista w `/run/reboot-required.pkgs` |
| `uname -r` różne od najnowszego `/boot/vmlinuz-*` | porównanie ręczne | jak `KSTA: 3` |

09.10.2026 na danaco-nexus i danaco-kvm-gra2 żadnego z tych sygnałów nie było (`KSTA: 1`, `UCSTA: 1`, brak
`/run/reboot-required`).

## 3. Skutki restartu typowych usług

| Usługa | Skutek restartu | Ocena |
|---|---|---|
| `unattended-upgrades.service` | brak dla użytkowników | bezpieczny poza godzinami aktualizacji |
| `networkd-dispatcher.service` | krótka przerwa w obsłudze zdarzeń sieci, sieć działa | bezpieczny |
| `ssh.service` | nowe połączenia chwilę odrzucane, bieżące sesje zostają | bezpieczny |
| `cron.service` | zadanie w trakcie startu może się nie uruchomić | bezpieczny poza pełnymi godzinami |
| `caddy` i inne serwery WWW | chwilowa przerwa, zwykle sekundy | w oknie serwisowym |
| bazy danych (PostgreSQL, MariaDB) | zerwane połączenia aplikacji | w oknie serwisowym, po uzgodnieniu |
| `docker.service` | zatrzymanie kontenerów bez `restart: always` | tylko na polecenie, wyłączony z automatu |
| `dbus.service`, `systemd-logind` | zerwanie sesji, problemy z logowaniem | zalecany pełny rozruch zamiast restartu |
| usługi `danaco-*` | zależnie od usługi: sprawdź `systemctl cat` i dziennik | na polecenie właściciela |

## 4. Konfiguracja na serwerach Danaco

| Ustawienie | Wartość | Skutek |
|---|---|---|
| `$nrconf{restart}` | zakomentowane (`#$nrconf{restart} = 'i';`) | domyślnie pytania w terminalu; w haku apt Ubuntu — `a` |
| `$nrconf{ui}` | domyślne; w haku apt `NeedRestart::UI::Ubuntu` | bez okien debconf |
| `$nrconf{blacklist}` | `/usr/bin/sudo`, `/usr/bin/apt-get`, `/memfd:` | procesy pomijane przy szukaniu |
| `$nrconf{override_rc}` | lista wzorców z wartością 0 | usługi nigdy nie restartowane automatycznie |
| `/etc/needrestart/conf.d/` | tylko `README.needrestart` | brak nadpisań Danaco |

Wyłączone z automatycznego restartu (wybrane wzorce z `override_rc`): menedżery logowania (`gdm`,
`lightdm`, `xrdp`), sieć (`network`, `NetworkManager`, `wpa_supplicant`, `openvpn`), `getty@`,
`user@N.service`, wirtualizacja i kontenery (`docker`, `lxc`, `libvirt`), `dbus`, `systemd-logind`,
`apt-daily.service`, `apt-daily-upgrade.service`, `unattended-upgrades.service`, `cron-*.service`,
`rc-local.service`, `emergency.service`, `rescue.service`. Pełną listę wypisze:

```bash
grep -oP 'qr\(\^\K[^)]*(?=\) => 0)' /etc/needrestart/needrestart.conf
```

Zmiana konfiguracji (np. wyłączenie automatycznych restartów usług `danaco-*` albo dopisanie ich do
`override_rc` w nowym pliku `conf.d/`) należy do właściciela. Asystent może przygotować propozycję
pliku, ale go nie zapisuje.

## 5. Gdy needrestart wskazuje usługę, której nie da się zrestartować

`systemd` odmawia restartu jednostek z `RefuseManualStart=` albo `RefuseManualStop=`; `needrestart`
odkłada je na listę odrzuconych. W trybie listy (`sudo needrestart -r l < /dev/null`) takie usługi trafiają
do sekcji `Service restarts being refused by systemd:`, a usługi z `override_rc` — do sekcji
`Service restarts being deferred:`. Dla odrzuconych rozwiązaniem jest ponowny rozruch serwera w oknie
serwisowym.

## 6. Sesje użytkowników

`NEEDRESTART-SESS: danaco-official @ session #1192` oznacza, że w sesji SSH konta `danaco-official` działa proces na starych
bibliotekach (np. powłoka albo długotrwały program). Restart nie jest potrzebny dla systemu; wystarczy
zakończyć i otworzyć sesję. `danaco-official @ user manager service` dotyczy `user@1001.service` — odświeży się
przy wylogowaniu wszystkich sesji konta.

## 7. Częstotliwość sprawdzania

Po każdej aktualizacji (`unattended-upgrades` na danaco-nexus działał 08.10.2026 o 23:15 i 09.10.2026 o
06:42 UTC) i przed
planowanym oknem serwisowym. Stały monitoring daje `sudo needrestart -p` w systemie monitoringu,
uruchamiany co kilka godzin — częściej nie ma sensu, bo stan zmienia się tylko po aktualizacjach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `needrestart` · danaco-id-1206 · plik `references/scenariusze-i-konfiguracja.md`
