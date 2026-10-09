---
name: plantuml
description: "PlantUML 1.2026.8 (Java 21, bez ekranu) na serwerze Danaco — diagramy z tekstu do SVG, PNG, PDF i ASCII: UML (sekwencji, klas, przypadków użycia, aktywności, stanów, komponentów, wdrożenia), ER bazy danych, architektura C4, chmura (AWS, Azure, GCP, Kubernetes — biblioteka standardowa offline), Gantt, mapy myśli, WBS, JSON/YAML. Wsad całych katalogów jednym startem JVM, kontrola składni kodem wyjścia (200 przy błędzie), motywy, polskie znaki, wysoka rozdzielczość PNG. Użyj, gdy pada „diagram sekwencji logowania”, „schemat bazy danych (ERD)”, „diagram C4 systemu”, „harmonogram Gantta do oferty”, „mapa myśli”, „UML klas”, „diagram w dokumentacji z tekstu w repozytorium”. Nowoczesne diagramy architektury — d2; diagramy w Markdownie/GitHubie — mmdc (Mermaid); dowolny graf — dot; edycja ręczna — drawio."
license: PlantUML — GPL-3.0 (wydanie GPL; istnieją też wersje LGPL/Apache/EPL/MIT tego samego kodu); diagramy wygenerowane należą do autora i nie są objęte licencją programu. Biblioteki standardowe (C4, AWS itd.) — własne licencje (głównie MIT/Apache/CC).
---

# PlantUML — diagramy z tekstu

## 1. Do czego służy, kiedy sięgać, a kiedy nie

PlantUML zamienia opis tekstowy (`@startuml … @enduml` i pokrewne) na diagram. Tekst trzyma się w
repozytorium obok kodu i dokumentacji, przegląda w `diff`, a obraz generuje automatycznie — diagram nie
„rozjeżdża się” z rzeczywistością tak jak rysunek w edytorze. Na serwerze: **PlantUML 1.2026.8**
(`plantuml.jar` w `/danaco-nexus/danaco-programs/grafika/plantuml/program`), uruchamiany przez nakładkę na JDK 21
w trybie bez ekranu; diagramy z układem grafowym korzystają z Graphviz `dot` (jest w PATH).

Zmierzone (01.10.2026): 6 diagramów różnych typów jednym wywołaniem — **0,74 s** (jeden start JVM).

Kiedy sięgać:
- dokumentacja techniczna z precyzyjną notacją UML (sekwencje komunikatów API, klasy, stany zamówienia);
- schemat bazy danych (ERD) do dokumentacji lub oferty;
- architektura C4 (kontekst, kontenery, komponenty) i diagramy chmurowe z ikonami AWS/Azure/GCP/K8s;
- harmonogram Gantta, mapa myśli, WBS do ofert i planów projektu;
- wizualizacja JSON/YAML (struktura odpowiedzi API, konfiguracji).

Kiedy NIE — i czym:

| Potrzeba | Program | Dlaczego |
|---|---|---|
| Nowoczesny wygląd diagramów architektury, sieci | `d2` (skill `d2`) | lepsza typografia i układ, motywy |
| Diagram w Markdownie renderowany przez GitHub/GitLab | `mmdc` (Mermaid, skill `mermaid`) | natywne wsparcie w repozytoriach |
| Dowolny graf zależności, drzewa | `dot` (skill `dot`) | pełna kontrola układu |
| Diagram do dalszej ręcznej edycji przez klienta | `drawio` (skill `drawio`) | plik edytowalny w programie |
| Wykres danych (liczby) | `python-analiza` (matplotlib), skill `dataviz` | to nie diagram |
| Graf zależności kodu | `depcruise`, `madge` | generowane z kodu |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Nakładka | `/danaco-nexus/danaco-programs/bin/plantuml` — `java -Djava.awt.headless=true -jar …/plantuml.jar` (JDK 21) |
| Program | `/danaco-nexus/danaco-programs/grafika/plantuml/program/plantuml.jar` |
| Graphviz | `dot` w PATH (`dot -V`) — wymagany przez diagramy klas, komponentów, stanów, przypadków użycia |
| Biblioteka standardowa | wbudowana w jar (`plantuml -stdlib`): adaml, archimate, aws, awslib, awslib10/14/20, azure, bootstrap, c4, classy, classy-c4, cloudinsight, cloudogu, domainstory, edgy, eip, elastic, gcp, ibm, k8s, kubernetes, logos, material, material2, material7, office, osa, osa2, tupadr3 |
| Kroje | systemowe (DejaVu, Liberation, Noto) — dla PNG/PDF; SVG korzysta z krojów przeglądarki |

