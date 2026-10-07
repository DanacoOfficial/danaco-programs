---
name: tailscale-headscale
description: Własna sieć mesh VPN (WireGuard) między serwerami i urządzeniami klienta — headscale to otwarty, samodzielnie hostowany serwer koordynujący (zamiennik SaaS login.tailscale.com), tailscale/tailscaled to klient i demon łączący maszynę z tą siecią. Sięgaj po ten skill, gdy trzeba połączyć kilka maszyn klienta (serwery, laptopy, urządzenia) w jedną prywatną, szyfrowaną sieć z własną kontrolą nad kontami, kluczami i regułami dostępu (ACL), bez płacenia za konto w chmurze Tailscale i bez przechodzenia ruchu przez infrastrukturę firmy trzeciej. W piaskownicy agenta cały mechanizm (serwer + rejestracja węzłów + realne połączenie peer-to-peer + Taildrop) działa w pełni lokalnie na jednej maszynie (pętla zwrotna, zero zależności od internetu) — to zarówno użyteczny wzorzec sam w sobie (mesh testowy/deweloperski), jak i sposób na sprawdzenie mechaniki przed wdrożeniem prawdziwego headscale na docelowym, stale działającym serwerze z publiczną domeną.
license: headscale — licencja BSD 3-Clause (projekt społecznościowy github.com/juanfont/headscale, NIE jest oficjalnym produktem firmy Tailscale Inc.). Klient tailscale/tailscaled — licencja BSD 3-Clause (otwarta część kodu z github.com/tailscale/tailscale, potwierdzone poleceniem `tailscale licenses`). Oba składniki bez ograniczeń użycia komercyjnego.
---

# tailscale-headscale — własna sieć mesh VPN (headscale 0.29.4, tailscale 1.102.4)

## 1. Co to jest i kiedy sięgać

- **headscale** — samodzielnie hostowany serwer koordynujący (zamiennik `login.tailscale.com`):
  użytkownicy, klucze rejestracyjne, węzły, **polityka ACL**, wbudowany przekaźnik DERP.
- **tailscaled** — demon utrzymujący tunele WireGuard; **tailscale** — CLI sterujące demonem
  (przez `--socket=`).
Ruch między węzłami idzie bezpośrednio (peer-to-peer, WireGuard), a gdy NAT nie pozwala — przez
DERP. Serwer koordynujący zna klucze i listę węzłów, nie widzi treści ruchu.

**Kiedy nie:** jedna maszyna, dostęp okazjonalny → `ssh`; tunel do jednej usługi →
`autossh` (`polaczenia-i-przesyl-danych`); pliki masowo → `rsync`/`rclone`; strona WWW na świat →
`caddy`. Na tym serwerze cały mesh testujesz na pętli zwrotnej; produkcyjny headscale działa na
stałym hoście klienta z domeną.

## 2. Instancja próbna (sprawdzone 01–02.10.2026)

### Konfiguracja minimalna, która startuje
```yaml
server_url: http://127.0.0.1:PORT_HTTP
listen_addr: 127.0.0.1:PORT_HTTP
metrics_listen_addr: 127.0.0.1:PORT_METR
grpc_listen_addr: 127.0.0.1:PORT_GRPC
grpc_allow_insecure: true
unix_socket: /KAT/hs/headscale.sock
private_key_path: /KAT/hs/private.key
noise:
  private_key_path: /KAT/hs/noise_private.key
database:
  type: sqlite
  sqlite:
    path: /KAT/hs/db.sqlite
prefixes:                      # wymagane: „no IPv4 or IPv6 prefix configured”
  v4: 100.64.0.0/10
  v6: fd7a:115c:a1e0::/48
derp:                          # wymagane: „initial DERPMap is empty”
  server:
    enabled: true
    region_id: 999
    region_code: "danaco"
    region_name: "Danaco"
    stun_listen_addr: "127.0.0.1:PORT_STUN"
    private_key_path: /KAT/hs/derp.key
    automatically_add_embedded_derp_region: true
  urls: []
  paths: []
  auto_update_enabled: false
dns:                           # override_local_dns: false + nameservers.global razem, inaczej nie startuje
  magic_dns: false
  override_local_dns: false
  base_domain: danaco-test.internal
  nameservers:
    global: [1.1.1.1]
policy:
  mode: file
  path: /KAT/polityka.hujson
```
- `headscale --config hs.yaml configtest` łapie składnię, ale **nie** brak `prefixes`/DERP/DNS —
  te błędy wychodzą dopiero przy `serve`. Pewny test: start i `grep -c 'listening and serving'`
  w logu = 3 (HTTP, gRPC, metryki); gotowość ~0,2 s.
