---
name: x11vnc
description: "x11vnc 0.9.17: serwer VNC, który udostępnia istniejący ekran X (własny Xvfb) klientom VNC i przez websockify przeglądarce — hasło z pliku (-storepasswd, -rfbauth), nasłuch tylko na 127.0.0.1 (-localhost, -rfbportv6 -1), tryb tylko do oglądania (-viewonly), wielu klientów (-shared, -forever), koniec bez klienta (-timeout), dziennik (-o). Używaj zawsze, gdy człowiek albo skrypt ma zobaczyć lub sterować przez VNC aplikacją okienkową uruchomioną na serwerze bez monitora, gdy trzeba zrobić zrzut ekranu przez vncdo albo pokazać klientowi działający program. Podgląd w przeglądarce dokłada websockify, lokalne klikanie robi xdotool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0368
  program: x11vnc
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.9.17"
---

# x11vnc

x11vnc nie tworzy własnego pulpitu: podłącza się do działającego serwera X (tu: Xvfb bez monitora)
i wystawia go protokołem VNC (RFB). Ekran zakładasz sam (`scripts/ekran.sh`), program okienkowy
uruchamiasz na nim, a x11vnc daje do niego dostęp klientowi VNC, `vncdo` albo — przez websockify —
przeglądarce.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `x11vnc` → `bin/x11vnc` → `/usr/bin/x11vnc` (pakiet `x11vnc` 0.9.17-2) |
| wersja | `x11vnc -version` → `x11vnc: 0.9.17 lastmod: 2025-04-11` |
| ekran | własny Xvfb z ciasteczkiem (`scripts/ekran.sh`); wspólny `:99` wymaga grupy `ekran`, której konta nie mają |
| klient do skryptów | `vncdo` (vncdotool 1.4.2): zrzut, ruch, klik, tekst |
| `~/.vnc` | katalog domowy zamknięty do zapisu — hasło zawsze do pliku podanego jawnie |

Kiedy co innego: klikanie i wpisywanie na lokalnym ekranie bez VNC — `xdotool` (szybsze, bez
hasła); podgląd w przeglądarce — `websockify` z noVNC przed x11vnc; pulpit Windows — `xfreerdp3`;
przestawianie okien — `wmctrl` z `openbox`.

## Opcje, które mają znaczenie

| Opcja | Działanie |
|---|---|
| `-display :N -auth PLIK` | ekran i jego ciasteczko (`$DISPLAY`, `$XAUTHORITY` z `ekran.sh`) |
| `-localhost` | nasłuch tylko na 127.0.0.1 i ::1 |
| `-rfbport P` | port; bez niego 5900 (albo pierwszy wolny od 5900) |
| `-rfbportv6 -1` | bez niej dochodzi nasłuch IPv6 także na domyślnym 5900 |
| `-storepasswd HASŁO PLIK` | zapis hasła do pliku (prawa 600); VNC bierze 8 pierwszych znaków |
| `-rfbauth PLIK` | hasło z pliku |
| `-passwd HASŁO` | hasło w argumentach — widoczne w `ps`, nie używaj |
| `-nopw` | tylko wycisza ostrzeżenie o braku hasła, niczego nie zabezpiecza |
| `-forever`, `-shared` | nie kończ po pierwszym kliencie, wielu klientów naraz |
| `-viewonly` | klienci tylko oglądają |
| `-timeout N`, `-once` | koniec, gdy nikt się nie połączy w N s; koniec po pierwszym kliencie |
| `-o PLIK`, `-bg` | dziennik do pliku; praca w tle (wypisuje `PORT=`) |

## Przepisy

### Hasło w pliku zamiast w argumentach

```bash przepis
(umask 077; x11vnc -storepasswd 'Tajne-12' "$PWD/vnc.pass" > zapis.log 2>&1)
stat -c 'prawa %a, %s B' vnc.pass
grep -o 'stored passwd in file' zapis.log
# oczekiwane: prawa 600, 8 B
# oczekiwane: stored passwd in file
```

Plik zawsze podawaj jawnie: domyślne `~/.vnc/passwd` leży w zamkniętym katalogu domowym. Hasło VNC
ma najwyżej 8 znaków — dłuższe jest obcinane i klient z innym końcem hasła też się połączy.

### Serwer z hasłem, powitanie RFB i zrzut przez vncdo

