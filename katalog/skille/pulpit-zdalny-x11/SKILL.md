---
name: pulpit-zdalny-x11
description: "Paczka narzędzi pulpitu zdalnego i sterowania X11 — xdotool (sterowanie myszą, klawiaturą i oknami), wmctrl (zarządzanie oknami przez menedżera EWMH, np. openbox), x11vnc (udostępnienie ekranu X przez VNC), websockify z noVNC 1.6 (podgląd VNC w przeglądarce) i xfreerdp3 (klient RDP do Windows). Sięgaj po tę paczkę przy automatyzacji programu okienkowego na własnym, wydzielonym ekranie Xvfb (wpisanie tekstu, klik, skrót, zrzut ekranu, nagranie), przy podglądzie takiego ekranu w przeglądarce albo kliencie VNC, przy sterowaniu ekranem przez VNC (vncdo) i przy sprawdzaniu logowania do serwera RDP klienta. Nie do automatyzacji samych stron WWW (playwright, shot-scraper, chrome) ani aplikacji Qt, które mogą działać bez ekranu (QT_QPA_PLATFORM=offscreen)."
license: xdotool (BSD-3-Clause), wmctrl (GPL-2.0), x11vnc (GPL-2.0), websockify (LGPL-3.0/MPL-2.0), xfreerdp3/FreeRDP (Apache-2.0) — bez ograniczeń użycia komercyjnego.
---

# pulpit-zdalny-x11 — xdotool, wmctrl, x11vnc, websockify/noVNC, xfreerdp3

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Na serwerze nie ma monitora. Program okienkowy dostaje ekran od **Xvfb** (wirtualny serwer X
w pamięci), a narzędzia z tej paczki pozwalają na nim działać:

| Narzędzie | Rola | Działa bez menedżera okien? |
|---|---|---|
| `xdotool` | szukanie okien, fokus, ruch i klik myszy, wpisywanie tekstu, skróty | tak, poza `windowactivate`/`getactivewindow` |
| `wmctrl` | lista okien, przesuwanie, zmiana rozmiaru, aktywacja, zamykanie, pulpity | **nie** — potrzebuje menedżera EWMH (sprawdzony `openbox`) |
| `x11vnc` | serwer VNC udostępniający istniejący ekran X | tak |
| `websockify` + noVNC | most WebSocket→VNC i klient VNC w przeglądarce | tak |
| `xfreerdp3` | klient RDP (Windows, serwery RDP); `+auth-only` sprawdza samo logowanie | nie dotyczy |

Kiedy sięgać:
- trzeba „przeklikać” program okienkowy (formularz, okno dialogowe, instalator) i sprawdzić wynik;
- trzeba zrobić zrzut ekranu albo nagranie działającej aplikacji okienkowej;
- człowiek albo inny program ma **zobaczyć** ekran (noVNC w przeglądarce, klient VNC, `vncdo`);
- trzeba sprawdzić, czy dane logowania do serwera RDP klienta działają.

Kiedy NIE — i czym to zrobić:

| Zadanie | Narzędzie |
|---|---|
| Automatyzacja strony WWW, zrzut strony | `playwright`, `shot-scraper`, `chrome --headless=new`, `python-automatyzacja` (Selenium) |
| Sterowanie ekranem przez VNC ze skryptu (klik, tekst, zrzut, porównanie z wzorcem) | `vncdo` / `vncdotool` — skill `automatyzacja-przegladarki-i-pulpitu` (tu tylko w połączeniu z x11vnc) |
| Aplikacja Qt bez potrzeby okna | `QT_QPA_PLATFORM=offscreen` (np. `python-aplikacje` według INDEKS.md) |
| Program z trybem wsadowym (GIMP, Inkscape, darktable-cli, melt...) | tryb bez okna tego programu — szybciej i pewniej niż klikanie |
| Program terminalowy (TUI) | `tmux` (`send-keys`, `capture-pane`) |
| Stały pulpit zdalny dla klienta | osobna infrastruktura; ta paczka służy do automatyzacji i diagnostyki |

## 2. Ścieżki i wersje na serwerze

| Program | Ścieżka | Wersja (29.09.2026) |
|---|---|---|
| `xdotool` | `/usr/bin/xdotool` | 3.20160805.1 |
| `wmctrl` | `/usr/bin/wmctrl` | 1.07 (pakiet 1.07+git20240228) |
| `x11vnc` | `/usr/bin/x11vnc` | 0.9.17 (lastmod 2025-04-11) |
| `websockify` | `/usr/bin/websockify` (Python) | 0.13.0 — nie ma `--version`, wersja z `dpkg -l websockify` |
| noVNC | `/usr/share/novnc` (`vnc.html`, `vnc_lite.html`) | 1.6.0 (pakiet `novnc`) |
| `xfreerdp3` | `/usr/bin/xfreerdp3` | FreeRDP 3.32.0 |
| `Xvfb`, `xvfb-run` | `/usr/bin` | Xvfb 21.1.22 |
| `openbox` | `/usr/bin/openbox` | 3.6.1 — lekki menedżer okien dla `wmctrl` |
| `vncdo` | `/danaco-nexus/danaco-programs/bin/vncdo` | vncdotool 1.4.2 (środowisko `python-automatyzacja`) |
| pomocnicze | `xdpyinfo`, `xwininfo`, `xprop`, `xev`, `xmessage`, `xrandr`, `xmodmap`, `setxkbmap`, `xauth`, `mcookie`, `import` (ImageMagick), `ffmpeg -f x11grab` | — |

