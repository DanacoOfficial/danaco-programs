---
name: airscan-discover
description: "airscan-discover (sane-airscan 0.99.36) wyszukuje w sieci lokalnej skanery eSCL/AirScan (mDNS przez Avahi) i WSD (WS-Discovery) i wypisuje gotową sekcję [devices] pliku airscan.conf z nazwą, adresem URL i protokołem każdego urządzenia; -d pokazuje przebieg wykrywania na interfejsach, -t śledzi protokół. Używaj, gdy pada: jakie skanery są w sieci, znajdź skaner sieciowy, adres skanera do konfiguracji, skaner nie jest wykrywany przez scanimage -L. Samo skanowanie to scanimage, druk ipptool i lp; skaner za VPN albo w innej podsieci wpisuje się ręcznie do airscan.conf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (w centrum danych nie wykrywa urządzeń); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0373
  program: airscan-discover
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.99.36 (sane-airscan)"
---

# airscan-discover

Narzędzie pakietu sane-airscan: przez około 5 sekund nasłuchuje ogłoszeń skanerów eSCL (mDNS) i
odpytuje WS-Discovery, a potem wypisuje fragment `airscan.conf`. Wynik wklejony do konfiguracji
pozwala `scanimage` otwierać urządzenie od razu, bez ponownego wykrywania przy każdym skanie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `airscan-discover` → `/usr/bin/airscan-discover`, sane-airscan 0.99.36 |
| czas | ok. 5 s, potem koniec z kodem 0 |
| wynik w centrum danych | sama sekcja `[devices]` — w sieci serwera nie ma skanerów, to nie błąd programu |
| pomoc | tylko `-h`; `--help` kończy się `Invalid argument --help` i kodem 1 |

Kiedy co innego: skanowanie i lista urządzeń wszystkich backendów SANE (USB, eSCL, WSD) —
`scanimage -L`; drukarki — `ipptool` (atrybuty IPP), `lp` (kolejka CUPS).

## Opcje

| Opcja | Działanie |
|---|---|
| `-d` | dziennik wykrywania: stan klienta Avahi (`MDNS:`), adresy interfejsów WS-Discovery (`WSDD:`) |
| `-t` | śledzenie protokołu (zapytania i odpowiedzi) |
| `-test-fast` | szybszy tryb wykrywania do testów |
| `-test-auto` | automatyczny wybór protokołu (eSCL albo WSD) do testów |
| `-h` | pomoc |

## Wynik i użycie w konfiguracji

Każde wykryte urządzenie to wiersz w składni sekcji `[devices]` pliku `airscan.conf` — jeden na
urządzenie i protokół (wzór składni, adresy zastępcze):

```
[devices]
  "Biuro MFP" = http://192.168.1.50/eSCL, eSCL
  "Biuro MFP" = http://192.168.1.50/WebServices/ScannerService, WSD
```

Dla urządzenia z oboma protokołami wybierz eSCL (prostszy, szybszy). Wiersz wklejasz do
`airscan.conf` w katalogu `SANE_CONFIG_DIR` i dopisujesz `discovery = disable` w sekcji
`[options]` — wtedy `scanimage -L` trwa milisekundy zamiast sekund. Zmiana systemowego
`/etc/sane.d/airscan.conf` należy do właściciela serwera.

## Przepisy

### Wykrywanie w sieci serwera: pusta sekcja po ok. 5 s

```bash przepis
start=$(date +%s)
timeout 30 airscan-discover > wynik.conf && echo "kod=0"
cat wynik.conf
echo "czas=$(( $(date +%s) - start ))s"
# oczekiwane: kod=0
# oczekiwane: [devices]
# oczekiwane: czas=5s
```

Pusta lista znaczy: w tym segmencie sieci żaden skaner się nie ogłosił. Wykrywanie działa tylko
w tej samej podsieci (mDNS i WS-Discovery to multicast); skaner za VPN albo w innym VLAN wpisz
ręcznie adresem.

### Diagnoza: na których interfejsach szuka

```bash przepis
timeout 30 airscan-discover -d > dziennik.txt 2>&1
grep -m1 '^MDNS:' dziennik.txt
grep -m1 'netif addresses update' dziennik.txt
grep -c '^WSDD:  + ' dziennik.txt | sed 's/^/interfejsy-adresy=/'
# oczekiwane: MDNS: AVAHI_CLIENT_CONNECTING
# oczekiwane: WSDD: netif addresses update
# oczekiwane: interfejsy-adresy=
```

Gdy na liście interfejsów brakuje sieci biurowej (np. `192.168.1.x`), komputer nie ma do niej
dostępu i wykrywanie niczego nie znajdzie — sprawdź routing albo VPN zamiast konfiguracji skanera.

### Pomoc tylko przez -h

```bash przepis
airscan-discover -h | head -1
airscan-discover --help 2>&1 | head -1 || true
# oczekiwane: Usage:
# oczekiwane: Invalid argument --help
```

### Wynik w konfiguracji scanimage

```bash przepis
mkdir -p sane && echo airscan > sane/dll.conf
printf '[devices]\n"Biuro MFP" = http://127.0.0.1:1/eSCL, eSCL\n[options]\ndiscovery = disable\n' > sane/airscan.conf
SANE_CONFIG_DIR=$PWD/sane scanimage -L
# oczekiwane: device `airscan:e0:Biuro MFP' is a eSCL Biuro MFP ip=127.0.0.1
```

Wiersz z sekcji `[devices]` (tu z adresem zastępczym) daje urządzenie `airscan:e0:<nazwa>`; numer
`e0`, `e1` odpowiada kolejności wpisów. Skanowanie opisuje skill `scanimage`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sama sekcja `[devices]` | brak skanerów w tym segmencie sieci | uruchom w sieci klienta albo wpisz adres ręcznie |
| `Invalid argument --help` | program zna tylko `-h` | `airscan-discover -h` |
| skaner widoczny w panelu routera, niewidoczny tu | inna podsieć lub VLAN, mDNS nie przechodzi | adres ręcznie w `airscan.conf` |
| ten sam skaner dwa razy | urządzenie ogłasza eSCL i WSD | zostaw wiersz `eSCL` |
| starszy skaner nie pojawia się nigdy | brak eSCL i WSD w modelu | sprawdź specyfikację; potrzebny sterownik producenta |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `airscan-discover` · danaco-id-0373 · plik `SKILL.md`
