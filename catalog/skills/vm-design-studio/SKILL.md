---
name: vm-design-studio
description: "Studio projektowe strefy środowisk Danaco: piaskownice z ekranem (Xvfb, openbox, noVNC) dla jednego projektu wizualnego, po jednej na rodzaj (grafika i strony, 3D i animacja, film), po 2 gniazda na rodzaj. Profile grafika, strony, 3d, animacja, wideo; narzędzie główne profilu otwarte na ekranie, cały katalog programów i /projekt tylko do odczytu, zapis w /praca, wyniki do projektu przez pobierz po obejrzeniu arkusza podglądu. Obowiązkowy przed wejściem do studia: start, shell, ekran, vnc, podglad, zmien-profil, arkusz, pobierz, stop; praca wizualna poza studiem jest odrzucana przez hook. Konta serwera: danaco-vm design-studio; metoda pracy projektowej (koncepcja, profile, arkusz, kilka piaskownic) w plikach paczki references/."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1305
  plik: SKILL.md
  przepisy: bez-uruchomienia
  pool: "design-studio"
  system: "Piaskownica projektowa (bwrap, ekran :1)"
  vm_description: "Piaskownica z ekranem i narzędziem głównym profilu (Inkscape, Blender, Kdenlive, przeglądarka z Penpotem i HyperFrames) dla jednego projektu wizualnego: grafika, strony, 3D, animacja, wideo; wyniki do projektu przez pobierz."
---

# vm-design-studio — piaskownica projektowa strefy środowisk

## 1. Po co studio i czym różni się od maszyn

Praca wizualna (znak, ilustracja, makieta, scena 3D, animacja, montaż) odbywa się w studiu projektowym, bo tam widzisz to, co
tworzysz: narzędzie główne profilu działa na ekranie, a każdy zapis w `/praca` odświeża arkusz podglądu z oceną maszynową. Hook
sesji odrzuca zapis pliku wizualnego, uruchomienie programu graficznego albo generatora obrazu i wideo, gdy konto nie ma
otwartej piaskownicy (wyjątki: wdrożenie zaakceptowanej makiety w kodzie aplikacji, testy, poprawka do 3 wierszy).

Studio jest czwartą maszyną strefy środowisk i używa się go tak jak Windows, Androida i Linuksa: ten sam broker i
polecenie `danaco-vm`, te same gniazda, kolejka, role i limity, ten sam obowiązek przeczytania skilla maszyny przed
wejściem (narzędzie `maszyna` albo `opis vm-design-studio`), jednorazowe sesje i pobieranie wyników przed `stop`.
Różni się techniką: zamiast maszyny wirtualnej ze wzorcem to piaskownica `bwrap` na hoście z natywną szybkością, bez roota i
bez sieci poza proxy HTTP(S). Ten skill opisuje polecenia, środowisko i pułapki; metoda pracy projektowej (koncepcja,
jakość, profile, arkusz, kilka piaskownic naraz) jest w plikach paczki (rozdział „Pliki paczki”). Zasady wspólne maszyn: skill
`maszyny-wirtualne`.

| Strefa brokera | Rodzaj piaskownicy | Profile (narzędzie główne na ekranie) |
|---|---|---|
| `design-studio-graphics` | grafika i strony | `grafika` i `strony` (Penpot z `penpot-mcp` w `chrome`; Inkscape i inne programy z `shell`) |
| `design-studio-3d` | 3D i animacja | `3d` (Blender), `animacja` (`chrome` z HyperFrames Studio) |
| `design-studio-video` | film | `wideo` (Kdenlive) |

W poleceniach używasz wspólnej nazwy `design-studio`; klient wybiera strefę po `--profil` albo po trwającej sesji. Każdy
rodzaj ma 2 gniazda. W obrębie jednego `--zadanie` otwierasz najwyżej jedną piaskownicę na rodzaj, czyli do trzech naraz (po
jednej z każdego rodzaju), każdą z własnym ekranem i podglądem; ponowny `start` tego samego rodzaju z tym `--zadanie` zwraca
`"juz_trwala": true` i niczego nie zmienia (narzędzie zmienia `zmien-profil`). Admin może zająć oba gniazda rodzaju przez dwa
różne `--zadanie`.

## 2. Polecenia

