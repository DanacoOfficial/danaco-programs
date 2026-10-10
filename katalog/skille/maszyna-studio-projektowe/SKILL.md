---
name: maszyna-studio-projektowe
description: "Studio projektowe strefy środowisk Danaco: piaskownice z ekranem (Xvfb, openbox, noVNC) dla jednego projektu wizualnego, po jednej na rodzaj (grafika i strony, 3D i animacja, film), po 2 gniazda na rodzaj. Profile grafika, strony, 3d, animacja, wideo; narzędzie główne profilu otwarte na ekranie, cały katalog programów i /projekt tylko do odczytu, zapis w /praca, wyniki do projektu przez pobierz po obejrzeniu arkusza podglądu. Obowiązkowy przed wejściem do studia: start, shell, ekran, vnc, podglad, zmien-profil, arkusz, pobierz, stop; praca wizualna poza studiem jest odrzucana przez hook. Konta serwera: danaco-srodowisko studio-projektowe; metoda pracy projektowej: skill studio-projektowe."
strefa: studio-projektowe
system: "Piaskownica projektowa (bwrap, ekran :1)"
opis_maszyny: "Piaskownica z ekranem i narzędziem głównym profilu (Inkscape, Blender, Kdenlive, przeglądarka z Penpotem i HyperFrames) dla jednego projektu wizualnego: grafika, strony, 3D, animacja, wideo; wyniki do projektu przez pobierz."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# maszyna-studio-projektowe — piaskownica projektowa strefy środowisk

## 1. Po co studio i czym różni się od maszyn

Praca wizualna (znak, ilustracja, makieta, scena 3D, animacja, montaż) odbywa się w studiu projektowym, bo tam widzisz to, co
tworzysz: narzędzie główne profilu działa na ekranie, a każdy zapis w `/praca` odświeża arkusz podglądu z oceną maszynową. Hook
sesji odrzuca zapis pliku wizualnego, uruchomienie programu graficznego albo generatora obrazu i wideo, gdy konto nie ma
otwartej piaskownicy (wyjątki: wdrożenie zaakceptowanej makiety w kodzie aplikacji, testy, poprawka do 3 wierszy).

Studio nie jest maszyną wirtualną: nie ma wzorca, warstwy ani roota. To piaskownica `bwrap` na hoście z natywną szybkością,
bez sieci poza pośrednikiem HTTP(S). Metoda pracy projektowej (koncepcja, jakość, profile, kilka piaskownic naraz) jest
w skillu zarządzanym `studio-projektowe`; ten skill opisuje polecenia, środowisko i pułapki. Zasady wspólne maszyn (kolejka,
jednorazowość): skill `maszyny-wirtualne`.

| Strefa pośrednika | Rodzaj piaskownicy | Profile (narzędzie główne na ekranie) |
|---|---|---|
| `studio-projektowe-grafika` | grafika i strony | `grafika` i `strony` (Penpot z `penpot-mcp` w `chrome`; Inkscape i inne programy z `shell`) |
| `studio-projektowe-3d` | 3D i animacja | `3d` (Blender), `animacja` (`chrome` z HyperFrames Studio) |
| `studio-projektowe-film` | film | `wideo` (Kdenlive) |

W poleceniach używasz wspólnej nazwy `studio-projektowe`; klient wybiera strefę po `--profil` albo po trwającej sesji. Każdy
rodzaj ma 2 gniazda. W obrębie jednego `--zadanie` otwierasz najwyżej jedną piaskownicę na rodzaj, czyli do trzech naraz (po
jednej z każdego rodzaju), każdą z własnym ekranem i podglądem; ponowny `start` tego samego rodzaju z tym `--zadanie` zwraca
`"juz_trwala": true` i niczego nie zmienia (narzędzie zmienia `zmien-profil`). Admin może zająć oba gniazda rodzaju przez dwa
różne `--zadanie`, agent jedno.