## 3. Pliki tymczasowe i cache

PlantUML zapisuje wynik obok pliku źródłowego (albo w katalogu z `-o`, liczonym względem źródła) —
pracuj w katalogu projektu. Nie potrzebuje sieci: biblioteka standardowa jest w jarze. `!include` z
adresów URL nie zadziała w piaskownicy Nexusa (brak sieci) — kopiuj potrzebne pliki do repozytorium.

## 4. Opcje wiersza poleceń

```bash
plantuml -version                       # PlantUML version 1.2026.8 …
plantuml -tsvg diagram.puml             # diagram.svg obok
plantuml -tpng -Sdpi=150 diagram.puml   # PNG w wyższej rozdzielczości (612×507 przy 150 dpi dla prostej sekwencji)
plantuml -tpdf diagram.puml             # PDF (wektorowy)
plantuml -ttxt diagram.puml             # ASCII-art (diagram.atxt) — do README i komentarzy w kodzie
plantuml -tsvg -o ../wyniki docs/*.puml # wyniki do katalogu (względem plików źródłowych)
plantuml -tsvg docs/                    # wszystkie .puml (i inne obsługiwane) w katalogu
cat d.puml | plantuml -pipe -tsvg > d.svg
plantuml -checkonly docs/*.puml         # tylko kontrola składni
plantuml -failfast2 -tsvg docs/*.puml   # przerwij przy pierwszym błędzie
plantuml -stdlib                        # lista bibliotek standardowych
```

Kody wyjścia (sprawdzone): sukces 0; **błąd składni → 200** (także przy `-checkonly`), na stderr
`Error line N in file: x.puml` i `Some diagram description contains errors`, a w SVG napis „Syntax
Error?”. W potokach CI sprawdzaj kod wyjścia.

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Sekwencja (przepływ żądania przez system)

```plantuml
@startuml
!theme plain
actor Klient
participant "Sklep WWW" as S
database "PostgreSQL" as DB
Klient -> S : Zamówienie
activate S
S -> DB : INSERT zamowienie
DB --> S : id=42
S --> Klient : Potwierdzenie (e-mail)
deactivate S
@enduml
```

`plantuml -tsvg seq.puml` → 5,3 KB SVG. Uczestnicy: `actor`, `participant`, `boundary`, `control`,
`entity`, `database`, `collections`, `queue`. Strzałki: `->` synchroniczna, `-->` odpowiedź, `->>`
asynchroniczna, `-[#red]>` kolor. Bloki: `alt/else/end`, `opt`, `loop`, `par`, `group`, `ref over`,
`note left/right/over`. Numeracja kroków: `autonumber`. Podział na etapy: `== Płatność ==`.

### Przepis 2. Schemat bazy danych (ERD)

```plantuml
@startuml
hide circle
skinparam linetype ortho
entity "klient" as k {
  *id : integer <<PK>>
  --
  nazwa : text
  nip : varchar(10)
}
entity "zamowienie" as z {
  *id : integer <<PK>>
  --
  *klient_id : integer <<FK>>
  data : date
}
k ||--o{ z : składa
@enduml
```

Krotności (notacja kurzej łapki): `||` dokładnie jeden, `|o` zero lub jeden, `}|` jeden lub wiele,
`}o` zero lub wiele. Pułapka sprawdzona: zapis encji w jednym wierszu (`entity Klient { *id : int -- nazwa : text }`)
daje błąd składni — separator `--` i pola muszą być w osobnych wierszach. Schemat z istniejącej bazy:
wygeneruj tekst z `information_schema` zapytaniem SQL (`psql -At -c "…"`) i złóż plik .puml skryptem —
diagram będzie zgodny z bazą.

### Przepis 3. Architektura C4 (offline, biblioteka standardowa)

```plantuml
@startuml
!include <C4/C4_Container>
Person(k, "Klient", "Kupuje online")
System_Boundary(s, "Sklep") {
  Container(w, "Aplikacja WWW", "Next.js", "Katalog i koszyk")
  ContainerDb(db, "Baza", "PostgreSQL 18", "Zamówienia")
}
Rel(k, w, "Używa", "HTTPS")
Rel(w, db, "Czyta/zapisuje", "SQL")
@enduml
```