Wszystkie polecenia: `danaco-vm [--zadanie ID] design-studio <operacja> …`. `--zadanie ID` stawiaj zawsze, tak jak
przy innych strefach: bez niego wszystkie prace konta dzielą sesję `<konto>-cli`, a `stop` jednej kończy pozostałe.
W sesji Danaco Code CLI hook studia zalicza tylko piaskownicę z zadaniem `<sesja>` albo `<sesja>-<nazwa>`, gdzie `<sesja>` to 8
pierwszych znaków identyfikatora sesji (koniec nazwy katalogu `$DANACO_SESSION`, `echo "${DANACO_SESSION##*-}"`); `start` z innym zadaniem
albo bez `--zadanie` jest odrzucany, a komunikat odmowy podaje przedrostek. Zadanie wpisuj w poleceniach dosłownie: hook nie
rozwija zmiennych powłoki, więc `pobierz` z `--zadanie "$ZMIENNA"` jest odrzucane (nie da się sprawdzić arkusza).

| Operacja | Działanie |
|---|---|
| `start --profil P --projekt KATALOG [--czekaj S]` | piaskownica dla jednego projektu z `/danaco-nexus/danaco-projects` (konto `danaco-official`); start trwa poniżej sekundy, narzędzie główne rysuje się dłużej (Blender ok. 30 s) i wczytuje pliki projektu (`.penpot`, `.blend`, kompozycja HyperFrames, `.kdenlive`); przy zajętych gniazdach polecenie czeka w kolejce do `--czekaj` sekund (domyślnie 21600) |
| `przeslij KATALOG [--zastap]` | zawartość katalogu hosta do `/praca` (bez dowiązań; limit w rozdziale „Limity”); `--zastap` robi kopię lustrzaną |
| `shell 'polecenie bash' [--profil P] [--czas S]` | bash w `/praca`; kod wyjścia polecenia wraca jako kod klienta; stan powłoki (`cd`, zmienne) nie przechodzi między wywołaniami |
| `ekran PLIK.png [--profil P]` | zrzut ekranu piaskownicy (1920×1080); obejrzyj go narzędziem Read |
| `vnc move X Y click 1 type TEKST key enter pause 1 … [--profil P]` | mysz i klawiatura na ekranie; polecenia `move`, `click` (1 lewy, 3 prawy), `type`, `paste`, `key`, `pause` |
| `arkusz --do KATALOG\|PLIK.png [--plik ŚCIEŻKA] [--czekaj S] [--profil P]` | bieżący arkusz podglądu profilu jako `studio-arkusz-<arkusz_id>.png` i JSON z polami `arkusz_id`, `czas`, `profil`, `zrodlo`, `ocena`, `plik`; `arkusz --stan` wypisuje sam JSON (kod 1, gdy arkusza nie ma); `--plik` (ścieżka względna wobec `/praca`) wymusza arkusz wskazanego pliku i czeka na niego (domyślnie 90 s; plik, którego jeszcze nie ma, jest oczekiwany); `--czekaj S` czeka na budowę arkusza zamiast `sleep` na hoście |
| `renderuj PLIK\|KATALOG [opcje] [--profil P]` | render finalny poza gniazdem (rozdział „Render finalny i konwencje z prób”); `renderuj --lista [--wszystkie] [--pelne] [--czekaj S]` pokazuje rendery konta z postępem, `renderuj --anuluj ID` przerywa, `renderuj --pobierz ID --do KATALOG` odbiera wynik czekający w strefie (rozdział „Render finalny i konwencje z prób”) |
| `zmien-profil P [--profil BIEZACY]` | inne narzędzie główne i arkusz w obrębie rodzaju piaskownicy; pliki w `/praca` zostają |
| `podglad [--profil P]` | tunel SSH i adres noVNC dla właściciela (rozdział „Podgląd dla właściciela”) |
| `pobierz ŚCIEŻKA… --do KATALOG [--profil P]` | pliki i katalogi z `/praca` (ścieżki względne wobec `/praca`) do katalogu projektu; `--do` jest zakładany; brak wskazanych plików to błąd; `__pycache__` i `*.pyc` są pomijane |
| `programy --profil P [--dzial D] [--wszystkie]` | wykaz programów z rejestru katalogu, bez sesji (każda rola): programy wspólne, domyślne profilu, dziedziny właściwe profilowi z krótkim opisem; `--wszystkie` dodaje pozostałe dziedziny katalogu (do 60 pozycji na dziedzinę), `--dzial D` jedną dziedzinę w całości; odpowiedź podaje też domyślne, których nie ma już w rejestrze. Lista nie jest zamknięta: cały katalog jest w sesji |
| `stan [--profil P]` | strefy, gniazda, sesje i rendery (`rendery`, `rendery_obciazenie`); role inne niż `danaco-official` widzą tylko własne sesje, kolejkę i rendery |
| `stop [--profil P]` | koniec piaskownicy; ekran, `/praca` i tmpfs znikają |

