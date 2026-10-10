---
name: tailscale
description: "Steruje klientem sieci Tailscale (Tailscale 1.102.4, CLI): dołącza maszynę do sieci Headscale kluczem (up --login-server), pokazuje stan, adresy i właścicieli węzłów, sprawdza łączność (ping), łączy się z usługą na innym węźle (nc), przesyła pliki między urządzeniami (Taildrop: file cp, file get) i odłącza węzeł. Używaj zawsze, gdy serwer albo urządzenie ma dołączyć do prywatnej sieci klienta, trzeba sprawdzić, czy węzły się widzą i którędy idzie ruch, przesłać plik na laptop użytkownika albo zdiagnozować „nie mogę się połączyć przez VPN”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0347
  program: tailscale
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.102.4"
---

# tailscale

`tailscale` to CLI demona `tailscaled`: nie przesyła ruchu sam, tylko steruje demonem przez gniazdo.
Na tym serwerze każdy węzeł to osobny demon w trybie userspace (bez roota), więc **każde polecenie
ma `--socket=<gniazdo tego demona>`**.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tailscale` → `/danaco-nexus/danaco-programs/bin/tailscale` |
| wersja | 1.102.4 |
| demon | `tailscaled --tun=userspace-networking --socket=… --state=…` (skill `tailscaled`) |
| serwer koordynacji | własny `headscale` (`--login-server=URL`), nie konto Tailscale |
| sieć do prób | `scripts/siec-proba.sh` — headscale i węzły na 127.0.0.1 |

Bez `--socket` CLI łączy się z `/run/tailscale/tailscaled.sock`, którego nie ma: „failed to connect
to local tailscaled”.

Kiedy co innego: serwer koordynacji, klucze, polityka — `headscale`; uruchomienie demona —
`tailscaled`; dostęp do serwera z publicznym SSH — `ssh`; pliki synchronizowane stale — `syncthing`.

## Przepisy

### Stan sieci, adresy i właściciel węzła

```bash przepis
# limit: 180
"$SKILL_DIR/scripts/siec-proba.sh" start 38800 laptop serwer > /dev/null
trap '"$SKILL_DIR/scripts/siec-proba.sh" stop > /dev/null' EXIT
T="tailscale --socket=siec/laptop/s.sock"
$T status --json | python3 -c 'import json, sys; d = json.load(sys.stdin); print(d["BackendState"], d["Self"]["HostName"], [p["HostName"] for p in d["Peer"].values()])'
$T ip -4
$T whois 100.64.0.2 | grep -m1 'Name:'
# oczekiwane: Running laptop ['serwer']
# oczekiwane: 100.64.0.1
# oczekiwane: serwer.siec-proba.internal
```

`BackendState` `Running` oznacza gotowość; `NeedsLogin` — brak rejestracji; `Peer` zawiera tylko
węzły dozwolone polityką ACL.

### Łączność i usługa na innym węźle

```bash przepis
# limit: 180
"$SKILL_DIR/scripts/siec-proba.sh" start 38820 laptop serwer > /dev/null
python3 -m http.server 38839 --bind 127.0.0.1 > /dev/null 2>&1 & www=$!
trap 'kill $www; "$SKILL_DIR/scripts/siec-proba.sh" stop > /dev/null' EXIT
T="tailscale --socket=siec/laptop/s.sock"
for _ in $(seq 10); do $T ping -c 1 serwer > ping.txt 2>&1 && break; done
grep -o 'pong from serwer (100.64.0.2)' ping.txt
for _ in $(seq 8); do (printf 'GET / HTTP/1.0\r\n\r\n'; sleep 2) | timeout 5 $T nc 100.64.0.2 38839 > odp.txt 2>&1 || true; grep -q '200 OK' odp.txt && break; done
head -1 odp.txt | tr -d '\r'
# oczekiwane: pong from serwer (100.64.0.2)
# oczekiwane: HTTP/1.0 200 OK
```

`ping` mówi też, którędy idzie ruch (`via 127.0.0.1:PORT` — bezpośrednio, `via DERP(…)` — przez
przekaźnik). Węzeł w trybie userspace przekazuje połączenia przychodzące na swój adres do
`127.0.0.1:port` hosta. `tailscale nc` łączy się przez sieć bez proxy; inne programy korzystają
z proxy SOCKS5 demona (`curl -x socks5h://127.0.0.1:PORT …`). Pierwsze połączenia po rejestracji
potrafią nie dojść przez kilka sekund — ponawiaj.