`!include <C4/…>` (nawiasy ostre = biblioteka w jarze, bez sieci) → 7,9 KB SVG. Poziomy: `C4_Context`
(system w otoczeniu), `C4_Container` (aplikacje i bazy), `C4_Component` (wnętrze aplikacji),
`C4_Deployment`. Dodatki: `SHOW_LEGEND()`, `LAYOUT_LEFT_RIGHT()`, `Rel_Down`/`Rel_R` dla kierunku.

### Przepis 4. Ikony chmurowe (AWS, Kubernetes)

```plantuml
@startuml
!include <awslib14/AWSCommon>
!include <awslib14/Compute/Lambda>
Lambda(f, "Funkcja", "Python")
@enduml
```

Sprawdzone: renderuje się offline. Analogicznie `<azure/…>`, `<gcp/…>`, `<kubernetes/…>`, `<k8s/…>`,
`<logos/…>` (logotypy technologii), `<material/…>` (ikony Material). Nazwy plików w bibliotece: lista
w repozytoriach źródłowych wypisanych przez `plantuml -stdlib`.

### Przepis 5. Aktywność (proces biznesowy)

```plantuml
@startuml
start
:Zamówienie przyjęte;
if (Płatność OK?) then (tak)
  :Wysyłka;
else (nie)
  :Anuluj;
endif
stop
@enduml
```

Torby (role): `|Klient|`, `|Magazyn|` przed akcjami; równoległość: `fork` / `fork again` / `end fork`;
pętle: `while (warunek?)` … `endwhile`, `repeat` … `repeat while`. To najlepszy typ do opisu procedur
dla klienta (czytelniejszy niż BPMN bez narzędzia).

### Przepis 6. Stany (cykl życia obiektu)

```plantuml
@startuml
[*] --> Nowe
Nowe --> Opłacone : płatność
Opłacone --> Wysłane
Wysłane --> [*]
@enduml
```

Stany złożone: `state Realizacja { … }`; warunki: `state wybór <<choice>>`; notatki przy przejściach.
Przydatne do dokumentowania statusów w bazie (zgodność z enumem w kodzie).

### Przepis 7. Klasy

```plantuml
@startuml
class Zamówienie {
  +numer: int
  +suma(): decimal
}
Zamówienie "1" --> "*" Pozycja : zawiera
Zamówienie --> Klient : złożył
@enduml
```

Relacje: `<|--` dziedziczenie, `*--` kompozycja, `o--` agregacja, `..>` zależność, `..|>` realizacja
interfejsu. Ukrywanie: `hide empty members`, `hide circle`. Pakiety: `package "Sklep" { … }`.

### Przepis 8. Harmonogram Gantta (oferta, plan projektu)

```plantuml
@startgantt
Project starts 2026-10-05
[Projekt graficzny] requires 5 days
[Wdrożenie strony] requires 8 days
[Wdrożenie strony] starts at [Projekt graficzny]'s end
[Testy] requires 3 days
[Testy] starts at [Wdrożenie strony]'s end
@endgantt
```

10,7 KB SVG. Dni wolne: `saturday are closed`, `sunday are closed`, `2026-11-11 is closed` (polskie
święta wpisz ręcznie); kamienie milowe: `[Odbiór] happens at [Testy]'s end`; procent wykonania:
`[Projekt graficzny] is 40% completed`; język dat: `language pl` (nazwy miesięcy po polsku).

### Przepis 9. Mapa myśli i WBS

```plantuml
@startmindmap
* Strona firmy
** Oferta
*** Usługi
*** Cennik
** O nas
left side
** Kontakt
@endmindmap
```

WBS (podział pracy): `@startwbs` z tą samą składnią gwiazdek — dobry do wyceny projektu (każdy liść =
pakiet pracy). Kolory gałęzi: `*[#lightblue] Oferta`.

### Przepis 10. Struktura JSON / YAML

```bash
printf '@startjson\n{"zamowienie": {"id": 42, "pozycje": [{"sku": "A1", "ilosc": 2}]}}\n@endjson\n' | plantuml -pipe -tsvg > json.svg
```