`--profil P` wskazuje piaskownicę, gdy masz otwartą więcej niż jedną (klient odmawia z komunikatem „masz kilka piaskownic”);
profil `animacja` wskazuje piaskownicę rodzaju 3D i animacja także wtedy, gdy zmieniono w niej profil z `3d`.
`zmien-profil` na profil innego rodzaju nie działa: otwórz obok drugą piaskownicę (`start --profil … --projekt …`).

## 3. Przebieg pracy

### Przepis 1. Projekt od startu do pobrania wyniku

```bash przepis-bez-uruchomienia
# powód: wymaga otwartej piaskownicy studia (start zajmuje gniazdo rodzaju; test paczki nie uruchamia studia)
danaco-vm --zadanie <sesja>-znak design-studio start --profil grafika --projekt /danaco-nexus/danaco-projects/marka
danaco-vm --zadanie <sesja>-znak design-studio shell 'ls /projekt; inkscape --version'
danaco-vm --zadanie <sesja>-znak design-studio shell 'cp /projekt/szkic.svg /praca/znak.svg'
danaco-vm --zadanie <sesja>-znak design-studio arkusz --do $TMPDIR/arkusze
# Read $TMPDIR/arkusze/studio-arkusz-<arkusz_id>.png — obejrzyj, oceń, popraw w /praca, powtórz
danaco-vm --zadanie <sesja>-znak design-studio pobierz znak.svg --do /danaco-nexus/danaco-projects/marka/wyniki
danaco-vm --zadanie <sesja>-znak design-studio stop
```

1. Skill przeczytany, `stan` sprawdzony (wolne gniazdo rodzaju albo świadome czekanie).
2. `start`; przy pierwszym oknie programu zamknij kreator (rozdział „Pierwsze okna narzędzi”).
3. Praca w `/praca` (poleceniem `shell` albo na ekranie przez `vnc`); po każdym zapisie arkusz się odświeża.
4. Arkusz obejrzyj przed każdą kolejną zmianą, przed pokazaniem wyniku i przed `pobierz`; tylko przed `pobierz` wymusza to hook (z zadaniem podanym dosłownie), dwa pierwsze momenty to obowiązek metody.
5. `pobierz` zabiera wynik i edytowalne pliki robocze (`.penpot`, `.blend`, kompozycja, `.kdenlive`) do katalogu projektu.
6. `stop`, gdy skończysz; inni czekają w kolejce, a sesja i tak wygaśnie po bezczynności.

## 3a. Render finalny i konwencje z prób

`renderuj` zgłasza pracę z `/praca` do kolejki strefy: gniazdo zostaje wolne, sesję można zakończyć, a wynik trafia do
`<projekt>/renders/render-<id>/` albo — gdy usługa nie może pisać w projekcie — czeka w strefie na pobranie (niżej). Opcje zależą od wejścia, a opcja spoza zestawu jest odrzucana z listą dozwolonych:

| Wejście | Opcje |
|---|---|
| `.blend` | `--probki N`, `--rozdzielczosc WxH`, `--klatki A-B`, `--format png\|exr` (format klatek; EXR bez MP4), `--fps N` i `--crf N` (MP4 składany z sekwencji PNG; domyślnie fps sceny i crf 16) |
| kompozycja HyperFrames (katalog z `index.html`) | `--jakosc draft\|looks\|delivery`, `--format mp4\|webm\|mov`, `--fps N` |
| `.kdenlive`, `.mlt` | `--crf N` |

