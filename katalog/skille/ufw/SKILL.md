---
name: ufw
description: "ufw: nakładka na zaporę netfilter w Ubuntu (ufw 0.36.2, zapora aktywna na danaco-nexus i danaco-server) — odczyt stanu zapory i reguł (sudo ufw status verbose, status numbered, show added, show listening, show raw), domyślnych polityk, poziomu logowania i blokad z dziennika /var/log/ufw.log albo journalctl -k. Sięgaj po ten skill przy zleceniach: czy port jest otwarty w zaporze, jakie reguły ma serwer, kto i na jakie porty próbuje się łączyć, ile jest blokad, czy po zmianie zapory nie odetnie się SSH, porównaj zaporę na dwóch serwerach. Bez roota ufw kończy się komunikatem „Skrypt wymaga uprawnień administracyjnych”. Zmiany reguł (allow, deny, delete, enable, disable, reset) wolno tylko opisać z ryzykiem odcięcia SSH, nie wykonywać; reguły niskiego poziomu i łańcuchy dockera pokazuje nft."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program ufw: GPL-3.0"
compatibility: "danaco-nexus: polecenie ufw po nazwie, odczyt reguł wymaga sudo; danaco-server: ssh danaco-server sudo -n ufw (ta sama wersja 0.36.2, tam także fail2ban); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1207
  program: ufw
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.36.2"
---

# ufw — odczyt stanu zapory serwera

Polecenie `ufw` (Uncomplicated Firewall) zarządza zaporą netfilter w Ubuntu: przechowuje reguły w
`/etc/ufw/user.rules` i `user6.rules`, a przy starcie ładuje je do łańcuchów `ufw-*` w iptables-nft.
Asystent diagnostyki używa go do odpowiedzi na pytania: czy zapora działa, jakie porty są otwarte i dla
kogo, jakie są polityki domyślne, ile i jakich połączeń zapora blokuje oraz czy planowana zmiana nie
odetnie dostępu SSH.

Najważniejsza wiedza: każde polecenie `ufw` poza `--version` i `--help` wymaga roota — bez niego kończy
się komunikatem `ERROR: Skrypt wymaga uprawnień administracyjnych` (po angielsku: `You need to be root to
run this script`) i kodem 1. Odczyt wykonujesz przez `sudo ufw status verbose`. Polecenia zmieniające
(`allow`, `deny`, `reject`, `limit`, `delete`, `insert`, `enable`, `disable`, `reload`, `reset`,
`default`, `logging`) opisujesz Właścicielowi z oceną ryzyka odcięcia SSH, ale ich nie wykonujesz.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `ufw`, co działa bez roota, jak czytać reguły i
dziennik, jakie są pułapki i gdzie są szczegóły. Pliki tematyczne, skrypty i próbki są wymienione w
sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `ufw` w diagnostyce

- Czy zapora jest aktywna i jakie ma polityki domyślne (przychodzące, wychodzące, trasowane).
- Lista reguł z numerami, komentarzami i interfejsami (`status numbered`, `status verbose`).
- Reguły w postaci poleceń, którymi je dodano (`show added`) — gotowy zapis do raportu i porównań.
- Które porty nasłuchują i jaka reguła je obejmuje (`show listening`).
- Analiza blokad z dziennika: adresy źródłowe, porty docelowe, interfejsy.
- Ocena ryzyka odcięcia SSH przed zmianą zapory (skrypt paczki).
- Porównanie zapory danaco-nexus i danaco-server.

