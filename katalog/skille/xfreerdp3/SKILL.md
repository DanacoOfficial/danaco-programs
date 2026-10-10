---
name: xfreerdp3
description: "xfreerdp3 (FreeRDP 3.32): klient pulpitu zdalnego RDP do Windows i serwerów RDP — sprawdzenie samego logowania bez okna (+auth-only), pełna sesja na własnym ekranie Xvfb ze zrzutem, udostępnienie katalogu (/drive), aplikacja zdalna (/app), brama RD Gateway, polski układ klawiatury, hasło przez stdin albo plik zamiast argumentu. Używaj zawsze, gdy trzeba sprawdzić, czy dane logowania RDP klienta działają, zdiagnozować, czemu pulpit zdalny się nie łączy (port, zabezpieczenia, certyfikat), albo otworzyć sesję Windows na serwerze bez monitora i zrobić zrzut. Polecenia na Windows bez pulpitu wykonasz pwsh przez SSH, maszynę testową Windows daje danaco-srodowisko."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0371
  program: xfreerdp3
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.32.1"
---

# xfreerdp3

FreeRDP łączy się z serwerem RDP (Windows, xrdp, brama RD Gateway). Na serwerze bez monitora ma
dwa tryby: `+auth-only` sprawdza logowanie (NLA) i kończy pracę bez okna, a pełna sesja potrzebuje
ekranu X — własnego Xvfb. Na danaco-nexus nie ma serwera RDP, więc przepisy uruchamiane sprawdzają
zachowanie klienta na błędach połączenia; udane logowanie i sesja są opisane jako przepisy bez
uruchomienia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `xfreerdp3` → `bin/xfreerdp3` → `/usr/bin/xfreerdp3` (pakiet `freerdp3-x11` 3.32.1) |
| wersja | `xfreerdp3 /version` → `This is FreeRDP version 3.32.1` |
| składnia | `/opcja:wartość`, `+przełącznik` włącza, `-przełącznik` wyłącza |
| ekran | pełna sesja: `xvfb-run -a` albo `scripts/ekran.sh`; `:99` wymaga grupy `ekran` |
| certyfikaty | `/cert:tofu` zapamiętuje odcisk serwera w `~/.config/freerdp` |
| serwer RDP do prób | brak (`xrdp`, `freerdp-shadow` niezainstalowane) |

Kiedy co innego: polecenia na Windows bez pulpitu — `pwsh` przez SSH albo WinRM
(`python-automatyzacja`); własna maszyna testowa Windows — `danaco-srodowisko windows`; podgląd
ekranu Linuksa — `x11vnc`; tunel do portu 3389 — `ssh -L`.

## Przepisy

### Wersja i tryb samego logowania

```bash przepis
xfreerdp3 /version
P=$(python3 "$SKILL_DIR/scripts/wolny-port.py")
xfreerdp3 /v:127.0.0.1:$P /u:jan /p:proba /cert:ignore +auth-only > rdp.log 2>&1 || echo "kod=$?"
grep -o -E "Authentication only. Don't connect to X|ERRCONNECT_CONNECT_FAILED" rdp.log | sort -u
# oczekiwane: FreeRDP version 3.32.1
# oczekiwane: kod=141
# oczekiwane: Authentication only. Don't connect to X
# oczekiwane: ERRCONNECT_CONNECT_FAILED
```

`+auth-only` nie potrzebuje ekranu. Kod 141 to brak połączenia TCP — dziennik pisze przy tym
także `Authentication only, exit status 0`, więc oceniaj kod wyjścia, nie ten wiersz.

### Logowanie bez hasła w argumentach procesu

```bash przepis
P=$(python3 "$SKILL_DIR/scripts/wolny-port.py")
RDP_HASLO='Tajne-12' bash "$SKILL_DIR/scripts/rdp-logowanie.sh" "127.0.0.1:$P" jan FIRMA 3000 || true
printf '' | xfreerdp3 /v:127.0.0.1:$P /u:jan /from-stdin:force +auth-only > s.log 2>&1 || echo "puste stdin: kod=$?"
printf '/v:127.0.0.1:%s\n/u:jan\n' "$P" > argi.txt
xfreerdp3 /args-from:file:argi.txt /log-level:ERROR > a.log 2>&1 || echo "args-from z innym argumentem: kod=$?"
# oczekiwane: wynik: kod=141 — brak połączenia TCP
# oczekiwane: puste stdin: kod=24
# oczekiwane: args-from z innym argumentem: kod=22
```

`/p:hasło` działa, ale hasło widać w `ps` i program sam to zgłasza. Bezpieczne drogi:
`/args-from:stdin` (skrypt `rdp-logowanie.sh`), `/args-from:env:ZMIENNA`, `/args-from:file:PLIK`
(prawa 600) albo `/from-stdin:force` (pyta o brakujące dane na stdin). `/args-from` musi być jedynym
argumentem — wszystko inne idzie do pliku lub strumienia, po jednym w wierszu.

