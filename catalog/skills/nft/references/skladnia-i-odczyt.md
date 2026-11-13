---
skill: nft
danaco-id: danaco-id-1208
program: nft
plik: references/skladnia-i-odczyt.md
temat: "Czytanie reguł nftables: rodziny, haki i priorytety, łańcuchy bazowe i zwykłe, wyrażenia, zbiory, liczniki, JSON oraz tablice ufw i dockera na danaco-nexus oraz tablice hosta danaco-kvm-gra2"
---

# Czytanie reguł nftables

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wynik `sudo nft list ruleset` trzeba zrozumieć i wyjaśnić w raporcie: który
łańcuch decyduje o pakiecie, w jakiej kolejności działają tablice ufw i dockera (danaco-nexus) oraz nftables hosta (danaco-kvm-gra2), co oznaczają
wyrażenia reguł, zbiory i liczniki, oraz jak czytać wynik JSON.

## 1. Budowa zestawu reguł

```text
table RODZINA NAZWA {
	set NAZWA { type …; elements = { … } }
	counter NAZWA { packets N bytes M }
	chain NAZWA {
		type filter|nat|route hook HAK priority PRIORYTET; policy accept|drop;
		WYRAŻENIA … WERDYKT
	}
}
```

- **Łańcuch bazowy** ma wiersz `type … hook … priority …` — jądro wywołuje go dla każdego pakietu na
  danym haku. **Łańcuch zwykły** (bez `hook`) działa tylko po `jump` albo `goto` z innego łańcucha.
- **Polityka** (`policy`) to werdykt dla pakietu, który przeszedł cały łańcuch bazowy bez decyzji.
- **Werdykty**: `accept` (kończy łańcuch bazowy, pakiet idzie do następnego łańcucha bazowego na tym
  haku), `drop`, `reject` (z odpowiedzią), `jump` (powrót po końcu łańcucha), `goto` (bez powrotu),
  `return`.

## 2. Haki i priorytety

| Hak | Ruch |
|---|---|
| `prerouting` | każdy pakiet przychodzący przed decyzją o trasie (DNAT dockera, `raw`) |
| `input` | pakiety do procesów hosta (SSH, Caddy) |
| `forward` | pakiety trasowane, np. do kontenerów |
| `output` | pakiety wysyłane przez procesy hosta (tablica runnerów) |
| `postrouting` | po decyzji o trasie (SNAT, maskarada dockera) |

Na jednym haku może być wiele łańcuchów bazowych; działają w kolejności rosnącego priorytetu. Nazwy
priorytetów: `raw` (-300), `mangle` (-150), `dstnat` (-100), `filter` (0), `security` (50), `srcnat`
(100). Opcja `-y` pokazuje liczby.

Pakiet zaakceptowany w jednym łańcuchu bazowym nadal przechodzi przez kolejne łańcuchy bazowe tego haka;
odrzucenie (`drop`) w którymkolwiek kończy jego drogę.

## 3. Kolejność na serwerach Danaco

**danaco-nexus, ruch przychodzący do usług hosta (port 22, 80, 443):**

1. `ip raw PREROUTING` (priorytet -300) — reguły dockera odrzucające bezpośredni dostęp do adresów
   kontenerów spoza ich mostka.
2. `ip nat PREROUTING` (-100) — skok do `DOCKER` dla adresów lokalnych (DNAT portów kontenerów
   opublikowanych na `127.0.0.1`).
3. `ip filter INPUT` (0, polityka `drop`) — łańcuchy ufw: `ufw-before-*`, `ufw-user-input` (reguły
   `ufw allow`), `ufw-after-*`, zapis `[UFW BLOCK]`.

**Ruch do kontenerów:** `prerouting` (DNAT) → `ip filter FORWARD` (polityka `drop`) → `DOCKER-USER`
(pusty) → `DOCKER-FORWARD` (`DOCKER-CT`, `DOCKER-INTERNAL`, `DOCKER-BRIDGE`, akceptacja z mostków) →
łańcuchy `ufw-*-forward`.

**Ruch wychodzący procesów:** `inet danaco_nexus_runners output` (0) dla kont runnerów, `ip filter
OUTPUT` (łańcuchy `ufw-*-output`), `ip nat OUTPUT` (DNAT dockera dla połączeń lokalnych).

**danaco-kvm-gra2, ruch przychodzący:** `inet danaco_host input` (hak `input`, polityka `drop`; dopuszcza SSH z `enp6s0` z limitem,
z `enp7s0` i z `danaco-vrack`, WireGuard UDP 51820 z `enp6s0` oraz ICMP); ruch do kontenerów przechodzi przez `inet danaco_host forward` i tablicę `inet incus`.

## 4. Wyrażenia spotykane w regułach

