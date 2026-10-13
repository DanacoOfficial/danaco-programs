---
name: krita-mcp-krita
description: "krita-mcp-krita uruchamia Kritę 6.0.4 bez ekranu (xvfb-run) z wtyczką Krita MCP Bridge, czyli mostem HTTP na 127.0.0.1:5678, z którym łączy się serwer krita-mcp, i działa do zatrzymania. Paczka daje skrypt most-krita.sh (start z czekaniem na odpowiedź zamiast stałego sleep, odmowa przy zajętym porcie, katalog wyników, zatrzymanie całej grupy procesów razem z Xvfb) oraz zapytanie-mostu.py do wysyłania poleceń bezpośrednio po HTTP. Używaj, gdy agent ma malować w prawdziwej Kricie przez krita-mcp, gdy trzeba przygotować Kritę przed pracą lub sprawdzić, czy most działa. Sam eksport i konwersję plików Krity robi krita z --export, obróbkę wsadową magick i gimp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (Krita i xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0577
  program: krita-mcp-krita
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "Krita 6.0.4"
---

# krita-mcp-krita

Nakładka uruchamia Kritę bez ekranu z wtyczką-mostem: wtyczka nasłuchuje na `127.0.0.1:5678` i wykonuje polecenia malowania, a serwer `krita-mcp` tłumaczy na nie narzędzia MCP. Port jest wpisany na stałe, więc na serwerze
działa jeden most naraz. Proces działa do zatrzymania i trzyma Xvfb, dlatego zawsze kończ go `most-krita.sh stop`.

## Kiedy krita-mcp-krita, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| agent maluje w Kricie przez narzędzia MCP | `krita-mcp-krita` (most) i `krita-mcp` (narzędzia) |
| eksport lub konwersja gotowego pliku `.kra` | `krita` z `--export` |
| wsadowa obróbka obrazów | `magick`, `gimp`, `vips` |
| grafika wektorowa przez agenta | `inkscape-mcp`, `inkscape` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `krita-mcp-krita` → `/danaco-nexus/danaco-programs/bin/krita-mcp-krita` → `…/grafika/krita-mcp/program/krita-mcp-krita.sh` |
| most | `127.0.0.1:5678` (port na stałe we wtyczce), gotowy po 4–8 s |
| wtyczka | kopiowana do `~/.local/share/krita/pykrita/kritamcp`, włączana w `~/.config/kritarc` |
| wyniki | `$KRITA_MCP_OUTPUT`, w razie braku `$XDG_DATA_HOME/krita-mcp-output` |
| zatrzymanie | koniec całej grupy procesów (`kill -- -PGID`), sam `krita` zostawia `Xvfb` |

## Przepisy

### Start, stan i zatrzymanie mostu

```bash przepis
$SKILL_DIR/scripts/most-krita.sh start wyniki
$SKILL_DIR/scripts/most-krita.sh stan
python3 $SKILL_DIR/scripts/zapytanie-mostu.py list_brushes '{"filter":"Basic","limit":2}'
$SKILL_DIR/scripts/most-krita.sh stop
$SKILL_DIR/scripts/most-krita.sh stan
# limit: 300
# oczekiwane: OK most na 127.0.0.1:5678
# oczekiwane: odpowiedź mostu: 200
# oczekiwane: "status": "ok"
# oczekiwane: zatrzymano, port 5678 wolny
# oczekiwane: port 5678 wolny
```

Skrypt czeka na odpowiedź HTTP w pętli (zwykle 4–8 s), a przy zatrzymaniu kończy całą grupę procesów razem z Xvfb i sprawdza, że port jest wolny.

### Malowanie bezpośrednio przez most

```bash przepis
$SKILL_DIR/scripts/most-krita.sh start wyniki > /dev/null
python3 $SKILL_DIR/scripts/zapytanie-mostu.py new_canvas '{"width":200,"height":100,"background":"#ffffff"}'
python3 $SKILL_DIR/scripts/zapytanie-mostu.py set_color '{"color":"#d02020"}'
python3 $SKILL_DIR/scripts/zapytanie-mostu.py draw_shape '{"shape":"ellipse","x":20,"y":10,"width":100,"height":60}'
python3 $SKILL_DIR/scripts/zapytanie-mostu.py get_canvas '{"filename":"obraz.png"}' > /dev/null
magick identify -format '%wx%h\n' wyniki/obraz.png
magick wyniki/obraz.png -format '%[pixel:p{70,40}]\n' info:
$SKILL_DIR/scripts/most-krita.sh stop > /dev/null
# limit: 300
# oczekiwane: "status": "ok", "width": 200
# oczekiwane: 200x100
# oczekiwane: srgba(208,32,32,1)
```

`draw_shape` liczy `x` i `y` od lewego górnego rogu kształtu; środek elipsy 100×60 w (20, 10) to (70, 40) i ma kolor `#d02020`.

### Zajęty port odrzuca drugi start

```bash przepis
$SKILL_DIR/scripts/most-krita.sh start wyniki > /dev/null
KRITA_MOST_CZEKAJ=0 $SKILL_DIR/scripts/most-krita.sh start wyniki 2>&1 | grep -o "BŁĄD: port 5678 jest zajęty" || true
$SKILL_DIR/scripts/most-krita.sh stop > /dev/null
# limit: 300
# oczekiwane: BŁĄD: port 5678 jest zajęty
```

Dwa mosty naraz się wykluczają: drugi start z `KRITA_MOST_CZEKAJ=0` kończy się od razu kodem 2 i nie rusza pierwszego. Domyślnie start czeka do 150 s, aż port się zwolni (starty są szeregowane blokadą), a stop kończy tylko most uruchomiony z tego samego katalogu roboczego.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| inna odpowiedź na porcie 5678 | port zajęty przez cudzy proces | `most-krita.sh stan` przed startem |
| most nie wstaje w 90 s | wtyczka niewłączona, `~` zamknięty | `krita.log`, `kritarc` (`enable_kritamcp=true`) |
| po pracy zostają `Xvfb` i `krita` | zatrzymany sam proces | `most-krita.sh stop` (cała grupa) |
| pliki wyników w nieoczekiwanym katalogu | brak `KRITA_MCP_OUTPUT` | `most-krita.sh start KATALOG` |
| stały `sleep 40` marnuje czas lub nie wystarcza | czas startu 4–8 s zależy od obciążenia | pętla na odpowiedź HTTP |

Protokół mostu, katalog wyników, zatrzymanie i diagnoza: `references/most-http-i-porzadek.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/most-krita.sh` | start, stan i zatrzymanie mostu z kontrolą portu i katalogiem wyników |
| `scripts/zapytanie-mostu.py` | pojedyncze polecenie do mostu po HTTP, bez serwera MCP |
| `references/most-http-i-porzadek.md` | co robi nakładka, protokół mostu, katalog wyników, zatrzymanie, tabela diagnozy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `krita-mcp-krita` · danaco-id-0577 · plik `SKILL.md`