### Przesłanie pliku na inne urządzenie (Taildrop)

```bash przepis
# limit: 180
"$SKILL_DIR/scripts/siec-proba.sh" start 38840 laptop telefon > /dev/null
trap '"$SKILL_DIR/scripts/siec-proba.sh" stop > /dev/null' EXIT
echo "faktura FV/7/2026" > faktura.txt
tailscale --socket=siec/laptop/s.sock file cp faktura.txt telefon:
mkdir -p odebrane && tailscale --socket=siec/telefon/s.sock file get odebrane/
cat odebrane/faktura.txt
# oczekiwane: faktura FV/7/2026
```

Taildrop działa tylko między urządzeniami tego samego użytkownika: do węzła z tagiem albo innej
osoby CLI odpowiada `cannot send files: peer is owned by a different user`. Demon musi mieć
`--statedir` (katalog na odebrane pliki).

### Błędny klucz rejestracyjny

```bash przepis
# opcja-spoza-pomocy: --login-server — tailscale up --help
# opcja-spoza-pomocy: --authkey — tailscale up --help
"$SKILL_DIR/scripts/siec-proba.sh" start 38860 > /dev/null
mkdir -p wezel
tailscaled --tun=userspace-networking --socket=wezel/s.sock --state=wezel/stan --port=0 > wezel/demon.log 2>&1 & d=$!
trap 'kill $d 2>/dev/null; wait $d 2>/dev/null || true; "$SKILL_DIR/scripts/siec-proba.sh" stop > /dev/null' EXIT
for _ in $(seq 50); do [ -S wezel/s.sock ] && break; sleep 0.1; done
tailscale --socket=wezel/s.sock up --login-server=http://127.0.0.1:38860 --authkey=hskey-auth-zly --timeout=10s > up.txt 2>&1 || grep -o 'key too short' up.txt
tailscale --socket=wezel/s.sock status > stan.txt 2>&1 || tail -1 stan.txt
# oczekiwane: key too short
# oczekiwane: Logged out.
```

Klucz zapisany z komunikatem błędu zamiast wartości (np. z `headscale preauthkeys` bez `-o json`)
kończy się tak samo — sprawdzaj klucz przed `up`.

## Dołączenie serwera do sieci klienta

```bash przepis-bez-uruchomienia
# powód: wymaga serwera headscale klienta i klucza rejestracyjnego ze zlecenia
tailscaled --tun=userspace-networking --socket="$PWD/ts/s.sock" --state="$PWD/ts/stan" --statedir="$PWD/ts" --port=0 --socks5-server=127.0.0.1:1055 &
tailscale --socket="$PWD/ts/s.sock" up --login-server=https://vpn.klient.pl --authkey="$KLUCZ_HS" --hostname=nexus-projekt --timeout=30s
tailscale --socket="$PWD/ts/s.sock" status
```

Po pracy: `tailscale --socket=… logout` (usuwa węzeł z sieci) albo `down` (rozłącza, zostaje
zarejestrowany), potem zatrzymanie demona.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `failed to connect to local tailscaled` | brak `--socket` | gniazdo demona węzła |
| `up` wisi bez końca | zły adres serwera | `--timeout=30s` |
| `key too short` / `invalid pre auth key` | uszkodzony klucz | klucz z `headscale … -o json` |
| `no matching peer` | polityka ACL nie daje drogi | reguła w `headscale`, `status` pokaże widocznych |
| `peer is owned by a different user` | Taildrop do węzła z tagiem lub innej osoby | wysyłaj między urządzeniami jednego użytkownika |
| pierwsze połączenie nie dochodzi | ścieżka jeszcze się zestawia | ponów po kilku sekundach |
| inny program nie widzi sieci | tryb userspace bez interfejsu | proxy SOCKS5 demona albo `tailscale nc` |

## Pliki paczki

- `scripts/siec-proba.sh` — sięgaj po niego, gdy trzeba sprawdzić polecenie `tailscale` na sieci
  próbnej: serwer headscale i węzły bez roota na 127.0.0.1.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailscale` · danaco-id-0347 · plik `SKILL.md`
