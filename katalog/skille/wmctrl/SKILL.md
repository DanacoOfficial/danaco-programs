---
name: wmctrl
description: "wmctrl 1.07: sterowanie oknami X11 przez menedżera okien zgodnego z EWMH (na serwerze openbox) — lista okien z geometrią i klasą, przesunięcie i zmiana rozmiaru (-e), maksymalizacja, pełny ekran i inne stany (-b), aktywacja (-a), zamknięcie okna jak przyciskiem X (-c), zmiana tytułu, pulpity wirtualne (-d, -s, -t). Na gołym Xvfb nie działa. Używaj zawsze, gdy trzeba ułożyć, zmaksymalizować, przełączyć albo zamknąć okna aplikacji na własnym ekranie Xvfb przed zrzutem lub nagraniem, gdy xdotool zgłasza brak _NET_ACTIVE_WINDOW albo gdy wmctrl pada z naruszeniem ochrony pamięci. Klik i tekst w oknie robi xdotool, podgląd ekranu x11vnc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0366
  program: wmctrl
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.07"
---

# wmctrl

wmctrl nie przesuwa okien sam: wysyła prośby do menedżera okien według standardu EWMH
(`_NET_CLIENT_LIST`, `_NET_ACTIVE_WINDOW`, `_NET_WM_STATE`). Bez menedżera nie ma kogo prosić —
na samym Xvfb każde polecenie kończy się kodem 1. Najpierw ekran, potem `openbox`, dopiero wtedy
wmctrl.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `wmctrl` → `bin/wmctrl` → `/usr/bin/wmctrl` (pakiet `wmctrl` 1.07+git20240228) |
| menedżer okien | `openbox` 3.6.1: 4 pulpity, ramki okien, gotowy po ok. 0,3 s |
| ekran | własny Xvfb (`scripts/ekran.sh`); wspólny `:99` wymaga grupy `ekran` |
| błąd wersji | `-l` pada w programie (kod 139), gdy żadne okno nie ma `WM_CLIENT_MACHINE` (okna Tk); nakładka `bin/wmctrl` łapie awarię i wypisuje listę z `_NET_CLIENT_LIST` w tym samym układzie (host „N/A”) |
| komunikaty | po polsku (`opcja musi mieć argument`) przy `LANG=pl_PL.UTF-8` |

Kiedy co innego: klik, tekst i skróty w oknie — `xdotool`; zrzut i nagranie — `import`, `ffmpeg -f
x11grab`; pokazanie ekranu człowiekowi — `x11vnc` i `websockify`; program z trybem wsadowym —
uruchom go bez okna zamiast układać okna.

## Przepisy

### Bez menedżera kod 1, z openbox działa

```bash przepis
. "$SKILL_DIR/scripts/ekran.sh" 1024x768x24 > /dev/null
wmctrl -m > bez.txt 2>&1 || echo "bez menedżera: kod=$?"
. "$SKILL_DIR/scripts/menedzer.sh"
wmctrl -m | head -1
menedzer_stop; ekran_stop
# oczekiwane: bez menedżera: kod=1
# oczekiwane: menedżer okien: Openbox
# oczekiwane: Name: Openbox
```

`menedzer.sh` uruchamia `openbox` w tle i czeka, aż `wmctrl -m` go zobaczy. Ostrzeżenie openbox
o braku `debian-menu.xml` jest nieszkodliwe (skrypt je wycisza).

### Lista okien, przesunięcie i zmiana rozmiaru

```bash przepis
. "$SKILL_DIR/scripts/ekran.sh" 1024x768x24 > /dev/null; . "$SKILL_DIR/scripts/menedzer.sh" > /dev/null
(timeout 30 xmessage -title "Raport dzienny" "gotowe") & (timeout 30 xmessage -title "Faktura wstepna" "obraz") &
timeout 10 xdotool search --sync --name "Raport dzienny" > /dev/null
timeout 10 xdotool search --sync --name "Faktura wstepna" > /dev/null
wmctrl -l -G | awk '{print $NF}' | sort | tr '\n' ' '; echo
wmctrl -r "raport" -e 0,300,200,400,150
sleep 0.5; wmctrl -l -G | awk '/Raport/ {print "po zmianie:", $3, $4, $5, $6}'
menedzer_stop; ekran_stop
# oczekiwane: dzienny wstepna
# oczekiwane: po zmianie: 302 244 400 150
```

Tytuł dopasowuje fragment bez względu na wielkość liter i bierze **pierwsze** pasujące okno — przy
kilku podobnych tytułach użyj `-F` (pełny tytuł, z wielkością liter) albo `-i -r 0xID`. Pozycja
po `-e` różni się od żądanej o ramkę openbox (tu +2, +44): `-G` podaje obszar klienta, a `-e`
ustawia ramkę. `-1` w `-e` zostawia daną wartość bez zmian.

### Okna Tk: obejście awarii listy

