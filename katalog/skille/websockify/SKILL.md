---
name: websockify
description: "websockify 0.13 z noVNC 1.6: most WebSocket–TCP, który pozwala przeglądarce rozmawiać z usługą TCP (najczęściej serwerem VNC), serwuje klienta noVNC (--web /usr/share/novnc), kieruje połączenia do wielu celów według tokenu (TokenFile), kończy pracę sam po bezczynności (--idle-timeout), obsługuje TLS i gniazda uniksowe. Używaj zawsze, gdy człowiek ma zobaczyć ekran Xvfb lub aplikację okienkową w przeglądarce, gdy trzeba wystawić VNC przez WebSocket za Caddy albo tunel SSH, gdy noVNC się nie łączy i trzeba sprawdzić most warstwa po warstwie. Serwer VNC daje x11vnc, sterowanie ekranem ze skryptu xdotool lub vncdo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0363
  program: websockify
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.13.0"
---

# websockify

Przeglądarka nie otworzy zwykłego gniazda TCP — umie tylko WebSocket. websockify przyjmuje
połączenie WebSocket i przepisuje ramki na strumień TCP do celu (i odwrotnie). Z `--web` jest
też serwerem plików, więc jednym portem podaje stronę noVNC i most do serwera VNC.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `websockify` → `bin/websockify` → `/usr/bin/websockify` (Python systemowy, pakiet `websockify` 0.13.0) |
| wersja | nie ma `--version`; wersję podaje `dpkg -l websockify` |
| noVNC | `/usr/share/novnc` (pakiet `novnc` 1.6.0): `vnc.html`, `vnc_lite.html` |
| moduł Pythona | `websockify` tylko w `/usr/bin/python3`, nie w domyślnym `python3` z katalogu programów |
| serwer VNC | `x11vnc`; ekran — własny Xvfb (`scripts/ekran.sh`), wspólny `:99` wymaga grupy `ekran` |

Kiedy co innego: samo sterowanie ekranem ze skryptu (klik, tekst, zrzut) — `xdotool` albo `vncdo`
bez WebSocket; udostępnienie ekranu klientowi VNC — sam `x11vnc`; zrzut strony WWW — `shot-scraper`;
pośrednik HTTP z certyfikatem przed websockify — `caddy`.

## Składnia i opcje

```
websockify [opcje] [adres:]port_źródłowy adres_celu:port_celu
websockify [opcje] --token-plugin=TokenFile --token-source=PLIK [adres:]port
websockify [opcje] --unix-target=GNIAZDO [adres:]port
```

| Opcja | Działanie |
|---|---|
| `127.0.0.1:PORT` | adres nasłuchu; bez adresu słucha na wszystkich interfejsach |
| `--web KATALOG` | serwuje pliki z katalogu na tym samym porcie (noVNC) |
| `--idle-timeout N` | kończy proces po N s bez aktywnych połączeń |
| `--timeout N` | kończy po N s, jeśli nikt się nie połączył |
| `--run-once` | obsługuje jedno połączenie i kończy |
| `--token-plugin TokenFile --token-source PLIK` | cel z pliku `token: host:port` według `?token=` w adresie |
| `--cert`, `--key`, `--ssl-only` | TLS (`wss://`) |
| `--unix-listen PLIK`, `--unix-target PLIK` | gniazdo uniksowe zamiast portu (prawa 0600) |
| `--log-file PLIK`, `-v` | dziennik, tryb szczegółowy |
| `-D` | demon (odłącza się od powłoki — trudniej go zatrzymać po PID) |

## Przepisy

### Most do usługi TCP i podprotokół binary

```bash przepis
python3 "$SKILL_DIR/scripts/echo-tcp.py" cel.port 30 &
sleep 0.5
W=$(python3 "$SKILL_DIR/scripts/wolny-port.py")
websockify --idle-timeout 5 "127.0.0.1:$W" "127.0.0.1:$(cat cel.port)" > ws.log 2>&1 &
sleep 1.5
/usr/bin/python3 "$SKILL_DIR/scripts/klient-ws.py" "ws://127.0.0.1:$W/" "ping" --protokol binary
grep -E 'Listen on' ws.log
# oczekiwane: 101 Switching Protocols
# oczekiwane: podprotokół: binary
# oczekiwane: odebrano: PING
# oczekiwane: Listen on 127.0.0.1:
```

Usługa `echo-tcp.py` odsyła dane wielkimi literami, więc `PING` dowodzi, że ramka przeszła przez
most w obie strony. Adres `127.0.0.1:` przed portem jest obowiązkowy: bez niego websockify słucha
na wszystkich interfejsach i wystawia cel na zewnątrz.

### noVNC na tym samym porcie

```bash przepis
python3 "$SKILL_DIR/scripts/echo-tcp.py" cel.port 30 &
sleep 0.5
W=$(python3 "$SKILL_DIR/scripts/wolny-port.py")
websockify --idle-timeout 5 --web /usr/share/novnc "127.0.0.1:$W" "127.0.0.1:$(cat cel.port)" > ws.log 2>&1 &
sleep 1.5
/usr/bin/python3 -c "import urllib.request as u; print('vnc.html', u.urlopen('http://127.0.0.1:$W/vnc.html').status)"
/usr/bin/python3 "$SKILL_DIR/scripts/klient-ws.py" "ws://127.0.0.1:$W/websockify" "abc"
# oczekiwane: vnc.html 200
# oczekiwane: odebrano: ABC
```