```bash przepis
# limit: 120
export PYTHONWARNINGS=ignore
. "$SKILL_DIR/scripts/ekran.sh" 800x600x24 > /dev/null
bash "$SKILL_DIR/scripts/vnc.sh" start
. ./vnc.env
python3 "$SKILL_DIR/scripts/rfb.py" "$VNC_PORT"
timeout 30 vncdo -s "$VNC_SERWER" -p "$(cat vnc.haslo)" capture ekran.png
python3 -c "import struct; d=open('ekran.png','rb').read(24); print('zrzut', *struct.unpack('>II', d[16:24]))"
timeout 30 vncdo -s "$VNC_SERWER" -p zlehaslo capture z.png > zle.log 2>&1 || echo "złe hasło: kod=$?"
bash "$SKILL_DIR/scripts/vnc.sh" stop; ekran_stop
# oczekiwane: powitanie: RFB 003.008
# oczekiwane: metody: 2
# oczekiwane: zrzut 800 600
# oczekiwane: złe hasło: kod=3
```

`vnc.sh` zakłada hasło losowe (plik 600), bierze wolny port od jądra, uruchamia x11vnc z
`-localhost -rfbportv6 -1 -rfbauth … -forever -shared`, czeka na wiersz `Listening for VNC
connections` w dzienniku i zapisuje `vnc.env`. Metoda `2` oznacza wymagane hasło (`1` — bez hasła).
Adres dla `vncdo` ma dwa dwukropki przed portem (`127.0.0.1::PORT`); jeden dwukropek to numer
ekranu (5900+N).

### Wpisanie tekstu w oknie przez VNC

```bash przepis
# limit: 120
export PYTHONWARNINGS=ignore
. "$SKILL_DIR/scripts/ekran.sh" 800x600x24 > /dev/null
bash "$SKILL_DIR/scripts/vnc.sh" start > /dev/null; . ./vnc.env
(timeout 40 python3 "$SKILL_DIR/scripts/formularz.py" wynik.txt) & APP=$!
timeout 10 xdotool search --sync --name "Formularz testowy" > /dev/null
timeout 30 vncdo -s "$VNC_SERWER" -p "$(cat vnc.haslo)" move 250 65 type 'Jan Kowalski' key enter
wait $APP; echo "okno dostało: $(cat wynik.txt)"
bash "$SKILL_DIR/scripts/vnc.sh" stop; ekran_stop
# oczekiwane: okno dostało: Jan Kowalski
```

Bez menedżera okien fokus klawiatury idzie za kursorem — dlatego `move` nad pole przed `type`.
Współrzędne sprawdzaj na zrzucie: klik o kilkadziesiąt pikseli niżej trafia w przycisk „Zapisz”.

### Tylko oglądanie (-viewonly)

```bash przepis
# limit: 120
export PYTHONWARNINGS=ignore
. "$SKILL_DIR/scripts/ekran.sh" 800x600x24 > /dev/null
bash "$SKILL_DIR/scripts/vnc.sh" start -viewonly > /dev/null; . ./vnc.env
(timeout 12 python3 "$SKILL_DIR/scripts/formularz.py" wynik.txt) & APP=$!
timeout 10 xdotool search --sync --name "Formularz testowy" > /dev/null
timeout 30 vncdo -s "$VNC_SERWER" -p "$(cat vnc.haslo)" move 250 65 type 'Jan' key enter && echo "vncdo: kod 0"
timeout 30 vncdo -s "$VNC_SERWER" -p "$(cat vnc.haslo)" capture podglad.png && echo "zrzut działa"
wait $APP || echo "okno nic nie dostało (zamknięte po czasie)"
bash "$SKILL_DIR/scripts/vnc.sh" stop; ekran_stop
# oczekiwane: vncdo: kod 0
# oczekiwane: zrzut działa
# oczekiwane: okno nic nie dostało
```

Do pokazu klientowi uruchamiaj serwer z `-viewonly`: klawisze i klik klienta nie docierają do
aplikacji, a `vncdo` mimo to kończy się kodem 0 — skutek sprawdzaj w aplikacji, nie po kodzie.

### Opcje pokazu i strojenia w pomocy programu

```bash przepis
x11vnc -help > pomoc.txt 2>/dev/null || true
grep -E '^-(clip|scale|input|speeds|defer|wait|viewpasswd|noxdamage) ' pomoc.txt | cut -c1-24
# oczekiwane: -clip WxH+X+Y
# oczekiwane: -scale fraction
# oczekiwane: -speeds rd,bw,lat
```

