---
name: xdotool
description: "xdotool 3.20160805: steruje myszą, klawiaturą i oknami X11 na własnym ekranie Xvfb — wyszukanie okna po nazwie lub klasie (z czekaniem), fokus, geometria okna, ruch i klik myszy, wpisywanie tekstu, skróty klawiszowe; działa bez menedżera okien. Paczka daje skrypt własnego ekranu z ciasteczkiem, okno próbne i obejście dla polskich znaków przez schowek. Używaj zawsze, gdy trzeba przeklikać program okienkowy (formularz, dialog, instalator), wpisać tekst albo wysłać skrót do aplikacji X11, kliknąć w miejsce okna i sprawdzić skutek zrzutem ekranu. Strony WWW automatyzuje playwright, sterowanie przez VNC vncdo, podgląd ekranu x11vnc z websockify."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0370
  program: xdotool
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.20160805.1"
---

# xdotool

Serwer nie ma monitora: program okienkowy dostaje ekran od Xvfb, a xdotool wysyła na ten ekran
zdarzenia myszy i klawiatury. Kod wyjścia xdotool jest 0 także wtedy, gdy aplikacja zdarzeń nie
przyjęła — skutek każdego kroku sprawdzaj w aplikacji (plik wyniku, zrzut ekranu), nie po kodzie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `xdotool` → `bin/xdotool` → `/usr/bin/xdotool` |
| wersja | `xdotool version 3.20160805.1` |
| ekran | zawsze własny Xvfb (`scripts/ekran.sh` albo `xvfb-run -a`); wspólny `:99` wymaga grupy `ekran`, której konta nie mają |
| pomocnicze | `Xvfb`, `xvfb-run`, `xauth`, `xdpyinfo`, `xwininfo`, `xprop`, `import` (zrzut), `ffmpeg -f x11grab` (nagranie), `openbox` (menedżer okien) |
| brak | `xclip`, `xsel` — schowek obsługuje `scripts/schowek.py` |

Kiedy co innego: strona WWW i formularze w przeglądarce — `playwright`, `shot-scraper`; sterowanie
ekranem przez VNC (także zdalnym) — `vncdo`; udostępnienie ekranu — `x11vnc`, podgląd w
przeglądarce — `websockify`; przestawianie okien przez menedżera — `wmctrl` z `openbox`; program z
trybem wsadowym (GIMP, Inkscape) — tryb bez okna; program terminalowy — `tmux`.

## Przepisy

### Własny ekran z ciasteczkiem

```bash przepis
. "$SKILL_DIR/scripts/ekran.sh" 1280x800x24
xdotool getdisplaygeometry
XAUTHORITY=/dev/null timeout 10 xdotool getdisplaygeometry 2>&1 | head -1 || true
ekran_stop
# oczekiwane: gotowy
# oczekiwane: 1280 800
# oczekiwane: Authorization required
```

Skrypt wybiera wolny numer ekranu (od `:140`, z pominięciem zajętych przez innych agentów), tworzy
ciasteczko w `$TMPDIR/ekran-N` (prawa 700) i startuje Xvfb z `-noreset`. Bez ciasteczka gniazdo
X ma prawa `srwxrwxrwx` i każde konto mogłoby czytać ekran i wysyłać klawisze. Bez `-noreset`
serwer resetuje się po odłączeniu ostatniego klienta: kursor wraca na środek, układ klawiatury
znika. Rozdzielczości nie zmienisz później (`xrandr` ma jeden tryb) — wybierz ją przy starcie.

### Tekst i Enter w oknie programu

```bash przepis
. "$SKILL_DIR/scripts/ekran.sh" > /dev/null
python3 "$SKILL_DIR/scripts/formularz.py" wynik.txt & APP=$!
trap 'set +e; kill $APP 2> /dev/null; ekran_stop' EXIT
ID=$(xdotool search --sync --name "Formularz testowy" | head -1)
xdotool windowfocus --sync "$ID"
xdotool type 'Jan Kowalski 123'
xdotool key Return
wait $APP; cat wynik.txt; echo
# oczekiwane: Jan Kowalski 123
```

`search --sync` czeka, aż okno się pojawi. `type` i `key` wywołuj osobno, nie w łańcuchu po
`search`: wtedy idą przez XSendEvent do okna ze stosu, a okna Tk takie zdarzenia ignorują (łańcuch
`search … windowfocus --sync type … key Return` zakończył się kodem 0 bez żadnego skutku).
`windowactivate` i `getactivewindow` wymagają menedżera okien — bez niego używaj `windowfocus`.

