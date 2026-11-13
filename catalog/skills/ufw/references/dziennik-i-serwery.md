---
skill: ufw
danaco-id: danaco-id-1207
program: ufw
plik: references/dziennik-i-serwery.md
temat: "Dziennik blokad ufw (rsyslog, journalctl -k, limit zapisu, rotacja), łańcuchy ufw w iptables-nft oraz zapora i fail2ban na danaco-kvm-gra2"
---

# Dziennik zapory, łańcuchy ufw i danaco-kvm-gra2

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy analizujesz blokady zapory (skąd, na jakie porty, w jakim okresie), gdy
trzeba zrozumieć, jak reguły ufw przekładają się na łańcuchy iptables-nft i gdzie wchodzą reguły
dockera, albo gdy diagnozujesz zaporę danaco-kvm-gra2 razem z fail2ban.

## 1. Skąd biorą się wpisy

Reguły logowania ufw dopisują do pakietu prefiks `[UFW BLOCK]`, `[UFW ALLOW]`, `[UFW AUDIT]` albo
`[UFW LIMIT BLOCK]` i przekazują go do dziennika jądra. Dalej:

| Droga | Plik lub polecenie | Dostęp na danaco-nexus |
|---|---|---|
| rsyslog (`/etc/rsyslog.d/20-ufw.conf`: `:msg,contains,"[UFW "`) | `/var/log/ufw.log` (`syslog:adm` 0640) | `sudo cat` |
| journald (wpisy jądra) | `journalctl -k --grep 'UFW BLOCK'` | `sudo journalctl` (konto spoza `adm` i `systemd-journal`) |
| bufor jądra | `dmesg` | `sudo dmesg` |

Rotacja `/etc/logrotate.d/ufw`: co tydzień, 4 pliki, kompresja z opóźnieniem — `ufw.log.1` jest
niespakowany, `ufw.log.2.gz` i dalsze są spakowane (`sudo zcat`).

## 2. Dziennik to próbka, nie licznik

Reguły logowania mają ograniczenie częstości:

```text
-A ufw-after-logging-input -m limit --limit 3/min --limit-burst 10 -j LOG --log-prefix "[UFW BLOCK] "
```

Po serii 10 wpisów zapora zapisuje najwyżej 3 wpisy na minutę. Liczby z `podsumuj-blokady.sh` mówią
więc, kto i na jakie porty się dobija, ale nie ile pakietów zablokowano. Liczbę pakietów i bajtów
odrzuconych przez politykę podaje licznik łańcucha: `sudo iptables -L INPUT -n -v` (wiersz `policy
DROP … packets`) albo `sudo ufw show raw`.

## 3. Poziomy logowania

| Poziom | Co jest zapisywane |
|---|---|
| `off` | nic |
| `low` | pakiety zablokowane przez politykę domyślną (z limitem) i pakiety reguł z `log` |
| `medium` | jak `low` plus pakiety dopuszczone niepasujące do polityki, pakiety `INVALID` i wszystkie nowe połączenia (z limitem) |
| `high` | jak `medium` bez limitu częstości plus wszystkie pakiety z limitem |
| `full` | jak `high`, wszystko bez limitu |

Oba serwery mają `low`. Podniesienie poziomu (`ufw logging medium`) jest zmianą konfiguracji i decyzją
Właściciela — zwiększa objętość dziennika wielokrotnie.

## 4. Analiza wpisów

```bash
sudo cat /var/log/ufw.log | bash $SKILL_DIR/scripts/podsumuj-blokady.sh --ile 10
sudo journalctl -k --grep 'UFW BLOCK' --since "2026-10-09 08:00" --until "2026-10-09 09:00" --no-pager -o short-iso \
  | bash $SKILL_DIR/scripts/podsumuj-blokady.sh
sudo grep ' DPT=22 ' /var/log/ufw.log | tail -n 5
```

Wynik z danaco-nexus 09.10.2026: ok. 25,9 tys. wpisów, wszystkie `[UFW BLOCK]`, prawie wszystkie na
interfejsie publicznym `enp6s0`, kilkanaście na `enp7s0` i mostku sieci dockera. Najczęstsze porty
docelowe: 23/tcp (telnet), 1433/tcp (MS SQL), 8080/tcp — typowy obraz skanerów internetowych.

