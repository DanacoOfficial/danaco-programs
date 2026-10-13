---
name: wine
description: "Uruchamia programy, instalatory i polecenia Windows na Linuksie bez maszyny wirtualnej (Wine 11.0): test .exe zbudowanego krzyżowo z kodem wyjścia, cicha instalacja i deinstalacja NSIS i MSI (msiexec), cmd.exe i pliki .bat, rejestr (reg, regedit), zamiana ścieżek (winepath), diagnostyka brakujących DLL (WINEDEBUG=err+module). Używaj zawsze, gdy pada „czy ten exe działa”, „uruchom program Windows”, „przetestuj instalator”, „exe kończy się bez komunikatu”, po kompilacji mingw i przed oddaniem programu dla Windows."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0916
  program: wine
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "11.0"
---

# wine

Warstwa zgodności, która ładuje pliki PE i tłumaczy wywołania Windows API na Linuksa. Najszybsza
odpowiedź na pytanie „czy program dla Windows w ogóle działa”, ale nie pełny Windows: wygląd okien,
sterowniki i część usług systemowych różnią się od prawdziwego systemu.

## 1. Kiedy wine, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| test `.exe` z kodem wyjścia, `.bat`, cicha instalacja | `wine` |
| czy plik w ogóle jest binarką Windows | `file`, `x86_64-w64-mingw32-objdump -p` |
| zawartość MSI bez instalowania | `msiextract`, `msiinfo` (pakiet `wixl`) |
| wierny test GUI, sterowniki, ostateczna próba | maszyna Windows: `danaco-srodowisko windows` |
| budowa programu, instalatora | `x86_64-w64-mingw32-gcc`, `makensis`, `wixl` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/wine` (nakładka) → `kod/wine/program/bin/wine` |
| wersja | `wine-11.0` (WineHQ wine-stable) |
| prefiks | `WINEPREFIX=/danaco-nexus/danaco-cache/konta/<konto>/wine` (nakładka; `~/.wine` jest zamknięty) — system „Windows 10 Pro” |
| `WINEDEBUG` | nakładka wycisza kanał ostrzeżeń o niezaimplementowanych funkcjach; do testów `-all` |
| aliasy | `wineserver`, `winepath`, `msiexec`, `regedit`, `regsvr32`, `wineboot`, `winecfg`, `wineconsole`, `winedbg`, `winegcc`, `wine64` i in. |

## 3. Zasady pracy

1. Ustaw `WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="`: wycisza log i wyłącza instalację Mono
   i Gecko, na której zakładanie nowego prefiksu bez ekranu potrafi zawisnąć na ponad 10 minut.
2. Uruchamiaj bez ekranu (`env -u DISPLAY`) albo przez `xvfb-run -a` dla programów z oknem.
3. Zawsze kończ w skrypcie `trap`: `wineserver` zostaje w tle i trzyma potoki — `wine x.exe | tail`
   potrafi czekać bez końca. Wynik zapisuj do pliku. Na wspólnym prefiksie konta `timeout 60 wineserver -w`
   (czeka ok. 3 s); `wineserver -k` zabija też Wine innych poleceń konta, więc tylko na własnym prefiksie.
4. Pierwsze polecenie w sesji trwa 35–55 s (start `wineserver` na obciążonym serwerze, nowy prefiks
   ok. 45 s), kolejne ułamki sekundy. Zadawaj `timeout` 300 s.
5. Kod wyjścia programu przechodzi do powłoki — `wine test.exe && echo OK` działa jako bramka.
6. Brak DLL kończy się kodem 53 bez komunikatu; przyczynę pokazuje `WINEDEBUG=err+module`.
7. Własny, czysty prefiks do testu instalatora: `WINEPREFIX="$TMPDIR/prefiks-test"` (koszt ok. 45 s);
   wspólny prefiks konta zostaw dla szybkich prób i sprzątaj po instalacjach.
8. Wine jest bardziej pobłażliwy niż Windows — ostateczną próbę rób na maszynie Windows.

## 4. Przepisy

### Przepis 1: program z kodem wyjścia