Sprawdzone: 4,2 KB SVG. `@startyaml` analogicznie. Wyróżnienie gałęzi: `#highlight "zamowienie" / "id"`.
Do dokumentacji API — pokazuje strukturę odpowiedzi czytelniej niż surowy JSON.

### Przepis 11. Wsad całej dokumentacji z kontrolą błędów

```bash
plantuml -checkonly docs/diagramy/*.puml || { echo "błąd składni w diagramach"; exit 1; }
plantuml -tsvg -o ../obrazy docs/diagramy/*.puml
```

Jeden start JVM na wszystkie pliki (0,74 s dla 6 diagramów); osobne wywołanie na plik kosztuje ok. 0,5–1 s
startu Javy każde. W repozytorium trzymaj `.puml`, obrazy generuj w CI albo przed wydaniem dokumentacji.

### Przepis 12. Wygląd: motywy, kroje, kolory marki

```plantuml
@startuml
!theme plain
skinparam defaultFontName "DejaVu Sans"
skinparam backgroundColor transparent
skinparam ArrowColor #12112a
skinparam ParticipantBackgroundColor #f4f1ff
Alicja -> Bożena : Zażółć gęślą jaźń
@enduml
```

Sprawdzone: polskie znaki w PNG poprawne z krojem DejaVu Sans. Motywy wbudowane: `plain` (czysty,
dobry do druku), `cerulean`, `materia`, `sketchy-outline` (szkic), `toy` i inne (`help themes` w
diagramie lub dokumentacja). Kolory marki zbierz w pliku `marka.iuml` (`skinparam …`) i dołączaj
`!include marka.iuml` w każdym diagramie — spójność całej dokumentacji. Tryb ciemny: `-darkmode`.

### Przepis 13. Diagram w ASCII do README i komentarzy

`plantuml -ttxt seq.puml` → plik `seq.atxt` z rysunkiem znakami (sprawdzony — czytelny dla sekwencji).
Działa dla sekwencji i części prostych diagramów; dla klas i C4 używaj obrazów.

### Przepis 14. Osadzanie w dokumentach

- Markdown/strona: `![Sekwencja zamówienia](obrazy/seq.svg)`; SVG skaluje się bez utraty jakości.
- Pandoc/Typst/LaTeX do PDF: wstawiaj `-tpdf` albo SVG (Typst czyta SVG); do Worda PNG z `-Sdpi=200`.
- Prezentacje (Marp, Slidev): SVG z przezroczystym tłem (`skinparam backgroundColor transparent`).

### Przepis 15. ERD wygenerowany z istniejącej bazy (zawsze zgodny ze schematem)

Skrypt `erd_z_bazy.py` dla SQLite (dla PostgreSQL to samo z `information_schema.columns` i
`information_schema.table_constraints` przez `psql -At`):

```python
import sqlite3, sys
db = sqlite3.connect(sys.argv[1]); w = ['@startuml', 'hide circle', 'skinparam linetype ortho']; rel = []
for (t,) in db.execute("select name from sqlite_master where type='table' order by name"):
    w.append(f'entity "{t}" as {t} {{')
    kol = db.execute(f'pragma table_info({t})').fetchall()
    fk = {r[3]: r[2] for r in db.execute(f'pragma foreign_key_list({t})')}
    for c in [k for k in kol if k[5]]:
        w.append(f'  *{c[1]} : {c[2].lower()} <<PK>>')
    w.append('  --')
    for c in [k for k in kol if not k[5]]:
        w.append(f"  {'*' if c[3] else ''}{c[1]} : {c[2].lower()}{' <<FK>>' if c[1] in fk else ''}")
        if c[1] in fk: rel.append(f'{fk[c[1]]} ||--o{{ {t}')
    w.append('}')
print('\n'.join(w + rel + ['@enduml']))
```

```bash
python3 erd_z_bazy.py sklep.db > erd.puml && plantuml -tsvg erd.puml
```

Sprawdzone na bazie z tabelami `klient`, `zamowienie`, `pozycja`: 3 encje, 2 relacje `||--o{`, kod 0.
`*` przed nazwą oznacza kolumnę NOT NULL. Uruchamiaj po każdej migracji (np. w CI) — diagram w
dokumentacji nie zestarzeje się.

### Przepis 16. Przypadki użycia i wdrożenie