Nie ma: `xclip`, `xsel`, `xwd`, `xinput`, `Xephyr`, serwera VNC innego niż x11vnc ani serwera RDP
(`xrdp`, `freerdp-shadow`) — pełnej sesji RDP nie da się tu przetestować lokalnie.

**Wspólny ekran `:99`** (`danaco-ekran.service`: `Xvfb :99 -screen 0 1920x1080x24 -dpi 96
-nolisten tcp -auth /etc/danaco/ekran/ekran.xauth`, użytkownik `nobody`, grupa `ekran`) wymaga
odczytu ciasteczka z `/etc/danaco/ekran/` (katalog `root:ekran 750`). Konto `admin` i sesje agentów
nie należą do grupy `ekran` (`id` → tylko `admin`), więc `DISPLAY=:99 xdotool getdisplaygeometry`
kończy się `Authorization required, but no authorization protocol specified`. Agent zawsze zakłada
**własny** Xvfb (przepis 1 albo 2).

Wpisy w rejestrze: `/danaco-nexus/danaco-programs/katalog/rejestr/devops.json` (xdotool, wmctrl, x11vnc,
websockify, xfreerdp3 — status `dziala`; vncdo ze skillem `automatyzacja-przegladarki-i-pulpitu`).
Katalog `references/` tego skilla zawiera starsze notatki z 28.09 (diagnostyka, wzorce) z dawną
numeracją przepisów; obowiązują polecenia z tego pliku.

## 3. Pliki tymczasowe i cache

- Wszystko, co tworzy sesja ekranu, trzymaj w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`
  (pliki nieużywane od 2 dni usuwa `systemd-tmpfiles`): ciasteczko X, logi, plik hasła VNC, listę
  PID-ów. Skrypt z przepisu 1 używa katalogu `$TMPDIR/ekran-N` (prawa 700).
- `xvfb-run -a` sam tworzy `$TMPDIR/xvfb-run.XXXXXX/Xauthority` i sprząta go po zakończeniu.
- `openbox` zapisuje log w `~/.cache/openbox/openbox.log`; `~/.cache` to dowiązanie do
  `/danaco-nexus/danaco-cache/konta/$USER`, więc to działa mimo zamkniętego `~`.
- `x11vnc -storepasswd` **zawsze z nazwą pliku** (`x11vnc -storepasswd HASŁO "$D/vnc.pass"`);
  domyślna ścieżka `~/.vnc/passwd` leży w zamkniętym `~`.
- `xfreerdp3 /cert:tofu` zapamiętuje certyfikat serwera przy pierwszym połączeniu — na tym serwerze
  nie było serwera RDP, więc miejsca zapisu nie sprawdzono; na próby używaj `/cert:ignore`.
- Zrzuty, nagrania i wyniki pracy zapisuj w katalogu projektu, nie w `~` ani w `$TMPDIR`.
- Na tym samym koncie `admin` pracuje wielu agentów — 29.09 działały jednocześnie cudze `Xvfb :77`,
  `:100`, `:101`. Nigdy `pkill Xvfb`/`pkill x11vnc`: zatrzymuj wyłącznie własne procesy po PID.

## 4. Przegląd poleceń i opcji

**xdotool** (polecenia można łączyć w jednym wywołaniu; `search` zapisuje wynik na „stos okien”):

| Polecenie | Uwagi z prób |
|---|---|
| `search --sync --name 'Tytuł'` / `--class Klasa` / `--onlyvisible` | `--sync` czeka, aż okno się pojawi; zwraca ID (jedno na wiersz) |
| `windowfocus --sync ID` | działa bez menedżera okien |
| `windowactivate ID`, `getactivewindow` | bez WM: `Your windowmanager claims not to support _NET_ACTIVE_WINDOW`; z openbox działa |
| `getwindowgeometry --shell ID` | zmienne `X Y WIDTH HEIGHT` do `eval` |
| `getwindowname ID`, `getwindowpid ID` | Tk i xmessage nie ustawiają `_NET_WM_PID` → `has no pid associated` |
| `mousemove --sync X Y`, `click 1`, `getmouselocation` | patrz pułapka resetu serwera (przepis 1) |
| `type --delay 12 'tekst'`, `key Return`, `key ctrl+v` | domyślne opóźnienie 12 ms na znak |
| `sleep 0.5` | pauza wewnątrz łańcucha |

Ważne: jeśli w tym samym wywołaniu było `search`, to `type`, `key` i `click` bez `--window` idą do
okna `%1` przez XSendEvent (tak mówi `man xdotool`, „SENDEVENT NOTES”) — okno Tk takie zdarzenia
zignorowało. Pisz osobnym wywołaniem `xdotool type ...` (stos pusty → XTEST do okna z fokusem).

**wmctrl** (tylko z menedżerem okien): `-m` (info o WM), `-l -G` (okna z geometrią), `-d` (pulpity),
`-r 'tytuł' -e 0,X,Y,SZER,WYS` (przesuń/zmień rozmiar), `-a 'tytuł'` (aktywuj), `-c 'tytuł'` (zamknij),
`-s N` (przełącz pulpit).

**x11vnc**:

| Opcja | Znaczenie |
|---|---|
| `-display :N -auth PLIK` | który ekran i ciasteczko do niego |
| `-localhost` | tylko 127.0.0.1 (i ::1) |
| `-rfbport P` / `-autoport 15900` | port stały / pierwszy wolny od 15900; z `-bg` wypisuje `PORT=15900` |
| `-rfbportv6 -1` | wyłącza dodatkowy nasłuch na `[::1]:5900` (patrz sekcja 8) |
| `-rfbauth PLIK` | hasło z pliku utworzonego `-storepasswd HASŁO PLIK`; w VNC liczy się tylko 8 znaków |
| `-passwd HASŁO` | hasło w argumentach — widoczne w `ps`, nie używaj |
| `-nopw` | **tylko wyłącza ostrzeżenie** o braku hasła, niczego nie zabezpiecza |
| `-forever`, `-shared` | nie kończ po pierwszym kliencie, wielu klientów naraz |
| `-viewonly` | klienci tylko patrzą (sprawdzone: wpisywanie przez vncdo nie dociera) |
| `-once`, `-timeout n` | koniec po pierwszym kliencie / gdy nikt się nie połączy w n s |
| `-bg`, `-o PLIK` | praca w tle, log do pliku |

**websockify**: `websockify [--web /usr/share/novnc] 127.0.0.1:PORT_WS 127.0.0.1:PORT_VNC`.
Bez adresu (`websockify 16095 ...`) słucha na **0.0.0.0** — zawsze podawaj `127.0.0.1:`.
Przydatne: `--idle-timeout N` (koniec po N s bez połączeń; sprawdzone: 3 → 3,3 s), `--timeout N`,
`--run-once`, `-D` (demon), `--cert/--key` (TLS), `--unix-listen PLIK` (gniazdo z prawami 0600),
`--token-plugin` (wiele celów).

**xfreerdp3**: `/v:host[:port]`, `/u:użytkownik`, `/d:domena`, `/from-stdin:force` (hasło ze stdin
przed połączeniem), `/args-from:file:PLIK` (wszystkie argumenty z pliku, po jednym w wierszu — nie
łączy się z innymi argumentami), `/cert:ignore|tofu|deny`, `+auth-only` (tylko logowanie, bez okna),
`/timeout:MS` (domyślnie 15000), `/log-level:ERROR`, `/size:1280x800`, `/app:`, `/drive:nazwa,ścieżka`,
`/sec:nla|tls|rdp`. `/p:hasło` działa, ale program sam ostrzega, że hasło widać na liście procesów.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

### Przepis 1. Własny ekran Xvfb z ciasteczkiem (skrypt `ekran.sh`)

```bash
# Źródłuj: . ekran.sh [SZERxWYSxGLEBIA] — własny Xvfb z ciasteczkiem MIT-MAGIC-COOKIE w $TMPDIR.
# Ustawia DISPLAY, XAUTHORITY, EKRAN_PID; sprzątanie: ekran_stop
: "${TMPDIR:=/danaco-nexus/danaco-cache/konta/$USER/tmp}"
for n in $(seq 140 199); do
  [ -e "/tmp/.X11-unix/X$n" ] || [ -e "/tmp/.X$n-lock" ] || break