W całym studiu liczy się naraz jeden render (limit `render_rownolegle_razem` 1 jest wspólny dla trzech stref; kolejne zlecenia czekają),
każdy z limitem `render_watki` 8 wątków, najwyżej `render_maks_s` 8 h i niskim priorytetem (`nice 19`, `ionice` bezczynny); render przerwany z zewnątrz kończy się stanem `przerwane` i nie startuje ponownie.
Wpis renderu (`stan`, `renderuj --lista`): `stan` (`w kolejce`, `trwa`, `gotowe`, `blad`, `anulowane`, `przerwane`),
`pozycja_w_kolejce`, `postep` (`zrobione_klatki`, `z_klatek`, `procent`, `pozostalo_s` jako szacowany czas do końca), `trwa_s`,
`zakonczono` i `zakonczono_s_temu`; zakończone wpisy znikają po godzinie, `--wszystkie` pokazuje starsze, `--pelne` pełne listy klatek.

Wynik w projekcie albo do pobrania: klient po zgłoszeniu zakłada `<projekt>/renders` i nadaje kontu usługi ACL zapisu. W zwykłej
sesji (`ssh danaco-nexus`) to działa, a wynik trafia do `<projekt>/renders/render-<id>/`. W sesji Code CLI proces działa w przestrzeni
nazw użytkownika, w której zmapowany jest tylko własny uid (`cat /proc/self/uid_map` → `1001 1001 1`), więc `setfacl` zapisuje
`user:4294967295` i usługa może nie mieć zapisu (zależy od ACL odziedziczonych po katalogu projektu). Klient sprawdza to przez `getfacl`:
bez potwierdzenia odpowiedź `renderuj` ma `"dostarczenie": "projekt albo pobranie"` i ostrzeżenie na stderr (po potwierdzeniu: `"projekt"`).
Gdy usługa nie zapisze w projekcie, render kończy się stanem `gotowe` z polami
`do_pobrania: true`, `wygasa` i komunikatem z poleceniem; wynik leży w strefie (`render/<id>/do-pobrania`, tylko konto usługi) przez
72 h (`render_wynik_przechowanie_s`). Odbiór:

### Przepis 2. Odbiór renderu czekającego w strefie

```bash przepis-bez-uruchomienia
# powód: wymaga wcześniej zgłoszonego renderu w strefie studia (wynik czeka do 72 h)
danaco-vm --zadanie <sesja>-znak design-studio renderuj --pobierz <id> --do /danaco-nexus/danaco-projects/marka/renders
# → /danaco-nexus/danaco-projects/marka/renders/render-<id>/ (pliki należą do Twojego konta)
```

`--do` jest zakładany, a w nim powstaje `render-<id>/`; wynik można pobrać wielokrotnie do wygaśnięcia; pobiera tylko właściciel
renderu (to samo konto, dla klientów Nexusa ten sam klient). Render, którego wynik leży w projekcie, nie ma czego pobierać (komunikat
„nie czekają na pobranie”). Wpis z wynikiem do pobrania nie znika z `renderuj --lista` po godzinie, tylko po wygaśnięciu wyniku.

Czekanie bez `sleep` na hoście: `renderuj --lista --czekaj S` (do S sekund, do końca renderów konta), `arkusz --czekaj S`
(do końca budowy arkusza), `arkusz --plik P` (arkusz wskazanego pliku). Odpowiedź `arkusz` z `w_budowie: true`
(`w_budowie_zrodlo`, `w_budowie_od`) niesie arkusz nieaktualny: nowa praca jest zapisywana albo rysowana, więc poczekaj i obejrzyj nowy.

### Przepis 3. Czekanie na render i arkusz wskazanego pliku

```bash przepis-bez-uruchomienia
# powód: wymaga otwartej piaskownicy studia i zgłoszonego renderu
danaco-vm --zadanie <sesja>-znak design-studio renderuj --lista --czekaj 600
danaco-vm --zadanie <sesja>-znak design-studio arkusz --plik znak.svg --do $TMPDIR/arkusze
```

Konwencje z prób:

- strony: stany widoku deklaruje `<meta name="studio-stany" content="pusty,blad">` w `<head>` (do 6 nazw: małe litery, cyfry, `-`, `_`);
  arkusz rysuje każdy stan pod adresem `?stan=<nazwa>`, więc strona czyta `new URLSearchParams(location.search).get("stan")`;