Wpis z `IN=br-…` dotyczy ruchu z sieci kontenerów, który trafił do łańcucha wejściowego hosta
(np. kontener łączy się z usługą hosta); warto go wyjaśnić w raporcie, bo może oznaczać źle
skonfigurowane połączenie kontenera.

## 5. Łańcuchy ufw w iptables-nft

ufw pracuje na iptables w odmianie nftables (`iptables-nft`): tablice `ip filter` i `ip6 filter`.

| Łańcuch | Rola |
|---|---|
| `INPUT` (polityka DROP) | skok do `ufw-before-logging-input`, `ufw-before-input`, `ufw-after-input`, `ufw-after-logging-input`, `ufw-reject-input`, `ufw-track-input` |
| `ufw-before-input` | reguły stałe z `before.rules`: pętla zwrotna, połączenia nawiązane, ICMP, DHCP, potem skok do `ufw-user-input` |
| `ufw-user-input` | reguły użytkownika (`ufw allow …`) jako `-p tcp --dport 22 -j ACCEPT` itd. |
| `ufw-after-logging-input` | zapis `[UFW BLOCK]` z limitem przed odrzuceniem polityką |
| `ufw-user-limit`, `ufw-user-limit-accept` | obsługa reguł `limit` |
| `FORWARD` | ruch trasowany; tu wchodzą łańcuchy dockera (`DOCKER-USER`, `DOCKER-FORWARD`) przed `ufw-*-forward` |

Podgląd: `sudo iptables -S ufw-user-input`, `sudo iptables -L INPUT -n -v --line-numbers`. Każde
wywołanie `iptables` wypisuje ostrzeżenie `iptables-legacy tables present` — na hoście istnieją też
puste tablice starej odmiany; nie ma w nich reguł ufw.

## 6. danaco-kvm-gra2

| Rzecz | Wartość (09.10.2026) |
|---|---|
| ufw | `/usr/sbin/ufw` 0.36.2, aktywna, `low`, polityki deny/allow/deny |
| Reguły | 22/tcp; 80/tcp, 443/tcp, 443/udp (Caddy); 51820/udp (WireGuard); 9180/tcp na `danaco-vrack` (diagnostyka); 25, 465, 587, 993, 995, 4190/tcp (Stalwart) — każda z komentarzem |
| Dziennik | `/var/log/ufw.log` (`syslog:adm` 0640); konto `danaco-official` w grupie `adm` — odczyt bez sudo |
| Lokalizacja | angielska (`Status: active`, `Default: deny (incoming)`) |
| fail2ban | 1.1.0, klatka `sshd` (dopasowanie dziennika `_SYSTEMD_UNIT=ssh.service`), tablica `inet f2b-table`, łańcuch `f2b-chain` na haku `input` z priorytetem `filter - 1` |

Polecenia (tylko odczyt):

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n ufw status verbose'
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n ufw show added'
ssh -o BatchMode=yes danaco-kvm-gra2 'cat /var/log/ufw.log' | bash $SKILL_DIR/scripts/podsumuj-blokady.sh
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n fail2ban-client status'
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n fail2ban-client status sshd'
```

`fail2ban-client status sshd` podaje liczby nieudanych prób (bieżące i łączne), zablokowane adresy
(bieżące i łączne) oraz listę zablokowanych adresów. Fail2ban działa przed regułami ufw (priorytet
`filter - 1`), więc zablokowany adres nie dociera do reguły `22/tcp ALLOW`. Polecenia `fail2ban-client
set … unbanip`, `banip`, `reload` zmieniają stan — tylko jako zalecenie dla Właściciela.

## 7. Porównanie zapór obu serwerów

```bash
diff <(sudo ufw show added | sed 1d | sed "s/ comment '.*'//" | sort) \
     <(ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n ufw show added' | sed 1d | sed "s/ comment '.*'//" | sort)
```

Pierwszy wiersz `show added` jest tłumaczony, dlatego go pomijamy; komentarze usuwamy, bo różnią się
między serwerami, a sortowanie usuwa różnice samej kolejności dodania reguł. Różnice 09.10.2026: danaco-kvm-gra2 ma dodatkowo 995/tcp i 4190/tcp (Stalwart); oba
mają 22/tcp, 80, 443/tcp i udp, 25, 465, 587, 993, 51820/udp i 9180/tcp na `danaco-vrack`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ufw` · danaco-id-1207 · plik `references/dziennik-i-serwery.md`
