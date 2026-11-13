---
name: nft
description: "nft: narzędzie nftables 1.1.6 do odczytu reguł zapory jądra Linux na danaco-nexus i danaco-kvm-gra2 — cały zestaw reguł (sudo nft list ruleset), tablice i łańcuchy, wynik JSON (-j), uchwyty reguł (-a), liczniki pakietów, zbiory, tabela inet danaco_nexus_runners, reguły dockera (DOCKER, DOCKER-USER, nat, raw) i łańcuchy ufw; w tym samym skillu alias iptables (iptables-nft 1.8.11): sudo iptables -S, -L -n -v. Sięgaj po ten skill przy zleceniach: pokaż wszystkie reguły zapory, które reguły dopuszczają ruch na porcie, ile pakietów odrzuca polityka, jak docker przekierowuje porty, co blokuje tabela dla runnerów CI, czy plik reguł .nft ma poprawną składnię. Tylko odczyt: bez roota nft kończy się Operation not permitted; składnię pliku sprawdza się bez roota w izolowanej przestrzeni nazw (unshare -rn). Zmiany reguł nie są dozwolone; wysokopoziomowy stan zapory pokazuje ufw."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: polecenia nft i iptables po nazwie, odczyt reguł hosta wymaga sudo; danaco-kvm-gra2: ssh danaco-kvm-gra2 sudo -n nft (ta sama wersja 1.1.6, tam tablice inet incus i inet danaco_host); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1208
  program: nft
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.1.6"
---

# nft — odczyt reguł nftables i iptables

Polecenie `nft` jest klientem podsystemu nftables jądra Linux: pokazuje tablice, łańcuchy, reguły,
zbiory i liczniki, które faktycznie filtrują i przekierowują ruch. Na serwerach Danaco reguły tworzą
trzy źródła: ufw (łańcuchy `ufw-*` przez iptables-nft), docker (łańcuchy `DOCKER*` w tablicach `filter`,
`nat` i `raw`) oraz własne tablice nftables (na danaco-nexus `inet danaco_nexus_runners`, na
danaco-kvm-gra2 `inet danaco_host` i `inet incus`; tam nie ma ufw, dockera ani fail2ban). `nft` widzi je wszystkie naraz, czego nie daje `ufw status`.

Najważniejsza wiedza: odczyt reguł hosta wymaga roota — bez niego `nft list ruleset` kończy się
`Operation not permitted` i kodem 1, a `iptables -S` kodem 4. Asystent diagnostyki tylko czyta (`sudo
nft list …`, `sudo iptables -S`). Tablic oznaczonych `managed by iptables-nft, do not touch!` nie
zmienia się poleceniami `nft`. Plik reguł `.nft` można sprawdzić bez roota i bez ryzyka w nowej
przestrzeni nazw użytkownika i sieci (`unshare -rn`) — skrypt paczki `scripts/sprawdz-plik-nft.sh`.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `nft` i aliasu `iptables`, jak czytać reguły, jakie są
pułapki i gdzie są szczegóły. Pliki tematyczne, skrypty i przykład są wymienione w sekcji „Pliki
paczki” na końcu.

## 1. Do czego służy `nft` w diagnostyce

- Pełny obraz zapory jądra: tablice, łańcuchy bazowe z hakami, priorytetami i politykami.
- Reguły dotyczące portu, adresu albo interfejsu, z licznikami pakietów i bajtów.
- Przekierowania portów dockera (DNAT w `ip nat`, łańcuch `DOCKER`) i ochrona w `ip raw`.
- Tabela `inet danaco_nexus_runners`: ograniczenia ruchu kont runnerów CI do usług lokalnych.
- Wynik JSON (`-j`) do analizy maszynowej i porównań między serwerami.
- Uchwyty reguł (`-a`) potrzebne do opisu zmian dla Właściciela.
- Sprawdzenie składni pliku `.nft` bez roota w izolowanej przestrzeni nazw.

