---
name: headscale
description: "Prowadzi własny serwer koordynacji sieci Tailscale (Headscale 0.29.4): użytkownicy, klucze rejestracyjne węzłów, tagi serwerów, lista i wygaszanie węzłów, polityka dostępu ACL z kontrolą przed wdrożeniem, klucze API, wbudowany przekaźnik DERP. Używaj zawsze, gdy klient chce prywatnej sieci VPN WireGuard między serwerami, laptopami i urządzeniami bez konta w chmurze Tailscale, trzeba dołączyć nowe urządzenie kluczem, odciąć zgubiony laptop, zaprojektować albo przetestować reguły, kto do czego ma dostęp, albo zdiagnozować, czemu węzeł nie widzi innego."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0277
  program: headscale
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.29.4"
---

# headscale

Headscale zastępuje usługę `login.tailscale.com`: rejestruje węzły, rozdaje im klucze i mapę sieci,
wymusza politykę ACL i może sam być przekaźnikiem DERP. Ruch między węzłami idzie bezpośrednio
(WireGuard) — serwer zna klucze i listę węzłów, nie widzi treści. Klientem jest `tailscale`
z demonem `tailscaled` i opcją `--login-server`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `headscale` → `/danaco-nexus/danaco-programs/bin/headscale` |
| wersja | v0.29.4 |
| konfiguracja | zawsze `--config plik.yaml` (domyślny `/etc/headscale/config.yaml` nie istnieje) |
| polecenia administracyjne | łączą się z działającym serwerem przez `unix_socket` z konfiguracji |
| sieć do prób | `scripts/siec-proba.sh` — serwer i węzły `tailscaled` bez roota na 127.0.0.1 |
| czas | serwer gotowy w 0,2 s; dwa węzły w 11 s, trzy w 17 s |

Kiedy co innego: dostęp do jednego serwera z publicznym SSH — `ssh`; tunel do jednej usługi —
`ssh -L` albo `autossh`; strona dla świata — `caddy`; synchronizacja plików między urządzeniami —
`syncthing`; klient sieci i jego stan — `tailscale`.

## Konfiguracja, która startuje

Minimum: adresy nasłuchu na 127.0.0.1, `unix_socket`, klucze, SQLite, **`prefixes`** (bez nich
„no IPv4 or IPv6 prefix configured”), **mapa DERP** (bez niej „initial DERPMap is empty”) i
**`dns.nameservers.global`** przy `override_local_dns: false`. `headscale configtest` nie wykrywa
braku tych sekcji — błąd wychodzi dopiero przy `serve`. Pełny wzór generuje
`scripts/siec-proba.sh` (plik `hs.yaml`); gotowość: trzy wiersze `listening and serving`
w dzienniku (HTTP, gRPC, metryki). Ścieżki gniazd mają limit 107 bajtów — w głębokich katalogach
podawaj je względnie.

## Przepisy

### Użytkownicy i klucze rejestracyjne

```bash przepis
"$SKILL_DIR/scripts/siec-proba.sh" start 38730 > /dev/null
trap '"$SKILL_DIR/scripts/siec-proba.sh" stop > /dev/null' EXIT
H="headscale --config hs.yaml"
$H users create anna -o json | python3 -c 'import json, sys; print("uzytkownik:", json.load(sys.stdin)["name"])'
$H preauthkeys create --user anna --expiration 1h > blad.txt 2>&1 || grep -o 'strconv.ParseUint: parsing "anna"' blad.txt
id=$($H users list -o json | python3 -c 'import json, sys; print([u["id"] for u in json.load(sys.stdin) if u["name"] == "anna"][0])')
$H preauthkeys create --user "$id" --expiration 1h -o json | python3 -c 'import json, sys; print(json.load(sys.stdin)["key"][:11])'
# oczekiwane: uzytkownik: anna
# oczekiwane: strconv.ParseUint: parsing "anna"
# oczekiwane: hskey-auth-
```

`--user` w `preauthkeys` to **identyfikator liczbowy**. Naiwne `| tail -1` zapisze komunikat błędu
jako „klucz”, a `tailscale up` odpowie wtedy `invalid pre auth key` — zawsze `-o json`.

### Kontrola polityki przed wdrożeniem

```bash przepis
"$SKILL_DIR/scripts/siec-proba.sh" start 38740 > /dev/null
trap '"$SKILL_DIR/scripts/siec-proba.sh" stop > /dev/null' EXIT
cp "$SKILL_DIR/assets/polityka.hujson" .
headscale --config hs.yaml policy check --file polityka.hujson
echo '{"acls":[{"action":"accept","src":["group:brak"],"dst":["*:*"]}]}' > zla.hujson
headscale --config hs.yaml policy check --file zla.hujson > blad.txt 2>&1 || grep -o 'group not defined in policy: "group:brak"' blad.txt
# oczekiwane: Policy is valid
# oczekiwane: group not defined in policy: "group:brak"
```

### Węzły w sieci i węzeł serwerowy z tagiem