## 2. Polecenia

Wszystkie polecenia: `danaco-srodowisko [--zadanie ID] studio-projektowe <operacja> …`. `--zadanie ID` stawiaj zawsze, tak jak
przy innych strefach: bez niego wszystkie prace konta dzielą sesję `<konto>-cli`, a `stop` jednej kończy pozostałe.

| Operacja | Działanie |
|---|---|
| `start --profil P --projekt KATALOG [--czekaj S]` | piaskownica dla jednego projektu z `/danaco-nexus/danaco-projects` (konto admin, agent); start trwa poniżej sekundy, narzędzie główne rysuje się dłużej (Blender ok. 30 s); przy zajętych gniazdach polecenie czeka w kolejce do `--czekaj` sekund (domyślnie 21600) |
| `przeslij KATALOG [--zastap]` | zawartość katalogu hosta do `/praca` (bez dowiązań; limit w rozdz. 7); `--zastap` robi kopię lustrzaną |
| `shell 'polecenie bash' [--profil P] [--czas S]` | bash w `/praca`; kod wyjścia polecenia wraca jako kod klienta; stan powłoki (`cd`, zmienne) nie przechodzi między wywołaniami |
| `ekran PLIK.png [--profil P]` | zrzut ekranu piaskownicy (1920×1080); obejrzyj go narzędziem Read |
| `vnc move X Y click 1 type TEKST key enter pause 1 … [--profil P]` | mysz i klawiatura na ekranie; polecenia `move`, `click` (1 lewy, 3 prawy), `type`, `paste`, `key`, `pause` |
| `arkusz --do KATALOG\|PLIK.png [--profil P]` | bieżący arkusz podglądu profilu jako `studio-arkusz-<arkusz_id>.png` i JSON z polami `arkusz_id`, `czas`, `profil`, `zrodlo`, `ocena`, `plik`; `arkusz --stan` wypisuje sam JSON (kod 1, gdy arkusza nie ma) |
| `zmien-profil P [--profil BIEZACY]` | inne narzędzie główne i arkusz w obrębie rodzaju piaskownicy; pliki w `/praca` zostają |
| `podglad [--profil P]` | tunel SSH i adres noVNC dla właściciela (rozdz. 5) |
| `pobierz ŚCIEŻKA… --do KATALOG [--profil P]` | pliki i katalogi z `/praca` (ścieżki względne wobec `/praca`) do katalogu projektu; `--do` jest zakładany; brak wskazanych plików to błąd |
| `stan [--profil P]` | strefy, gniazda i sesje |
| `stop [--profil P]` | koniec piaskownicy; ekran, `/praca` i tmpfs znikają |

`--profil P` wskazuje piaskownicę, gdy masz otwartą więcej niż jedną (klient odmawia z komunikatem „masz kilka piaskownic”);
profil `animacja` wskazuje piaskownicę rodzaju 3D i animacja także wtedy, gdy zmieniono w niej profil z `3d`.
`zmien-profil` na profil innego rodzaju nie działa: otwórz obok drugą piaskownicę (`start --profil … --projekt …`).

## 3. Przebieg pracy

```bash
danaco-srodowisko --zadanie znak-1 studio-projektowe start --profil grafika --projekt /danaco-nexus/danaco-projects/marka
danaco-srodowisko --zadanie znak-1 studio-projektowe shell 'ls /projekt; inkscape --version'
danaco-srodowisko --zadanie znak-1 studio-projektowe shell 'cp /projekt/szkic.svg /praca/znak.svg'
danaco-srodowisko --zadanie znak-1 studio-projektowe arkusz --do $TMPDIR/arkusze
# Read $TMPDIR/arkusze/studio-arkusz-<arkusz_id>.png — obejrzyj, oceń, popraw w /praca, powtórz
danaco-srodowisko --zadanie znak-1 studio-projektowe pobierz znak.svg --do /danaco-nexus/danaco-projects/marka/wyniki
danaco-srodowisko --zadanie znak-1 studio-projektowe stop
```

