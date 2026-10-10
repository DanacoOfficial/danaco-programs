---
name: plantuml
description: "Renderuje diagramy z tekstu PlantUML 1.2026.8 do SVG, PNG, PDF i ASCII: UML (sekwencja, klasy, aktywność, stany, przypadki użycia, wdrożenie), ERD bazy danych, architektura C4, ikony AWS, Azure, GCP i Kubernetes z biblioteki w jarze bez sieci, Gantt, mapy myśli, WBS, JSON i YAML. Wsad katalogu jednym startem JVM, kontrola składni kodem 200, ERD generowany z bazy SQLite. Używaj zawsze, gdy pada diagram sekwencji, schemat bazy, diagram C4, harmonogram Gantta, mapa myśli, UML klas albo diagram w dokumentacji trzymany jako tekst w repozytorium."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (Java 21, bez ekranu, Graphviz dot w PATH); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0592
  program: plantuml
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.2026.8"
---

# plantuml — diagramy z tekstu

Diagram trzymany jako tekst `.puml` żyje w repozytorium obok kodu, przegląda się go w `diff`, a obraz
powstaje automatycznie — nie rozjeżdża się z rzeczywistością jak rysunek w edytorze. Edytujesz źródło,
nigdy wygenerowany SVG.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `plantuml` → `java -Djava.awt.headless=true -jar /danaco-nexus/danaco-programs/grafika/plantuml/program/plantuml.jar` (JDK 21) |
| wersja | PlantUML 1.2026.8 |
| układ grafowy | Graphviz `dot` w PATH (klasy, komponenty, stany, przypadki użycia) |
| biblioteka standardowa | w jarze, bez sieci: `C4`, `aws`, `awslib14`, `azure`, `gcp`, `k8s`, `kubernetes`, `logos`, `material`, `office` i inne |
| czas | jeden diagram ok. 2–7 s (start JVM); katalog wielu plików jednym wywołaniem prawie tyle samo |
| kody wyjścia | 0 sukces, 50 brak pliku, 100 brak diagramu w pliku, **200 błąd składni** |

Kiedy co innego: nowoczesne diagramy architektury z lepszą typografią — `d2`; diagram w Markdownie
renderowany przez GitHub — `mmdc` (Mermaid); dowolny graf zależności — `dot`; diagram do ręcznej
edycji przez klienta — `drawio`; wykres liczb — biblioteka wykresów, nie diagram.

## Opcje (nowy zapis; stare `-tsvg`, `-o`, `-checkonly` nadal działają)

| Opcja | Działanie |
|---|---|
| `--svg`, `--png`, `--pdf`, `--txt`, `--utxt` | format wyniku (domyślnie PNG); `--txt` daje plik `.atxt` |
| `--output-dir DIR` | katalog wyników; podawaj ścieżkę bezwzględną, bo względna liczy się od pliku źródłowego |
| `--check-syntax` | sama kontrola składni (kod 200 przy błędzie) |
| `--stop-on-error`, `--no-error-image` | przerwij przy pierwszym błędzie; bez obrazów z napisem „Syntax Error” |
| `-p`, `--pipe` | źródło ze stdin, wynik na stdout |
| `--theme NAZWA`, `--skinparam K=W`, `--dark-mode` | wygląd bez zmiany źródła; `--skinparam dpi=150` dla ostrzejszego PNG |
| `--threads N` | wątki przy wsadzie; na współdzielonym serwerze najwyżej 4 |
| `--xmi`, `--scxml`, `--latex` | eksport modelu klas, automatu stanów, TikZ |

## Przepisy

### Sekwencja do SVG i kontrola polskich znaków

```bash przepis
printf '@startuml\nAlicja -> Bożena : Zażółć gęślą jaźń\n@enduml\n' > sekw.puml
plantuml --svg sekw.puml
grep -o 'Zażółć gęślą jaźń' sekw.svg
# oczekiwane: Zażółć gęślą jaźń
```

### Błąd składni kończy się kodem 200

```bash przepis
printf '@startuml\nentity Klient { *id : int -- nazwa : text }\n@enduml\n' > zly.puml
plantuml --check-syntax zly.puml || echo "kod=$?"
# oczekiwane: Some diagram description contains errors
# oczekiwane: kod=200
```

Błędny diagram bez `--check-syntax` też daje kod 200, ale dodatkowo powstaje obraz z napisem
„Syntax Error?” — w CI sprawdzaj kod wyjścia i nie publikuj takiego obrazu.