```bash przepis
# limit: 180
"$SKILL_DIR/scripts/siec-proba.sh" start 38750 laptop serwer:admin:tag:serwer > /dev/null
trap '"$SKILL_DIR/scripts/siec-proba.sh" stop > /dev/null' EXIT
headscale --config hs.yaml nodes list -o json | python3 -c '
import json, sys
for n in json.load(sys.stdin):
    print(n["given_name"], n["ip_addresses"][0], "online" if n.get("online") else "offline", ",".join(n.get("tags") or []) or n["user"]["name"])'
# oczekiwane: laptop 100.64.0.1 online admin
# oczekiwane: serwer 100.64.0.2 online tag:serwer
```

Węzeł zarejestrowany kluczem z `--tags` należy do tagu, nie do osoby — odejście pracownika nie
odcina serwera. W tabeli `nodes list` widać go jako użytkownika `tagged-devices`.

### Macierz ACL: kto do czego dochodzi

```bash przepis
# limit: 300
cp "$SKILL_DIR/assets/polityka.hujson" .
"$SKILL_DIR/scripts/siec-proba.sh" start 38760 laptop:anna serwer:anna:tag:serwer gosc:gosc > /dev/null
python3 -m http.server 38799 --bind 127.0.0.1 > /dev/null 2>&1 & www=$!
trap 'kill $www; "$SKILL_DIR/scripts/siec-proba.sh" stop > /dev/null' EXIT
ip=$(tailscale --socket=siec/serwer/s.sock ip -4)
for z in laptop gosc; do
  wynik=odrzucone
  for _ in $(seq 8); do curl -s -o /dev/null --max-time 3 -x "socks5h://$(cat siec/$z/socks)" "http://$ip:38799/" && { wynik=200; break; }; done
  echo "$z -> serwer:38799 $wynik"
done
tailscale --socket=siec/gosc/s.sock ping -c 1 "$ip" > ping.txt 2>&1 || tail -1 ping.txt
# oczekiwane: laptop -> serwer:38799 200
# oczekiwane: gosc -> serwer:38799 odrzucone
# oczekiwane: no matching peer
```

Z polityką w pliku obowiązuje „domyślnie zabronione”: przechodzi tylko ruch pasujący do reguły
`accept`, reguły są kierunkowe, a węzeł bez reguły nie widzi celu wcale (`no matching peer`).
Pierwsze połączenia po rejestracji potrafią nie dojść przez kilka sekund — testuj z ponowieniami.

## Polityka: zasady projektowania

- Ludzie w grupach (`"group:admini": ["anna@"]` — użytkownik headscale z `@`), maszyny z tagami
  (`tag:serwer`, `tag:baza`); właściciele tagów w `tagOwners`.
- Reguły grupa → tag:port, porty jawnie (`tag:baza:5432`); `*` tylko dla `autogroup:self`.
- Bez sekcji `policy` headscale przepuszcza wszystko między wszystkimi — w sieci klienta rzadko
  właściwe (laptop gościa widzi bazę).
- Zmiana pliku polityki nie działa sama: `policy check`, potem `kill -HUP <PID headscale>`
  (dziennik: `Policy reload completed with changes`), węzły dostają nową mapę po 5–10 s.

## Klucze i cykl życia węzłów

- Klucze rejestracyjne krótkie (`--expiration 1h`) i jednorazowe; `--reusable` tylko do
  automatycznego wdrażania wielu maszyn, `--ephemeral` dla maszyn chwilowych (CI).
- `headscale apikeys create` daje klucz `hskey-api-…` z pełną administracją — wyświetlany raz,
  przechowuj jak hasło roota; `apikeys list` pokazuje tylko prefiks.
- Zgubione urządzenie: `nodes expire -i ID` (wymusza ponowne logowanie) albo `nodes delete -i ID`.

## Produkcja u klienta

`server_url: https://vpn.klient.pl` za `caddy`, headscale na 127.0.0.1; DERP osiągalny z internetu
(publiczny `stun_listen_addr`, UDP 3478) albo zewnętrzna mapa w `derp.urls`; MagicDNS
(`magic_dns: true`, `base_domain`); kopia `db.sqlite` i plików `*.key` (bez kluczy węzły rejestrują
się od nowa); jednostka systemd.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `strconv.ParseUint: parsing "anna"` | nazwa zamiast ID w `--user` | ID z `users list -o json` |
| `no IPv4 or IPv6 prefix configured` | brak `prefixes` | sekcja `prefixes` |
| `initial DERPMap is empty` | brak DERP | wbudowany DERP albo `derp.urls` |
| `configtest` przechodzi, `serve` pada | `configtest` nie sprawdza sekcji sieci | próbny start i dziennik |
| polecenia `users`, `nodes` nie działają | serwer nie działa albo inne gniazdo | ta sama konfiguracja co `serve` |
| zmiana polityki bez efektu | plik nie jest przeładowywany | `kill -HUP` |
| `no matching peer` | polityka nie daje drogi do celu | reguła `accept` albo to zamierzone |

## Pliki paczki

- `scripts/siec-proba.sh` — sięgaj po niego, gdy trzeba sprawdzić konfigurację, klucze, politykę
  albo cały przepływ rejestracji na sieci próbnej bez roota.
- `assets/polityka.hujson` — wzorzec polityki: grupa administratorów, tag serwera, dostęp tylko do
  jednego portu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `headscale` · danaco-id-0277 · plik `SKILL.md`