## 2. Kiedy inny program zamiast `ufw`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Pełny zestaw reguł jądra, liczniki, tablice dockera | `nft`, `iptables` (sudo) | `ufw` pokazuje tylko własne reguły |
| Porty opublikowane przez kontenery | `docker port`, `nft` (tablica `nat`) | docker omija reguły ufw |
| Zablokowane adresy po nieudanym logowaniu SSH | `fail2ban-client` (tylko danaco-server) | osobny mechanizm z własną tablicą nftables |
| Co faktycznie nasłuchuje na porcie | `ss -tulpn` | `ufw` nie widzi procesów bez `show listening` |
| Czy port jest osiągalny z zewnątrz | `nc`, `curl` z innego hosta | zapora to tylko jeden z elementów |
| Ruch na interfejsie na żywo | `tcpdump` (sudo) | dziennik ufw zapisuje tylko blokady (poziom `low`) |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość (sprawdzone 09.10.2026) |
|---|---|
| Polecenie | `ufw`, plik `/danaco-nexus/danaco-programs/bin/ufw` → `/usr/sbin/ufw` |
| Pakiet | `ufw` 0.36.2 (Canonical), skrypt Python |
| Stan | aktywna (`ENABLED=yes` w `/etc/ufw/ufw.conf`), logowanie `low` |
| Polityki | `DEFAULT_INPUT_POLICY="DROP"`, `DEFAULT_OUTPUT_POLICY="ACCEPT"`, `DEFAULT_FORWARD_POLICY="DROP"` (`/etc/default/ufw`) |
| Reguły użytkownika | `/etc/ufw/user.rules`, `/etc/ufw/user6.rules` (`root:root` 0640 — tylko sudo) |
| Reguły stałe | `/etc/ufw/before.rules`, `after.rules`, `before6.rules`, `after6.rules` (0640) |
| Czytelne bez roota | `/etc/ufw/ufw.conf`, `/etc/default/ufw`, `/etc/ufw/sysctl.conf`, `/etc/ufw/applications.d/*` |
| Profile aplikacji | `lighttpd`, `openssh-server`, `syncthing` (`/etc/ufw/applications.d`) |
| Dziennik | `/var/log/ufw.log` (`syslog:adm` 0640, rotacja do `ufw.log.1`), także `journalctl -k` |
| Zaplecze | iptables-nft: łańcuchy `ufw-*` i `ufw6-*` w tablicach `ip filter` i `ip6 filter` |
| Dział katalogu | bezpieczeństwo |
| danaco-server | `/usr/sbin/ufw` 0.36.2, aktywna, logowanie `low`; dodatkowo fail2ban 1.1.0 (klatka `sshd`) |

Wyniki i notatki zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do
zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Co działa bez roota, a co wymaga sudo

| Polecenie | Bez roota | Z `sudo` |
|---|---|---|
| `ufw --version`, `ufw --help` | działa | — |
| `ufw status`, `status verbose`, `status numbered` | kod 1, „Skrypt wymaga uprawnień administracyjnych” | działa |
| `ufw show added`, `show listening`, `show raw`, `show user-rules` | kod 1 | działa |
| `ufw app list`, `ufw app info PROFIL` | kod 1 | działa |
| `ufw --dry-run …` | kod 1 | pokazuje skutek bez zapisu |
| odczyt `/etc/ufw/ufw.conf`, `/etc/default/ufw` | działa | — |
| odczyt `/etc/ufw/user.rules` | `Permission denied` | działa (`sudo cat`) |
| odczyt `/var/log/ufw.log` | na danaco-nexus odmowa (konto spoza `adm`) | działa (`sudo cat`) |
| `journalctl -k` | tylko własne wpisy (konto spoza `adm` i `systemd-journal`) | pełny dziennik jądra |

Na danaco-server konto `admin` należy do grup `adm` i `systemd-journal`, więc `/var/log/ufw.log` i
`journalctl -k` czyta tam bez sudo; same polecenia `ufw` nadal wymagają `sudo -n`.

## 5. Szybki start

```bash
sudo ufw status verbose
sudo ufw status numbered
sudo ufw show added
sudo cat /var/log/ufw.log | bash $SKILL_DIR/scripts/podsumuj-blokady.sh --ile 10
sudo ufw status verbose | bash $SKILL_DIR/scripts/sprawdz-ssh.sh
```

Pierwsze polecenie pokazuje stan, polityki, logowanie i reguły; drugie — reguły z numerami (potrzebne do
opisu `delete NUM`); trzecie — reguły jako polecenia `ufw allow …`; czwarte podsumowuje blokady z
dziennika; piąte ocenia ryzyko odcięcia SSH.

## 6. Raporty `ufw status` i `ufw show`