```bash przepis
. "$SKILL_DIR/scripts/ekran.sh" 1024x768x24 > /dev/null; . "$SKILL_DIR/scripts/menedzer.sh" > /dev/null
(timeout 30 python3 "$SKILL_DIR/scripts/formularz.py" w.txt) &
timeout 10 xdotool search --sync --name "Formularz testowy" > /dev/null
wmctrl -l; echo "wmctrl -l: kod=$?"
wmctrl -l -G
bash "$SKILL_DIR/scripts/lista-okien.sh"
wmctrl -r "Formularz" -e 0,100,100,-1,-1 && echo "przesunięcie działa"
menedzer_stop; ekran_stop
# oczekiwane: wmctrl -l: kod=0
# oczekiwane: Formularz testowy
# oczekiwane: przesunięcie działa
```

wmctrl 1.07 pada przy wypisywaniu listy (`-l`), gdy żadne okno nie ma właściwości
`WM_CLIENT_MACHINE` (Tk, część aplikacji Java i Electron). Nakładka `bin/wmctrl` wykrywa tę awarię
(kod 139) i wypisuje listę z `_NET_CLIENT_LIST` przez `xprop` i `xdotool`, także z `-G`; kolumna hosta
ma wtedy „N/A”. `-x`, `-p` i `-L` w trybie awaryjnym nie są obsługiwane — użyj `lista-okien.sh`.

### Maksymalizacja, tytuł, pulpit i zamknięcie

```bash przepis
. "$SKILL_DIR/scripts/ekran.sh" 1024x768x24 > /dev/null; . "$SKILL_DIR/scripts/menedzer.sh" > /dev/null
(timeout 30 python3 "$SKILL_DIR/scripts/formularz.py" w.txt; echo "aplikacja zakończona: kod=$?") & APP=$!
timeout 10 xdotool search --sync --name "Formularz testowy" > /dev/null
ID=$(xdotool search --name "Formularz testowy")
wmctrl -r "Formularz" -N "Faktura 12" && xdotool getwindowname "$ID"
wmctrl -r "faktura" -b add,maximized_vert,maximized_horz
sleep 0.5; xprop -id "$ID" _NET_WM_STATE | tr ',' '\n' | grep -c MAXIMIZED
wmctrl -r "faktura" -t 2; wmctrl -s 2; wmctrl -d | awk '$2=="*" {print "bieżący pulpit:", $1}'
wmctrl -i -c "$ID"; wait $APP
menedzer_stop; ekran_stop
# oczekiwane: Faktura 12
# oczekiwane: 2
# oczekiwane: bieżący pulpit: 2
# oczekiwane: aplikacja zakończona: kod=0
```

`-c` zamyka okno tak jak przycisk X (prośba `WM_DELETE_WINDOW`) — aplikacja może zapytać o zapis
albo odmówić, więc skutek sprawdzaj. Pulpity liczone są od zera (`-d` pokazuje „pulpit 1” jako 0).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot get client list properties`, kod 1 | brak menedżera okien | `. scripts/menedzer.sh` |
| `Naruszenie ochrony pamięci`, kod 139 przy `-L`, `-x`, `-p` | żadne okno nie ma `WM_CLIENT_MACHINE`; nakładka naprawia tylko `-l` i `-l -G` | `scripts/lista-okien.sh`; działania `-r` działają |
| zmienione nie to okno | dopasowanie fragmentu tytułu, pierwsze trafienie | `-F` albo `-i -r 0xID` |
| pozycja inna niż w `-e` | ramka menedżera | licz przesunięcie ramki albo czytaj `-G` po zmianie |
| tytuł `N/A` na liście | aplikacja zapisała tytuł z polskimi literami tylko w starym `WM_NAME` (np. `xmessage`) | wskazuj okno `-x` klasą albo `-i` identyfikatorem |
| `opcja musi mieć argument -- 'Y'` | `-Y` przyjmuje okno wprost | `wmctrl -Y TYTUŁ`, nie `-r … -Y` |
| `Authorization required` | ekran `:99` albo powłoka bez `XAUTHORITY` | własny ekran z `ekran.sh` |

Więcej: `references/opcje-i-stany.md` (wszystkie działania i stany `-b`), `references/diagnostyka.md`
(właściwości EWMH, kody wyjścia, ramki).

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/ekran.sh` | własny ekran Xvfb z ciasteczkiem (wczytaj `.`), sprzątanie `ekran_stop` |
| `scripts/menedzer.sh` | openbox na bieżącym ekranie z czekaniem na gotowość (wczytaj `.`), `menedzer_stop` |
| `scripts/lista-okien.sh` | lista okien z pulpitem i geometrią, gdy `wmctrl -l` pada |
| `scripts/formularz.py` | okno próbne Tk do sprawdzenia działań na oknach |
| `references/opcje-i-stany.md` | pełna lista działań, opcji i stanów okna (`-b`), format list |
| `references/diagnostyka.md` | gdy działanie nie ma skutku: sprawdzanie właściwości EWMH przez `xprop`, kody wyjścia, ramki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wmctrl` · danaco-id-0366 · plik `SKILL.md`