### Architektura C4 offline i wsad katalogu

```bash przepis
mkdir -p diagramy wyniki
printf '@startuml\n!include <C4/C4_Container>\nPerson(k, "Klient", "Kupuje")\nContainer(w, "Sklep WWW", "Next.js", "Koszyk")\nRel(k, w, "Używa", "HTTPS")\n@enduml\n' > diagramy/c4.puml
printf '@startuml\n[*] --> Nowe\nNowe --> Opłacone\n@enduml\n' > diagramy/stany.puml
# opcja-spoza-pomocy: --threads — plantuml --help-more
plantuml --svg --threads 2 --output-dir "$PWD/wyniki" diagramy/
ls wyniki
# oczekiwane: c4.svg
# oczekiwane: stany.svg
```

### ERD z bazy SQLite

```bash przepis
python3 -c "import sqlite3; d=sqlite3.connect('sklep.db'); d.executescript('create table klient(id integer primary key, nazwa text not null); create table zamowienie(id integer primary key, klient_id integer not null references klient(id));')"
python3 "$SKILL_DIR/scripts/erd-z-bazy.py" sklep.db > erd.puml
plantuml --svg erd.puml && grep -c '<svg' erd.svg
grep 'o{' erd.puml
# oczekiwane: klient ||--o{ zamowienie
```

Generuj ERD po każdej migracji (np. w CI) — diagram w dokumentacji nie zestarzeje się.

### Diagram ASCII do README

```bash przepis
printf '@startuml\nKlient -> API : POST /zamowienia\n@enduml\n' > api.puml
plantuml --txt api.puml
cat api.atxt
# oczekiwane: POST /zamowienia
```

## Styl marki

```plantuml
@startuml
!theme plain
skinparam defaultFontName "DejaVu Sans"
skinparam backgroundColor transparent
skinparam ArrowColor #12112a
Alicja -> Bożena : Zażółć gęślą jaźń
@enduml
```

Kolory marki zbierz w `marka.iuml` i dołączaj `!include marka.iuml` w każdym diagramie albo podaj
przy wsadzie `-I marka.iuml`. Kroje systemowe z polskimi znakami: DejaVu, Liberation, Noto. Format
do miejsca użycia: SVG na stronę, PDF do druku, PNG z `--skinparam dpi=200` do Worda.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 200, „Some diagram description contains errors” | błąd składni (numer wiersza na stderr) | `--check-syntax` przed renderem |
| encja lub klasa w jednym wierszu nie parsuje się | pola i `--` w jednym wierszu | pola w osobnych wierszach |
| wynik w nieoczekiwanym katalogu | `--output-dir` względny liczony od źródła | ścieżka bezwzględna |
| `!include` z adresu WWW nie działa | brak sieci w piaskownicy Nexusa | `!include <bibl/plik>` albo plik lokalny |
| obraz PNG przycięty | limit 4096 px | SVG albo PDF; większy limit `JAVA_TOOL_OPTIONS=-DPLANTUML_LIMIT_SIZE=8192` |
| po `newpage` brakuje części | strony to osobne pliki `_001`, `_002` | przetwarzaj `nazwa*.svg` |
| miesiące w Gantcie po angielsku | `language pl` nie tłumaczy nazw w tej wersji | opis w tytule albo legendzie |
| strzałki nachodzą na siebie | układ automatyczny | `skinparam linetype ortho`, `left to right direction`, `-[hidden]->` |

## Integracja

`pandoc`, `typst`, `marp`, `quarto` — dokumenty z diagramami SVG lub PDF; `rsvg-convert`, `resvg` —
SVG do PNG w dowolnej rozdzielczości; `svgo` — zmniejszenie SVG (sprawdź wynik); `qpdf` — scalanie
stron z `newpage`; `psql`, `sqlite3` — źródło metadanych do ERD.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/typy-diagramow.md](references/typy-diagramow.md) | gdy potrzebujesz składni konkretnego typu: sekwencja, ERD, C4, ikony chmurowe, aktywność, stany, klasy, Gantt, mapa myśli, wdrożenie, strony |
| [scripts/erd-z-bazy.py](scripts/erd-z-bazy.py) | gdy diagram bazy ma powstać z istniejącej bazy SQLite, a nie ręcznie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `plantuml` · danaco-id-0592 · plik `SKILL.md`