Tabele opcji pokazu (`-input`, `-clip`, `-scale`) i strojenia wydajności: `references/opcje-pokazu-i-wydajnosci.md`.

### Koniec bez klienta (-timeout)

```bash przepis
. "$SKILL_DIR/scripts/ekran.sh" 640x480x24 > /dev/null
P=$(python3 "$SKILL_DIR/scripts/wolny-port.py")
SECONDS=0
x11vnc -display "$DISPLAY" -auth "$XAUTHORITY" -localhost -rfbport "$P" -rfbportv6 -1 -nopw -timeout 3 -o t.log > /dev/null 2>&1
echo "kod=$? po ${SECONDS} s"
grep -o 'No client after 3 secs' t.log
ekran_stop
# oczekiwane: kod=0
# oczekiwane: No client after 3 secs
```

`-timeout` przydaje się, gdy serwer ma czekać na jednego klienta i nie zostawać w tle. Serwer
uruchomiony z `-forever` żyje do zabicia — zatrzymuj go po PID (`vnc.sh stop`), nigdy
`pkill x11vnc`, bo na koncie działają serwery innych agentów.

### Współrzędne myszy przy -clip

```bash przepis
# limit: 120
export PYTHONWARNINGS=ignore
. "$SKILL_DIR/scripts/ekran.sh" 800x600x24 > /dev/null
bash "$SKILL_DIR/scripts/vnc.sh" start -clip 400x300+100+100 > /dev/null; . ./vnc.env
timeout 30 vncdo -s "$VNC_SERWER" -p "$(cat vnc.haslo)" capture z.png move 50 40
python3 -c "import struct; print(*struct.unpack('>II', open('z.png','rb').read(24)[16:24]))"
xdotool getmouselocation | cut -d' ' -f1,2
bash "$SKILL_DIR/scripts/vnc.sh" stop > /dev/null; ekran_stop
# oczekiwane: 400 300
# oczekiwane: x:150 y:140
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ekran dostępny spoza serwera | brak `-localhost` | `-localhost` i port z `wolny-port.py` |
| dodatkowy nasłuch `[::1]:5900` | zachowanie 0.9.17 (także z `-noipv6`) | `-rfbportv6 -1` |
| hasło widoczne w `ps` | `-passwd` | `-storepasswd` + `-rfbauth` |
| „zabezpieczony” serwer z `-nopw` | `-nopw` tylko wycisza ostrzeżenie | hasło z pliku; `-nopw` tylko z `-localhost` na próbę |
| `Authorization required` na `:99` | konto bez grupy `ekran` | własny ekran (`ekran.sh`) |
| `vncdo` kod 3, `password check failed!` | złe hasło (liczy się 8 znaków) | hasło z `vnc.haslo` |
| `vncdo` kod 10, `Connection refused` | zły port albo jeden dwukropek | `127.0.0.1::PORT` |
| tekst przez VNC nie dochodzi, kod 0 | `-viewonly` albo kursor nie nad polem | `move` nad pole; sprawdź opcje serwera |
| polskie litery giną przy `vncdo type` | klawisze spoza układu | wklejenie ze schowka na ekranie (skill `xdotool`) |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-pokazu-i-wydajnosci.md` | pokaz klientowi (tylko oglądanie, wycinek ekranu, ograniczenie wejścia) i strojenie wolnego obrazu |
| `scripts/ekran.sh` | własny ekran Xvfb z ciasteczkiem (wczytaj `.`), sprzątanie `ekran_stop` |
| `references/clip-scale-wspolrzedne.md` | gdy klient steruje ekranem udostępnionym z `-clip` lub `-scale`: rozmiar obrazu i przeliczanie współrzędnych |
| `scripts/vnc.sh` | serwer VNC z hasłem losowym na wolnym porcie 127.0.0.1 i zatrzymanie po PID |
| `scripts/rfb.py` | sprawdzenie, czy na porcie odpowiada serwer VNC i czy wymaga hasła |
| `scripts/formularz.py` | okno próbne Tk do sprawdzenia, czy zdarzenia z VNC docierają do aplikacji |
| `scripts/wolny-port.py` | wolny port na 127.0.0.1 bez zderzeń z innymi agentami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `x11vnc` · danaco-id-0368 · plik `SKILL.md`