| Polecenie | Zawartość |
|---|---|
| `status` | stan i reguły (Do, Działanie, Z) |
| `status verbose` | jak wyżej plus logowanie, polityki domyślne, polityka nowych profili, kierunek `IN`/`OUT` |
| `status numbered` | reguły z numerami `[ n]` |
| `show added` | reguły użytkownika w postaci poleceń (`ufw allow 22/tcp`) |
| `show listening` | porty nasłuchujące z procesem i regułami, które je obejmują |
| `show raw` | pełny stan iptables z licznikami pakietów (format `iptables -L -v`) |
| `show builtins`, `before-rules`, `user-rules`, `after-rules`, `logging-rules` | wybrane części w formacie iptables |

Wynik `status` jest tłumaczony według lokalizacji (`Stan: aktywny`, `Działanie`, `Domyślnie`). Do
porównań maszynowych uruchamiaj `LANG=C sudo ufw status verbose` albo używaj `show added`.

## 7. Zmierzone zachowania

| Sytuacja | Wynik |
|---|---|
| `ufw status` na koncie admin bez sudo | `ERROR: Skrypt wymaga uprawnień administracyjnych`, kod 1 |
| `ufw --dry-run status` bez sudo | ten sam komunikat — `--dry-run` nie omija wymogu roota |
| `sudo ufw status verbose` na danaco-nexus | `Stan: aktywny`, `Logowanie: on (low)`, 19 reguł (10 IPv4, 9 IPv6) |
| reguły danaco-nexus | 22/tcp, 80/tcp, 443/tcp i udp, 25, 465, 587, 993/tcp, 51820/udp (WireGuard), 9180/tcp tylko na `danaco-vrack` |
| `sudo ufw --dry-run deny 2222/tcp` | wypisuje plik reguł iptables, reguła nie zostaje dodana |
| `/var/log/ufw.log` 09.10.2026 | ok. 25,9 tys. wpisów, wyłącznie `[UFW BLOCK]` (poziom `low`) |
| najczęstsze porty blokad | 23/tcp, 1433/tcp, 8080/tcp (skanery) |
| `ufw status` w środowisku `LANG=C` | nagłówki po angielsku: `Status: active`, `To`, `Action`, `From` |

## 8. Pułapki

1. **Docker omija ufw.** Porty opublikowane przez kontenery przechodzą przez łańcuchy `DOCKER` w
   tablicy `nat` i `FORWARD`, zanim zadziałają reguły `ufw-user-input`. Brak reguły w `ufw status` nie
   oznacza, że port kontenera jest zamknięty — sprawdź skillem programu `nft` i `docker port`.
2. **Reguła `ALLOW` dla `(v6)` jest osobna.** Port otwarty tylko dla IPv4 pozostaje zamknięty dla IPv6
   i odwrotnie; czytaj obie części listy.
3. **Kolejność reguł ma znaczenie.** Pierwsza pasująca reguła wygrywa; `DENY` nad `ALLOW` dla tego
   samego portu zamyka go dla wskazanych adresów.
4. **`on INTERFEJS` zawęża regułę.** `9180/tcp on danaco-vrack` nie otwiera portu na interfejsie
   publicznym.
5. **Poziom `low` loguje tylko blokady pakietów niepasujących do reguł** oraz reguły z `log`, i to z
   limitem 3 wpisy na minutę (seria 10). Dziennik jest próbką: pokazuje, kto się dobija, ale nie ile
   pakietów odrzucono — to podaje licznik polityki w `sudo ufw show raw`.
6. **`status` bez `verbose` nie pokazuje polityk.** Do oceny skutku zmian zawsze `status verbose`.
7. **Numery z `status numbered` zmieniają się po każdej zmianie.** Nie zapisuj ich w raporcie jako
   stałych identyfikatorów; podawaj treść reguły.
8. **Wynik jest tłumaczony.** Skrypty paczki rozumieją wersję polską i angielską; własne `grep`
   uruchamiaj na `LANG=C`.
9. **Zmiana zapory przez SSH grozi odcięciem.** `ufw enable`, `default deny`, `delete` reguły 22/tcp,
   `reset` — opis ryzyka w `references/zmiany-i-ryzyko-ssh.md`.