done
export DISPLAY=":$n" XAUTHORITY="$TMPDIR/ekran-$n/Xauthority"
mkdir -p "$TMPDIR/ekran-$n" && chmod 700 "$TMPDIR/ekran-$n"
touch "$XAUTHORITY"; xauth -q -f "$XAUTHORITY" add "$DISPLAY" . "$(mcookie)"
Xvfb "$DISPLAY" -screen 0 "${1:-1280x800x24}" -nolisten tcp -noreset -auth "$XAUTHORITY" 2>"$TMPDIR/ekran-$n/xvfb.log" &
EKRAN_PID=$!
for _ in $(seq 50); do xdpyinfo >/dev/null 2>&1 && break; sleep 0.1; done
ekran_stop() { kill "$EKRAN_PID" 2>/dev/null; wait "$EKRAN_PID" 2>/dev/null; rm -rf "$TMPDIR/ekran-${DISPLAY#:}"; }
echo "ekran $DISPLAY gotowy (Xvfb PID $EKRAN_PID)"
```

```bash
. ./ekran.sh 1280x800x24          # ekran :140 gotowy (0,09 s)
xdotool getdisplaygeometry        # 1280 800
XAUTHORITY=/dev/null xdotool getdisplaygeometry   # Authorization required... — obcy bez ciasteczka nie wejdzie
ekran_stop
```

Dlaczego tak:
- **Ciasteczko**: Xvfb uruchomiony bez `-auth` przyjął klienta z `XAUTHORITY=/dev/null`, a gniazdo
  `/tmp/.X11-unix/XN` ma prawa `srwxrwxrwx` — każde konto na serwerze mogłoby czytać ekran i wysyłać
  klawisze. Z `-auth` wpuszcza tylko posiadacza pliku (prawa 600).
- **Wolny numer**: stałe `:77` czy `:100` są już zajmowane przez innych agentów; pętla omija
  zajęte gniazda i pliki blokad.
- **`-noreset`**: bez niego serwer X resetuje się po odłączeniu ostatniego klienta. Sprawdzone:
  `xdotool mousemove 100 100` i osobne `xdotool getmouselocation` dało `x:640 y:400` (kursor wrócił
  na środek), a `setxkbmap pl` przepadał; z `-noreset` stan zostaje (`x:100 y:100`, układ `pl`).
- Rozdzielczości nie zmienisz później: `xrandr` pokazuje jeden tryb (maksimum = bieżący),
  `xrandr -s 1024x768` → `Size 1024x768 not found`. Rozmiar wybierz przy starcie.

### Przepis 2. Jednorazowe polecenie na ekranie: xvfb-run

```bash
xvfb-run -a -s "-screen 0 1024x768x24" bash -c 'echo "$DISPLAY $XAUTHORITY"; xdotool getdisplaygeometry'
# :102 /danaco-nexus/danaco-cache/konta/admin/tmp/xvfb-run.qNLiGV/Xauthority
# 1024 768
```

`-a` wybiera wolny numer (tu :102), ciasteczko trafia do `$TMPDIR/xvfb-run.XXXXXX`, a po zakończeniu
polecenia Xvfb jest zamykany. Wygodne dla jednego skryptu; gdy ekran ma żyć dłużej (podgląd, kilka
kroków), użyj przepisu 1 albo 9.

### Przepis 3. Wpisanie tekstu i Enter w oknie programu

Okno testowe `formularz.py` (Tk; przechodzi `ruff check` i `ruff format --check`):

```python
"""Okno testowe Tk: pole tekstowe i przycisk; Enter albo klik zapisuje tekst do pliku i zamyka okno."""