### Klik w miejsce okna według jego geometrii

```bash przepis
. "$SKILL_DIR/scripts/ekran.sh" > /dev/null
python3 "$SKILL_DIR/scripts/formularz.py" wynik.txt & APP=$!
trap 'set +e; kill $APP 2> /dev/null; ekran_stop' EXIT
W=$(xdotool search --sync --name "Formularz testowy" | head -1)
eval "$(xdotool getwindowgeometry --shell "$W")"
echo "okno: $X $Y $WIDTH $HEIGHT"
xdotool mousemove --sync $((X + WIDTH / 2)) $((Y + 25)) click 1 type 'klik w pole'
xdotool mousemove --sync $((X + WIDTH / 2)) $((Y + 55)) click 1
wait $APP; cat wynik.txt; echo
import -window root zrzut.png && echo zrzut-zapisany
# oczekiwane: okno: 50 50 400 120
# oczekiwane: klik w pole
# oczekiwane: zrzut-zapisany
```

Współrzędne licz od lewego górnego rogu okna (`getwindowgeometry --shell` daje `X Y WIDTH HEIGHT`),
wtedy są odporne na przesunięcie okna. Tu `type` w tym samym wywołaniu działa, bo łańcuch nie
zaczyna się od `search`. Położenie przycisków ustal na zrzucie (`import -window root`, a samo
okno: `import -window ID`).

### Polskie znaki przez schowek

```bash przepis
. "$SKILL_DIR/scripts/ekran.sh" > /dev/null
python3 "$SKILL_DIR/scripts/formularz.py" a.txt & APP=$!
trap 'set +e; kill $APP 2> /dev/null; ekran_stop' EXIT
ID=$(xdotool search --sync --name "Formularz testowy" | head -1)
xdotool windowfocus --sync "$ID"; xdotool type 'Zażółć'; xdotool key Return
wait $APP; echo "type: $(cat a.txt)"
python3 "$SKILL_DIR/scripts/formularz.py" b.txt & APP=$!
ID=$(xdotool search --sync --name "Formularz testowy" | head -1)
python3 "$SKILL_DIR/scripts/schowek.py" 'Zażółć gęślą jaźń – Jan' 5 & SCH=$!
sleep 1.5; xdotool windowfocus --sync "$ID"; xdotool key ctrl+v; sleep 0.5; xdotool key Return
wait $APP; wait $SCH; echo "schowek: $(cat b.txt)"
# oczekiwane: type: Za
# oczekiwane: schowek: Zażółć gęślą jaźń – Jan
```

`xdotool type` gubi polskie litery w aplikacjach Tk (`--delay`, nazwy klawiszy i `setxkbmap pl` nie
pomagają). Pewna droga to schowek: skrypt trzyma tekst w CLIPBOARD przez podany czas, a `ctrl+v`
go wkleja (w terminalach `ctrl+shift+v`). Właściciel schowka musi żyć do chwili wklejenia.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Authorization required, but no authorization protocol specified` | ekran `:99` albo powłoka bez `XAUTHORITY` | własny ekran, `export XAUTHORITY=…` z `ekran.sh` |
| `Server is already active for display N` | numer zajęty przez innego agenta | wolny numer (`ekran.sh`, `xvfb-run -a`) |
| tekst nie dociera, kod 0 | `type` w łańcuchu po `search` albo brak fokusu | osobne `xdotool type` po `windowfocus --sync` |
| `Your windowmanager claims not to support _NET_ACTIVE_WINDOW` | `windowactivate` bez menedżera okien | `windowfocus --sync` albo `openbox &` |
| kursor wraca na środek między wywołaniami | reset serwera X | Xvfb z `-noreset` |
| `X Error … BadWindow` po `key Return` | okno zamknęło się przed zwolnieniem klawisza | nieszkodliwe, gdy skutek nastąpił |
| `has no pid associated` przy `getwindowpid` | aplikacja nie ustawia `_NET_WM_PID` | szukaj po nazwie albo klasie |

Zatrzymuj tylko własne procesy po PID — na tym koncie pracują ekrany innych agentów, więc nigdy
`pkill Xvfb`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/ekran.sh` | własny ekran Xvfb z ciasteczkiem (wczytaj `.`), sprzątanie `ekran_stop` |
| `scripts/formularz.py` | okno próbne Tk z polem i przyciskiem, do sprawdzenia kroków automatyzacji |
| `scripts/schowek.py` | tekst w schowku X11 do wklejenia — polskie znaki i długie teksty |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xdotool` · danaco-id-0370 · plik `SKILL.md`