- strony: `index.html` w katalogu z `vite.config.*` i `node_modules` dostaje serwer deweloperski Vite (port 5173 w piaskownicy), więc
  arkusz powstaje z działającego projektu bez `vite build`; gdy Vite nie wstanie w 30 s, arkusz idzie z plików statycznych z uwagą.
  Inne strony serwuje serwer statyczny z korzeniem w `/praca` (bez `node_modules`): ścieżki zasobów w podkatalogu muszą być względne
  (`base: './'`), a `arkusz --plik <ścieżka>` wymusza arkusz wskazanej strony;
- `referencja.*` i `referencja-<nazwa>.*` to wzorzec porównania, nie źródło podglądu: w `3d` obraz (`.png`, `.jpg`, `.jpeg`, `.webp`
  w `/praca` albo `/projekt`) daje zgodność struktury i mapę różnic, w `wideo` plik (`.mp4`, `.mov`, `.mkv`, `.webm`) daje VMAF, PSNR i SSIM;
- `3d`: widoki i obrót kadrują produkt, nie tło. Tłem są obiekty ze słowem tła w nazwie lub kolekcji (`cyklorama`, `tlo`, `background`,
  `backdrop`, `cyc`), z właściwością własną `studio_tlo`, cienkie rozległe płaszczyzny i bryły obejmujące resztę sceny; właściwość
  `studio_produkt` oznacza produkt zawsze. Największy panel arkusza to kadr kamery sceny; materiały z teksturami obrazów widać w
  widokach EEVEE i w obrocie.

## 4. Środowisko piaskownicy