import sys
import tkinter as tk

wynik = sys.argv[1]
okno = tk.Tk()
okno.title("Formularz testowy")
okno.geometry("400x120+50+50")
pole = tk.Entry(okno, width=40)
pole.pack(pady=10)
pole.focus_set()


def zapisz(_zdarzenie=None):
    with open(wynik, "w", encoding="utf-8") as f:
        f.write(pole.get())
    okno.destroy()


tk.Button(okno, text="Zapisz", command=zapisz).pack()
okno.bind("<Return>", zapisz)
okno.mainloop()
```

```bash
. ./ekran.sh
python3 formularz.py wynik.txt & APP=$!
ID=$(xdotool search --sync --name "Formularz testowy" | head -1)
xdotool windowfocus --sync "$ID"
xdotool type 'Jan Kowalski 123'
xdotool key Return
wait $APP; cat wynik.txt          # Jan Kowalski 123
ekran_stop
```

Wynik sprawdzaj skutkiem w aplikacji (plik, zrzut ekranu), nie kodem wyjścia xdotool — ten jest 0
także wtedy, gdy zdarzenia nie dotarły. Pułapka sprawdzona na tym oknie: łańcuch
`xdotool search --sync --name "Formularz testowy" windowfocus --sync type '...' key Return`
(tak wygląda przykład w rejestrze) trwał 0,68 s, a do okna Tk nie dotarł ani tekst, ani Enter —
także z `sleep 0.3` w łańcuchu. Ten sam `search ... windowfocus --sync` i **osobne** `xdotool type`
działa. Program `xev` odbiera łańcuch poprawnie, więc zachowanie zależy od aplikacji.

### Przepis 4. Klik w miejsce okna według jego geometrii

```bash
python3 formularz.py wynik.txt & APP=$!
W=$(xdotool search --sync --name "Formularz testowy" | head -1)
eval "$(xdotool getwindowgeometry --shell "$W")"          # X=50 Y=50 WIDTH=400 HEIGHT=120
xdotool mousemove --sync $((X + WIDTH / 2)) $((Y + 25)) click 1 type 'klik w pole'
xdotool mousemove --sync $((X + WIDTH / 2)) $((Y + 55)) click 1                  # przycisk „Zapisz”
wait $APP; cat wynik.txt                                    # klik w pole
```

Współrzędne liczone od lewego górnego rogu okna są odporne na przesunięcie okna. Tu `type` w tym
samym wywołaniu co `mousemove`/`click` zadziałał, bo wywołanie nie zaczyna się od `search` (stos
okien pusty). Dla przycisków bez stałego położenia zrób zrzut (przepis 7) i wyznacz punkt z obrazu.

### Przepis 5. Polskie znaki: schowek zamiast `xdotool type`

`xdotool type 'Zażółć gęślą jaźń – Jan Kowalski'` wpisał do okna Tk tylko `Za gl ja  Jan Kowalski`.
Nie pomogły: `--delay 200`, nazwy klawiszy (`xdotool key zabovedot`), układ `setxkbmap pl`
(z klientem trzymającym połączenie układ był już `pl`), `LC_ALL=C.UTF-8`. `xev` dostawał przy tym
poprawne `ż` i `–`, więc problem leży po stronie Tk. `vncdo type` przez VNC też zgubił polskie litery.
Pewna droga — wkleić tekst ze schowka:

```python
"""Wystawia tekst w schowku X11 (CLIPBOARD) przez N sekund - do wklejenia ctrl+v w aplikacji."""

import sys
import tkinter as tk

