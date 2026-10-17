---
name: sonar-scanner
description: "SonarScanner CLI 8.1.0 skanuje projekt lokalnie i wysyła wynik analizy do serwera SonarQube, a z opcją qualitygate.wait czeka na kontrolę jakości i zwraca kod 3, gdy kontrola nie przeszła. Sięgaj po ten skill przy zleceniach: wyślij analizę projektu do SonarQube, kontrola jakości w CI, skonfiguruj sonar-project.properties, przekaż raport pokrycia do SonarQube, napraw błąd Failed to query server version albo 401 przy analizie. Wymaga działającego serwera (instancję na żądanie daje skill sonarqube), token podawaj zmienną SONAR_TOKEN, a katalog .scannerwork powstaje w projekcie. Projekty Maven i Gradle mają własne wtyczki sonar, a szybką kontrolę bez serwera robią semgrep, ruff i eslint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0883
  program: sonar-scanner
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "8.1.0.6389"
---

# sonar-scanner — wysyłanie analizy do SonarQube

`sonar-scanner` to klient SonarQube: odczytuje źródła projektu, uruchamia analizatory pobrane z serwera i wysyła raport. Z opcją
`sonar.qualitygate.wait=true` czeka na przetworzenie raportu i zwraca kod wyjścia zależny od kontroli jakości, więc nadaje się na krok blokujący w CI.
Sam niczego nie przechowuje — potrzebuje działającego serwera (instancję na żądanie opisuje skill `sonarqube`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `sonar-scanner` → `/danaco-nexus/danaco-programs/bin/sonar-scanner`, SonarScanner CLI 8.1.0.6389, JDK 21 |
| opcje | `-D właściwość=wartość`, `-X` (debug), `-v` (wersja), `-h` (pomoc) |
| pamięć podręczna analizatorów | nakładka ustawia `SONAR_USER_HOME` na katalog konta w `danaco-cache` (ponad 500 MB), poza zamkniętym `~` |
| konfiguracja projektu | plik `sonar-project.properties` w katalogu projektu (skaner podaje wiersz `Project root configuration file`) |
| katalog roboczy skanu | `.scannerwork` w katalogu projektu |
| kody wyjścia | 0 sukces (i kontrola przeszła), 3 kontrola niezaliczona, 1 błąd skanera lub serwera |

## Zasady pracy

1. **Token przez `SONAR_TOKEN`.** Podany jako `-Dsonar.token=…` trafia do `ps` i historii powłoki. Nie wypisuj go na ekran.
2. **Adres serwera w `sonar.host.url`.** Dla tymczasowej instancji jest to `http://127.0.0.1:PORT`; błąd `Failed to query server version` oznacza, że serwer
   nie działa albo adres jest zły (przepis 2).
3. **Wymagane są `sonar.projectKey` oraz katalog źródeł** (`sonar.sources`, domyślnie bieżący). Własne pliki wyłączaj `sonar.exclusions`
   (`**/node_modules/**,**/vendor/**`).
4. **Kontrola tylko z `-Dsonar.qualitygate.wait=true`** i tylko dla nowego kodu; bez historii git ustaw `-Dsonar.scm.disabled=true`, a w repozytorium git zostaw
   SCM włączony (skrypt paczki robi to sam, zależnie od katalogu `.git`).
5. **Katalog `.scannerwork` zostaje w projekcie.** Dopisz go do `.gitignore` i usuń po pracy przez `rm`.
6. **`sonar.sourceEncoding=UTF-8`** dla kodu z polskimi znakami.
7. **Pokrycie testami przekazuj raportem:** `sonar.python.coverage.reportPaths`, `sonar.javascript.lcov.reportPaths`, `sonar.coverage.jacoco.xmlReportPaths`; skaner
   pokrycia nie liczy.
8. **Maven i Gradle** analizuj ich wtyczkami (`mvn sonar:sonar`, `gradle sonar`); `sonar-scanner` jest dla pozostałych projektów.

## Procedura

1. Uzyskaj adres serwera i token (dla próby: `sonarqube` na własnym porcie, skill `sonarqube`).
2. Dodaj do projektu `sonar-project.properties` według wzoru `assets/sonar-project.properties` albo przekaż właściwości przez `-D`.
3. Uruchom: `SONAR_TOKEN=… bash $SKILL_DIR/scripts/skan-projektu.sh KATALOG KLUCZ ADRES`.
4. Odczytaj kod wyjścia i wiersz `QUALITY GATE STATUS`; szczegóły zgłoszeń pobierz z API serwera.
5. Usuń `.scannerwork`.

## Przepisy

Pliki próbne w `assets/`: `analizowany.py`, `analizowany.js` oraz wzór `sonar-project.properties`.

### Przepis 1: wersja i opcje

```bash przepis
sonar-scanner --version > wersja.txt 2>&1
grep -m1 -o 'SonarScanner CLI 8.1.0.6389' wersja.txt
sonar-scanner -h > pomoc.txt 2>&1
for o in -D -h -v -X; do grep -q -e " $o," pomoc.txt && echo "opcja $o"; done
# oczekiwane: SonarScanner CLI 8.1.0.6389
# oczekiwane: opcja -D
# oczekiwane: opcja -X
```

### Przepis 2: brak serwera kończy się kodem 1

```bash przepis
mkdir zrodla && echo 'x = 1' > zrodla/a.py
timeout 120 sonar-scanner -Dsonar.host.url=http://127.0.0.1:9 -Dsonar.projectKey=k -Dsonar.sources=zrodla > wynik.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'Failed to query server version' wynik.txt
grep -m1 -o 'EXECUTION FAILURE' wynik.txt
# oczekiwane: kod=1
# oczekiwane: Failed to query server version
# oczekiwane: EXECUTION FAILURE
```

### Przepis 3: skaner czyta sonar-project.properties

```bash przepis
mkdir projekt && cp "$SKILL_DIR/assets/analizowany.py" projekt/
grep -v '^#' "$SKILL_DIR/assets/sonar-project.properties" > projekt/sonar-project.properties
echo 'sonar.host.url=http://127.0.0.1:9' >> projekt/sonar-project.properties
cd projekt
timeout 120 sonar-scanner > ../wynik.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'Project root configuration file: .*sonar-project.properties' ../wynik.txt | cut -c1-40
# oczekiwane: kod=1
# oczekiwane: Project root configuration file:
```

### Przepis 4: tryb debug pokazuje szczegóły

```bash przepis
mkdir zrodla && echo 'x = 1' > zrodla/a.py
timeout 120 sonar-scanner -X -Dsonar.host.url=http://127.0.0.1:9 -Dsonar.projectKey=k -Dsonar.sources=zrodla > wynik.txt 2>&1 || true
grep -c ' DEBUG ' wynik.txt | awk '{print ($1 > 0) ? "debug-jest" : "brak"}'
# oczekiwane: debug-jest
```

### Przepis 5: skrypt paczki — błędy użycia i brak serwera

```bash przepis
mkdir projekt && cp "$SKILL_DIR/assets/analizowany.py" projekt/
bash "$SKILL_DIR/scripts/skan-projektu.sh" projekt klucz http://127.0.0.1:9 > /dev/null 2> blad.txt || echo "bez tokenu: kod=$?"
cat blad.txt | cut -c1-60
SONAR_TOKEN=zly bash "$SKILL_DIR/scripts/skan-projektu.sh" projekt klucz http://127.0.0.1:9 > wynik.txt 2>&1 || echo "bez serwera: kod=$?"
grep -m1 -o 'EXECUTION FAILURE' wynik.txt
# oczekiwane: bez tokenu: kod=2
# oczekiwane: BŁĄD: użycie: SONAR_TOKEN=... skan-projektu.sh
# oczekiwane: bez serwera: kod=1
# oczekiwane: EXECUTION FAILURE
```

### Przepis 6: analiza wobec tymczasowej instancji

```bash przepis
# limit: 600
mkdir projekt && cp "$SKILL_DIR/assets/analizowany.py" "$SKILL_DIR/assets/analizowany.js" projekt/
port=$(python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
nice -n 10 sonarqube instancja "$port" > start.log 2>&1 &
instancja=$!
gotowy=0
for _ in $(seq 1 360); do
  python3 -I -c "import sys, urllib.request; sys.exit(0 if b'UP' in urllib.request.urlopen('http://127.0.0.1:$port/api/system/status', timeout=3).read() else 1)" 2> /dev/null && { gotowy=1; break; }
  sleep 1
done
[ "$gotowy" = 1 ] || { echo "SonarQube nie wstał w 360 s:"; tail -5 start.log; exit 1; }
token=$(python3 -I -c "import base64, json, urllib.request; z = urllib.request.Request('http://127.0.0.1:$port/api/user_tokens/generate', data=b'name=s'); z.add_header('Authorization', 'Basic ' + base64.b64encode(b'admin:admin').decode()); print(json.load(urllib.request.urlopen(z, timeout=10))['token'])")
SONAR_TOKEN=$token bash "$SKILL_DIR/scripts/skan-projektu.sh" projekt proba "http://127.0.0.1:$port" | cut -c1-60
kill "$instancja"; wait "$instancja" 2> /dev/null || true; sleep 2; rm -r instancja
# oczekiwane: QUALITY GATE STATUS: PASSED
# oczekiwane: EXECUTION SUCCESS
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failed to query server version` | serwer nie działa albo zły adres | uruchom instancję, sprawdź `sonar.host.url` |
| `HTTP 401` przy `qualitygate.wait` | brak tokenu | `SONAR_TOKEN` w środowisku |
| kontrola zawsze `PASSED` | pierwsza analiza albo `sonar.scm.disabled=true` | repozytorium z commitami, druga analiza po zmianie |
| ostrzeżenie „No SCM system was detected” | brak `.git` w katalogu projektu | `-Dsonar.scm.disabled=true` |
| token widoczny w `ps` | `-Dsonar.token=…` | zmienna `SONAR_TOKEN` |
| `.scannerwork` w repozytorium | katalog roboczy skanu | `.gitignore`, usuń po pracy |
| brak pokrycia w raporcie | skaner go nie liczy | przekaż raport właściwością `…reportPaths` |
| nieznane pliki w analizie | brak wykluczeń | `sonar.exclusions` |

Właściwości i integracja z CI: `references/wlasciwosci-i-ci.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/wlasciwosci-i-ci.md](references/wlasciwosci-i-ci.md) | gdy dobierasz właściwości analizy, raporty pokrycia, wykluczenia albo kroki CI |
| [scripts/skan-projektu.sh](scripts/skan-projektu.sh) | gdy chcesz jednym poleceniem przeskanować projekt i dostać status kontroli |
| [assets/sonar-project.properties](assets/sonar-project.properties) | gdy potrzebujesz wzoru pliku konfiguracji projektu |
| [assets/analizowany.py](assets/analizowany.py) | gdy potrzebujesz próbnego kodu Pythona z problemami |
| [assets/analizowany.js](assets/analizowany.js) | gdy potrzebujesz próbnego kodu JavaScript z `eval` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sonar-scanner` · danaco-id-0883 · plik `SKILL.md`