## 9. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/sprawdz-ssh.sh` | `[--port N] [PLIK]` | czyta wynik `ufw status` (verbose albo numbered, PL lub EN) z pliku albo wejścia; wypisuje reguły dotyczące portu SSH i werdykt; kod 1, gdy brak reguły dopuszczającej |
| `scripts/podsumuj-blokady.sh` | `[--ile N] [PLIK]` | czyta wpisy `[UFW …]` z pliku albo wejścia; liczy rodzaje, adresy źródłowe, porty docelowe i interfejsy |

Oba skrypty analizują tekst; same nie wywołują `ufw` i niczego nie zmieniają.

## 10. Przepisy

Przepisy uruchamiane działają bez roota: wersja i pomoc programu, pliki konfiguracji czytelne dla
wszystkich oraz próbki z `assets/` (dane sztuczne, adresy z zakresów dokumentacyjnych). Polecenia z
`sudo` są oznaczone jako przepisy bez uruchomienia. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja programu

```bash przepis
# opcja-spoza-pomocy: --version — podręcznik ufw(8), sekcja OPTIONS
ufw --version | head -n 1
# oczekiwane: ufw 0.36.2
```

### Przepis 2: odczyt stanu bez roota kończy się odmową

```bash przepis
LANG=pl_PL.UTF-8 ufw status 2>&1 || echo "kod=$?"
# oczekiwane: Skrypt wymaga uprawnień administracyjnych
# oczekiwane: kod=1
```

### Przepis 3: raporty dostępne w programie

```bash przepis
# opcja-spoza-pomocy: --help — podręcznik ufw(8), sekcja OPTIONS
ufw --help | grep -E 'status (numbered|verbose)|show ARG'
# oczekiwane: status numbered
```

### Przepis 4: czy zapora ma się włączać przy starcie

```bash przepis
grep -E '^(ENABLED|LOGLEVEL)=' /etc/ufw/ufw.conf
# oczekiwane: ENABLED=
```

### Przepis 5: polityki domyślne z pliku konfiguracji

```bash przepis
grep -E '^(DEFAULT_[A-Z]+_POLICY|IPV6)=' /etc/default/ufw
# oczekiwane: DEFAULT_INPUT_POLICY=
```

### Przepis 6: profil aplikacji OpenSSH

```bash przepis
grep -A3 '^\[OpenSSH\]' /etc/ufw/applications.d/openssh-server
# oczekiwane: ports=22/tcp
```

### Przepis 7: podsumowanie blokad z próbnego dziennika

```bash przepis
bash $SKILL_DIR/scripts/podsumuj-blokady.sh --ile 3 $SKILL_DIR/assets/ufw-proba.log
# oczekiwane: wpisów ufw: 12, w tym blokad: 11
# oczekiwane: 198.51.100.23
# oczekiwane: 3389/tcp
```

### Przepis 8: SSH dozwolony w regułach próbnych

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-ssh.sh $SKILL_DIR/assets/status-verbose-proba.txt
# oczekiwane: polityka przychodzących: deny
# oczekiwane: wynik: SSH (port 22) dozwolony ze wszystkich adresów
```

### Przepis 9: zapora bez reguły SSH — ostrzeżenie

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-ssh.sh $SKILL_DIR/assets/status-bez-ssh-proba.txt || echo "kod=$?"
# oczekiwane: UWAGA: brak reguły dopuszczającej SSH
# oczekiwane: kod=1
```

### Przepis 10: SSH na niestandardowym porcie

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-ssh.sh --port 2222 $SKILL_DIR/assets/status-verbose-proba.txt || echo "kod=$?"
# oczekiwane: brak reguły dopuszczającej SSH (port 2222)
```

### Przepis 11: blokady jednego portu w dzienniku

```bash przepis
grep -E '\[UFW (LIMIT )?BLOCK\]' $SKILL_DIR/assets/ufw-proba.log | grep -c ' DPT=3389 '
# oczekiwane: 4
```

### Przepis 12: prawa dziennika zapory

```bash przepis
ls -l /var/log/ufw.log | awk '{ print "dziennik:", $1, $3, $4 }'
# oczekiwane: dziennik: -rw-r-----
```

### Przepis 13: pełny stan zapory

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo ufw status verbose
sudo ufw status numbered
sudo ufw show added
```