```plantuml
@startuml
left to right direction
actor Klient
actor Księgowa
rectangle Sklep {
  usecase "Złóż zamówienie" as UC1
  usecase "Wystaw fakturę" as UC2
}
Klient --> UC1
Księgowa --> UC2
UC1 ..> UC2 : <<include>>
@enduml
```

```plantuml
@startuml
node "danaco-web" {
  [Caddy] --> [Next.js]
}
node "danaco-data" {
  database "PostgreSQL 18" as pg
}
[Next.js] --> pg : SQL/TLS
@enduml
```

Oba sprawdzone (kod 0). Przypadki użycia — do uzgodnień z klientem (kto co robi w systemie, bez
technikaliów); wdrożenie — do dokumentacji infrastruktury (serwery, usługi, porty). Dla infrastruktury
w chmurze lepiej C4 Deployment albo ikony z przepisu 4.

### Przepis 17. Diagram jako element przeglądu zmian

W PR z nowym przepływem dołącz `.puml` i wygenerowany SVG; recenzent czyta tekst w `diff` (zmiana
jednego komunikatu to jeden wiersz), a obraz ogląda w podglądzie. Zasady utrzymania: jeden diagram =
jedno pytanie (nie „wszystko o systemie”), nazwa pliku mówi, co pokazuje (`sekwencja-platnosc-blik.puml`),
w pierwszym wierszu komentarz `' Źródło prawdy: …` wskazujący kod lub dokument, z którym diagram ma być
zgodny. Diagramy generowane z kodu lub bazy (przepis 15) oznaczaj komentarzem „nie edytuj ręcznie”.

### Przepis 18. Tytuł, nagłówek, stopka, legenda i podział na strony

```plantuml
@startuml
title Płatność BLIK — wersja 1.2
header Danaco
footer Strona %page% z %lastpage%
legend right
  Kolor czerwony: błąd
endlegend
A -> B : krok 1
newpage Część 2
B -> C : krok 2
@enduml
```

Sprawdzone: `newpage` dzieli sekwencję na osobne pliki — `strony.svg` i `strony_001.svg` (w PDF:
`strony.pdf`, `strony_001.pdf`). Wersja i data w tytule albo stopce pozwalają odbiorcy sprawdzić, czy
patrzy na aktualny diagram. Do dokumentu wielostronicowego scal PDF-y `qpdf --empty --pages strony*.pdf -- diagramy.pdf`.

### Przepis 19. Dobre praktyki czytelności (wiedza dziedzinowa)

- Jeden diagram odpowiada na jedno pytanie; do 15–20 elementów. Większy system — kilka diagramów
  (poziomy C4: kontekst → kontenery → komponenty), nie jeden plakat.
- Kierunek czytania: sekwencje z lewej (inicjator) do prawej (systemy zaplecza); procesy z góry na
  dół; architektura `left to right direction`, gdy nazwy są długie.
- Nazwy biznesowe dla klienta („Klient”, „Księgowa”), techniczne dla zespołu („API zamówień”,
  „kolejka zdarzeń”). Nie mieszaj poziomów abstrakcji na jednym diagramie.
- Strzałki opisuj czasownikiem i protokołem („zapisuje (SQL)”, „wysyła e-mail (SMTP)”).
- Kolor tylko z znaczeniem (błąd, zewnętrzny system, nowy element) i z legendą; reszta neutralna.
- Diagram dla klienta sprawdź w wydruku czarno-białym — znaczenie nie może zależeć wyłącznie od koloru.

## 6. Integracja z innymi programami serwera

- `dot` — silnik układu (wymagany); `d2`, `mmdc`, `drawio` — alternatywy (tabela w p. 1).
- `pandoc`, `typst`, `marp`, `slidev`, `quarto` — dokumenty i prezentacje z diagramami.
- `psql`/`duckdb` — generowanie ERD z metadanych bazy (przepis 2).
- `rsvg-convert`, `resvg` — SVG → PNG w dowolnej rozdzielczości, gdy potrzebny raster z SVG.
- `svgo` — zmniejszenie SVG przed publikacją (sprawdź wynik — usuwa `id`).
- `inkscape` — ręczna poprawka SVG w wyjątkowych przypadkach.
- `qpdf` — scalanie stron PDF z `newpage` (przepis 18); `magick` — zestawienie kilku PNG w jedną planszę.
- `sqlite3`, `psql` — źródło metadanych do generowanych ERD; `git` — przegląd zmian w plikach `.puml`.
- `vale`, `languagetool` — pisownia etykiet po polsku w diagramach dla klienta (tekst jest w `.puml`).

