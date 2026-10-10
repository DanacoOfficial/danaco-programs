---
name: vncdo
description: "Steruje pulpitem przez protokół VNC z wiersza poleceń (vncdotool 1.4.2): ruch i klik myszy, przeciąganie, wpisywanie tekstu i pliku, klawisze i skróty, zrzut całego ekranu albo fragmentu (capture, rcapture), czekanie na zgodność ekranu ze wzorcem (expect, rexpect) z limitem czasu, sekwencja poleceń z pliku. Sięgaj po ten skill, gdy trzeba zrobić zrzut albo kliknąć w aplikacji okienkowej na ekranie Xvfb wystawionym przez x11vnc, w maszynie wirtualnej z konsolą VNC albo na zdalnym pulpicie, i gdy skrypt ma poczekać, aż ekran pokaże oczekiwany stan. Lokalny ekran bez VNC szybciej obsłuży xdotool, strony WWW playwright, pulpit Windows xfreerdp3."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0362
  program: vncdo
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.4.2"
---

# vncdo

`vncdo` (vncdotool 1.4.2) łączy się z serwerem VNC, wykonuje po kolei polecenia z argumentów albo
z pliku i kończy pracę. Na serwerze bez monitora ekran daje własny Xvfb (`scripts/ekran.sh`), a VNC —
`x11vnc` uruchomiony skryptem `scripts/vnc.sh` (hasło losowe w pliku 0600, wolny port na 127.0.0.1).

## Kiedy vncdo, a kiedy inny program

| Zadanie | Program |
|---|---|
| zrzut, klik, tekst przez VNC (Xvfb + x11vnc, konsola maszyny wirtualnej, zdalny pulpit) | `vncdo` |
| to samo na lokalnym ekranie X bez VNC, polskie znaki | `xdotool` |
| serwer VNC dla ekranu X | `x11vnc` |
| podgląd VNC w przeglądarce | `websockify` z noVNC |
| strony WWW | `playwright` |
| pulpit Windows (RDP) | `xfreerdp3` |

## Składnia

```bash
vncdo -s 127.0.0.1::PORT -p HASŁO [-t SEKUNDY] [--delay MS] [--nocursor] POLECENIE ARG… [POLECENIE ARG…]
vncdo -s … -p … plik-polecen.vdo        # albo - dla stdin
```

| Polecenie | Działanie |
|---|---|
| `move X Y`, `click 1`, `mousedown 1`, `mouseup 1`, `drag X Y` | mysz (1 lewy, 2 środkowy, 3 prawy) |
| `type TEKST`, `typefile PLIK` | tekst ASCII (polskie litery giną) |
| `key enter`, `key ctrl-c`, `keydown shift`, `keyup shift` | klawisze i skróty (nazwy keysym) |
| `capture PLIK`, `rcapture PLIK X Y W H` | zrzut PNG całości albo prostokąta |
| `expect PLIK FUZZ`, `rexpect PLIK X Y FUZZ` | czekaj, aż ekran (fragment w X,Y) zgadza się ze wzorcem |
| `pause S` | przerwa — aplikacja potrzebuje czasu na odrysowanie |

Adres: `HOST::PORT` (dwa dwukropki) to port TCP; `HOST:N` (jeden) to ekran VNC N, czyli port 5900+N.
`-t` przerywa całą sekwencję po czasie; bez niego `expect` czeka bez końca.

## Przepisy

### Zrzut całości i fragmentu, złe hasło

```bash przepis
# limit: 120
export PYTHONWARNINGS=ignore
. "$SKILL_DIR/scripts/ekran.sh" 800x600x24 > /dev/null
bash "$SKILL_DIR/scripts/vnc.sh" start > /dev/null; . ./vnc.env
timeout 30 vncdo -s "$VNC_SERWER" -p "$(cat vnc.haslo)" capture ekran.png rcapture rog.png 0 0 100 50
python3 -c "import struct; [print(f, *struct.unpack('>II', open(f,'rb').read(24)[16:24])) for f in ('ekran.png', 'rog.png')]"
timeout 30 vncdo -s "$VNC_SERWER" -p zle capture z.png > zle.log 2>&1 || echo "złe hasło: kod=$?"
bash "$SKILL_DIR/scripts/vnc.sh" stop > /dev/null; ekran_stop
# oczekiwane: ekran.png 800 600
# oczekiwane: rog.png 100 50
# oczekiwane: złe hasło: kod=3
```

### Sekwencja z pliku: klik w pole, tekst, Enter