tekst, sekundy = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 5
r = tk.Tk()
r.withdraw()
r.clipboard_clear()
r.clipboard_append(tekst)
r.update()
r.after(int(sekundy * 1000), r.destroy)
r.mainloop()
```

```bash
python3 formularz.py wynik.txt & APP=$!
ID=$(xdotool search --sync --name "Formularz testowy" | head -1)
python3 schowek.py 'Zażółć gęślą jaźń – Jan Kowalski' 3 &   # właściciel schowka musi żyć do wklejenia
sleep 0.5
xdotool windowfocus --sync "$ID"; xdotool key ctrl+v; sleep 0.3; xdotool key Return
wait $APP; cat wynik.txt          # Zażółć gęślą jaźń – Jan Kowalski
```

`xclip` i `xsel` nie są zainstalowane — stąd mały skrypt Tk. Skrót wklejania zależy od aplikacji
(`ctrl+v`, w terminalach `ctrl+shift+v`).

### Przepis 6. Menedżer okien openbox i wmctrl

```bash
. ./ekran.sh
openbox & WM=$!
for _ in $(seq 30); do wmctrl -m >/dev/null 2>&1 && break; sleep 0.2; done
xmessage -title "Komunikat testowy" "Ala ma kota" &
python3 formularz.py wynik.txt & APP=$!
xdotool search --sync --name "Formularz testowy" >/dev/null
wmctrl -l -G                                      # ID, pulpit, x, y, szer., wys., host, tytuł
wmctrl -d                                         # 4 pulpity: pulpit 1..4
wmctrl -r "Formularz testowy" -e 0,300,200,500,150
wmctrl -a "Formularz testowy"; xdotool getactivewindow getwindowname   # Formularz testowy
wmctrl -c "Komunikat testowy"                     # zamyka xmessage
kill $APP $WM; ekran_stop
```

Bez menedżera `wmctrl -l`, `-m`, `-d` kończą się kodem 1 (`Cannot get client list properties`,
`Cannot get window manager info properties`, `Cannot get number of desktops properties`). Openbox
jest gotowy po ok. 0,3 s (pętla z `wmctrl -m`), wypisuje nieszkodliwe `Nie można znaleźć prawidłowego pliku menu
"/var/lib/openbox/debian-menu.xml"` i dodaje ramki: po `-e 0,300,200,500,150` `xdotool` podał pozycję
302,244 (obszar klienta wewnątrz ramki). Z openbox działa też `xdotool windowactivate`.

### Przepis 7. Zrzut ekranu, zrzut okna, nagranie wideo

```bash
import -window root zrzut.png                         # cały ekran, 0,07 s
import -window "$(xdotool search --name 'Komunikat testowy' | head -1)" okno.png   # samo okno
ffmpeg -hide_banner -loglevel error -y -f x11grab -video_size 1280x800 -framerate 10 \
  -i "$DISPLAY" -t 3 -c:v libx264 -pix_fmt yuv420p nagranie.mp4                   # 3 s, 30 klatek
ffmpeg -hide_banner -loglevel error -y -f x11grab -video_size 1280x800 -i "$DISPLAY" -frames:v 1 klatka.png
xwininfo -root -tree | grep '"'                        # okna z tytułami i geometrią, bez WM
xprop -id "$ID" WM_NAME WM_CLASS                       # tytuł i klasa okna
```

`import` i `ffmpeg` biorą ekran z `DISPLAY`, a ciasteczko z `XAUTHORITY` — oba muszą być ustawione.
`-video_size` musi zgadzać się z rozmiarem ekranu (`xdotool getdisplaygeometry`). Zrzut przez VNC
(`vncdo capture`) opisuje przepis 8.

### Przepis 8. x11vnc z hasłem i sterowanie przez vncdo

```bash
. ./ekran.sh; D="$TMPDIR/ekran-${DISPLAY#:}"
x11vnc -storepasswd 'Tajne-12' "$D/vnc.pass"          # stored passwd in file: ... (8 B, prawa 600)
P=15900; while ss -ltn | grep -q ":$P "; do P=$((P + 1)); done
x11vnc -display "$DISPLAY" -auth "$XAUTHORITY" -localhost -rfbport "$P" -rfbportv6 -1 \
  -rfbauth "$D/vnc.pass" -forever -shared -o "$D/x11vnc.log" >/dev/null 2>&1 & VNC=$!
until ss -ltn | grep -q "127.0.0.1:$P "; do sleep 0.2; done
export PYTHONWARNINGS=ignore                           # ukrywa CryptographyDeprecationWarning z vncdotool
python3 formularz.py wynik.txt & APP=$!; xdotool search --sync --name "Formularz testowy" >/dev/null
vncdo -s "127.0.0.1::$P" -p 'Tajne-12' capture vnc.png          # 1280x800, ok. 1,1 s
vncdo -s "127.0.0.1::$P" -p 'Tajne-12' move 250 65 type 'Jan Kowalski' key enter
wait $APP; cat wynik.txt                               # Jan Kowalski
kill $VNC; ekran_stop
```

- Bez menedżera okien fokus klawiatury idzie za kursorem, dlatego `move` nad pole przed `type`.
  Pierwsza próba z `move 250 100 click 1` trafiła w przycisk „Zapisz” i zapisała pusty tekst —
  współrzędne sprawdzaj na zrzucie.
- Kody `vncdo`: złe hasło → 3 (`password check failed!`), brak serwera → 10 (`Connection refused`).
- VNC bierze tylko 8 znaków hasła: klient z hasłem wydłużonym o dowolne znaki też się połączył.
- `-viewonly` blokuje wejście: `vncdo ... type ... key enter` zakończył się kodem 0, ale okno nic nie
  dostało; zrzut działa. Do pokazu klientowi uruchamiaj x11vnc z `-viewonly`.
- `ss -ltnp` pokazuje nasłuch tylko na `127.0.0.1:P` i `[::1]:P`; bez `-rfbportv6 -1` dochodzi jeszcze
  `[::1]:5900`, nawet z `-noipv6`.

### Przepis 9. Podgląd ekranu w przeglądarce: Xvfb + x11vnc + websockify/noVNC (`podglad.sh`)

```bash
#!/bin/bash
# podglad.sh start [SZERxWYSxGLEBIA] — Xvfb + x11vnc (hasło) + websockify/noVNC, wszystko na 127.0.0.1
# podglad.sh stop KATALOG           — zatrzymuje procesy zapisane w KATALOG/pids i sprząta
set -eu
: "${TMPDIR:=/danaco-nexus/danaco-cache/konta/$USER/tmp}"
case "${1:-}" in
start)
  . "$(dirname "$0")/ekran.sh" "${2:-1280x800x24}" >/dev/null
  D="$TMPDIR/ekran-${DISPLAY#:}"
  echo "$EKRAN_PID" > "$D/pids"
  HASLO=$(tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 8)      # VNC używa tylko 8 znaków
  x11vnc -storepasswd "$HASLO" "$D/vnc.pass" >/dev/null 2>&1
  P=15900; while ss -ltn | grep -q ":$P "; do P=$((P + 1)); done
  x11vnc -display "$DISPLAY" -auth "$XAUTHORITY" -localhost -rfbport "$P" -rfbportv6 -1 \
    -rfbauth "$D/vnc.pass" -forever -shared -o "$D/x11vnc.log" >/dev/null 2>&1 &
  echo $! >> "$D/pids"
  W=16080; while ss -ltn | grep -q ":$W "; do W=$((W + 1)); done
  websockify --web /usr/share/novnc "127.0.0.1:$W" "127.0.0.1:$P" > "$D/websockify.log" 2>&1 &
  echo $! >> "$D/pids"
  until ss -ltn | grep -q "127.0.0.1:$P " && ss -ltn | grep -q "127.0.0.1:$W "; do sleep 0.2; done
  printf 'export DISPLAY=%s XAUTHORITY=%s\n' "$DISPLAY" "$XAUTHORITY" > "$D/env.sh"
  echo "katalog:  $D"
  echo "ekran:    . $D/env.sh"
  echo "VNC:      127.0.0.1::$P  hasło $HASLO"
  echo "noVNC:    http://127.0.0.1:$W/vnc.html?autoconnect=1&resize=scale"
  ;;
