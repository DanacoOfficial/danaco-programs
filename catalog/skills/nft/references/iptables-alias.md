---
skill: nft
danaco-id: danaco-id-1208
program: nft
plik: references/iptables-alias.md
temat: "Alias iptables (iptables-nft 1.8.11): odczyt -S i -L -n -v, tablice nat i raw dockera, ip6tables, iptables-save, odmiana legacy, tłumaczenie reguł na nft i porównanie zapisów"
---

# Alias iptables (iptables-nft)

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy reguły trzeba odczytać w składni iptables (tak opisuje je dokumentacja ufw i
dockera), gdy potrzebne są liczniki w czytelnej tabeli (`-L -n -v`), gdy trzeba przetłumaczyć regułę
iptables na nftables albo wyjaśnić ostrzeżenie o tablicach iptables-legacy.

## 1. Co to jest `iptables` na tych serwerach

| Rzecz | Wartość (09.10.2026, oba serwery) |
|---|---|
| Polecenie katalogu | `/danaco-nexus/danaco-programs/bin/iptables` → `/usr/sbin/iptables` |
| Alternatywa | `/etc/alternatives/iptables` → `/usr/sbin/iptables-nft` (tryb auto) |
| Wersja | `iptables v1.8.11 (nf_tables)` |
| Pakiet | `iptables` |
| Pozostałe polecenia | `ip6tables`, `iptables-save`, `iptables-restore`, `iptables-translate`, `iptables-restore-translate`, `iptables-legacy`, `iptables-apply` |

`iptables-nft` zapisuje reguły jako reguły nftables w tablicach `ip filter`, `ip nat`, `ip raw` (i
`ip6 …` dla `ip6tables`). To te same reguły, które pokazuje `sudo nft list ruleset` — tylko w innym
zapisie. Reguły ufw i dockera powstają właśnie tą drogą.

## 2. Odczyt

| Polecenie | Co daje |
|---|---|
| `sudo iptables -S` | wszystkie łańcuchy tablicy `filter` jako polecenia `-P`, `-N`, `-A` |
| `sudo iptables -S ŁAŃCUCH` | jeden łańcuch, np. `ufw-user-input`, `DOCKER-USER` |
| `sudo iptables -L ŁAŃCUCH -n -v --line-numbers` | tabela: numer, pakiety, bajty, cel, protokół, interfejsy, adresy, dopasowania |
| `sudo iptables -t nat -S` | tablica `nat` (DNAT i maskarada dockera) |
| `sudo iptables -t raw -S` | tablica `raw` (ochrona adresów kontenerów) |
| `sudo ip6tables -S` | reguły IPv6 (łańcuchy `ufw6-*`) |
| `sudo iptables-save` | cały stan wszystkich tablic w formacie `iptables-restore`, z licznikami `[pakiety:bajty]` przy `-c` |

Nagłówek `-L … -v` zawiera licznik polityki, np. `Chain INPUT (policy DROP 31803 packets, 3142K bytes)` —
tyle pakietów odrzuciła polityka domyślna od ostatniego przeładowania. To najprostsza miara ruchu
zablokowanego przez zaporę (dziennik ufw jest próbką z limitem).

Opcja `-n` jest obowiązkowa: bez niej `iptables -L` tłumaczy adresy przez DNS i potrafi wisieć.

## 3. Bez roota

| Polecenie | Wynik bez roota |
|---|---|
| `iptables --version` | działa |
| `iptables -S`, `-L` | `Could not fetch rule set generation id: Permission denied (you must be root)`, kod 4 |
| `iptables-translate …` | działa — tłumaczy tekst, nie czyta jądra |
| `unshare -rn sh -c 'iptables …'` | działa w nowej, pustej przestrzeni sieci (próby składni) |

## 4. Ostrzeżenie o tablicach legacy

Każde wywołanie `sudo iptables` na danaco-nexus wypisuje:

