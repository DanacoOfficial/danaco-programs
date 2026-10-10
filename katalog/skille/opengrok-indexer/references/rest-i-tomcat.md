---
skill: opengrok-indexer
danaco-id: danaco-id-0808
program: opengrok-indexer
plik: references/rest-i-tomcat.md
temat: "OpenGrok: parametry REST API, kontekst Tomcata, zatrzymywanie serwera i opcje indeksera spoza podstawowych"
---

# REST API OpenGrok, Tomcat i opcje indeksera

## Kiedy czytać ten plik

Czytaj go, gdy odpytujesz indeks przez REST, stawiasz tymczasowy Tomcat albo szukasz opcji indeksera spoza tych w `SKILL.md`.

## Spis treści

1. Parametry `/api/v1/search`
2. Inne endpointy
3. Kontekst i zatrzymanie Tomcata
4. Opcje indeksera
5. Dobór narzędzia

## 1. Parametry `/api/v1/search`

| Parametr | Działanie | Status |
|---|---|---|
| `full=FRAZA` | pełny tekst we wszystkich zaindeksowanych plikach | sprawdzone |
| `def=SYMBOL` | wyszukiwanie wśród definicji (wymaga Universal Ctags przy indeksowaniu); pole `tag` podaje rodzaj (`function`, `func`) | sprawdzone |
| `path=FRAGMENT` | pliki, których ścieżka zawiera fragment; działa bez frazy | sprawdzone w poprzednich próbach |
| `maxresults=N` | limit wyników | sprawdzone |
| `refs=SYMBOL` | w starszym interfejsie formularzowym odwołania; jako samodzielny parametr REST w 1.14.19 daje HTTP 400 | sprawdzone w poprzednich próbach |
| `projects=NAZWA` | ograniczenie do projektu (indeks z `-P`) | niesprawdzone |
| `start=N` | przesunięcie stronicowania | niesprawdzone |

Odpowiedź to JSON: `time` (ms), `resultCount`, `results` (mapa ścieżka → lista `{line, lineNumber, tag}`; w `line` dopasowanie
jest otoczone `<b>…</b>`), `startDocument`, `endDocument`.

## 2. Inne endpointy

| Endpoint | Wynik |
|---|---|
| `/source/xref/ŚCIEŻKA` | strona HTML z podświetloną składnią, otwarta |
| `/source/api/v1/projects`, `/source/api/v1/configuration` | 401 — wymagają uwierzytelniania |

Odczyt wyników i przeglądanie kodu są otwarte, zarządzanie instancją jest chronione. 401 na endpointach administracyjnych nie oznacza
awarii.

## 3. Kontekst i zatrzymanie Tomcata

Plik `conf/Catalina/localhost/source.xml` w `CATALINA_BASE`:

```xml
<Context docBase="/ścieżka/do/source.war">
  <Parameter name="CONFIGURATION" value="/ścieżka/do/configuration.xml" override="false"/>
</Context>
```

`override="false"` jest konieczne: wartość domyślna (`true`) pozwala, by `web.xml` aplikacji nadpisał parametr i wtedy
aplikacja szuka nieistniejącego `/var/opengrok/etc/configuration.xml`. W `server.xml` konektor wiąż jawnie do
`address="127.0.0.1"`; bez tego Tomcat nasłuchuje na wszystkich interfejsach.

Zatrzymanie: ustaw `CATALINA_PID` przed `catalina.sh start`, a potem `catalina.sh stop 10 -force` — bez zmiennej `-force` nie ma czym
zakończyć procesu. Instalacja w `/danaco-nexus/danaco-programs` (`CATALINA_HOME`) zostaje tylko do odczytu, a zapisywalny
`CATALINA_BASE` powstaje w katalogu tymczasowym i jest usuwany po pracy.

## 4. Opcje indeksera

| Opcja | Działanie |
|---|---|
| `-s`, `--source` | katalog źródeł |
| `-d`, `--dataRoot` | katalog danych (indeks, xref, konfiguracja) |
| `-c`, `--ctags` | ścieżka do Universal Ctags |
| `-W`, `--writeConfig` | zapis konfiguracji dla aplikacji webowej |
| `-R PLIK` | odczyt zapisanej konfiguracji |
| `-P`, `--projects` | każdy katalog najwyższego poziomu to projekt |
| `-H`, `-S`, `-G` | historia VCS, wykrywanie repozytoriów, przypisanie tagów |
| `-e`, `--economical` | xref generowany na żądanie, mniej miejsca na dysku |
| `-I`, `--include` / `-i`, `--ignore` | dodatkowe wzorce plików |
| `-m`, `--memory` | limit pamięci indeksera |
| `-N`, `--symlink` | zezwolenie na dowiązanie symboliczne |
| `-Q`, `--quickScan on\|off` | szybkie skanowanie kontekstu w aplikacji webowej |
| `--reduceSegmentCount` | scalenie segmentów Lucene do jednego |
| `--checkIndex [tryb]` | kontrola spójności indeksu (z `-R`) |
| `-q`, `-v` | mniej lub więcej komunikatów |

## 5. Dobór narzędzia

| Potrzeba | Narzędzie |
|---|---|
| jedno szybkie szukanie tekstu | `rg` |
| indeks trygramowy dużego repozytorium bez semantyki symboli | `zoekt` |
| lokalny indeks symboli w C, C++, Java, PHP | `global` |
| wspólna wyszukiwarka dla zespołu z REST i przeglądarką | OpenGrok |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opengrok-indexer` · danaco-id-0808 · plik `references/rest-i-tomcat.md`