stop)
  xargs -r kill < "$2/pids" 2>/dev/null || true
  sleep 0.5; rm -rf "$2"
  ;;
*) echo "użycie: $0 start [ROZMIAR] | stop KATALOG" >&2; exit 2 ;;
esac
```

```bash
./podglad.sh start                     # katalog, ekran, VNC 127.0.0.1::15900 hasło ..., adres noVNC
. /danaco-nexus/danaco-cache/konta/admin/tmp/ekran-140/env.sh      # w kolejnych poleceniach (także w nowej powłoce)
xmessage "Sesja trwa" &                # dowolny program na tym ekranie
shot-scraper shot "http://127.0.0.1:16080/vnc.html?autoconnect=1&password=HASŁO&resize=scale" \
  --wait 5000 --width 1280 --height 800 -o novnc.png     # 7,2 s; widać okno z ekranu Xvfb
./podglad.sh stop /danaco-nexus/danaco-cache/konta/admin/tmp/ekran-140   # procesy zabite, porty wolne
```

Procesy uruchomione w tle przetrwały koniec polecenia i były używane z następnych wywołań. Pamięć po
starcie: Xvfb 69 MB, x11vnc 16 MB, websockify 45 MB. Człowiek ogląda podgląd przez tunel SSH do portu
websockify (np. `ssh -L 16080:127.0.0.1:16080 ...`) — port nie jest wystawiony na zewnątrz. Rejestr
wspomina też VNC przez WebSocket za Caddy; konfiguracja Caddy (`/etc/danaco/caddy`) należy do
właściciela serwera i nie jest czytelna dla konta agenta. Hasło w adresie (`password=`) nadaje się
do testów, nie do linków wysyłanych ludziom.

### Przepis 10. Diagnostyka łańcucha warstwa po warstwie

```bash
ss -ltnp | grep -E ':(15900|16080) '                  # kto słucha i na jakim adresie
exec 3<>/dev/tcp/127.0.0.1/15900; head -c 12 <&3; exec 3<&-      # RFB 003.008 = to jest VNC
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:16080/vnc.html                 # 200
curl -s -i -N --max-time 3 -H "Connection: Upgrade" -H "Upgrade: websocket" \
  -H "Sec-WebSocket-Version: 13" -H "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" \
  -H "Sec-WebSocket-Protocol: binary" http://127.0.0.1:16080/websockify | head -c 300 | strings
# HTTP/1.1 101 Switching Protocols ... Sec-WebSocket-Protocol: binary ... RFB 003.008
```

Kolejność: gniazdo → nagłówek RFB → strona noVNC (200) → uzgodnienie WebSocket (101 i `RFB 003.008`
przepuszczone przez most). Kod 200 dla `vnc.html` sprawdza tylko serwowanie plików; dopiero 101
z nagłówkiem RFB potwierdza, że most dochodzi do x11vnc. Log websockify pokazuje ustawienia (`Listen
on 127.0.0.1:16080`, `No SSL/TLS support (no cert file)`, `proxying from ... to ...`).

### Przepis 11. Sprawdzenie logowania RDP bez hasła w argumentach

```bash
umask 077
printf '%s\n' '/v:serwer.klienta.pl' '/u:jan' '/p:HASŁO' '/cert:tofu' '+auth-only' '/timeout:5000' > "$TMPDIR/rdp-args.txt"
xfreerdp3 /args-from:file:"$TMPDIR/rdp-args.txt" > rdp.log 2>&1; echo "kod=$?"; rm -f "$TMPDIR/rdp-args.txt"
# albo hasło ze stdin:
printf '%s\n' "$HASLO_RDP" | xfreerdp3 /v:serwer.klienta.pl /u:jan /from-stdin:force /cert:tofu +auth-only
```

Sprawdzone bez serwera RDP (na zamkniętym porcie 127.0.0.1:13389 i adresie 192.0.2.1): `+auth-only`
nie potrzebuje ekranu (`Authentication only. Don't connect to X`); połączenie odrzucone → kod 141
(`ERRCONNECT_CONNECT_FAILED`, choć log pisze też `Authentication only, exit status 0`); `/timeout:3000`
kończy próbę po 3,05 s (domyślnie 15 s); `/from-stdin:force` z pustym wejściem → kod 24;
`/args-from` połączone z innym argumentem → kod 22 (`can not be used in combination with other
arguments`); pełna sesja bez `DISPLAY` → kod 136 (`failed to open display`,
`ERRCONNECT_PRE_CONNECT_FAILED`), więc sesję z oknem uruchamiaj na własnym ekranie (`xvfb-run -a
xfreerdp3 ...` jak w rejestrze). Z `/from-stdin` i `/args-from` znikają ostrzeżenia `Using /p is
insecure`. Udanego logowania nie dało się tu sprawdzić — brak serwera RDP.

