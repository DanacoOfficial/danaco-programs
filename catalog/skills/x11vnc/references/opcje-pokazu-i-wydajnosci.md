---
skill: x11vnc
danaco-id: danaco-id-0368
program: x11vnc
plik: references/opcje-pokazu-i-wydajnosci.md
temat: "Opcje x11vnc do pokazu klientowi i strojenia wolnego obrazu: ograniczenie wejścia, wycinek ekranu, skala, opóźnienia, hasła"
---

# Opcje pokazu i wydajności x11vnc

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy VNC ma służyć do pokazu (klient ogląda, nie steruje, widzi tylko jedno okno) albo obraz się
ślimaczy, a serwer obciąża procesor. Opcje pochodzą z `x11vnc -help` wersji 0.9.17 (pełna lista ma ponad pięć tysięcy
wierszy; szukaj `x11vnc -help | grep -A8 '^-opcja'`).

## Pokaz klientowi

| Potrzeba | Opcje | Uwagi |
|---|---|---|
| klient tylko ogląda | `-viewonly` | klawisze i klik nie docierają do aplikacji, a `vncdo` kończy się kodem 0: skutek sprawdzaj w aplikacji |
| klient steruje myszą, ale nie pisze | `-input M,M` albo `-input BM` | litery oznaczają rodzaje wejścia: `K` klawisze, `M` ruch myszy, `B` przyciski, `C` schowek, `F` pliki; część przed przecinkiem dotyczy zwykłych klientów, po przecinku klientów tylko do oglądania |
| tylko fragment ekranu | `-clip SZERxWYS+X+Y` | serwer pokazuje prostokąt zamiast całego ekranu; ukrywa resztę pulpitu |
| mały obraz dla wolnego łącza | `-scale 2/3` albo `-scale 0.5` | obraz mniej ostry i odpowiedź wolniejsza; zapis ułamkiem `m/n` jest dokładny |
| bez schowka | `-noclipboard`, `-nosel` | pokaz nie wymienia treści schowka z klientem |
| bez dzwonka | `-nobell` | dźwięk X nie jest przekazywany |
| jedno połączenie i koniec | `-once`, `-timeout N` | serwer nie zostaje w tle po pokazie |
| drugie hasło tylko do oglądania | `-viewpasswd HASLO` razem z `-passwd` | oba hasła trafiają do argumentów procesu i są widoczne w `ps`; używaj tylko na próbie, hasło produkcyjne dawaj przez `-rfbauth` |

Hasło pełnego dostępu trzymaj w pliku (`-storepasswd`, `-rfbauth`); `-passwdfile PLIK` czyta je z pierwszego wiersza pliku i też
nie pokazuje go w `ps`.

## Strojenie wydajności

| Objaw | Opcja | Działanie |
|---|---|---|
| procesor serwera wysoki przy nieruchomym ekranie | `-wait 50`, `-defer 50` | dłuższa przerwa między odczytami i wysyłką (wartości domyślne po 20 ms) |
| obraz opóźniony po zmianie | `-defer 10`, `-wait 10` | częstsze odczyty kosztem procesora |
| złe wykrywanie zmian na Xvfb | `-noxdamage` | wyłącza rozszerzenie DAMAGE i czyta ekran w całości; wolniej, ale pewniej |
| ograniczona liczba segmentów pamięci współdzielonej | `-noshm` | odczyt bez MIT-SHM; wolniejszy, używaj tylko przy takim ograniczeniu |
| błędne zgadywanie szybkości łącza | `-speeds rd,bw,lat` | ręczne podanie odczytu karty (MB/s), pasma (KB/s) i opóźnienia (ms) |
| monitor fizyczny ma nie gasnąć przy połączonym kliencie | `-nodpms` | blokuje przejście w tryb oszczędzania energii; na Xvfb zbędne |

Najpierw zmierz, potem zmieniaj: `top -p PID` przy nieruchomym ekranie i przy przewijaniu; zmieniaj jedną opcję naraz i porównuj
zużycie procesora i opóźnienie zrzutu (`vncdo capture` z `time`).

## Zgodność z klientami

| Sytuacja | Opcja |
|---|---|
| kształt kursora przekazywany inaczej lub wcale | `-cursor [tryb]`, `-nocursor` (tryby w `x11vnc -help`) |
| port VNC ma się znaleźć automatycznie z dala od innych serwerów | `-autoport N` (szuka wolnego od N); stały port: `-rfbport` |
| serwer ma pytać o zgodę na każde połączenie | `-accept popup` (okno na ekranie, na którym człowiek kliknie) albo polecenie decydujące |

Opcja `-viewonly` razem z `-clip` to wzorzec pokazu: klient widzi jedno okno i nic nie może w nim zmienić.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `x11vnc` · danaco-id-0368 · plik `references/opcje-pokazu-i-wydajnosci.md`