1. Skill przeczytany, `stan` sprawdzony (wolne gniazdo rodzaju albo świadome czekanie).
2. `start`; przy pierwszym oknie programu zamknij kreator (rozdz. 6).
3. Praca w `/praca` (poleceniem `shell` albo na ekranie przez `vnc`); po każdym zapisie arkusz się odświeża.
4. Arkusz obejrzyj przed każdą kolejną zmianą, przed pokazaniem wyniku i przed `pobierz`; przed `pobierz` wymusza to hook.
5. `pobierz` zabiera wynik i edytowalne pliki robocze (`.penpot`, `.blend`, kompozycja, `.kdenlive`) do katalogu projektu.
6. `stop`, gdy skończysz; inni czekają w kolejce, a sesja i tak wygaśnie po bezczynności.

## 4. Środowisko piaskownicy

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| konto | `studio`, bez roota; `sudo` niedostępne (flaga `no new privileges`), instalacja pakietów niemożliwa |
| `/praca` | katalog roboczy i jedyne miejsce zapisu na dysku; zapis w `/projekt` i w `/danaco-nexus/danaco-programs` kończy się „Read-only file system” |
| `/projekt` | katalog jednego projektu tylko do odczytu; plik zapisany tam przez hosta jest widoczny od razu |
| `/tmp`, `/home/studio` | tmpfs po 8 GB, znikają z sesją |
| ekran | `DISPLAY=:1`, 1920×1080, `openbox`; zmienne `DANACO_STUDIO_PROFIL`, `DANACO_STUDIO_PRACA`, `DANACO_STUDIO_PROJEKT` |
| programy | cały katalog `/danaco-nexus/danaco-programs` w `PATH`; obowiązek `opis` przed pierwszym użyciem programu obowiązuje także tu, bo hook sprawdza polecenie na hoście |
| sieć | tylko pośrednik HTTP(S) (`HTTP_PROXY`), porty 80 i 443 i adresy publiczne; inny port (np. 8080) pośrednik odrzuca |
| procesor, pamięć | 32 wątki i ok. 125 GB współdzielone z serwerem; przy obciążeniu produkcji sesja dostaje mniej (wagi plastra) |

Program piszący we własnym katalogu (tylko do odczytu) przestawiasz zmienną na `/praca` albo `/tmp`. Przeróbki programów
serwera (łatki, przebudowa) nie należą do studia — maszyna `linux`.

## 5. Podgląd dla właściciela

`podglad` wypisuje tunel SSH (`ssh -N -L 16080:<gniazdo> danaco-nexus`), adres `http://127.0.0.1:16080/vnc.html?autoconnect=1&resize=scale`
i hasło VNC sesji. Właściciel łączy się przeglądarką i widzi ten sam ekran, na którym pracujesz, i może poprawiać ręcznie.
Hasło sesji podaj wyłącznie właścicielowi w odpowiedzi; nie zapisuj go w plikach, commitach ani raportach.

## 6. Pierwsze okna narzędzi

| Narzędzie | Co zobaczysz | Co zrobić |
|---|---|---|
| Blender (`3d`) | przez ok. 30 s czarny ekran, potem okno Quick Setup | `vnc move 958 758 click 1` (przycisk Continue); do czasu rysowania ekran jest czarny — pobierz zrzut ponownie |
| Kdenlive (`wideo`) | kreator „Witaj w pomocniku szybkiego ustawiania Kdenlive”, okno 1280×720 | `vnc move 985 806 click 1` („Rozpocznij edytowanie”); potem komunikat „Nie można włączyć okna podglądu” — zatwierdź OK, monitor Kdenlive w piaskownicy nie działa, podgląd klatek daje arkusz i render `melt`/`ffmpeg` |
| Penpot w `chrome` (`grafika`, `strony`) | do ok. 30 s strona „Penpot uruchamia się”, potem otwarty plik projektu z wtyczką `penpot-mcp` | rozdz. 6a; zrzut `ekran` pokazuje to samo, co widzi właściciel |
| Inkscape (`grafika`) | nie startuje sam (narzędziem głównym jest Penpot); uruchomiony przez `shell 'inkscape plik.svg &'` pokazuje okno z interfejsem po polsku | pracuj w `/praca`; zapis `.svg` odświeża arkusz |
| `chrome` (`animacja`) | pusta strona `about:blank`, przeglądarka przez pośrednika | otwórz adres serwera podglądu z `/praca` albo kompozycji HyperFrames |

