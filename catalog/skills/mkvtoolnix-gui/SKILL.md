---
name: mkvtoolnix-gui
description: "Okienkowy MKVToolNix GUI 102.0 (Qt, rozpakowany AppImage): multipleksowanie ścieżek do MKV, narzędzie informacyjne, edytor nagłówków i edytor rozdziałów w jednym oknie, z kolejką zadań i plikami ustawień .mtxcfg. Używaj, gdy właściciel chce ręcznie, w oknie na ekranie :99, złożyć plik MKV, przejrzeć jego budowę albo poprawić rozdziały i nagłówki, lub gdy trzeba otworzyć dla niego plik w odpowiednim narzędziu (--info, --edit-chapters, --edit-headers). Agent w skryptach używa zamiast tego mkvmerge (składanie), mkvpropedit (nagłówki i rozdziały w miejscu), mkvextract (wyciąganie) i mkvinfo (budowa pliku)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1150
  program: mkvtoolnix-gui
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "v102.0 ('Little Houses')"
---

# mkvtoolnix-gui

Program dla człowieka przy ekranie. Wszystko, co robi, ma odpowiednik w wierszu poleceń — agent
pracuje tymi poleceniami, a GUI uruchamia tylko wtedy, gdy właściciel chce pracować w oknie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mkvtoolnix-gui` → dowiązanie do `/danaco-nexus/danaco-programs/video/mkvtoolnix/program/app/AppRun` |
| wersja | `mkvtoolnix-gui v102.0 ('Little Houses') 64-bit` |
| ekran | `:99`, wymaga odczytu `/etc/danaco/xvfb/xvfb.xauth` (grupa `ekran`; konto `danaco-official` jej nie ma) |
| bez ekranu | `QT_QPA_PLATFORM=offscreen` — program startuje bez okna (wersja, pomoc, próba uruchomienia) |
| ustawienia | `$XDG_CONFIG_HOME/bunkus.org/mkvtoolnix-gui/mkvtoolnix-gui.ini` |
| sieć | przy starcie sprawdza dostępność nowej wersji (połączenie wychodzące) |

## Tryby otwarcia

| Wywołanie | Otwiera |
|---|---|
| `mkvtoolnix-gui plik.mkv` albo `--multiplex` | pliki jako źródła multipleksowania |
| `--info plik.mkv` | narzędzie informacyjne (odpowiednik `mkvinfo`) |
| `--edit-headers plik.mkv` | edytor nagłówków (odpowiednik `mkvpropedit`) |
| `--edit-chapters plik.mkv` | edytor rozdziałów |
| `ustawienia.mtxcfg` | zapisane ustawienia multipleksowania |

Odpowiedniki dla agenta: multipleksowanie — `mkvmerge`; nagłówki i rozdziały — `mkvpropedit`;
informacje — `mkvinfo`, `mkvmerge -J`; wyciąganie — `mkvextract`.

## Przepisy

### Wersja bez ekranu

```bash przepis
QT_QPA_PLATFORM=offscreen mkvtoolnix-gui --version 2>/dev/null
# oczekiwane: mkvtoolnix-gui v102.0
```

Bez `QT_QPA_PLATFORM=offscreen` i bez dostępu do `:99` Qt kończy się abortem („could not connect
to display”).

### Dostępne tryby z pomocy

```bash przepis
QT_QPA_PLATFORM=offscreen mkvtoolnix-gui --help 2>/dev/null | grep -o -- '--edit-[a-z]*' | sort -u
# oczekiwane: --edit-chapters
# oczekiwane: --edit-headers
```

### Próba uruchomienia z plikiem w edytorze nagłówków

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -pix_fmt yuv420p a.mp4
mkvmerge -q -o film.mkv a.mp4
kod=0; QT_QPA_PLATFORM=offscreen XDG_CONFIG_HOME="$PWD/konfig" timeout 8 mkvtoolnix-gui --edit-headers film.mkv >/dev/null 2>&1 || kod=$?
echo "kod=$kod"
ls konfig/bunkus.org/mkvtoolnix-gui/
# oczekiwane: kod=124
# oczekiwane: mkvtoolnix-gui.ini
```

Kod 124 oznacza, że program wystartował i działał do limitu `timeout` (nie wywrócił się na pliku);
`XDG_CONFIG_HOME` kieruje ustawienia poza zamknięty katalog domowy.

### Otwarcie pliku dla właściciela na ekranie :99

```bash przepis-bez-uruchomienia
# powód: otwiera okno na wspólnym ekranie :99 i czeka na człowieka
DISPLAY=:99 XAUTHORITY=/etc/danaco/xvfb/xvfb.xauth mkvtoolnix-gui --edit-chapters /danaco-nexus/danaco-projects/film/film.mkv &
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| abort Qt „could not connect to display :99” | konto bez grupy `ekran` albo brak `DISPLAY` | agent: polecenia CLI; admin: `DISPLAY=:99 XAUTHORITY=…` |
| polecenie wisi w skrypcie | GUI czeka na człowieka | w automatyzacji tylko `mkvmerge`, `mkvpropedit` |
| `Permission denied` przy zapisie ustawień | katalog domowy zamknięty do zapisu | `XDG_CONFIG_HOME` na katalog konta w `/danaco-nexus/danaco-cache` |
| komunikaty o sprawdzaniu aktualizacji | wbudowany sprawdzacz wersji | ignoruj; aktualizacje robi administrator |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mkvtoolnix-gui` · danaco-id-1150 · plik `SKILL.md`