## 7. Wydajność

- Start JVM ok. 0,5–1 s — renderuj wiele diagramów jednym wywołaniem.
- Duże diagramy klas (setki klas) liczy `dot` — mogą trwać sekundy; dziel na pakiety.
- PNG z `-Sdpi=300` dla dużych diagramów może przekroczyć limit rozmiaru obrazu
  (`PLANTUML_LIMIT_SIZE`, domyślnie 4096 px) — wtedy SVG albo PDF; limit podniesiesz
  `java -DPLANTUML_LIMIT_SIZE=8192` (nakładka przekazuje opcje JVM tylko przez `JAVA_TOOL_OPTIONS`).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Kod 200, „Some diagram description contains errors” | błąd składni | numer wiersza w `Error line N`; `-checkonly` przed renderem |
| SVG z napisem „Syntax Error?” | jw. | popraw źródło; nie publikuj takiego obrazu |
| Encja/klasa w jednym wierszu się nie parsuje | pola i `--` w jednym wierszu | pola w osobnych wierszach (przepis 2) |
| `Dot executable … does not exist` | brak Graphviz | `dot -V`; na serwerze jest |
| `!include` z adresu WWW nie działa | brak sieci w piaskownicy | `!include <bibl/plik>` albo plik lokalny |
| Krzaki zamiast polskich liter w PNG | brak kroju z polskimi znakami | `skinparam defaultFontName "DejaVu Sans"` |
| Obraz przycięty | limit 4096 px | SVG/PDF albo `PLANTUML_LIMIT_SIZE` |
| Wynik w nieoczekiwanym katalogu | `-o` liczone względem pliku źródłowego | ścieżka bezwzględna w `-o` |
| Strzałki nachodzą na siebie | układ automatyczny | `skinparam linetype ortho`, `left to right direction`, ukryte łącza `-[hidden]->` |
| Po `newpage` tylko część diagramu w pliku | podział na strony tworzy pliki `_001`, `_002` | przetwarzaj wszystkie pliki `nazwa*.svg`/`.pdf` |
| ERD rozjechany z bazą | ręcznie utrzymywany diagram | generowanie ze schematu (przepis 15) |
| Diagram nieczytelny po wydruku | za dużo elementów, znaczenie tylko w kolorze | podział (przepis 19), legenda, wzory linii |

## 9. Checklista

- [ ] Typ diagramu dobrany do pytania (sekwencja = kto z kim, aktywność = proces, stany = cykl życia,
      ERD = dane, C4 = architektura, Gantt = czas).
- [ ] Źródło `.puml` w repozytorium, obrazy generowane (nie edytowane ręcznie), nazwa pliku mówi, co pokazuje.
- [ ] `-checkonly` przechodzi (kod 0); w CI błąd składni (kod 200) zatrzymuje budowanie dokumentacji.
- [ ] Wspólny plik stylu marki (`!include marka.iuml`), krój z polskimi znakami.
- [ ] Format wyjścia do miejsca użycia: SVG (WWW), PDF (druk), PNG `-Sdpi=200` (Word).
- [ ] Tytuł z wersją/datą, legenda dla kolorów.
- [ ] Diagram czytelny w skali wydruku (maks. ok. 15–20 elementów na diagram; większe — dziel).

## 10. Ścieżka nauki

Zasada: diagram jest tekstem w repozytorium — obraz to tylko wynik budowania. Edytujesz `.puml`,
nigdy wygenerowany SVG, a diagramy zgodne z kodem lub bazą generujesz skryptem (przepis 15).

1. Przepis 1 (sekwencja) i 5 (aktywność) — najczęstsze w dokumentacji technicznej.
2. Przepis 2 (ERD) i 3 (C4) — dokumentacja systemu.
3. Przepisy 8–10 (Gantt, mapa myśli, JSON) — oferty, plany projektów i dokumentacja API.
4. Przepisy 11–12 — wsad, CI, styl marki.

## 11. Licencja

PlantUML — GPL-3.0 (ten jar); diagramy są Twoją treścią. Biblioteki standardowe mają własne licencje
(C4-PlantUML — MIT; ikony AWS/Azure/GCP — warunki dostawców dotyczące użycia ikon w materiałach
o ich usługach).