```text
# Warning: iptables-legacy tables present, use iptables-legacy to see them
```

W jądrze istnieją też tablice starej odmiany (xtables), ale są puste (`sudo iptables-legacy -S` pokazuje
same polityki `ACCEPT`). Reguły ufw i dockera są w odmianie nft. Ostrzeżenie nie oznacza problemu; nie
mieszaj wyników obu odmian w raporcie.

## 5. Ten sam zestaw w obu zapisach

| iptables (`-S`) | nftables (`nft list`) |
|---|---|
| `-P INPUT DROP` | `chain INPUT { type filter hook input priority filter; policy drop; }` |
| `-A ufw-user-input -p tcp -m tcp --dport 22 -j ACCEPT` | `tcp dport 22 counter accept` w łańcuchu `ufw-user-input` |
| `-A ufw-user-input -i danaco-vrack -p tcp -m tcp --dport 9180 -j ACCEPT` | `iifname "danaco-vrack" tcp dport 9180 counter accept` |
| `-A ufw-after-logging-input -m limit --limit 3/min --limit-burst 10 -j LOG --log-prefix "[UFW BLOCK] "` | `limit rate 3/minute burst 10 packets counter log prefix "[UFW BLOCK] "` |
| `-t nat -A DOCKER -d 127.0.0.1/32 ! -i docker0 -p tcp -m tcp --dport 15432 -j DNAT --to-destination 172.17.0.4:5432` | `ip daddr 127.0.0.1 iifname != "docker0" tcp dport 15432 counter dnat to 172.17.0.4:5432` |
| `-t raw -A PREROUTING -d 172.17.0.2/32 ! -i docker0 -j DROP` | `ip daddr 172.17.0.2 iifname != "docker0" counter drop` |

Liczniki: w `nft` są widoczne przy regule (`counter packets … bytes …`), w iptables przez `-L -v`
albo `iptables-save -c`.

## 6. Tłumaczenie reguł

`iptables-translate` zamienia regułę iptables na polecenie `nft` bez dostępu do jądra:

```bash
iptables-translate -A INPUT -p tcp --dport 22 -j ACCEPT
# nft 'add rule ip filter INPUT tcp dport 22 counter accept'
iptables-translate -t nat -A PREROUTING -d 127.0.0.1 -p tcp --dport 18080 -j DNAT --to-destination 172.17.0.2:80
```

Przydaje się, gdy dokumentacja (np. dockera) podaje regułę w składni iptables, a raport ma ją pokazać
w zapisie nft. Wynik jest tylko tekstem — nie wolno go wykonywać na hoście. Dopasowania bez
odpowiednika nft tłumacz zwraca jako komentarz albo `xt match`.

## 7. Zmiany — zakaz

Polecenia `iptables -A`, `-I`, `-D`, `-R`, `-F`, `-X`, `-N`, `-P`, `-Z` (zerowanie liczników),
`iptables-restore` i `iptables-apply` zmieniają stan zapory. Na tych serwerach reguły należą do ufw i
dockera: ręczna zmiana zostanie nadpisana przy ich przeładowaniu albo rozjedzie się z ich stanem.
Asystent diagnostyki opisuje zalecaną regułę (z miejscem — zwykle `DOCKER-USER` dla ruchu do kontenerów
albo reguła ufw dla ruchu do hosta) i zostawia wykonanie Właścicielowi.

## 8. danaco-kvm-gra2

Ten sam `iptables` 1.8.11 (nf_tables). Reguły hosta są natywnymi tablicami nftables (`inet incus`, `inet danaco_host`),
więc `iptables -S` pokazuje tam tylko polityki `ACCEPT` bez reguł; zaporę opisuje `nft list table inet danaco_host`.
Odczyt: `ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n iptables -S; sudo -n iptables -t nat -S'`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nft` · danaco-id-1208 · plik `references/iptables-alias.md`