## 2. Kiedy inny program zamiast `nft`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Stan zapory w języku reguł ufw (porty, polityki, logowanie) | `ufw` (sudo) | czytelniej niż łańcuchy `ufw-*` |
| Blokady z dziennika | `ufw` (skrypt podsumowania), `journalctl -k` | `nft` nie przechowuje historii |
| Reguły zapory hosta danaco-kvm-gra2 | `ssh danaco-kvm-gra2 'sudo -n nft list table inet danaco_host'` | tam zaporą jest wyłącznie nftables; `ufw` i `fail2ban` nie istnieją |
| Porty kontenerów | `docker port`, `docker ps` | nazwy kontenerów zamiast adresów 172.x |
| Gniazda nasłuchujące | `ss -tulpn` | zapora nie mówi, co słucha |
| Śledzenie połączeń | `conntrack` | stan połączeń, nie reguły |
| Reguły w składni iptables | alias `iptables` (`iptables-nft`) | ten sam zestaw reguł, inny zapis |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość (sprawdzone 09.10.2026) |
|---|---|
| Polecenie | `nft`, plik `/danaco-nexus/danaco-programs/bin/nft` → `/usr/sbin/nft` |
| Pakiet | `nftables` 1.1.6 („Commodore Bullmoose #7”), `libnftables1`; obsługa JSON tak, libxtables tak |
| Alias | `iptables`, plik `/danaco-nexus/danaco-programs/bin/iptables` → `/usr/sbin/iptables` → alternatywa `iptables-nft` (iptables 1.8.11, nf_tables) |
| Usługa `nftables` | wyłączona (`/etc/nftables.conf` nie jest ładowany przy starcie) |
| Własna tablica | `inet danaco_nexus_runners` z pliku `/etc/nftables.d/danaco-nexus-runners.nft`, ładowana jednostką `danaco-nexus-2-runners-nft.service` |
| Tablice na danaco-nexus | `ip filter`, `ip6 filter`, `inet danaco_nexus_runners`, `ip nat`, `ip6 nat`, `ip raw` |
| Rozmiar | 6 tablic, 90 łańcuchów, 275 reguł, 564 wiersze `nft list ruleset` |
| Uprawnienia | odczyt reguł hosta tylko przez `sudo`; `--version`, `-V`, `describe` i przestrzeń nazw `unshare -rn` bez roota |
| Dział katalogu | bezpieczeństwo |
| danaco-kvm-gra2 | `/usr/sbin/nft` 1.1.6, `/usr/sbin/iptables` 1.8.11 (nf_tables); tablice `inet incus` (Incus) i `inet danaco_host` (zapora hosta z `/etc/nftables.d/danaco-host.nft`, ładowana włączoną jednostką `nftables.service`); 25 łańcuchów i 54 reguły (13.11.2026); polityka `drop` w łańcuchach `input` i `forward` tablicy `danaco_host`; `iptables -S` pokazuje tylko polityki `ACCEPT` bez reguł |

Wyniki (zrzuty JSON, notatki) zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest
zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
sudo nft list tables
sudo nft list table inet danaco_nexus_runners
sudo nft -a list chain ip filter DOCKER-USER
sudo nft -j list ruleset | python3 -I $SKILL_DIR/scripts/podsumuj-ruleset.py - --ile 10
sudo iptables -L INPUT -n -v --line-numbers
bash $SKILL_DIR/scripts/sprawdz-plik-nft.sh plik.nft --pokaz
```

Pierwsze polecenie wypisuje tablice, drugie jedną tablicę, trzecie łańcuch z uchwytami reguł,
czwarte podsumowuje cały zestaw z licznikami, piąte pokazuje łańcuch `INPUT` w zapisie iptables z
licznikami, szóste sprawdza plik reguł bez roota.

## 5. Polecenia odczytu `nft`

| Polecenie | Co daje |
|---|---|
| `nft list ruleset` | cały zestaw reguł wszystkich tablic |
| `nft list tables` | lista tablic (rodzina, nazwa) |
| `nft list table RODZINA NAZWA` | jedna tablica z łańcuchami, zbiorami i licznikami |
| `nft list chain RODZINA TABLICA ŁAŃCUCH` | jeden łańcuch |
| `nft list chains` | wszystkie łańcuchy z hakami, bez reguł |
| `nft list sets`, `nft list set R T NAZWA` | zbiory i ich elementy |
| `nft list counters`, `nft list counter R T NAZWA` | liczniki nazwane |
| `nft list maps`, `nft list flowtables` | mapy, tablice przepływów |
| `nft describe WYRAŻENIE` | typ danych wyrażenia (np. `tcp dport`) — bez roota |

Rodziny: `ip`, `ip6`, `inet` (IPv4 i IPv6 razem), `arp`, `bridge`, `netdev`.

## 6. Opcje formatowania

| Opcja | Znaczenie |
|---|---|
| `-j`, `--json` | wynik JSON (obiekt `nftables` z tablicą `metainfo`, `table`, `chain`, `rule`, `set`, `counter`) |
| `-a`, `--handle` | uchwyt (`# handle N`) przy każdej regule, łańcuchu i tablicy |
| `-n`, `--numeric` | wszystko liczbowo (porty, protokoły, priorytety) |
| `-y`, `--numeric-priority` | priorytety łańcuchów jako liczby zamiast `filter`, `dstnat` |
| `-s`, `--stateless` | bez liczników i stanu (porównania między serwerami) |
| `-t`, `--terse` | bez zawartości zbiorów |
| `-S`, `--service` | porty jako nazwy usług z `/etc/services` |
| `-c`, `--check` | sprawdzenie poleceń bez wprowadzania zmian (wymaga dostępu do netlink) |
| `-f`, `--file` | odczyt poleceń z pliku |
| `-V` | wersja z opcjami kompilacji |

Pełne opcje i składnia wyrażeń: `references/skladnia-i-odczyt.md`.

## 7. Zmierzone zachowania

| Sytuacja | Wynik |
|---|---|
| `nft list ruleset` na koncie `danaco-official` bez sudo | `Operation not permitted (you must be root)`, `netlink: Error: cache initialization failed`, kod 1 |
| `nft -c -f plik.nft` bez sudo | ten sam błąd netlink — `-c` nie omija wymogu uprawnień |
| `unshare -rn nft -c -f plik.nft` | sprawdzenie składni w nowej przestrzeni nazw, bez roota, bez wpływu na host |
| `iptables -S` bez sudo | `Permission denied (you must be root)`, kod 4 |
| `sudo iptables …` | każde wywołanie poprzedza ostrzeżenie `iptables-legacy tables present` |
| `sudo nft list ruleset` | wiersze `# Warning: table ip filter is managed by iptables-nft, do not touch!` dla 4 tablic |
| tablica `ip nat`, łańcuch `DOCKER` | 9 reguł DNAT (cała tablica 17 reguł), wszystkie dla `ip daddr 127.0.0.1` (demon z `"ip": "127.0.0.1"`) |
| tablica `ip raw`, `PREROUTING` | 22 reguły `drop` dla adresów kontenerów spoza ich mostka |
| `nft -j list ruleset` | jeden wiersz JSON; podsumowanie skryptem paczki w ułamku sekundy |
| `iptables-translate -A INPUT -p tcp --dport 22 -j ACCEPT` | `nft 'add rule ip filter INPUT tcp dport 22 counter accept'` (bez roota) |

## 8. Pułapki

1. **Bez roota nic nie widać.** Komunikat `Operation not permitted` nie znaczy, że zapory brak.
2. **Nie zmieniaj tablic iptables-nft poleceniami `nft`.** Tablice `ip filter`, `ip6 filter`,
   `ip nat`, `ip6 nat` należą do ufw i dockera; zmiana `nft` rozjedzie się z ich stanem.
3. **Kolejność wykonania to priorytety haków, nie kolejność tablic na liście.** Na danaco-kvm-gra2
   pakiet przechodzi przez łańcuchy bazowe tablic `inet incus` i `inet danaco_host`; każdy z nich może go odrzucić.
4. **Polityka `drop` łańcucha bazowego działa tylko w nim.** Pakiet dopuszczony w jednym łańcuchu
   bazowym może być odrzucony w innym o tym samym haku; ostatecznie decyduje każdy z nich.
5. **Docker publikuje porty przez DNAT** w `ip nat` (`PREROUTING` → `DOCKER`), a filtruje w `FORWARD`;
   reguły `INPUT` ufw ich nie obejmują. Dotyczy to wyłącznie danaco-nexus (na danaco-kvm-gra2 nie ma dockera); DNAT dotyczy tam tylko `127.0.0.1`.
6. **Liczniki zerują się przy przeładowaniu reguł** (restart ufw, dockera, jednostki runnerów). Porównuj
   je z czasem startu usług.
7. **`nft list sets` wypisuje też puste tablice** — to nie błąd.
8. **`iptables -L` bez `-n` tłumaczy adresy przez DNS** i może wisieć; zawsze `-n`.
9. **Na hoście istnieją puste tablice iptables-legacy.** Reguły są w odmianie nft; `iptables-legacy`
   nie pokaże ufw ani dockera.

## 9. Alias `iptables` (iptables-nft)

`iptables` na obu serwerach to `iptables-nft` 1.8.11: zapisuje i czyta reguły w tablicach nftables, w
składni iptables. Ten skill obejmuje go jako alias `nft`.

| Polecenie | Co daje |
|---|---|
| `sudo iptables -S [ŁAŃCUCH]` | reguły w postaci poleceń `-A …` |
| `sudo iptables -L ŁAŃCUCH -n -v --line-numbers` | tabela z licznikami pakietów i bajtów i numerami |
| `sudo iptables -t nat -S DOCKER` | przekierowania portów dockera |
| `sudo iptables -t raw -S` | ochrona adresów kontenerów |
| `sudo ip6tables -S` | reguły IPv6 |
| `sudo iptables-save` | cały stan w formacie `iptables-restore` |
| `iptables-translate REGUŁA` | tłumaczenie reguły iptables na `nft` — bez roota |
| `iptables --version` | wersja i odmiana (`nf_tables`) |

Zmiany (`-A`, `-I`, `-D`, `-F`, `-P`, `-X`, `iptables-restore`) są zabronione tak samo jak zmiany `nft`.
Szczegóły i porównanie zapisów: `references/iptables-alias.md`.

## 10. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/podsumuj-ruleset.py` | `[PLIK.json\|-] [--ile N]` | podsumowanie `nft -j list ruleset`: tablice (z oznaczeniem dockera), łańcuchy bazowe z hakiem, priorytetem, polityką i liczbą reguł, zbiory, liczniki nazwane, reguły z największym licznikiem |
| `scripts/sprawdz-plik-nft.sh` | `PLIK.nft [--pokaz\|--json]` | sprawdza składnię w `unshare -rn` (bez roota, bez wpływu na host); opcjonalnie ładuje plik w tej przestrzeni i pokazuje wynik z uchwytami albo JSON |

## 11. Przepisy

Przepisy uruchamiane działają bez roota: wersja, opis typów, tłumaczenie reguł oraz ładowanie
przykładu w izolowanej przestrzeni nazw, która znika po zakończeniu polecenia. Odczyt reguł hosta z
`sudo` jest oznaczony jako przepis bez uruchomienia. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja nft

```bash przepis
nft --version
# oczekiwane: nftables v1.1.6
```

### Przepis 2: opcje kompilacji

```bash przepis
nft -V | grep -E 'json|libxtables'
# oczekiwane: json:
```

### Przepis 3: odczyt reguł hosta bez roota kończy się odmową

```bash przepis
nft list ruleset 2>&1 || echo "kod=$?"
# oczekiwane: Operation not permitted
# oczekiwane: kod=1
```

### Przepis 4: typ danych wyrażenia

```bash przepis
nft describe tcp dport
nft describe ip saddr
# oczekiwane: inet_service
# oczekiwane: ipv4_addr
```

### Przepis 5: składnia pliku reguł bez roota

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-plik-nft.sh $SKILL_DIR/assets/przyklad.nft
# oczekiwane: wynik: składnia poprawna
```

### Przepis 6: błąd składni jest wykrywany

```bash przepis
printf 'table inet x {\n chain c {\n  tcp dport 22 akcept\n }\n}\n' > zly.nft
bash $SKILL_DIR/scripts/sprawdz-plik-nft.sh zly.nft 2>&1 || echo "kod=$?"
# oczekiwane: wynik: błąd składni
# oczekiwane: kod=1
```

### Przepis 7: reguły z uchwytami w izolowanej przestrzeni

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-plik-nft.sh $SKILL_DIR/assets/przyklad.nft --pokaz 2>&1 | grep -E 'chain wejscie|policy drop|@zablokowane'
# oczekiwane: # handle
```

### Przepis 8: podsumowanie wyniku JSON

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-plik-nft.sh $SKILL_DIR/assets/przyklad.nft --json 2> /dev/null \
  | python3 -I $SKILL_DIR/scripts/podsumuj-ruleset.py - --ile 3
# oczekiwane: tablic: 2, łańcuchów: 3, reguł: 12
# oczekiwane: inet proba_filtr wejscie: hak input, priorytet 0, polityka drop, reguł 10
```

### Przepis 9: zbiór i licznik nazwany

```bash przepis
unshare -rn sh -c 'nft -f "$1" && nft list set inet proba_filtr zablokowane && nft list counter inet proba_filtr odrzucone_ssh' sh $SKILL_DIR/assets/przyklad.nft
# oczekiwane: 203.0.113.7
# oczekiwane: packets 0 bytes 0
```

### Przepis 10: wersja aliasu iptables

```bash przepis
iptables --version
# oczekiwane: iptables v1.8.11 (nf_tables)
```

### Przepis 11: iptables bez roota

```bash przepis
iptables -S 2>&1 || echo "kod=$?"
# oczekiwane: you must be root
# oczekiwane: kod=4
```

### Przepis 12: tłumaczenie reguły iptables na nft

```bash przepis
iptables-translate -A INPUT -p tcp --dport 22 -j ACCEPT
iptables-translate -t nat -A PREROUTING -d 127.0.0.1 -p tcp --dport 18080 -j DNAT --to-destination 172.17.0.2:80
# oczekiwane: nft 'add rule ip filter INPUT tcp dport 22 counter accept'
# oczekiwane: dnat to 172.17.0.2:80
```

### Przepis 13: reguła iptables widoczna w nftables

```bash przepis
# opcja-spoza-pomocy: --dport — dopasowanie tcp, podręcznik iptables-extensions(8)
unshare -rn sh -c 'iptables -A INPUT -p tcp --dport 22 -j ACCEPT && iptables -S INPUT && nft list chain ip filter INPUT'
# oczekiwane: -A INPUT -p tcp -m tcp --dport 22 -j ACCEPT
# oczekiwane: tcp dport 22 counter packets 0 bytes 0 accept
```

### Przepis 14: cały zestaw reguł hosta

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo nft list tables
sudo nft -j list ruleset | python3 -I $SKILL_DIR/scripts/podsumuj-ruleset.py - --ile 10
```

### Przepis 15: tablica runnerów i łańcuchy dockera

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo nft list table inet danaco_nexus_runners
sudo nft -a list chain ip filter DOCKER-USER
sudo nft list chain ip nat DOCKER
```

### Przepis 16: łańcuch INPUT z licznikami w zapisie iptables

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo iptables -L INPUT -n -v --line-numbers
sudo iptables -t nat -S DOCKER
```

### Przepis 17: danaco-kvm-gra2 i tablica zapory hosta

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-kvm-gra2 i sudo na zdalnym hoście
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n nft list tables; sudo -n nft list table inet danaco_host'
```

## 12. Wzorce użycia

| Chcę | Zapis |
|---|---|
| wszystkie tablice | `sudo nft list tables` |
| reguły dla portu 5432 | `sudo nft -a list ruleset \| grep -n 'dport 5432'` |
| łańcuchy bazowe i polityki | `sudo nft list chains` |
| podsumowanie z licznikami | `sudo nft -j list ruleset \| python3 -I $SKILL_DIR/scripts/podsumuj-ruleset.py -` |
| porównanie serwerów | `diff <(sudo nft -s list ruleset) <(ssh danaco-kvm-gra2 sudo -n nft -s list ruleset)` |
| przekierowania dockera | `sudo nft list chain ip nat DOCKER` |
| reguły w zapisie iptables | `sudo iptables -S`, `sudo iptables -t nat -S` |
| liczniki polityki INPUT | `sudo iptables -L INPUT -n -v` (pierwszy wiersz) |
| reguły zapory hosta danaco-kvm-gra2 | `ssh danaco-kvm-gra2 sudo -n nft list table inet danaco_host` |
| składnia pliku `.nft` | `bash $SKILL_DIR/scripts/sprawdz-plik-nft.sh plik.nft` |
| reguła iptables w zapisie nft | `iptables-translate -A …` |

## 13. Najczęstsze objawy

| Objaw | Przyczyna | Co sprawdzić |
|---|---|---|
| `Operation not permitted` | brak roota | `sudo nft …` |
| `cache initialization failed` przy `-c` | `-c` też potrzebuje netlink | `scripts/sprawdz-plik-nft.sh` |
| port kontenera osiągalny mimo ufw | DNAT dockera w `ip nat` | `nft list chain ip nat DOCKER`, adres `ip daddr` |
| ruch z runnera CI do usługi lokalnej odrzucany | tabela `danaco_nexus_runners` (`reject with tcp reset`) | `meta skuid` 1400–1402, zakres portów |
| SSH odrzucany na danaco-kvm-gra2 | brak reguły dla interfejsu źródła w łańcuchu `input` (SSH przyjmują `enp6s0` z limitem 60 na minutę, `enp7s0` z sieci 10.10.0.0/24 i `danaco-vrack` z 10.77.0.0/24) | `nft list chain inet danaco_host input`, liczniki reguł |
| liczniki zerowe mimo ruchu | reguły przeładowane niedawno | czas startu ufw, dockera |
| `iptables -L` wisi | tłumaczenie DNS | `-n` |
| różne wyniki `iptables` i `iptables-legacy` | dwie odmiany | obowiązuje `iptables` (nft) |

## 14. Weryfikacja wyniku diagnozy

1. Odczyt objął wszystkie tablice (`list tables`), nie tylko `ip filter`.
2. Dla pytanego ruchu ustalono hak (input, forward, prerouting) i wszystkie łańcuchy bazowe na nim.
3. Dla portów kontenerów sprawdzono `ip nat` (DNAT) i `ip raw`.
4. Liczniki podano z czasem odczytu i informacją o ostatnim przeładowaniu reguł.
5. Na danaco-kvm-gra2 uwzględniono obie tablice (`inet incus` i `inet danaco_host`).
6. Żadne polecenie zmieniające (`nft add`, `delete`, `flush`, `-f` na hoście, `iptables -A/-D/-F`) nie
   zostało wykonane.

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Pokaż wszystkie reguły zapory” | `list tables`, `podsumuj-ruleset.py`, fragmenty `list chain` |
| „Czy port 15432 jest dostępny z zewnątrz?” | `ip nat DOCKER` (adres `127.0.0.1`), reguły `INPUT` ufw, `ss -tlnp` |
| „Ile pakietów odrzuca zapora?” | `iptables -L INPUT -n -v` (polityka DROP), licznik w JSON |
| „Dlaczego runner CI nie łączy się z usługą?” | `list table inet danaco_nexus_runners`, konto (UID 1400–1402), port |
| „Co blokuje ruch na danaco-kvm-gra2?” | `list table inet danaco_host` (łańcuchy `input` i `forward`, liczniki reguł) |
| „Sprawdź mój plik reguł” | `sprawdz-plik-nft.sh plik.nft --pokaz` |
| „Porównaj zapory obu serwerów” | `nft -s list ruleset` na obu i `diff` |

## 16. Raport z diagnozy

Raport dla Właściciela zawiera: host, czas odczytu, listę tablic z liczbą reguł, łańcuchy bazowe
istotne dla pytania (hak, priorytet, polityka), reguły dotyczące pytanego ruchu z uchwytami i
licznikami, wniosek oraz zalecenia (np. regułę w `DOCKER-USER`) z informacją, że żadna zmiana nie
została wykonana. Adresy publiczne z liczników i zbiorów tylko wtedy, gdy są potrzebne do wniosku.

## 17. Czego nie robić

- Nie wykonuj `nft add`, `insert`, `replace`, `delete`, `flush`, `destroy` ani `nft -f` na hoście.
- Nie wykonuj `iptables -A`, `-I`, `-D`, `-R`, `-F`, `-X`, `-P`, `-Z`, `iptables-restore`.
- Nie zeruj liczników (`nft reset counters`, `iptables -Z`) — to też zmiana stanu.
- Nie uruchamiaj `nft monitor` bez limitu czasu (`timeout`).
- Nie ładuj plików prób na hoście; tylko `unshare -rn` albo skrypt paczki.
- Nie przepisuj adresów publicznych ze zbiorów i liczników do dokumentacji.

## 18. Kolejność działań przy każdym zleceniu

1. Ustal host i ruch, którego dotyczy pytanie (kierunek, port, adres, interfejs, konto).
2. `sudo nft list tables` i podsumowanie `podsumuj-ruleset.py`.
3. Wskaż łańcuchy bazowe na właściwym haku i przeczytaj je (`list chain`, `-a`).
4. Dla kontenerów: `ip nat` i `ip raw`; dla ufw: łańcuchy `ufw-user-*` albo skill `ufw`.
5. Liczniki i czas ostatniego przeładowania.
6. Raport z wnioskiem i zaleceniem bez wykonywania zmian.

## 19. Tablica `inet danaco_nexus_runners`

Jedyna tablica na danaco-nexus spoza ufw i dockera. Plik `/etc/nftables.d/danaco-nexus-runners.nft`
ładuje jednostka `danaco-nexus-2-runners-nft.service` (włączona). Zawartość 09.10.2026:

```text
table inet danaco_nexus_runners {
	chain output {
		type filter hook output priority filter; policy accept;
		meta skuid { 1400, 1401, 1402 } ip daddr 127.0.0.0/8 tcp dport { 5433-5434, 5436, 6335-6356, 8000-8999, 9180, 9200-13999 } reject with tcp reset
		meta skuid { 1400, 1401, 1402 } ip6 daddr ::1 tcp dport { … te same porty … } reject with tcp reset
	}
}
```

Znaczenie: procesy kont `nexus-ci` (1400), `nexus-releases` (1401) i `nexus-build` (1402) nie mogą
łączyć się z usługami lokalnymi na wymienionych portach — dostają natychmiastowy `RST`. Objaw po
stronie runnera: `Connection refused` mimo działającej usługi. Polityka łańcucha to `accept`, więc
pozostały ruch tych kont i ruch innych kont przechodzi bez zmian. Tablica nie ma liczników; skutek
widać tylko w zachowaniu połączeń.

## 20. Pytania i odpowiedzi

**Czy `nft list ruleset` coś zmienia?** Nie. Polecenia `list`, `describe` i opcje formatowania tylko
czytają.

**Czy `unshare -rn` może zmienić zaporę hosta?** Nie. Tworzy nową przestrzeń nazw sieci, która ma
własny, pusty zestaw reguł i znika po zakończeniu polecenia.

**Dlaczego tablica `ip filter` ma ostrzeżenie „do not touch”?** Zarządzają nią ufw i docker przez
iptables-nft; zmiana `nft` nie zostałaby uwzględniona w ich stanie.

**Skąd wiadomo, czyje są UID 1400–1402?** Z `getent passwd`: `nexus-ci`, `nexus-releases`,
`nexus-build` (runnery potoku Nexus 2.0).

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/skladnia-i-odczyt.md](references/skladnia-i-odczyt.md) | gdy czytasz reguły nftables, haki i priorytety, JSON, zbiory albo tablice dockera i runnerów |
| [references/iptables-alias.md](references/iptables-alias.md) | gdy pracujesz aliasem `iptables`, porównujesz zapis iptables i nft albo tłumaczysz reguły |
| [scripts/podsumuj-ruleset.py](scripts/podsumuj-ruleset.py) | gdy potrzebujesz zwięzłego podsumowania wyniku `nft -j list ruleset` |
| [scripts/sprawdz-plik-nft.sh](scripts/sprawdz-plik-nft.sh) | gdy sprawdzasz plik reguł `.nft` bez roota i bez wpływu na host |
| [assets/przyklad.nft](assets/przyklad.nft) | gdy pokazujesz albo sprawdzasz odczyt reguł na wzorcowym zestawie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nft` · danaco-id-1208 · plik `SKILL.md`
