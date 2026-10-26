---
skill: websockify
danaco-id: danaco-id-0363
program: websockify
plik: references/diagnoza-lancucha.md
temat: "Diagnoza podglądu ekranu w przeglądarce warstwa po warstwie: serwer VNC, strona noVNC, most WebSocket, przeglądarka; objawy i polecenia"
---

# Diagnoza łańcucha noVNC → websockify → x11vnc

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy człowiek widzi „Failed to connect”, czarny ekran, wieczne „Connecting” albo stronę noVNC
bez obrazu. Łańcuch ma cztery warstwy i błąd w jednej wygląda w przeglądarce tak samo jak w innej; wskazuje ją dopiero
sprawdzenie od dołu.

## Warstwy

| Warstwa | Dowód, że działa | Narzędzie |
|---|---|---|
| ekran X (Xvfb) | `xdpyinfo -display $DISPLAY` odpowiada, okno aplikacji istnieje | skrypt `ekran.sh`, `xdotool` |
| serwer VNC (x11vnc) | powitanie `RFB 003.008` na jego porcie | `scripts/sprawdz-lancuch.sh`, `klient-ws.py` |
| strona noVNC (`--web`) | `vnc.html` daje 200 | `sprawdz-lancuch.sh` |
| most WebSocket | uzgodnienie 101 i powitanie RFB przez most | `klient-ws.py ... --protokol binary` |
| przeglądarka | strona używa tych samych portu i ścieżki co most | adres z parametrami (`references/parametry-novnc.md`) |

`bash $SKILL_DIR/scripts/sprawdz-lancuch.sh PORT_WS PORT_VNC` sprawdza trzy środkowe warstwy po kolei i zatrzymuje się na
pierwszej uszkodzonej, podając, co zbadać. Porty bierze z pliku `porty` sesji `podglad.sh`.

## Objawy i przyczyny

| Objaw w przeglądarce | Najczęstsza przyczyna | Sprawdzenie |
|---|---|---|
| „Failed to connect to server”, strona się ładuje | most nie dochodzi do VNC albo VNC nie wstał | etap 1 i 3 skryptu; log `x11vnc.log` |
| „Disconnected: …Authentication failed” | złe hasło VNC (protokół czyta 8 znaków) | hasło z wyjścia `podglad.sh start` |
| ekran czarny po połączeniu | pusty Xvfb bez okna | uruchom aplikację na tym `DISPLAY`; `xdotool search` |
| stale „Connecting…” | port mostu zajęty przez inny proces albo złe `path` | `ss -ltnp`, parametr `path` w adresie |
| strona 404 pod `/vnc.html` | brak `--web` albo złe katalogi | `websockify --web /usr/share/novnc` |
| działa lokalnie, za proxy nie | proxy nie przekazuje nagłówków Upgrade albo ma inny prefiks | `references/dostep-przez-siec.md` |
| połączenia z tokenem zrywane | `--web` razem z `--token-plugin` | osobny proces dla tokenów |
| obraz zamarza po minucie | brak ruchu, proxy tnie bezczynne połączenia | limit czasu proxy powyżej `--idle-timeout` |

## Logi

| Plik | Co pokazuje |
|---|---|
| `websockify.log` | `Listen on`, połączenia klientów, błędy celu (`Failed to connect to ...`) |
| `x11vnc.log` | `Listening for VNC connections`, autoryzacja, klienci |
| log przeglądarki (konsola, filtr `websock`) | kod zamknięcia i URL, z którym próbował się połączyć |

Zwiększ szczegółowość mostu opcją `-v`; logi trzymaj w katalogu sesji, nie w `~`.

## Kolejność działań

1. Uruchom `sprawdz-lancuch.sh`; pierwsza warstwa z komunikatem BRAK to początek poszukiwań.
2. Jeśli warstwa 1 nie odpowiada, sprawdź, czy Xvfb żyje i czy x11vnc dostał ciasteczko `-auth`.
3. Jeśli 1 i 2 działają, a 3 nie, porównaj cel mostu z portem VNC (`ps` procesu websockify).
4. Jeśli wszystko działa, a przeglądarka nie, porównaj adres w przeglądarce (port, `path`, `encrypt`) z mostem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `websockify` · danaco-id-0363 · plik `references/diagnoza-lancucha.md`
