# pulpit-zdalny-x11 — diagnostyka połączeń, porównanie VNC/RDP/przeglądarka

## Kolejność diagnostyczna przy zgłoszeniu klienta "nie widzę zdalnego pulpitu"

1. **Czy proces docelowy w ogóle nasłuchuje?** `ss -ltnp | grep PORT` (SKILL.md przepis 4.6b) —
   potwierdza fizyczne istnienie gniazda nasłuchującego zanim podejrzewa się cokolwiek dalej.
2. **Czy protokół faktycznie odpowiada na tym porcie?** Dla VNC: surowe połączenie TCP i odczyt
   nagłówka `RFB` (przepis 4.6b) — jeśli port nasłuchuje, ale to INNA usługa (pomyłka numeru portu),
   nagłówek będzie inny/brak w ogóle.
3. **Czy most WebSocket (jeśli używany) faktycznie proxy'uje?** `curl` do portu `websockify`
   (przepis 4.7) — kod 200 na `/` potwierdza serwowanie plików noVNC, ale NIE gwarantuje jeszcze, że
   sam most do VNC działa — dopiero faktyczne połączenie przez przeglądarkę (albo klienta VNC wprost
   do portu docelowego) potwierdza cały łańcuch.
4. **Czy zapora sieciowa/reguła firewall blokuje dostęp z zewnątrz piaskownicy?** Poza zakresem tej
   paczki (infrastruktura sieciowa klienta), ale częsta przyczyna "działa lokalnie, nie działa z
   zewnątrz" przy realnym wdrożeniu.

## VNC kontra RDP kontra podgląd przez przeglądarkę (noVNC) — kiedy który

| Potrzeba | Rozwiązanie |
|---|---|
| Podgląd/sterowanie Linuksem z dowolnej przeglądarki, bez instalacji klienta | `x11vnc` + `websockify` (noVNC), SKILL.md przepisy 4.6/4.7 |
| Podgląd/sterowanie Linuksem z dedykowanego klienta VNC (TigerVNC, RealVNC) | `x11vnc` wprost, bez `websockify` — klient VNC łączy się bezpośrednio do portu `x11vnc` |
| Łączenie się z serwerem Windows klienta | `xfreerdp3` (RDP to natywny protokół pulpitu zdalnego Windows, nie VNC) |
| Automatyzacja bez JAKIEGOKOLWIEK interfejsu wizualnego (tylko sterowanie programowe) | `xdotool` wprost na Xvfb, bez VNC/RDP w ogóle — szybsze, mniej ruchomych części |

Wybór między VNC a RDP nie jest kwestią preferencji — zależy od SYSTEMU OPERACYJNEGO maszyny
docelowej: RDP jest protokołem naturalnym dla Windows (wbudowany serwer RDP w Windows Pro/Server),
VNC jest protokołem uniwersalnym, wymagającym zainstalowania serwera VNC (jak `x11vnc` w tej sesji)
na maszynie docelowej niezależnie od jej systemu operacyjnego.

## Wydajność — koszt każdej warstwy łańcucha

Każda dodana warstwa (Xvfb → x11vnc → websockify → przeglądarka) dokłada narzut kompresji/
przesyłania obrazu ekranu — dla zadania WYŁĄCZNIE automatyzacyjnego (kliknięcia, wpisywanie tekstu,
odczyt struktury okna), pomiń VNC/websockify CAŁKOWICIE i operuj samym `xdotool` bezpośrednio na
Xvfb (SKILL.md przepisy 4.1/4.2/4.2b) — szybsze, mniej zasobożerne, bez potrzeby przesyłania obrazu
w ogóle. Warstwę VNC/noVNC dokładaj TYLKO gdy faktycznie potrzebny jest WIZUALNY podgląd przez
człowieka (np. demonstracja klientowi, debugowanie "co się dzieje na ekranie" przy nieoczekiwanym
zachowaniu automatyzacji), nie jako domyślny element każdego zadania sterowania GUI.

## `xdotool` a nowoczesne środowiska Wayland — ograniczenie warte znajomości

Wszystkie przepisy tej paczki dotyczą serwera **X11** (Xvfb, `DISPLAY=:N`) — `xdotool` (podobnie jak
`wmctrl`/`x11vnc`) NIE działa na Waylandzie (nowszy protokół wyświetlania w wielu współczesnych
dystrybucjach Linuksa desktopowego) bez dodatkowej warstwy kompatybilności XWayland. Dla zadania
dotyczącego RZECZYWISTEGO pulpitu klienta (nie Xvfb w piaskownicy), zawsze najpierw sprawdź, czy
system klienta faktycznie używa X11 czy Wayland (`echo $XDG_SESSION_TYPE` na tamtej maszynie) —
narzędzia tej paczki bez adaptacji nie zadziałają na czystej sesji Wayland.