### Przepis 12. Sprzątanie i kontrola, że nic nie zostało

```bash
kill "$APP" "$VNC" "$WM" 2>/dev/null; ekran_stop          # tylko własne PID-y
ls /tmp/.X11-unix/                                          # zniknęło własne XN; cudze X77, X100... zostają
ss -ltn | grep -E ':(159[0-9][0-9]|160[89][0-9]) '         # żadnych własnych portów
pgrep -a -u "$USER" -f "Xvfb $DISPLAY"                      # pusto
```

Po `ekran_stop` znika gniazdo i plik blokady ekranu; `podglad.sh stop` zabija procesy z pliku `pids`.
Przerwany skrypt zostawia procesy — dlatego PID-y zapisuj do pliku od razu po starcie.

## 6. Integracja z innymi programami serwera

- **vncdo / python-automatyzacja** (vncdotool): skrypty klik–tekst–zrzut–porównanie z wzorcem
  (`expect`) na ekranie udostępnionym przez x11vnc (przepis 8); szczegóły w skillu
  `automatyzacja-przegladarki-i-pulpitu`.
- **shot-scraper / chrome**: zrzut strony noVNC dowodzi, że cały łańcuch działa (przepis 9);
  `chrome` wymaga `--no-sandbox` i `--headless=new` (rejestr).
- **ffmpeg**: nagrywanie ekranu `-f x11grab` (przepis 7), dalsza obróbka nagrania.
- **ImageMagick `import`**, `compare`: zrzuty i porównanie z wzorcem po kroku automatyzacji.
- **Programy okienkowe z katalogu** (`audacity`, `darktable`, `rawtherapee`, `shotcut`, `freecad`...):
  INDEKS.md opisuje je na ekranie `:99`, do którego agent nie ma dostępu — do prób uruchamiaj je
  na własnym Xvfb z tej paczki, a do pracy wsadowej używaj ich trybów bez okna.
- **bramka**: sprawdza kod Pythona, JS, Go i Rusta — skrypty `formularz.py` i `schowek.py`
  przechodzą `ruff check` i `ruff format --check`; skrypty powłoki (`ekran.sh`, `podglad.sh`) nie są
  przez bramkę sprawdzane, więc testuj je uruchomieniem.

## 7. Wydajność

| Operacja | Czas / zasoby (29.09.2026, obciążony serwer) |
|---|---|
| Start Xvfb do gotowości (`xdpyinfo` odpowiada) | 0,09 s |
| Łańcuch `search ... windowfocus ... type` 16 znaków | 0,68 s (`type` domyślnie 12 ms na znak) |
| `import -window root` | 0,07 s |
| `vncdo capture` przez x11vnc | ok. 1,1 s (połączenie + uzgodnienie hasła) |
| `ffmpeg x11grab` 3 s nagrania | 3,2 s (czas rzeczywisty) |
| `shot-scraper` strony noVNC z `--wait 5000` | 7,2 s |
| RSS: Xvfb 1280x800 / x11vnc / websockify | 69 / 16 / 45 MB |

Wnioski: do samej automatyzacji wystarczy Xvfb + xdotool — VNC i noVNC dokładaj tylko, gdy ktoś ma
patrzeć albo sterować przez VNC. Każde wywołanie xdotool to osobny proces i połączenie z serwerem X,
więc serie operacji na tym samym oknie łącz w jedno wywołanie tam, gdzie nie ma `search` (przepis 4).
Większy ekran to więcej pamięci Xvfb i większe zrzuty — dobierz rozdzielczość do aplikacji.

## 8. Typowe błędy: objaw → przyczyna → naprawa

- **`Authorization required, but no authorization protocol specified` na `:99`** → brak grupy
  `ekran` → własny Xvfb (przepis 1/2).
- **Ten sam błąd na własnym ekranie** → inna powłoka bez `XAUTHORITY` → `. $TMPDIR/ekran-N/env.sh`
  albo `export XAUTHORITY=...`.
- **`Server is already active for display N`** → numer zajęty (także przez innych agentów) →
  wybieraj wolny automatycznie (`xvfb-run -a`, pętla z przepisu 1).
- **Kursor „wraca na środek”, układ klawiatury znika między poleceniami** → reset serwera X po
  odłączeniu ostatniego klienta → Xvfb z `-noreset` albo stały klient.