Strona noVNC łączy się z mostem pod ścieżką `/websockify` tego samego portu. Kod 200 dla
`vnc.html` sprawdza tylko serwowanie plików — o działaniu mostu mówi dopiero odpowiedź 101.

### Pełny podgląd ekranu: Xvfb, x11vnc i noVNC

```bash przepis
# limit: 120
bash "$SKILL_DIR/scripts/podglad.sh" start 800x600x24 > start.txt
K=$(sed -n 's/^katalog: //p' start.txt); . "$K/porty"
grep -E '^(VNC|noVNC):' start.txt | cut -c1-14
/usr/bin/python3 "$SKILL_DIR/scripts/klient-ws.py" "ws://127.0.0.1:$PORT_WS/websockify" --protokol binary
bash "$SKILL_DIR/scripts/podglad.sh" stop "$K"
# oczekiwane: noVNC:   http
# oczekiwane: odebrano: RFB 003.008
# oczekiwane: zatrzymano
```

`RFB 003.008` to powitanie serwera VNC przepuszczone przez most — cały łańcuch działa.
Skrypt wypisuje hasło VNC (8 znaków, tyle bierze protokół) i adres
`http://127.0.0.1:PORT/vnc.html?autoconnect=1&resize=scale`. Człowiek ogląda go przez tunel
`ssh -L PORT:127.0.0.1:PORT danaco-nexus`; port nie jest wystawiony na zewnątrz.

### Wiele celów według tokenu

```bash przepis
python3 "$SKILL_DIR/scripts/echo-tcp.py" a.port 30 &
python3 "$SKILL_DIR/scripts/echo-tcp.py" b.port 30 &
sleep 0.5
printf 'biuro: 127.0.0.1:%s\nmagazyn: 127.0.0.1:%s\n' "$(cat a.port)" "$(cat b.port)" > cele.txt
W=$(python3 "$SKILL_DIR/scripts/wolny-port.py")
websockify --idle-timeout 5 --token-plugin TokenFile --token-source cele.txt "127.0.0.1:$W" > ws.log 2>&1 &
sleep 1.5
/usr/bin/python3 "$SKILL_DIR/scripts/klient-ws.py" "ws://127.0.0.1:$W/?token=magazyn" "towar"
/usr/bin/python3 "$SKILL_DIR/scripts/klient-ws.py" "ws://127.0.0.1:$W/?token=brak" "x" > nieznany.txt 2>&1 || echo "nieznany token: kod=$?"
# oczekiwane: odebrano: TOWAR
# oczekiwane: nieznany token: kod=1
```

`TokenFile` czyta plik przy każdym połączeniu, więc cele można dopisywać bez restartu. Nieznany
token kończy się zerwaniem połączenia bez odpowiedzi HTTP. Ten sam proces z `--web` i wtyczką
tokenów zrywał połączenia WebSocket także dla poprawnych tokenów — tokeny uruchamiaj w osobnym
websockify bez `--web`.

### Samodzielne zakończenie po bezczynności

```bash przepis
W=$(python3 "$SKILL_DIR/scripts/wolny-port.py")
SECONDS=0
websockify --idle-timeout 2 "127.0.0.1:$W" 127.0.0.1:9 > ws.log 2>&1
echo "zakończony po ${SECONDS} s"
grep -o 'exit due to --idle-timeout' ws.log
# oczekiwane: zakończony po
# oczekiwane: exit due to --idle-timeout
```

Proces uruchomiony w tle bez `--idle-timeout` żyje do zabicia. Na współdzielonym koncie zatrzymuj
go po PID (`kill $!`), nigdy `pkill websockify` — zabijesz mosty innych agentów.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| port widoczny z zewnątrz | port bez adresu słucha na `0.0.0.0` | zawsze `127.0.0.1:PORT` |
| noVNC: „Failed to connect”, a `vnc.html` daje 200 | most nie dochodzi do VNC (zły port, VNC nie wstał, złe hasło) | `klient-ws.py … --protokol binary` musi dać `RFB 003.008` |
| zwykłe GET na port bez `--web` daje 405 | port przyjmuje tylko WebSocket | to poprawne; strona wymaga `--web` |
| `Address already in use` | port zajęty przez innego agenta | `scripts/wolny-port.py` zamiast stałego numeru |
| `ModuleNotFoundError: websockify` | domyślny `python3` to środowisko katalogu programów | moduł jest tylko w `/usr/bin/python3` |
| połączenia z tokenem zrywane | `--web` razem z `--token-plugin` | osobny proces bez `--web` |
| hasło w adresie `password=` | wygodne w próbie, widoczne w historii przeglądarki | w linkach dla ludzi bez hasła; hasło przekazuj osobno |
| procesy zostały po przerwanym skrypcie | brak listy PID | `podglad.sh` zapisuje PID-y do `pids`, `stop` je zabija |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/podglad.sh` | gdy człowiek ma zobaczyć ekran w przeglądarce: Xvfb, x11vnc z hasłem i websockify z noVNC jednym poleceniem, sprzątanie `stop` |
| `scripts/ekran.sh` | własny ekran Xvfb z ciasteczkiem (wczytywany przez `podglad.sh`, także osobno przez `.`) |
| `scripts/klient-ws.py` | sprawdzenie mostu bez przeglądarki: status uzgodnienia, podprotokół, pierwsza ramka |
| `scripts/echo-tcp.py` | usługa TCP do prób mostu i tokenów |
| `scripts/wolny-port.py` | wolny port na 127.0.0.1 bez zderzeń z innymi agentami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `websockify` · danaco-id-0363 · plik `SKILL.md`