### Przepis 14: porty nasłuchujące i obejmujące je reguły

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo ufw show listening
```

### Przepis 15: blokady z dziennika hosta

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) — konto admin na danaco-nexus nie należy do grupy adm
sudo cat /var/log/ufw.log | bash $SKILL_DIR/scripts/podsumuj-blokady.sh --ile 10
sudo journalctl -k --grep 'UFW BLOCK' --since "1 hour ago" --no-pager -o short-iso | bash $SKILL_DIR/scripts/podsumuj-blokady.sh
```

### Przepis 16: ocena ryzyka SSH na żywej zaporze

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo ufw status verbose | bash $SKILL_DIR/scripts/sprawdz-ssh.sh
```

### Przepis 17: danaco-server i fail2ban

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server i sudo na zdalnym hoście; fail2ban-client jest tylko tam
ssh -o BatchMode=yes danaco-server 'sudo -n ufw status verbose; sudo -n fail2ban-client status sshd'
```

## 11. Wzorce użycia

| Chcę | Zapis |
|---|---|
| stan i polityki | `sudo ufw status verbose` |
| reguły z numerami | `sudo ufw status numbered` |
| reguły jako polecenia | `sudo ufw show added` |
| czy port 8080 jest w regułach | `LANG=C sudo ufw status \| grep -E '^8080(/tcp)? '` |
| porty nasłuchujące z regułami | `sudo ufw show listening` |
| liczniki pakietów reguł | `sudo ufw show raw` |
| blokady z ostatniej godziny | `sudo journalctl -k --grep 'UFW BLOCK' --since "1 hour ago"` |
| najczęstsi skanerzy | `sudo cat /var/log/ufw.log \| bash $SKILL_DIR/scripts/podsumuj-blokady.sh` |
| skutek zmiany bez zapisu | `sudo ufw --dry-run allow 8443/tcp` |
| ryzyko SSH | `sudo ufw status verbose \| bash $SKILL_DIR/scripts/sprawdz-ssh.sh` |
| porównanie serwerów | `diff <(sudo ufw show added \| sort) <(ssh danaco-server sudo -n ufw show added \| sort)` |

## 12. Najczęstsze objawy

| Objaw | Przyczyna | Co sprawdzić |
|---|---|---|
| „Skrypt wymaga uprawnień administracyjnych” | brak roota | `sudo ufw …` |
| port nie odpowiada mimo reguły `ALLOW` | usługa nie nasłuchuje albo słucha na 127.0.0.1 | `sudo ufw show listening`, `ss -tulpn` |
| port kontenera dostępny mimo braku reguły | docker publikuje port z pominięciem ufw | `docker port`, `sudo iptables -t nat -S DOCKER` |
| połączenie IPv6 odrzucane | brak reguły `(v6)` | druga część listy `status` |
| dziennik pełen blokad z jednego adresu | skaner portów | `podsumuj-blokady.sh`; ewentualna reguła `deny from` to decyzja Właściciela |
| `[UFW LIMIT BLOCK]` dla SSH | reguła `limit` (6 połączeń w 30 s) | czy administrator nie łączy się zbyt często |
| brak wpisów w dzienniku | logowanie `off` albo rotacja | `status verbose` (Logowanie), `ufw.log.1` |
| inne reguły na danaco-server | niezależne konfiguracje | `show added` na obu i `diff` |

## 13. Zmiany zapory — tylko ostrzeżenie

Asystent diagnostyki nie zmienia zapory. W raporcie opisuje zalecaną zmianę, jej skutek i ryzyko
odcięcia dostępu; decyzję i wykonanie zostawia Właścicielowi. Szczegóły i kolejność bezpiecznego
wprowadzania zmian: `references/zmiany-i-ryzyko-ssh.md`.

