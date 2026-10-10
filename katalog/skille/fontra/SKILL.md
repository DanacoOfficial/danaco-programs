---
name: fontra
description: "Fontra (wersja rozwojowa 2026.9) to edytor krojów pisma w przeglądarce: lokalny serwer HTTP do ręcznej edycji glifów przez człowieka w źródłach UFO, designspace i .fontra. Paczka daje skrypt serwer-fontra.sh (wybór wolnego portu powyżej 20000, nasłuch tylko na 127.0.0.1, czekanie na odpowiedź HTTP, polecenie tunelu SSH, zatrzymanie po PID) oraz szablon zamiany gotowego fontu na źródła. Używaj, gdy projektant ma ręcznie poprawić glify znaku firmowego albo kroju marki, przejrzeć źródła UFO lub designspace w przeglądarce albo gdy trzeba udostępnić edytor przez tunel. Operacje wsadowe robi fontra-workflow, edycję skryptem fontparts, binarki fontforge."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0559
  program: fontra
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2026.9.1.dev45"
---

# fontra

Fontra edytuje źródła kroju (`.ufo`, `.designspace`, `.fontra`) w przeglądarce. Na serwerze uruchamiasz ją tylko na czas pracy człowieka, jako proces w tle bez jednostki systemd, z nasłuchem na `127.0.0.1`
i dostępem przez tunel SSH. Agent nie klika w edytorze: udostępnia go projektantowi albo robi te same zmiany skryptem.

## Kiedy fontra, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ręczna poprawka kształtu glifu, ogonka, kreski | `fontra` |
| podzbiór, instancja, scalanie, skalowanie bez człowieka | `fontra-workflow` |
| skryptowa edycja glifów, kerningu, metryk UFO | `fontparts` |
| edycja binarki, kontury, konwersje | `fontforge`, `fonttools` |
| kompilacja źródeł do OTF lub TTF | `fontc` |
| kontrola jakości | `fontspector` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fontra --host 127.0.0.1 --http-port PORT filesystem ŚCIEŻKA` → `/danaco-nexus/danaco-programs/bin/fontra`, `fontra --version` → `2026.9.1.dev45+g9cd89bcb1` |
| porty | bez `--http-port` Fontra zajmuje pierwszy wolny od 8000; na wspólnym serwerze podawaj port powyżej 20000 |
| start | około 1 s do odpowiedzi HTTP 200 |
| zatrzymanie | proces w tle do `kill PID`; bez jednostki systemd |
| zapis | w trybie zwykłym zmiany idą do plików źródłowych; `--read-only` wyłącza zapis |
| źródła | `.ufo`, `.designspace`, `.fontra`; binarki zamień `fontra-workflow` |

## Przepisy

### Uruchomienie edytora i zatrzymanie

```bash przepis
fontra-workflow $SKILL_DIR/assets/zrodlo-z-binarki.yaml --output-dir . --substitute "ZRODLO:/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" --substitute "GLIFY:[A,B,C,a,b,c,space]" --substitute CEL:probny.fontra > /dev/null 2>&1
mkdir zrodla && mv probny.fontra zrodla/
$SKILL_DIR/scripts/serwer-fontra.sh start zrodla 24731
python3 -c "import urllib.request as u; r=u.urlopen('http://127.0.0.1:24731/', timeout=3); print(r.status, 'Fontra' in r.read().decode())"
$SKILL_DIR/scripts/serwer-fontra.sh stop 24731
# oczekiwane: OK http://127.0.0.1:24731/
# oczekiwane: 200 True
# oczekiwane: zatrzymano serwer na porcie 24731
```

Skrypt czeka na odpowiedź HTTP 200 i wypisuje polecenie tunelu SSH (`ssh -L PORT:127.0.0.1:PORT konto@danaco-nexus`). Port wolny od 20000 do 29999 wybiera sam, gdy go nie podasz.

### Tryb tylko do odczytu i wykaz uruchomionych serwerów

```bash przepis
mkdir zrodla
fontra-workflow $SKILL_DIR/assets/zrodlo-z-binarki.yaml --output-dir zrodla --substitute "ZRODLO:/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" --substitute "GLIFY:[A,B,space]" --substitute CEL:maly.fontra > /dev/null 2>&1
$SKILL_DIR/scripts/serwer-fontra.sh start zrodla 24732 --read-only > start.txt
head -1 start.txt
$SKILL_DIR/scripts/serwer-fontra.sh stan
$SKILL_DIR/scripts/serwer-fontra.sh stop 24732
# oczekiwane: OK http://127.0.0.1:24732/
# oczekiwane: działa: port 24732
# oczekiwane: zatrzymano serwer na porcie 24732
```

`--read-only` służy do przeglądu: zmiany nie trafiają do plików. Przed edycją produkcyjną serwuj kopię roboczą źródeł.

### Brak ścieżki kończy się błędem

```bash przepis
$SKILL_DIR/scripts/serwer-fontra.sh start nie-ma 2>&1 | grep -o "BŁĄD: brak nie-ma" || true
$SKILL_DIR/scripts/serwer-fontra.sh stop 29999 2>&1 | grep -o "nie ma zapisanego PID" || true
# oczekiwane: BŁĄD: brak nie-ma
# oczekiwane: nie ma zapisanego PID
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| edytor zajął cudzy port 8000 i dalsze | brak `--http-port` | port powyżej 20000, `--host 127.0.0.1` |
| proces został po zakończeniu pracy | brak jednostki systemd | `serwer-fontra.sh stop PORT` albo `kill PID`; nie `pkill -f` ze wzorcem polecenia |
| projektant nie widzi strony | brak tunelu | `ssh -L PORT:127.0.0.1:PORT konto@danaco-nexus` |
| TTF otwarty bez hintingu po zapisie | binarka zamieniona na źródła traci hinting | kompilacja `fontc` ze źródeł i kontrola `fontspector` |
| zmiany trafiły do oryginału | tryb zwykły zapisuje do plików | kopia robocza źródeł albo `--read-only` |

Przekazanie edytora, tryb tylko do odczytu, zamiana binarki na źródła: `references/przekazanie-edytora-czlowiekowi.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/serwer-fontra.sh` | start, stop i wykaz serwerów edytora z wyborem portu i kontrolą odpowiedzi HTTP |
| `assets/zrodlo-z-binarki.yaml` | szablon `fontra-workflow` zamieniający gotowy krój na źródło `.fontra` do edycji |
| `references/przekazanie-edytora-czlowiekowi.md` | opcje programu, tunel SSH, tryb tylko do odczytu, kopia robocza, zakończenie pracy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontra` · danaco-id-0559 · plik `SKILL.md`