| Wyrażenie | Znaczenie |
|---|---|
| `iif "lo"`, `iifname "br-…"`, `oifname` | interfejs wejściowy lub wyjściowy (`iif` po indeksie, `iifname` po nazwie) |
| `ip saddr`, `ip daddr`, `ip6 saddr` | adres źródłowy lub docelowy |
| `tcp dport 22`, `udp dport { 80, 443 }`, `th dport` | port docelowy; nawiasy klamrowe to zbiór anonimowy |
| `ct state established,related` | połączenia nawiązane (śledzenie połączeń) |
| `ct state invalid` | pakiety niepasujące do żadnego połączenia |
| `meta skuid 1400` | UID procesu wysyłającego (tylko `output`) |
| `meta l4proto tcp` | protokół warstwy 4 niezależnie od IPv4/IPv6 |
| `limit rate 3/minute burst 10 packets` | ograniczenie częstości (zapis dziennika ufw) |
| `counter packets N bytes M` | licznik anonimowy przy regule |
| `log prefix "[UFW BLOCK] "` | zapis do dziennika jądra |
| `ip saddr @nazwa` | adres w zbiorze nazwanym |
| `dnat to 172.17.0.2:80` | przekierowanie (NAT docelowy) |
| `reject with tcp reset` | odrzucenie z pakietem RST |
| `xt match "…"`, `xt target "…"` | dopasowanie iptables bez odpowiednika nft — czytaj przez `iptables -S` |

`nft describe WYRAŻENIE` (bez roota) podaje typ danych, np. `tcp dport` → `inet_service`, `ip saddr` →
`ipv4_addr`.

## 5. Zbiory i liczniki

- Zbiór nazwany (`set`) ma typ (`ipv4_addr`, `inet_service`), flagi (`interval` dla zakresów, `timeout`
  dla wpisów wygasających) i elementy. Zbiory zapory hosta danaco-kvm-gra2 (`@kontenery`, `@kontenery_kvm`, `@kontenery_dev`, `@kontenery_projektow`) grupują adresy kontenerów Incus:
  reguły `forward` odwołują się do nich przez `ip saddr @kontenery`; liczba elementów zbioru to liczba adresów w grupie.
- Licznik anonimowy (`counter` w regule) liczy pakiety i bajty, które dopasowały regułę.
- Licznik nazwany (`counter NAZWA`) można odczytać osobno: `nft list counter R T NAZWA`.
- Liczniki zerują się przy przeładowaniu tablicy (ufw reload, restart dockera) — podawaj czas odczytu.

## 6. Wynik JSON

`nft -j list ruleset` daje obiekt:

```json
{"nftables": [
  {"metainfo": {"version": "1.1.6", "json_schema_version": 1}},
  {"table": {"family": "inet", "name": "proba_filtr", "handle": 1}},
  {"chain": {"family": "inet", "table": "proba_filtr", "name": "wejscie", "handle": 1,
             "type": "filter", "hook": "input", "prio": 0, "policy": "drop"}},
  {"rule": {"family": "inet", "table": "proba_filtr", "chain": "wejscie", "handle": 8,
            "expr": [{"match": {…}}, {"counter": {"packets": 0, "bytes": 0}}, {"drop": null}]}}
]}
```

Reguły mają pole `handle` zawsze (także bez `-a`), a wyrażenia jako listę słowników. Skrypt
`scripts/podsumuj-ruleset.py` liczy z tego tablice, łańcuchy bazowe, reguły i największe liczniki.

## 7. Uchwyty

Uchwyt (`# handle N` przy `-a`) jest stałym identyfikatorem reguły w obrębie tablicy do czasu jej
usunięcia; zmiany typu `nft delete rule … handle N` posługują się nim. W raporcie podawaj uchwyt razem
z treścią reguły, bo przy przeładowaniu tablicy uchwyty się zmieniają.

## 8. Sprawdzanie plików reguł bez roota

`nft -c` (sprawdzenie) potrzebuje połączenia netlink, więc bez roota kończy się `Operation not
permitted`. Obejście bez roota i bez wpływu na host: nowa przestrzeń nazw użytkownika i sieci, w której
konto jest „rootem” tylko dla własnej, pustej sieci:

```bash
unshare -rn nft -c -f plik.nft
unshare -rn sh -c 'nft -f plik.nft && nft -a list ruleset'
```

Skrypt `scripts/sprawdz-plik-nft.sh` robi to samo z czytelnym wynikiem. Ograniczenie: w nowej
przestrzeni nie ma interfejsów hosta, więc reguła z `iif "enp6s0"` kończy się błędem `Interface does
not exist`, a ta sama reguła z `iifname "enp6s0"` przechodzi (sprawdzone 09.10.2026).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nft` · danaco-id-1208 · plik `references/skladnia-i-odczyt.md`