| Polecenie | Skutek | Ryzyko |
|---|---|---|
| `ufw allow PORT/tcp` | otwiera port dla wszystkich | wystawienie usługi na świat |
| `ufw deny PORT/tcp` | zamyka port | dla 22/tcp — odcięcie SSH |
| `ufw delete NUM` | usuwa regułę o numerze | numer zmienia się po każdej zmianie; łatwo usunąć regułę SSH |
| `ufw default deny incoming` | polityka przychodzących | bez reguły SSH — odcięcie |
| `ufw enable` | włącza zaporę i zapisuje `ENABLED=yes` | bez reguły SSH — natychmiastowe odcięcie sesji |
| `ufw disable` | wyłącza zaporę | wszystkie porty otwarte |
| `ufw reset` | usuwa wszystkie reguły i wyłącza zaporę | utrata konfiguracji |
| `ufw reload` | przeładowuje reguły z plików | ręczne zmiany w `before.rules` zaczynają działać |

## 14. Weryfikacja wyniku diagnozy

1. Stan i polityki odczytano z `status verbose` (nie z samego `status`).
2. Dla pytanego portu sprawdzono reguły IPv4 i IPv6 oraz interfejs (`on …`).
3. Dla portów kontenerów sprawdzono łańcuchy dockera (skill `nft`).
4. Analiza blokad ma okno czasu i źródło (`ufw.log`, `ufw.log.1`, `journalctl -k`).
5. Przy zaleceniu zmiany wykonano `sprawdz-ssh.sh` i opisano ryzyko.
6. Żadne polecenie zmieniające nie zostało wykonane.

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Czy port 5432 jest otwarty?” | `status verbose`, `show listening`, porty dockera |
| „Jakie reguły ma serwer?” | `show added` (do raportu), `status numbered` |
| „Kto skanuje serwer?” | `podsumuj-blokady.sh` na `ufw.log`, porównanie z raportem `goaccess` |
| „Czy mogę włączyć regułę X bez ryzyka?” | `--dry-run` (sudo), `sprawdz-ssh.sh`, opis ryzyka |
| „Porównaj zaporę obu serwerów” | `show added` lokalnie i przez SSH, `diff` |
| „Czy fail2ban kogoś blokuje?” | tylko danaco-server: `sudo -n fail2ban-client status sshd` |

## 16. Praca na danaco-server

Na danaco-server działa ten sam `ufw` 0.36.2 z regułami: 22/tcp, 80/tcp, 443/tcp i udp (Caddy),
51820/udp (WireGuard), 9180/tcp na `danaco-vrack` oraz 25, 465, 587, 993, 995 i 4190/tcp
(Stalwart). Wynik jest po angielsku
(lokalizacja serwera). Odczyt: `ssh -o BatchMode=yes danaco-server sudo -n ufw status verbose`. Tam też
działa fail2ban 1.1.0 z klatką `sshd`, który blokuje adresy w tablicy nftables `inet f2b-table`
(łańcuch `f2b-chain`, hak `input`): `ssh danaco-server sudo -n fail2ban-client status sshd`. Na
danaco-nexus fail2ban nie jest używany. Szczegóły: `references/dziennik-i-serwery.md`.

## 17. Raport z diagnozy

Raport dla Właściciela zawiera: host, czas odczytu, stan zapory, polityki, poziom logowania, reguły
istotne dla pytania (z IPv6 i interfejsem), wynik analizy blokad (okno czasu, liczba, najczęstsze porty
i źródła bez kopiowania pełnych list adresów), ocenę ryzyka SSH i zalecenia ze skutkiem — z informacją,
że żadna zmiana nie została wykonana.

## 18. Czego nie robić

- Nie wykonuj `ufw allow`, `deny`, `reject`, `limit`, `delete`, `insert`, `enable`, `disable`,
  `reload`, `reset`, `default`, `logging`, `app update`.
- Nie edytuj plików w `/etc/ufw` ani `/etc/default/ufw`.
- Nie uruchamiaj `ufw` w pętli monitorującej; do obserwacji służy dziennik.
- Nie przepisuj pełnych adresów IP z dziennika do dokumentacji ani skilli; w raporcie tylko te
  potrzebne do wniosku.
- Nie wnioskuj o zamkniętym porcie kontenera z samych reguł `ufw`.

## 19. Kolejność działań przy każdym zleceniu

