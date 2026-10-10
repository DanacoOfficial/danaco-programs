---
skill: carla
danaco-id: danaco-id-0489
program: carla
plik: references/projekt-okno-i-tryby.md
temat: "Projekt .carxp, tryb --no-gui, carla-single i jalv na JACK, okno Carli dla człowieka na Xvfb, ustawienia"
---

# Projekt, tryby pracy i okno

Kiedy czytać ten plik: gdy przekazujesz projekt Carli człowiekowi, uruchamiasz projekt bez okna albo
jedną wtyczkę jako klienta JACK, albo człowiek ma zobaczyć okno Carli.

## Projekt .carxp

XML `<CARLA-PROJECT VERSION='2.5'>`: `<EngineSettings>` (ForceStereo, PreferUiBridges, MaxParameters…)
i dla każdej wtyczki `<Plugin>` z `<Info>` (Type, Name, URI albo Binary i Label) oraz `<Data>`
(Active, ControlChannel, `<Parameter>` z indeksem, nazwą, symbolem i wartością). Plik nadaje się do
gita i `diff`. Do projektu dołącz listę URI wtyczek — odbiorca musi mieć te same.

## Tryby bez okna

```bash
. $SKILL_DIR/scripts/jack-dummy.sh
carla --no-gui projekt.carxp & CP=$!                        # „Carla ready!” = projekt załadowany
carla-single lv2 http://calf.sourceforge.net/plugins/Reverb &  # jedna wtyczka
jalv -s http://calf.sourceforge.net/plugins/Reverb &           # lżejszy host z konsolą parametrów
kill $CP; jack_stop
```

Na serwerze nie ma narzędzi nagrywających JACK, więc tryby czasu rzeczywistego służą do sprawdzenia,
że projekt i wtyczki się ładują, oraz do sterowania przez `carla-control` (OSC). Pliki obrabiaj offline.

## Okno dla człowieka

```bash
xvfb-run -a -s "-screen 0 1600x1000x24" bash -c \
  'carla projekt.carxp & CP=$!; sleep 5; import -window root carla.png; kill $CP'
```

Dłuższą pracę w oknie prowadź na własnym, trwałym ekranie Xvfb z ciasteczkiem (skille `xdotool`
i `x11vnc` mają gotowy skrypt ekranu).

Człowiek ogląda okno przez VNC (`x11vnc`) albo przeglądarkę (`websockify` z noVNC). Wspólny ekran
`:99` wymaga grupy `ekran`, której konta agentów nie mają.

## Ustawienia i porządek

- Ustawienia Carli: `~/.config/falkTX/`; przy problemach z oknem start z czystymi ustawieniami
  (katalog do kosza przez `rm -r`).
- Projekty, pliki audio i skrypty trzymaj w katalogu projektu albo w `$TMPDIR`.
- Serwer JACK zawsze z własną nazwą i zatrzymywany po PID — na koncie pracują serwery innych agentów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `carla` · danaco-id-0489 · plik `references/projekt-okno-i-tryby.md`