```bash przepis
# limit: 120
export PYTHONWARNINGS=ignore
. "$SKILL_DIR/scripts/ekran.sh" 800x600x24 > /dev/null
bash "$SKILL_DIR/scripts/vnc.sh" start > /dev/null; . ./vnc.env
(timeout 40 python3 "$SKILL_DIR/scripts/formularz.py" wynik.txt) & APP=$!
timeout 10 xdotool search --sync --name "Formularz testowy" > /dev/null
printf 'move 250 65\npause 0.3\ntype "Anna Nowak"\nkey enter\n' > kroki.vdo
timeout 30 vncdo -s "$VNC_SERWER" -p "$(cat vnc.haslo)" kroki.vdo
wait $APP; echo "okno dostało: $(cat wynik.txt)"
bash "$SKILL_DIR/scripts/vnc.sh" stop > /dev/null; ekran_stop
# oczekiwane: okno dostało: Anna Nowak
```

Bez menedżera okien fokus idzie za kursorem: najpierw `move` nad pole, potem `type`. W pliku poleceń tekst
ze spacjami bierz w cudzysłów — bez niego `Nowak` jest brane za polecenie (`unknown cmd`).

### Czekanie na stan ekranu z limitem czasu

```bash przepis
# limit: 120
export PYTHONWARNINGS=ignore
. "$SKILL_DIR/scripts/ekran.sh" 800x600x24 > /dev/null
bash "$SKILL_DIR/scripts/vnc.sh" start > /dev/null; . ./vnc.env
V="vncdo -s $VNC_SERWER -p $(cat vnc.haslo)"
timeout 30 $V --nocursor capture pusty.png
(timeout 40 python3 "$SKILL_DIR/scripts/formularz.py" w.txt) & APP=$!
timeout 10 xdotool search --sync --name "Formularz testowy" > /dev/null; sleep 1
timeout 30 $V -t 4 expect pusty.png 0 2> e.log || echo "inny ekran: kod=$?"
grep -o 'TIMEOUT Exceeded' e.log
timeout 30 $V --nocursor capture okno.png && timeout 30 $V -t 4 expect okno.png 5 && echo "ekran zgodny"
kill $APP; wait $APP 2>/dev/null || true; bash "$SKILL_DIR/scripts/vnc.sh" stop > /dev/null; ekran_stop
# oczekiwane: inny ekran: kod=40
# oczekiwane: TIMEOUT Exceeded
# oczekiwane: ekran zgodny
```

`FUZZ` to dopuszczalna różnica obrazów; `--nocursor` usuwa kursor z wzorca, inaczej ruch myszy
psuje porównanie. Wzorzec rób zrzutem z tego samego ekranu i tej samej rozdzielczości.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Connection refused`, kod 0 lub 10 | jeden dwukropek przed portem | `127.0.0.1::PORT` |
| kod 3, `password check failed!` | złe hasło (liczy się 8 znaków) | hasło z `vnc.haslo` |
| `Łódź` wpisane jako `d` | `type` wysyła tylko klawisze ASCII | na lokalnym ekranie `xdotool type`, w VNC tekst bez polskich znaków |
| skrypt wisi na `expect` | brak limitu | `-t SEKUNDY` (przekroczenie: kod 40) |
| zrzut sprzed odrysowania | polecenia nie czekają na aplikację | `pause` albo `expect` przed `capture` |
| tekst nie dochodzi mimo kodu 0 | serwer z `-viewonly` albo kursor poza polem | `move` nad pole, sprawdź opcje serwera |
| ostrzeżenia Pythona na stderr | biblioteki vncdotool | `PYTHONWARNINGS=ignore` |

Hasła nie podawaj w wierszu poleceń jawnie w skryptach zapisywanych do repozytorium: czytaj je z pliku
0600 (`-p "$(cat vnc.haslo)"`). Serwery VNC zatrzymuj po PID (`vnc.sh stop`), nigdy `pkill`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/klawisze-api-i-scenariusze.md` | nazwy klawiszy i skrótów, zasady pliku poleceń, API Pythona vncdotool, scenariusze (formularz, regresja wyglądu, konsola maszyny wirtualnej) |
| `scripts/ekran.sh` | własny ekran Xvfb z ciasteczkiem (wczytaj `.`), sprzątanie `ekran_stop` |
| `scripts/vnc.sh` | x11vnc z hasłem losowym na wolnym porcie 127.0.0.1 (`start`, `stop`), zapis `vnc.env` |
| `scripts/wolny-port.py` | wolny port na 127.0.0.1 (używa go `vnc.sh`) |
| `scripts/formularz.py` | okno próbne Tk: sprawdzenie, czy klik i tekst z VNC dochodzą do aplikacji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vncdo` · danaco-id-0362 · plik `SKILL.md`