1. Ustal host i pytanie (port, adres, okres, planowana zmiana).
2. `sudo ufw status verbose` — stan, polityki, reguły.
3. Przy pytaniu o port: `show listening`, porty dockera, reguły IPv6.
4. Przy pytaniu o ruch: dziennik (`ufw.log` albo `journalctl -k`) i `podsumuj-blokady.sh`.
5. Przy planowanej zmianie: `sudo ufw --dry-run …` i `sprawdz-ssh.sh`.
6. Raport z wnioskami i zaleceniami bez wykonywania zmian.

## 20. Jak czytać wiersz reguły i wpis dziennika

| Fragment | Znaczenie |
|---|---|
| `22/tcp` | port i protokół; bez `/tcp` reguła obejmuje TCP i UDP |
| `9180/tcp on danaco-vrack` | reguła tylko dla interfejsu `danaco-vrack` |
| `(v6)` | reguła IPv6 (osobna od IPv4) |
| `ALLOW IN`, `DENY IN`, `REJECT IN`, `LIMIT IN` | działanie i kierunek; `REJECT` odpowiada klientowi, `DENY` milczy |
| `Anywhere` | dowolny adres (`0.0.0.0/0` albo `::/0`) |
| `# komentarz` | komentarz nadany przy dodaniu reguły (`comment '…'`) |
| `[ 3]` | numer w `status numbered`, ważny do następnej zmiany |

| Pole wpisu `[UFW BLOCK]` | Znaczenie |
|---|---|
| `IN=enp6s0` | interfejs wejściowy (publiczny na danaco-nexus) |
| `SRC=`, `DST=` | adres źródłowy i docelowy |
| `PROTO=TCP`, `SPT=`, `DPT=` | protokół, port źródłowy, port docelowy |
| `SYN` | pierwszy pakiet połączenia — próba nawiązania, zwykle skan |
| `TTL=` | wysoki TTL (powyżej 200) często oznacza masowe skanery |

## 21. Pytania i odpowiedzi

**Czy `ufw status` pokazuje wszystkie reguły zapory?** Nie. Pokazuje reguły użytkownika ufw; reguły
stałe (`before.rules`) i reguły dockera widać w `sudo ufw show raw` albo w `sudo nft list ruleset`.

**Czy brak blokad w dzienniku oznacza brak ataków?** Nie. Poziom `low` nie loguje pakietów
dopuszczonych, a rotacja przenosi starsze wpisy do `ufw.log.1`.

**Czy mogę sprawdzić skutek reguły bez jej dodania?** Tak, `sudo ufw --dry-run allow …` wypisuje
plik reguł bez zapisu; wymaga roota i nadal nie jest zmianą zapory.

**Dlaczego wynik jest po polsku na jednym serwerze, a po angielsku na drugim?** Program tłumaczy wynik
według lokalizacji konta; danaco-nexus ma `pl_PL.UTF-8`, danaco-server — angielską.

## 22. Licencja programu

- `ufw`: GPL-3.0 (`/usr/share/doc/ufw/copyright`, © Canonical Ltd.); pliki tłumaczeń na licencji BSD-3-Clause.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 23. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/zmiany-i-ryzyko-ssh.md](references/zmiany-i-ryzyko-ssh.md) | gdy trzeba opisać skutki zmiany zapory i ryzyko odcięcia SSH |
| [references/dziennik-i-serwery.md](references/dziennik-i-serwery.md) | gdy analizujesz dziennik blokad, łańcuchy ufw w iptables albo zaporę danaco-server i fail2ban |
| [scripts/sprawdz-ssh.sh](scripts/sprawdz-ssh.sh) | gdy oceniasz, czy reguły dopuszczają SSH przed zmianą zapory |
| [scripts/podsumuj-blokady.sh](scripts/podsumuj-blokady.sh) | gdy podsumowujesz blokady z `/var/log/ufw.log` albo `journalctl -k` |
| [assets/ufw-proba.log](assets/ufw-proba.log) | gdy sprawdzasz analizę dziennika na danych próbnych |
| [assets/status-verbose-proba.txt](assets/status-verbose-proba.txt) | gdy sprawdzasz ocenę SSH na wzorcowym wyniku `status verbose` |
| [assets/status-bez-ssh-proba.txt](assets/status-bez-ssh-proba.txt) | gdy pokazujesz ostrzeżenie dla zapory bez reguły SSH |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ufw` · danaco-id-1207 · plik `SKILL.md`