Gdy `stan` zawiera `penpot_pominiety` (brak obrazów Penpota), na ekranie jest dawne narzędzie profilu: Inkscape (`grafika`) albo pusty `chrome` (`strony`).

## 6a. Penpot (profile `grafika` i `strony`)

Penpot jest jednorazowy na sesję (Penpot 2.17.0, kontenery w osobnej sieci bez wyjścia na zewnątrz) i otwarty w `chrome` na ekranie
sesji; wtyczka `penpot-mcp` łączy kartę z serwerem MCP piaskownicy automatycznie. `start` nie czeka na Penpota: stan pokazują
`stan` i `podglad` w bloku `penpot` (`kontenery`: start, gotowy, blad; `piaskownica.etap`: oczekiwanie, projekt, przegladarka,
wtyczka, gotowy, blad; `przyczyna`). Zmierzone 10.10.2026: wtyczka połączona ok. 31 s po `start`, kontenery ok. 2,7–2,9 GB pamięci.
Najnowszy plik `*.penpot` z głównego katalogu projektu jest wczytywany przy starcie (`plik_wejsciowy`); bez niego powstaje pusty
plik „Projekt”. Penpot znika z sesją — `.penpot` odbierasz przez `eksport` i `pobierz`.

Polecenie w piaskownicy: `$DANACO_PENPOT` (`/run/studio-kod/penpot-sesja`); adres serwera MCP: `$DANACO_PENPOT_MCP`.

| Zadanie | Polecenie w `shell` |
|---|---|
| etap i plik | `$DANACO_PENPOT stan` |
| rysowanie kodem wtyczki Penpota (JavaScript z pliku w `/praca`) | `$DANACO_PENPOT kod rysunek.js` |
| dowolne narzędzie MCP (`execute_code`, `export_shape`, `penpot_api_info`, `high_level_overview`) | `$DANACO_PENPOT mcp lista` oraz `$DANACO_PENPOT mcp wywolaj NARZĘDZIE 'JSON'` |
| eksport zaznaczenia albo kształtu do SVG, PNG, JPEG, PDF | `$DANACO_PENPOT eksport-ksztaltu pdf plansza.pdf [ID kształtu]` (narzędzie MCP `export_shape` zna tylko SVG i PNG) |
| zapis projektu jako `.penpot` (każdy plik projektu) | `$DANACO_PENPOT eksport [katalog]` i potem `pobierz` |
| wczytanie kolejnego `.penpot` (np. po `przeslij`) | `$DANACO_PENPOT importuj plik.penpot` |
| ponowne podłączenie wtyczki po jej zamknięciu | `$DANACO_PENPOT wtyczka` |

Składnia API wtyczki i szkielet zadania: skill `penpot-mcp` (`references/kod-plugin-api.md`); sygnatury sprawdzaj
`mcp wywolaj penpot_api_info '{"type":"Board"}'` przed napisaniem kodu. Okna wtyczek w Penpocie mają angielskie napisy.
`zmien-profil` między `grafika` i `strony` nie restartuje Penpota ani połączenia MCP.

## 7. Limity