- Domyślna konfiguracja `/etc/headscale/config.yaml` nie istnieje — zawsze `--config`.
- Wszystkie porty na `127.0.0.1` z puli zadania; zatrzymanie po PID (`kill $(cat hs.pid)`).

### Użytkownicy, klucze, węzły
```bash
H="headscale --config hs.yaml"
$H users create admin; $H users create gosc
UA=$($H users list -o json | python3 -c "import json,sys;print([u['id'] for u in json.load(sys.stdin) if u['name']=='admin'][0])")
umask 077
$H preauthkeys create --user $UA --expiration 1h -o json | python3 -c "import json,sys;print(json.load(sys.stdin)['key'])" > klucz_a
$H preauthkeys create --user $UA --expiration 1h --tags tag:serwer -o json | python3 -c "import json,sys;print(json.load(sys.stdin)['key'])" > klucz_b
tailscaled --tun=userspace-networking --socket=$PWD/a/s.sock --state=$PWD/a/st --statedir=$PWD/a \
  --port=PORT_WG_A --socks5-server=127.0.0.1:PORT_SOCKS_A > a.log 2>&1 & echo $! > a.pid
timeout 20 tailscale --socket=$PWD/a/s.sock up --login-server=http://127.0.0.1:PORT_HTTP \
  --authkey="$(< klucz_a)" --hostname=wezel-a --timeout=15s
```
Pułapki (sprawdzone):
- `--user` w `preauthkeys create` to **ID liczbowe** — nazwa daje błąd
  `strconv.ParseUint: parsing "admin"`, a naiwne `| tail -1` zapisze tekst błędu jako „klucz”
  (`tailscale up` → `invalid pre auth key`). Zawsze `-o json`.
- `tailscale up` bez `--timeout` potrafi wisieć przy złym serwerze; z `--timeout=15s` kończy się
  `timeout waiting for Tailscale service to enter a Running state`. Sukces jest cichy (rc 0).
- `--tun=userspace-networking` — bez roota i bez TUN; ruch wychodzący z hosta do sieci mesh
  tylko przez proxy demona (`--socks5-server=` / `--outbound-http-proxy-listen=`), przychodzący na
  adres węzła jest przekazywany do `127.0.0.1:port` hosta.
- `--statedir` (katalog) jest potrzebny dla Taildrop; sam `--state` → `Taildrop disabled; no
  storage directory`.
- Każdy demon: własne `--socket`, `--state`, `--port`. Węzeł z kluczem z `--tags` należy do
  `tagged-devices`, nie do użytkownika (kolumna User w `nodes list`).

Pomiary: start demona + `up` do `BackendState: Running` ~5,8 s; trzy węzły zarejestrowane w ~10 s;
`tailscale ping` między węzłami: `pong from wezel-b (100.64.0.2) via 127.0.0.1:PORT in 0s`
(połączenie bezpośrednie, nie DERP); cała instancja z dwoma węzłami 688 KB na dysku.

## 3. Polityka dostępu (ACL) — wiedza kluczowa dla bezpieczeństwa

Z polityką w pliku obowiązuje zasada **domyślnie wszystko zabronione** — ruch przechodzi tylko,
gdy pasuje do reguły `accept`. Bez sekcji `policy` headscale przepuszcza wszystko między
wszystkimi węzłami — w sieci klienta to rzadko jest właściwe (laptop gościa widzi serwer bazy).

### Wzorzec (`proby/polityka-przyklad.hujson`)
```hujson
{
  "groups":    { "group:admini": ["admin@"] },          // użytkownik headscale = "nazwa@"
  "tagOwners": { "tag:serwer": ["group:admini"] },      // kto może nadawać tag
  "acls": [
    { "action": "accept", "src": ["group:admini"],     "dst": ["tag:serwer:13166"] },
    { "action": "accept", "src": ["autogroup:member"], "dst": ["autogroup:self:*"] }
  ]
}
```
Sprawdzanie: `headscale --config hs.yaml policy check --file polityka.hujson` → `Policy is valid`
(wymaga działającego serwera — łączy się przez gniazdo).