| Element | Wartość (sprawdzone 10 i 11.10.2026) |
|---|---|
| konto | `studio`, bez roota; `sudo` niedostępne (flaga `no new privileges`), instalacja pakietów niemożliwa |
| `/praca` | katalog roboczy i jedyne miejsce zapisu na dysku; zapis w `/projekt` i w `/danaco-nexus/danaco-programs` kończy się „Read-only file system” |
| `/projekt` | katalog jednego projektu tylko do odczytu; plik zapisany tam przez hosta jest widoczny od razu |
| `/tmp`, `/home/studio` | tmpfs po 8 GB, znikają z sesją |
| ekran | `DISPLAY=:1`, 1920×1080, `openbox`; zmienne `DANACO_STUDIO_PROFIL`, `DANACO_STUDIO_PRACA`, `DANACO_STUDIO_PROJEKT` |
| programy | cały katalog `/danaco-nexus/danaco-programs` w `PATH`; obowiązek `opis` przed pierwszym użyciem programu obowiązuje także tu, bo hook sprawdza polecenie na hoście |
| `rm` | systemowy `rm` bez kosza (`/praca` jest jednorazowa); nakładka kosza serwera w piaskownicy nie obowiązuje |
| Playwright | `NODE_PATH` (globalne moduły Node'a) i `PLAYWRIGHT_BROWSERS_PATH` (`/danaco-nexus/danaco-programs/web/playwright`) ustawione; `require("playwright")` działa w CommonJS bez ręcznych zmiennych |
| Python z `fontTools` | `python-dane` (fontTools z matplotlib) albo `/danaco-nexus/danaco-programs/code/narzedzia/fonttools/srodowisko/bin/python` (fontTools, brotli, uharfbuzz); narzędzia `fonttools` i `pyftsubset`; domyślny `python3` piaskownicy nie ma `fontTools`, a pakietów systemowych nie instaluje się |
| sieć | tylko proxy HTTP(S) (`HTTP_PROXY`), porty 80 i 443 i adresy publiczne; inny port (np. 8080) proxy odrzuca |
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
| Penpot w `chrome` (`grafika`, `strony`) | do ok. 30 s strona „Penpot uruchamia się”, potem otwarty plik projektu z wtyczką `penpot-mcp` | rozdział „Penpot (profile `grafika` i `strony`)”; zrzut `ekran` pokazuje to samo, co widzi właściciel |
| Inkscape (`grafika`) | nie startuje sam (narzędziem głównym jest Penpot); uruchomiony przez `shell 'inkscape plik.svg &'` pokazuje okno z interfejsem po polsku | pracuj w `/praca`; zapis `.svg` odświeża arkusz |
| HyperFrames Studio w `chrome` (`animacja`) | strona oczekiwania, potem `hyperframes preview` z kompozycją HyperFrames znalezioną w `/praca` (głębokość do 3; przy zmianie kompozycji podgląd się restartuje) | zapisz kompozycję (`index.html` z `data-composition-id`) w `/praca`; bez niej karta czeka |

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

Składnia API wtyczki i szkielet zadania: skill `penpot-mcp` (`references/kod-plugin-api.md` tego skilla); sygnatury sprawdzaj
`mcp wywolaj penpot_api_info '{"type":"Board"}'` przed napisaniem kodu. Okna wtyczek w Penpocie mają angielskie napisy.
`zmien-profil` między `grafika` i `strony` nie restartuje Penpota ani połączenia MCP.

## 7. Limity

| Limit | Wartość |
|---|---|
| gniazda | 2 na rodzaj piaskownicy; agent zajmuje najwyżej 1 gniazdo rodzaju, 1 gniazdo zostaje w rezerwie dla Nexusa i admina |
| czas sesji / bezczynność | `danaco-official` 4 h / 30 min, Nexus 2 h / 15 min (najwyżej 8 h / 1 h według strefy) |
| jedno polecenie `shell` | do 4 h (`--czas`) |
| przesłanie do piaskownicy | 4096 MB (film 8192 MB) |
| wyniki `pobierz` | 8192 MB (grafika i strony), 16384 MB (3D, animacja, film) |
| rendery (`renderuj`) | w toku i w kolejce razem najwyżej 4 na właściciela w strefie (`render_na_konto`); naraz jeden render w całym studiu, do 8 wątków, najwyżej 8 h |

`stan` podaje dla sesji `trwa_s`, `bezczynna_s` i `operacji_w_toku`; bezczynność liczy się od ostatniej operacji klienta
(aktywność noVNC i zapisy w `/praca` też ją przedłużają).

## 7a. Z danaco-kvm-gra2 i z Nexusa

- **Usługi na danaco-kvm-gra2** (rola `zdalne`, 1 gniazdo w strefie, 1 h / 15 min): to samo polecenie `danaco-vm` na
  danaco-kvm-gra2 przekazuje argumenty przez SSH (konto `danaco-zdalne`). `start --projekt <nazwa>` bierze nazwę projektu, nie
  ścieżkę (korzeń `/danaco-nexus/danaco-projects/danaco-server-zdalne`); materiały idą `przeslij <katalog>` do `/praca`, wyniki
  wracają `pobierz … --do <katalog lokalny>`, a wyniki `renderuj` odbiera `pobierz-projekt <nazwa> renders/render-<id> --do`
  (`renderuj --pobierz` jest tam odrzucane). Hook obowiązku studia na danaco-kvm-gra2 nie działa; obowiązek metody (koncepcja,
  przegląd wzorców, obejrzenie arkusza) obowiązuje tak samo.
- **Klienci Nexusa** (role `nexus` i `przedsionek`): piaskownicę otwiera narzędzie Nexusa `srodowisko` ze strefą
  `design-studio`; katalog projektu wskazuje Nexus, nie model. Klient widzi tylko swoje sesje, kolejkę i rendery, a podgląd
  ekranu w interfejsie Nexusa. Operacje `arkusz`, `renderuj` i odbiór renderu (`dzialanie=pobierz`) są w kodzie Nexusa i
  czekają na wydanie.

## 8. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| odmowa hooka „Praca wizualna … odbywa się w studiu projektowym” | zapis pliku wizualnego albo program graficzny poza piaskownicą | `start`, praca w `/praca`; wdrożenie makiety w kodzie aplikacji odbywa się w katalogu projektu ze znacznikiem (package.json, go.mod, .git …) |
| odmowa hooka przed `pobierz` | arkusz bieżący nie został obejrzany narzędziem Read; arkusz jest w budowie (`w_budowie`); `--zadanie` podano zmienną powłoki; klient zwrócił błąd (np. „masz kilka piaskownic”) | `arkusz --czekaj 60 --do`, Read pliku `studio-arkusz-<id>.png`, ponów; zadanie wpisz dosłownie; dodaj `--profil`; po każdej zmianie arkusz jest nowy |
| odmowa hooka przy `start` albo zapisie mimo otwartej piaskownicy | zadanie piaskownicy nie zaczyna się od 8 znaków identyfikatora sesji (np. domyślne `<konto>-cli` albo zadanie innej sesji) | `stop` takiej piaskownicy (jeśli twoja) i `start --zadanie <sesja>-<nazwa>` |
| `masz kilka piaskownic studia` | otwarte dwie piaskownice konta z tym samym `--zadanie` | dodaj `--profil` do każdego polecenia |
| `nie masz otwartej piaskownicy studia` | brak `start`, `stop` z innej pracy albo bezczynność | `start` od nowa — `/praca` jest pusta, wyniki przepadły |
| wyniki zniknęły | `stop`, bezczynność albo restart usługi `danaco-vm-broker` kończy piaskownice | `pobierz` po każdym ważnym kroku |
| `nie znaleziono żadnej ze wskazanych ścieżek w /praca` | ścieżki w `pobierz` są względne wobec `/praca` | `shell 'ls -R'` i popraw ścieżkę |
| `start` wisi bez odpowiedzi | oba gniazda rodzaju zajęte albo limit roli; domyślnie kolejka czeka do 6 h | `stan`, przerwij i ponów z `--czekaj 60` albo wróć później |
| program nie może zapisać pliku | zapis w katalogu programu (tylko do odczytu) | zmienna katalogu na `/praca` albo `/tmp` |
| arkusz dotyczy innego pliku niż ten, o który chodzi | arkusz powstaje z ostatnio zapisanej pracy profilu (obok leżą inne kompozycje, generator zapisuje inny plik) | `arkusz --plik <ścieżka względna wobec /praca>`; samo `touch` też odświeża arkusz |
| `arkusz` zwraca stary arkusz, w odpowiedzi `w_budowie: true` | nowa praca jest zapisywana albo rysowana (arkusz powstaje od 1 do 30 s po zapisie) | `arkusz --czekaj S`, obejrzyj nowy arkusz przed `pobierz` |
| `renderuj` odrzuca opcję | opcja spoza zestawu wejścia (rozdział „Render finalny i konwencje z prób”) | dopasuj opcje do wejścia (`.blend`, HyperFrames, `.mlt`) |
| render `gotowe`, ale w `<projekt>/renders` brak `render-<id>`; w opisie `do_pobrania: true` | w sesji Code CLI usługa nie ma ACL zapisu w projekcie (rozdział „Render finalny i konwencje z prób”), wynik czeka w strefie | `renderuj --pobierz <id> --do <katalog>` przed `wygasa` (72 h) |
| render stoi w kolejce | w całym studiu liczy się 1 render naraz (`render_rownolegle_razem`), także z innych stref i od innych właścicieli | `renderuj --lista` (pozycja, `pozostalo_s`), `--czekaj S`, `--anuluj ID` |
| `Executable doesn't exist` w Playwright | w piaskownicach sprzed poprawki brak zmiennych Playwrighta | nowa sesja (`stop`, `start`); ręcznie `PLAYWRIGHT_BROWSERS_PATH` i `NODE_PATH` z rozdziału „Środowisko piaskownicy” |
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

## 10. Pliki paczki

| Plik | Kiedy czytać |
|---|---|
| `references/work-method.md` | przed pierwszą pracą wizualną w sesji: kiedy wchodzić, wyjątki hooka, wybór profilu, przebieg pracy, jakość, arkusz, kilka piaskownic, checklista |
| `references/profiles-and-programs.md` | wybierasz profil albo narzędzia: narzędzie główne, programy domyślne, skille i pętla podglądu każdego z pięciu profili |
| `references/preview-and-contact-sheet.md` | oglądasz arkusz: co oceniać w każdym profilu, jak czytać ocenę maszynową, jak działa hook obejrzenia |
| `references/build-conventions.md` | budujesz w piaskownicy: zadanie sesji, Penpot, stany widoku stron i serwer Vite, `referencja.*`, `renderuj`, `arkusz --stan` i `--plik` |
| `references/multiple-sandboxes.md` | zadanie łączy rodzaje pracy albo deleguje do podagentów: równoległe piaskownice, przekazywanie przez projekt |
| `references/visual-quality.md` | zaczynasz projekt albo prezentujesz kierunki: powiązania ze skillami metody, rytm koncepcji i wykonania, błędy typowe |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vm-design-studio` · danaco-id-1305 · plik `SKILL.md`