| Limit | Wartość |
|---|---|
| gniazda | 2 na rodzaj piaskownicy; agent zajmuje najwyżej 1 gniazdo rodzaju, 1 gniazdo zostaje w rezerwie dla Nexusa i admina |
| czas sesji / bezczynność | admin 4 h / 30 min, agent 2 h / 20 min, Nexus 2 h / 15 min (najwyżej 8 h / 1 h według strefy) |
| jedno polecenie `shell` | do 4 h (`--czas`) |
| przesłanie do piaskownicy | 4096 MB (film 8192 MB) |
| wyniki `pobierz` | 8192 MB (grafika i strony), 16384 MB (3D, animacja, film) |

`stan` podaje dla sesji `trwa_s`, `bezczynna_s` i `operacji_w_toku`; bezczynność liczy się od ostatniej operacji klienta.

## 8. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| odmowa hooka „Praca wizualna … odbywa się w studiu projektowym” | zapis pliku wizualnego albo program graficzny poza piaskownicą | `start`, praca w `/praca`; wdrożenie makiety w kodzie aplikacji odbywa się w katalogu projektu ze znacznikiem (package.json, go.mod, .git …) |
| odmowa hooka przed `pobierz` | arkusz bieżący nie został obejrzany narzędziem Read | `arkusz --do`, Read pliku `studio-arkusz-<id>.png`, ponów; po każdej zmianie arkusz jest nowy |
| `masz kilka piaskownic studia` | otwarte dwie piaskownice konta z tym samym `--zadanie` | dodaj `--profil` do każdego polecenia |
| `nie masz otwartej piaskownicy studia` | brak `start`, `stop` z innej pracy albo bezczynność | `start` od nowa — `/praca` jest pusta, wyniki przepadły |
| wyniki zniknęły | `stop`, bezczynność albo restart usługi `danaco-srodowiska` kończy piaskownice | `pobierz` po każdym ważnym kroku |
| `nie znaleziono żadnej ze wskazanych ścieżek w /praca` | ścieżki w `pobierz` są względne wobec `/praca` | `shell 'ls -R'` i popraw ścieżkę |
| `start` wisi bez odpowiedzi | oba gniazda rodzaju zajęte albo limit roli; domyślnie kolejka czeka do 6 h | `stan`, przerwij i ponów z `--czekaj 60` albo wróć później |
| program nie może zapisać pliku | zapis w katalogu programu (tylko do odczytu) | zmienna katalogu na `/praca` albo `/tmp` |
| czarny ekran po starcie | narzędzie główne jeszcze się rysuje | zrzut `ekran` po 30 s; log w `/tmp/dzienniki/narzedzie-<profil>.log` |
| `No Penpot plugin instances are currently connected` | wtyczka rozłączona albo jeszcze się łączy (`stan`: etap inny niż gotowy) | `$DANACO_PENPOT stan`, po błędzie `$DANACO_PENPOT wtyczka`; dzienniki `/tmp/dzienniki/penpot*.log` |
| `piaskownica.etap` = `blad` | przyczyna w polu `przyczyna`, zrzut `/tmp/dzienniki/penpot-blad.png` | `$DANACO_PENPOT wtyczka` (krok interfejsu) albo `stop` i `start` |
| `penpot.kontenery` = `blad` | kontener Penpota nie wstał (pole `przyczyna`) | `stop` i `start`; powtarzający się błąd zgłoś właścicielowi |

## 9. Checklista

- [ ] Skill przeczytany, `--zadanie` ustalone i podawane w każdym poleceniu (z `--profil`, gdy są dwie piaskownice).
- [ ] Projekt wskazany jako katalog z `/danaco-nexus/danaco-projects`; wyniki wracają przez `pobierz`, nie przez zapis w `/projekt`.
- [ ] Arkusz obejrzany przed każdą kolejną zmianą, przed pokazaniem wyniku i przed `pobierz`.
- [ ] Wyniki i pliki robocze pobrane przed `stop`, sprawdzone w katalogu projektu.
- [ ] Na końcu `stop`.