### Macierz zmierzona 02.10.2026 (trzy węzły: A = admin, B = tag:serwer, C = gosc; HTTP przez SOCKS demona)
| Połączenie | Wynik |
|---|---|
| A → B:13166 (dozwolony port) | **200** |
| A → B:13167 (inny port) | odrzucone |
| C → B:13166 | odrzucone; `tailscale ping` z C: `no matching peer`; C nie widzi B w `status` |
| B → A:13166 (w drugą stronę) | odrzucone — reguły są kierunkowe, odpowiedzi na dozwolone połączenia przechodzą |
Zmiana polityki: edycja pliku **nie wystarcza** (po 8 s nadal odrzucone); `kill -HUP` procesu
headscale → log `Received SIGHUP, reloading ACL policy … Policy reload completed with changes`,
a dostęp C → B zadziałał po kolejnych ~5–10 s (węzły dostają nową mapę).

### Zasady projektowania polityki
- Ludzie w **grupach**, maszyny z **tagami** (`tag:serwer`, `tag:baza`, `tag:drukarka`); reguły
  piszesz grupa → tag:port, nigdy „wszyscy → wszystko”.
- Porty jawnie (`tag:baza:5432`, `tag:serwer:22,443`), `*` tylko dla `autogroup:self` (własne
  urządzenia użytkownika).
- Serwery rejestruj kluczem z `--tags` (właścicielem staje się tag, nie osoba — odejście
  pracownika nie odcina serwera).
- Test polityki = macierz jak wyżej: dla każdej pary (grupa, tag:port) oczekiwane
  dozwolone/odrzucone, sprawdzone `curl --socks5-hostname` lub `nc` przez proxy demona.
- Wersjonuj `polityka.hujson` w repozytorium klienta, zmiany przez `policy check` + `SIGHUP`.

## 4. Klucze i cykl życia węzłów

- Klucze rejestracyjne: krótki termin (`--expiration 1h`), jednorazowe (domyślnie; `--reusable`
  tylko dla automatycznego wdrażania wielu maszyn), z tagami dla serwerów; `--ephemeral` dla
  maszyn chwilowych (CI) — znikają po rozłączeniu.
- Klucz API serwera (`headscale apikeys create`, prefiks `hskey-api-`) daje pełną administrację —
  inny niż klucz węzła (`hskey-auth-`); po utworzeniu nie da się go wyświetlić ponownie
  (`apikeys list` pokazuje skrót z `***`). Trzymaj jak hasło root.
- Wygaszanie: `headscale nodes expire -i ID` (wymusza ponowne logowanie), `nodes delete -i ID`
  (usunięcie urządzenia — zgubiony laptop). Klienci starsi niż `minimum_version=v1.80` (log
  startowy) są odrzucani — przy aktualizacjach pilnuj obu stron.

## 5. Produkcja u klienta (rola Operatora)

- `server_url: https://vpn.klient.pl` za `caddy` (TLS), headscale na `127.0.0.1`.
- DERP osiągalny z internetu: wbudowany serwer DERP z publicznym `stun_listen_addr` (UDP 3478
  otwarty w zaporze) albo `derp.urls` z zewnętrzną mapą. DERP na `127.0.0.1` jak w próbie działa
  tylko na jednej maszynie.
- Na maszynach klienta zwykle tryb TUN (usługa systemowa `tailscaled`, root) — wtedy ruch idzie
  przez interfejs `tailscale0`, bez proxy SOCKS.
- MagicDNS (`magic_dns: true` + `base_domain`) — nazwy `wezel-a.base_domain` zamiast adresów IP.
- Kopie: `hs/db.sqlite` + klucze `hs/*.key` (bez nich węzły muszą się rejestrować od nowa).
- `tailscale netcheck` mierzy realne warunki sieci i opóźnienia DERP — sensowny dopiero na
  maszynach klienta (tutaj brak swobodnego UDP do internetu).

## 6. Weryfikacja i sprzątanie

Bramki: log `listening and serving` ×3; `headscale nodes list -o json` — wszystkie węzły
`online`; `tailscale status --json` → `BackendState: Running`, oczekiwane `Peer` (polityka ogranicza
widoczność!); `tailscale ping` dla par dozwolonych i `no matching peer` dla zabronionych; macierz
ACL z sekcji 3; Taildrop (`tailscale file cp plik wezel-b:` → `tailscale file get katalog/`) treść
zgodna.
Sprzątanie: `tailscale --socket=… down` dla każdego węzła, `kill` PID-ów demonów i headscale,
`ss -ltnu` — porty wolne, `rm -r` katalogu próby.

## 7. Licencja

headscale — BSD-3-Clause (projekt społecznościowy, niezależny od Tailscale Inc.); tailscale i
tailscaled — BSD-3-Clause (`tailscale licenses`). Własny headscale nie korzysta z usługi SaaS
Tailscale — nie obowiązują jej limity ani cenniki; jedyną różnicą po stronie klienta jest
`--login-server=`.
