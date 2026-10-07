# pulpit-zdalny-x11 — wzorce automatyzacji GUI, bezpieczeństwo pulpitu zdalnego

## Wzorzec pełnego łańcucha podglądu zdalnego w przeglądarce

```bash
Xvfb :77 -screen 0 1280x1024x24 &
export DISPLAY=:77
# tu uruchom aplikację GUI klienta do przetestowania (poza zakresem tej paczki)
x11vnc -display :77 -rfbport 15900 -nopw -forever -shared &
websockify --web /usr/share/novnc 15901 127.0.0.1:15900 &
# otworz w przegladarce: http://127.0.0.1:15901/vnc.html?host=127.0.0.1&port=15901
```

Ten czteroetapowy łańcuch (SKILL.md przepisy 4.1, 4.6, 4.7) daje żywy, interaktywny podgląd
DOWOLNEJ aplikacji GUI Linuksa uruchomionej na wydzielonym Xvfb, dostępny z przeglądarki bez
instalowania klienta VNC — przydatne przy demonstrowaniu klientowi działania aplikacji desktopowej
(np. wynik pracy nad interfejsem Qt/GTK) bez fizycznego dostępu do serwera.

## Automatyzacja GUI przez `xdotool` — wzorzec bez polegania na WM

Ponieważ `getactivewindow`/funkcje zależne od EWMH zawodzą bez menedżera okien (SKILL.md przepis
4.2b), praktyczny wzorzec automatyzacji na gołym Xvfb to identyfikacja okna przez `xdotool search`
(po nazwie/klasie, NIE przez "aktywne okno") i operowanie na zwróconym identyfikatorze wprost:

```bash
ID_OKNA=$(xdotool search --name "Nazwa Aplikacji" | head -1)
xdotool windowactivate "$ID_OKNA"
xdotool windowfocus "$ID_OKNA"
xdotool type --window "$ID_OKNA" "tekst do wpisania"
xdotool key --window "$ID_OKNA" Return
```

Podanie `--window ID` wprost (zamiast polegania na "aktualnie aktywnym oknie") do każdej komendy
`type`/`key`/`click` czyni skrypt automatyzacji NIEZALEŻNYM od obecności/braku menedżera okien —
solidniejszy wzorzec niż zakładanie, że system śledzi "aktywne okno" jak na typowym pulpicie
użytkownika.

## Menedżer okien minimalny — kiedy warto go jednak dodać

Dla zadań WYMAGAJĄCYCH pełnej funkcjonalności `wmctrl` (przełączanie pulpitów, zapytania o listę
okien przez EWMH), rozwiązaniem jest uruchomienie LEKKIEGO menedżera okien (np. `openbox`,
nietestowany bezpośrednio w tej sesji, ale standardowy, minimalny wybór dla Xvfb w automatyzacji)
OBOK samego Xvfb, przed uruchomieniem aplikacji docelowej:

```bash
Xvfb :77 -screen 0 1280x1024x24 &
export DISPLAY=:77
openbox &                    # menedzer okien minimalny, dopiero teraz EWMH dostepne
sleep 1
wmctrl -m                    # powinno teraz dzialac
```

Koszt: dodatkowy proces do uruchomienia/zatrzymania, dodatkowa zależność systemowa. Dla WIĘKSZOŚCI
zadań automatyzacji (wypełnienie formularza, kliknięcie konkretnego przycisku) `xdotool` z
identyfikacją okna przez `search` (wzorzec wyżej) wystarcza bez tego dodatkowego kroku.

## Bezpieczeństwo — VNC/RDP bez hasła tylko w pełnej izolacji

- **`-nopw` na `x11vnc`** (SKILL.md przepis 4.6) jest akceptowalne WYŁĄCZNIE gdy port nie jest
  osiągalny spoza piaskownicy zadania (potwierdzone `ss -ltnp`, przepis 4.6b, pokazuje nasłuch na
  WSZYSTKICH interfejsach `0.0.0.0`/`::` — w REALNYM wdrożeniu u klienta zawsze ogranicz to do
  `127.0.0.1` explicite albo dodaj hasło `-passwd`/`-rfbauth`).
- **Hasła RDP w wierszu poleceń** (`xfreerdp3 /p:hasło`, SKILL.md przepis 4.10) są widoczne w
  liście procesów (`ps aux`) dla każdego innego użytkownika tej samej maszyny — na realnym zadaniu
  klienta zawsze `/from-stdin` (wpisanie interaktywne) albo zmienna środowiskowa `FREERDP_ASKPASS`,
  nigdy dosłowne hasło jako argument na współdzielonym serwerze.
- **Websockify bez SSL/TLS** (log przepisu 4.7 potwierdza `No SSL/TLS support (no cert file)`) —
  ruch WebSocket między przeglądarką a mostem jest NIESZYFROWANY; dla podglądu w piaskownicy lokalnej
  to akceptowalne, ale REALNE wdrożenie noVNC dla klienta dostępne z internetu wymaga certyfikatu
  (`--cert`/`--key` websockify) albo terminowania TLS przez odwrotne proxy (`caddy`) przed mostem.
