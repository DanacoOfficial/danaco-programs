---
name: tailscaled
description: "Uruchamia demona węzła sieci Tailscale lub Headscale (tailscaled 1.102.4), który utrzymuje tunele WireGuard: na serwerze bez roota w trybie --tun=userspace-networking z własnym stanem, gniazdem i portem, z proxy SOCKS5 i HTTP dla innych programów oraz katalogiem na pliki Taildrop; sterowany poleceniem tailscale. Używaj zawsze, gdy serwer ma na czas pracy stać się węzłem prywatnej sieci klienta, inny program (curl, psql, rsync) ma dojść do urządzenia w tej sieci, trzeba uruchomić kilka niezależnych węzłów na jednej maszynie albo demon nie startuje z błędem TUN."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0348
  program: tailscaled
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.102.4"
---

# tailscaled

Demon węzła: rejestruje się na serwerze koordynacji, zestawia połączenia WireGuard z innymi węzłami
(bezpośrednio albo przez DERP), przechowuje stan i odebrane pliki. Polecenia wydaje mu `tailscale`
przez gniazdo `--socket`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tailscaled` → nakładka ustawiająca `TS_NO_LOGS_NO_SUPPORT=true` (bez wysyłki dzienników do log.tailscale.com) |
| wersja | 1.102.4 |
| tryb | wyłącznie `--tun=userspace-networking` — konto nie zakłada interfejsu TUN |
| stała usługa | brak; demon uruchamiany na czas pracy i zatrzymywany `kill` |
| sieć do prób | `scripts/siec-proba.sh` — headscale i węzły na 127.0.0.1 |

Opcje obowiązkowe dla każdego węzła: `--tun=userspace-networking`, własne `--socket`, `--state`
(plik stanu, klucze węzła), `--statedir` (katalog: Taildrop, pamięć DERP) i `--port` (UDP WireGuard;
`0` = losowy). Dwa demony z tym samym stanem albo gniazdem psują się nawzajem.

Kiedy co innego: sterowanie węzłem i stan — `tailscale`; serwer koordynacji — `headscale`; tunel
do jednej usługi na serwerze z SSH — `ssh -L`; tunel samonaprawiający — `autossh`.

## Przepisy

### Bez trybu userspace demon nie wystartuje

```bash przepis
mkdir -p wezel
timeout 20 tailscaled --socket=wezel/s.sock --state=wezel/stan --port=0 > demon.log 2>&1 || echo "kod=$?"
grep -o 'tstun.New("tailscale0"): operation not permitted' demon.log
# oczekiwane: kod=1
# oczekiwane: tstun.New("tailscale0"): operation not permitted
```

Komunikaty `TPM: error opening: open /dev/tpmrm0: permission denied` i błędy `iptables` przy
starcie są w trybie userspace nieszkodliwe.

### Demon w trybie userspace przed rejestracją

```bash przepis
mkdir -p wezel
tailscaled --tun=userspace-networking --socket=wezel/s.sock --state=wezel/stan --statedir=wezel --port=0 > wezel/demon.log 2>&1 & d=$!
trap 'kill $d 2>/dev/null; wait $d 2>/dev/null || true' EXIT
for _ in $(seq 50); do [ -S wezel/s.sock ] && break; sleep 0.1; done
tailscale --socket=wezel/s.sock status --json | python3 -c 'import json, sys; print("stan:", json.load(sys.stdin)["BackendState"])'
# oczekiwane: stan: NeedsLogin
```

Gniazdo pojawia się po około 0,5 s. `NeedsLogin` oznacza działający demon bez rejestracji —
następny krok to `tailscale up --login-server=… --authkey=…`.

### Proxy SOCKS5 dla innych programów

```bash przepis
# limit: 180
"$SKILL_DIR/scripts/siec-proba.sh" start 38880 laptop serwer > /dev/null
mkdir -p www && echo "panel serwera" > www/index.html
python3 -m http.server 38899 --bind 127.0.0.1 --directory www > /dev/null 2>&1 & www=$!
trap 'kill $www; "$SKILL_DIR/scripts/siec-proba.sh" stop > /dev/null' EXIT
for _ in $(seq 10); do r=$(curl -s --max-time 3 -x "socks5h://$(cat siec/laptop/socks)" http://serwer:38899/) && [ -n "$r" ] && break; done
echo "$r"
# oczekiwane: panel serwera
```

`--socks5-server=127.0.0.1:PORT` udostępnia sieć programom bez interfejsu TUN: `curl -x
socks5h://…` (z `h` nazwy węzłów rozwiązuje demon), `ssh -o ProxyCommand='nc -X 5 -x 127.0.0.1:PORT
%h %p'`. `--outbound-http-proxy-listen=127.0.0.1:PORT` daje proxy HTTP.
W drugą stronę węzeł przekazuje połączenia przychodzące na swój adres do `127.0.0.1:port` hosta.

## Wzorzec węzła na czas pracy

```bash przepis-bez-uruchomienia
# powód: wymaga serwera headscale klienta i klucza rejestracyjnego ze zlecenia
mkdir -p "$PWD/ts"
tailscaled --tun=userspace-networking --socket="$PWD/ts/s.sock" --state="$PWD/ts/stan" --statedir="$PWD/ts" --port=0 --socks5-server=127.0.0.1:1055 > "$PWD/ts/demon.log" 2>&1 &
echo $! > "$PWD/ts/demon.pid"
tailscale --socket="$PWD/ts/s.sock" up --login-server=https://vpn.klient.pl --authkey="$KLUCZ_HS" --hostname=nexus-projekt --timeout=30s
# … praca przez proxy 127.0.0.1:1055 …
tailscale --socket="$PWD/ts/s.sock" logout && kill "$(cat "$PWD/ts/demon.pid")"
```

Katalog stanu trzymaj w katalogu projektu (nie w `~`), z prawami 0700 — plik `stan` zawiera
klucz prywatny węzła.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `tstun.New("tailscale0"): operation not permitted` | brak `--tun=userspace-networking` | dodaj opcję |
| dwa projekty widzą ten sam węzeł | wspólny `--state` | osobny katalog stanu na projekt |
| kolizja portu UDP z innym węzłem | ten sam stały `--port` | `--port=0` albo osobne porty |
| `Taildrop disabled; no storage directory` | brak `--statedir` | `--statedir=katalog` |
| program nie widzi węzłów | brak interfejsu w trybie userspace | proxy SOCKS5 lub HTTP demona |
| demon działa po zadaniu | brak zatrzymania | PID z `$!` i `kill`, przedtem `tailscale logout` |

## Pliki paczki

- `scripts/siec-proba.sh` — sięgaj po niego, gdy trzeba sprawdzić opcje demona na sieci próbnej:
  headscale i kilka węzłów bez roota na 127.0.0.1.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailscaled` · danaco-id-0348 · plik `SKILL.md`