### Port otwarty, ale to nie RDP

```bash przepis
python3 "$SKILL_DIR/scripts/echo-tcp.py" e.port 15 &
sleep 0.5
RDP_HASLO=x bash "$SKILL_DIR/scripts/rdp-logowanie.sh" "127.0.0.1:$(cat e.port)" jan || true
# oczekiwane: wynik: kod=133
```

Kod 133 (`ERRCONNECT_SECURITY_NEGO_CONNECT_FAILED`) znaczy, że TCP się połączyło, ale uzgodnienie
zabezpieczeń nie wyszło: pod portem działa inna usługa, pośrednik przecina ruch albo serwer wymaga
innego trybu (`/sec:tls`, `/sec:rdp`). Tę samą diagnozę daje brama, która nie przepuszcza RDP.

### Pełna sesja wymaga ekranu

```bash przepis
P=$(python3 "$SKILL_DIR/scripts/wolny-port.py")
env -u DISPLAY xfreerdp3 /v:127.0.0.1:$P /u:jan /p:x /cert:ignore > b.log 2>&1 || echo "bez ekranu: kod=$?"
grep -o 'failed to open display' b.log | head -1
xvfb-run -a xfreerdp3 /v:127.0.0.1:$P /u:jan /p:x /cert:ignore /timeout:2000 > c.log 2>&1 || echo "z Xvfb: kod=$?"
# oczekiwane: bez ekranu: kod=136
# oczekiwane: failed to open display
# oczekiwane: z Xvfb: kod=141
```

Z Xvfb klient doszedł do etapu połączenia (141 — brak serwera), czyli ekran był jedyną przeszkodą.

### Sesja z zapisanym zrzutem i katalogiem wymiany

```bash przepis-bez-uruchomienia
# powód: na serwerze nie ma serwera RDP; wymaga adresu i konta klienta
. "$SKILL_DIR/scripts/ekran.sh" 1280x800x24
printf '/v:%s\n/u:%s\n/p:%s\n/cert:tofu\n/size:1280x800\n/kbd:layout:0x00000415\n/drive:wymiana,%s\n' \
  "$RDP_HOST" "$RDP_UZYTKOWNIK" "$RDP_HASLO" "$PWD/wymiana" | xfreerdp3 /args-from:stdin & SESJA=$!
sleep 20; import -window root pulpit.png
kill "$SESJA"; ekran_stop
```

Pliki z `$PWD/wymiana` są w sesji Windows jako dysk `wymiana` w „Ten komputer”. Układ
`0x00000415` to polski (programisty) — bez niego znaki z AltGr giną.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 141 `ERRCONNECT_CONNECT_FAILED` | brak połączenia TCP | adres, port (domyślnie 3389), zapora, tunel `ssh -L` |
| kod 133 `SECURITY_NEGO_CONNECT_FAILED` | to nie RDP albo inny tryb zabezpieczeń | sprawdź usługę; `/sec:tls` lub `/sec:rdp` |
| kod 136 `failed to open display` | pełna sesja bez ekranu | `xvfb-run -a` albo `+auth-only` |
| kod 136 `auth-only, but no password set` | brak hasła przy `+auth-only` | hasło przez stdin lub plik |
| kod 24 | `/from-stdin:force` z pustym wejściem | podaj dane na stdin |
| kod 22 | `/args-from` z innym argumentem | wszystko do pliku lub stdin |
| `Using /p is insecure` | hasło w argumentach | `/args-from:stdin`, `/args-from:env:…` |
| pytanie o certyfikat blokuje skrypt | brak `/cert:` | `/cert:tofu` (stały serwer) albo `/cert:ignore` (tylko próba) |

Więcej: `references/opcje-sesji.md` (rozmiar, klawiatura, dźwięk, dyski, schowek, brama, RemoteApp,
zabezpieczenia), `references/diagnostyka.md` (kody wyjścia, kolejność kontroli, certyfikaty, logi).

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/rdp-logowanie.sh` | sprawdzenie loginu i hasła RDP bez okna i bez hasła w `ps`, z opisem kodu |
| `scripts/ekran.sh` | własny ekran Xvfb z ciasteczkiem dla pełnej sesji i zrzutu |
| `scripts/wolny-port.py` | wolny port na 127.0.0.1 (zamknięty port do prób, tunel `ssh -L`) |
| `scripts/echo-tcp.py` | usługa TCP, która nie jest RDP — do odróżnienia błędu sieci od błędu protokołu |
| `references/opcje-sesji.md` | gdy otwierasz pełną sesję: rozmiar, klawiatura, dyski, schowek, dźwięk, brama, RemoteApp |
| `references/diagnostyka.md` | gdy połączenie nie wychodzi: kody, kolejność kontroli, certyfikaty, dziennik |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xfreerdp3` · danaco-id-0371 · plik `SKILL.md`