```bash przepis
# limit: 300
trap 'timeout 60 wineserver -w 2> /dev/null || true' EXIT
export WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
printf '#include <stdio.h>\nint main(void) { printf("Faktura OK\\n"); return 3; }\n' > a.c
x86_64-w64-mingw32-gcc -O2 -o a.exe a.c
env -u DISPLAY wine a.exe > wynik.txt 2>&1 || echo "kod=$?"
tr -d '\r' < wynik.txt
# oczekiwane: kod=3
# oczekiwane: Faktura OK
```

### Przepis 2: brakująca biblioteka DLL

```bash przepis
# limit: 300
trap 'timeout 60 wineserver -w 2> /dev/null || true' EXIT
export WINEDLLOVERRIDES="mscoree,mshtml="
printf '#include <iostream>\nint main() { std::cout << "OK" << std::endl; }\n' > b.cpp
x86_64-w64-mingw32-g++ -O2 -o dyn.exe b.cpp
WINEDEBUG=-all env -u DISPLAY wine dyn.exe > d.txt 2>&1 || echo "kod=$?"
WINEDEBUG=err+module env -u DISPLAY wine dyn.exe 2>&1 | grep -o 'Library libstdc++-6.dll (which is needed' || true
# oczekiwane: kod=53
# oczekiwane: Library libstdc++-6.dll (which is needed
```

Naprawa: `x86_64-w64-mingw32-g++ -static` albo dołączenie DLL do instalatora.

### Przepis 3: cmd.exe, ścieżki i rejestr

```bash przepis
# limit: 300
trap 'timeout 60 wineserver -w 2> /dev/null || true' EXIT
export WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
env -u DISPLAY wine cmd /c echo test-cmd 2> /dev/null | tr -d '\r'
env -u DISPLAY winepath -w /danaco-nexus 2> /dev/null
env -u DISPLAY wine reg query 'HKLM\Software\Microsoft\Windows NT\CurrentVersion' /v ProductName 2> /dev/null | tr -d '\r' | grep -o 'Windows 10 Pro'
# oczekiwane: test-cmd
# oczekiwane: Z:\danaco-nexus
# oczekiwane: Windows 10 Pro
```

Dysk `Z:` to cały system plików Linuksa; `C:` to `drive_c` prefiksu.

### Przepis 4: wersja i prefiks

```bash przepis
wine --version
grep -o 'WINEPREFIX="[^"]*"' "$(command -v wine)"
# oczekiwane: wine-11.0
# oczekiwane: DANACO_KONTO/wine
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pierwsze uruchomienie wisi kilkanaście minut | instalacja Mono/Gecko czeka na okno | `WINEDLLOVERRIDES="mscoree,mshtml="`, `env -u DISPLAY` |
| `wine x.exe \| tail` nie kończy się | `wineserver` trzyma potok | wynik do pliku, `wineserver -w` |
| polecenie Wine zwraca pusty wynik, osobno działa | inne polecenie konta zrobiło `wineserver -k` na wspólnym prefiksie | `-k` tylko na własnym `WINEPREFIX`, na wspólnym `wineserver -w` |
| kod 53 bez komunikatu | brak DLL (`libstdc++-6.dll` i in.) | `WINEDEBUG=err+module`, `-static` |
| `is not owned by you, refusing to create` | prefiks w zamkniętym `~/.wine` | nakładka ustawia prefiks konta; własny przez `WINEPREFIX` |
| deinstalator NSIS „nic nie usunął” | odinstalowuje asynchronicznie z kopii w TEMP | odczekaj albo sprawdź po `wineserver -w` |
| każde `wine` czeka 5 min, potem działa | w tle wisi `wineboot.exe --init` z `winedbg --auto` (np. po przerwanej próbie) i blokuje prefiks | `pgrep -af 'wineboot\|winedbg'`, potem `wineserver -k` (sprawdzone 10.10.2026) |
| `\r` na końcu wierszy | wyjście programów Windows | `tr -d '\r'` |
| program działa pod Wine, u klienta nie | Wine jest pobłażliwy | test na `danaco-srodowisko windows` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/instalatory-pod-wine.md` | cicha instalacja i deinstalacja NSIS i MSI pod Wine, czysty prefiks testowy, porządki w prefiksie konta |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wine` · danaco-id-0916 · plik `SKILL.md`