- **`Your windowmanager claims not to support _NET_ACTIVE_WINDOW`** → `windowactivate`/
  `getactivewindow` bez WM → `windowfocus --sync` albo uruchom `openbox`.
- **`wmctrl`: `Cannot get client list properties`, kod 1** → brak menedżera okien → `openbox &`.
- **Tekst nie dociera, kod xdotool 0** → `type` w łańcuchu po `search` idzie przez XSendEvent albo
  aplikacja nie ma jeszcze fokusu → osobne `xdotool type` po `windowfocus --sync`; weryfikuj skutek.
- **Znikają polskie litery (`Za gl ja`)** → xdotool/vncdo nie przenoszą ich do aplikacji Tk →
  wklejanie ze schowka (przepis 5).
- **`X Error of failed request: BadWindow` po `key --window ID Return`** → okno zamknęło się po Enterze,
  a xdotool wysyłał jeszcze zwolnienie klawisza → nieszkodliwe, gdy skutek (zapis) nastąpił.
- **`vncdo` kod 3 / `password check failed!`** → złe hasło (pierwsze 8 znaków); **kod 10** → brak serwera
  albo zły port (`127.0.0.1::PORT` — dwa dwukropki przed numerem portu).
- **Hasło VNC widoczne w `ps`** → użyto `-passwd` → `-storepasswd` + `-rfbauth`.
- **„Zabezpieczone” `-nopw`** → ta opcja tylko wycisza ostrzeżenie → hasło przez `-rfbauth`.
- **Serwer VNC lub websockify dostępny spoza serwera** → brak `-localhost` / websockify bez adresu
  słucha na `0.0.0.0` → `-localhost` i `127.0.0.1:PORT`.
- **Dodatkowy nasłuch `[::1]:5900`** → zachowanie x11vnc 0.9.17 (także z `-noipv6`) → `-rfbportv6 -1`.
- **noVNC się nie łączy, a `vnc.html` daje 200** → most nie dochodzi do x11vnc → test uzgodnienia
  WebSocket (przepis 10), zgodność portów, hasło.
- **`websockify --version` wypisuje tylko składnię** → brak takiej opcji → `dpkg -l websockify`.
- **`xrandr -s ...`: `Size ... not found in available modes`** → Xvfb ma jeden tryb → nowy Xvfb
  z właściwym `-screen`.
- **`xfreerdp3` kod 136 `failed to open display`** → brak `DISPLAY` przy pełnej sesji → `xvfb-run -a`
  albo `+auth-only`; **kod 141** → brak połączenia (port, zapora, adres); **kod 24** przy
  `/from-stdin:force` → puste stdin.
- **Po przerwanym skrypcie zostają procesy** → PID-y nie zapisane → plik `pids`, sprzątanie po PID,
  nigdy `pkill` po nazwie na współdzielonym koncie.

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp`; własny ekran z ciasteczkiem (`ekran.sh` albo
   `xvfb-run -a`), nigdy `:99` ani stały numer.
2. Rozdzielczość ustalona przy starcie; przy wielu krokach `-noreset`.
3. Aplikacja wystartowała: `xdotool search --sync --name ...` zwraca ID.
4. Fokus przez `windowfocus --sync` (lub `openbox` + `windowactivate`), tekst osobnym `xdotool type`;
   polskie znaki przez schowek.
5. Skutek każdego kroku sprawdzony (plik wyniku, zrzut `import`, `xwininfo`), nie tylko kod wyjścia.
6. VNC: `-localhost`, `-rfbportv6 -1`, `-rfbauth` z pliku w `$TMPDIR`, `-viewonly` przy pokazie.
7. websockify: `127.0.0.1:PORT`, najlepiej `--idle-timeout`; łańcuch sprawdzony testem 101 + RFB.
8. RDP: hasło przez `/from-stdin:force` albo `/args-from:file:` (prawa 600), `+auth-only` do testu logowania.
9. Wszystkie PID-y zapisane i zatrzymane; gniazdo `/tmp/.X11-unix/XN` i porty zwolnione.
10. Zrzuty i nagrania przeniesione do katalogu projektu; `$TMPDIR/ekran-N` usunięty.

## 10. Ścieżka nauki

1. Uruchom `ekran.sh`, sprawdź `xdpyinfo`, `xdotool getdisplaygeometry` i odmowę bez ciasteczka.
2. Powtórz pułapkę resetu: dwa osobne `xdotool` bez `-noreset` i z `-noreset` (przepis 1).
3. Przejdź przepisy 3 i 4 na `formularz.py`; porównaj łańcuch z `search` z osobnym `type`.
4. Obejrzyj zdarzenia w `xev -event keyboard` podczas `xdotool type 'aż'` i wklej polski tekst przez
   schowek (przepis 5).
5. Dodaj `openbox` i przećwicz `wmctrl -l -G`, `-r -e`, `-a`, `-c` (przepis 6).
6. Zrób zrzut ekranu, zrzut okna i 3-sekundowe nagranie (przepis 7).
7. Postaw x11vnc z hasłem, steruj przez `vncdo`, sprawdź `-viewonly` i kody błędów (przepis 8).
8. Zbuduj pełny podgląd `podglad.sh`, zdiagnozuj go przepisem 10 i zrób zrzut noVNC przez shot-scraper.
9. Przećwicz bezpieczne przekazywanie hasła do `xfreerdp3` i odczyt kodów błędów (przepis 11).
10. Zakończ zawsze przepisem 12 — sprzątanie po PID na współdzielonym koncie.
