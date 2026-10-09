---
name: mmdc
description: "Polecenie mmdc (Mermaid CLI 11.17.0) renderuje diagramy Mermaid (flowchart, sekwencji, klas, ER, stanów, Gantta, wykres kołowy, mindmap) z pliku mmd albo z bloków mermaid w Markdown do SVG, PNG i PDF, uruchamiając Chromium w tle przez Puppeteer, w około sekundę na diagram. Sięgaj po ten skill, gdy pada: zrób diagram z tekstu, diagram przepływu lub sekwencji, diagram Gantta harmonogramu, bloki mermaid z README zamień na obrazy, diagram w ciemnym motywie z przezroczystym tłem, diagram w kolorach marki, SVG z diagramem do PDF, błąd Chromium w piaskownicy agenta (no-sandbox, pcfg.json), puste prostokąty w SVG po konwersji (foreignObject)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program Mermaid CLI i biblioteka Mermaid: licencja MIT; Puppeteer: Apache-2.0; Chromium: licencje BSD i pokrewne"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0582
  program: mmdc
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "11.17.0"
---

# mmdc

Skill programu `mmdc`: renderer diagramów Mermaid do obrazów. Ten plik jest rdzeniem i mapą paczki; szczegóły
tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `mmdc`

`mmdc` (Mermaid CLI, pakiet `@mermaid-js/mermaid-cli`) zamienia tekstowy opis diagramu na SVG, PNG lub PDF. Pod
spodem uruchamia prawdziwą przeglądarkę (Chromium headless przez Puppeteer) z biblioteką Mermaid, więc wynik jest
identyczny z tym, co renderują GitHub, GitLab i Notion z bloków `mermaid` w Markdown.

Najważniejsze zalety:

- szeroki zestaw typów diagramów w jednym narzędziu,
- wejście `.md` z blokami `mermaid` jest wykrywane automatycznie i każdy diagram trafia do osobnego obrazu,
- cztery motywy wbudowane i pełna konfiguracja JSON z własnym motywem,
- eksport SVG, PNG i PDF z kontrolą tła, skali i rozmiaru,
- wynik deterministyczny, zgodny z tym, co zobaczy odbiorca na platformie renderującej Mermaid.

Typowe zlecenia:

- diagram przepływu albo sekwencji z tekstu Mermaid,
- bloki `mermaid` z `README.md` zamienione na obrazy,
- diagram Gantta harmonogramu projektu,
- diagram w ciemnym motywie z przezroczystym tłem lub w kolorach marki.

Czego `mmdc` nie robi:

- nie rysuje diagramów UML z rozbudowaną notacją (przypadki użycia, komponenty): to `plantuml`,
- nie układa dopracowanej architektury z automatycznym układem: to `d2` lub `dot`,
- nie służy do diagramów edytowanych ręcznie: to `drawio`,
- nie pobiera ikon Iconify bez sieci.

## 2. Kiedy `mmdc`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| diagram ma żyć jako kod w Markdown renderowanym przez platformę | `mmdc` (składnia Mermaid) |
| gotowy obraz z bloków `mermaid` w README | `mmdc` |
| diagram klasy, sekwencji, stanów, ER z tekstu | `mmdc` |
| rozbudowany UML | `plantuml` |
| architektura z dopracowanym układem | `d2`, `dot` |
| diagram do ręcznej edycji | `drawio` |
| rasteryzacja SVG do PNG poza `mmdc` | `resvg` |
| optymalizacja SVG | `svgo` |

Zasada wyboru: gdy diagram ma trafić jako kod do Markdown renderowanego przez GitHub lub GitLab, użyj Mermaid; gdy ma
być dopracowanym obrazem dla klienta, porównaj wynik z `d2` i wybierz lepszy.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `mmdc` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/mmdc` |
| wersja | `mmdc --version` zwraca `11.17.0` |
| silnik | Chromium headless przez Puppeteer |
| dziedzina w rejestrze | grafika |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `plantuml`, `d2`, `dot`, `drawio`, `resvg` |

Gdzie działa:

- na `danaco-nexus` polecenie `mmdc` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Pliki wynikowe zapisuj w katalogu projektu, a pliki tymczasowe w `$TMPDIR`, nigdy w `~`.

## 4. Opcje

Wzorzec: `mmdc -i wejście -o wyjście [opcje]`.

| Opcja | Znaczenie |
|---|---|
| `-i`, `--input` | wejście: `.mmd` (kod diagramu) albo `.md` (Markdown z blokami `mermaid`) |
| `-o`, `--output` | wyjście; rozszerzenie decyduje o formacie (`.svg`, `.png`, `.pdf`), przy wejściu Markdown `.md` |
| `-t`, `--theme` | `default`, `forest`, `dark`, `neutral` |
| `-b`, `--backgroundColor` | tło: `transparent`, `white`, `#1a1a2e` (nie dotyczy PDF) |
| `-w`, `-H` | szerokość i wysokość w pikselach (domyślnie 800 i 600) |
| `-s`, `--scale` | skala renderowania (wyższa daje ostrzejszy PNG) |
| `-c`, `--configFile` | konfiguracja Mermaid w JSON (na przykład motyw, kształt krawędzi) |
| `-C`, `--cssFile` | własny CSS nakładany na stronę diagramu |
| `-f`, `--pdfFit` | dopasowanie strony PDF do wymiarów diagramu |
| `-j`, `--jobs` | liczba równoległych renderów (domyślnie połowa rdzeni) |
| `-q`, `--quiet` | wyciszenie logów |
| `-a`, `--artefacts` | katalog obrazów przy wejściu Markdown |
| `-p`, `--puppeteerConfigFile` | konfiguracja Puppeteer, w piaskownicy agenta z `--no-sandbox` |

## 5. Chromium w piaskownicy agenta

W piaskownicy agenta (`run_program`) Chromium bez dodatkowej flagi nie startuje: `mmdc` kończy się kodem 2 i nie
tworzy pliku. Dlatego w każdym wywołaniu podawaj `-p pcfg.json`, gdzie plik zawiera `{"args":["--no-sandbox"]}`.
Skrypt `scripts/przygotuj-konfiguracje.sh` tworzy ten plik, a `scripts/renderuj-diagram.sh` sam go używa. Uzasadnienie
i szczegóły: `references/svg-poza-przegladarka-i-motyw-marki.md`.

## 6. Zasady działania

1. Każde wywołanie `mmdc` ma `-p pcfg.json`; w powłoce konta `admin` działa też bez niej, ale z nią działa wszędzie.
2. Sprawdzaj kod wyjścia: błąd składni daje kod 1 i brak pliku wyjściowego.
3. Dla SVG, który wyjdzie poza stronę WWW, użyj motywu bez etykiet HTML i sprawdź `grep -c foreignObject`.
4. PNG do dokumentu renderuj w skali 2 (`-s 2`).
5. PDF z `-f`: strona dopasowana do diagramu.
6. Wiele diagramów renderuj z jednego pliku Markdown, nie w pętli osobnych wywołań.
7. Diagram większy niż około 20 węzłów podziel na podprocesy.
8. Ikon Iconify nie używaj bez sieci.

## 7. Wydajność

| Diagram | Czas |
|---|---|
| flowchart do SVG | 0,69 s |
| sekwencja do PNG | 1,22 s |
| Gantt | 1,56 s |
| klasy | 0,90 s |
| ER, pie, stan | 0,68 do 0,70 s |
| PDF jednej strony | 0,70 s |

Każde wywołanie startuje Chromium, co dodaje od 0,4 do 0,6 s; na serwerze współdzielonym nie uruchamiaj dziesiątek
instancji naraz. Pełna tabela: `references/typy-diagramow-i-skladnia.md`.

## 8. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Źródła diagramów
powstają w przepisach, więc nie potrzeba plików wejściowych. Każdy przepis jest samodzielny i tworzy własną
konfigurację Chromium.

### Przepis 1: wersja programu

```bash przepis
mmdc --version
# oczekiwane: 11.17.0
```

### Przepis 2: przepływ do SVG z przezroczystym tłem

```bash przepis
cat > przeplyw.mmd <<'KONIEC'
flowchart LR
    A[Zlecenie] --> B{Czy komplet danych?}
    B -->|tak| C[Realizacja]
    B -->|nie| D[Prośba o uzupełnienie]
    D --> B
    C --> E[Odbiór]
KONIEC
sh $SKILL_DIR/scripts/przygotuj-konfiguracje.sh konfiguracja
mmdc -q -p konfiguracja/pcfg.json -i przeplyw.mmd -o przeplyw.svg -t neutral -b transparent
ls przeplyw.svg
# oczekiwane: przeplyw.svg
```

### Przepis 3: PNG w skali 2

```bash przepis
cat > krok.mmd <<'KONIEC'
flowchart TD
    A[Plik wejściowy] --> B[Przetwarzanie] --> C[Plik wyjściowy]
KONIEC
echo '{"args":["--no-sandbox"]}' > pcfg.json
mmdc -q -p pcfg.json -i krok.mmd -o krok.png -s 2
identify krok.png
# oczekiwane: PNG
```

### Przepis 4: sekwencja w motywie ciemnym z polskimi znakami

```bash przepis
cat > sekwencja.mmd <<'KONIEC'
sequenceDiagram
    participant K as Klient
    participant S as Serwer
    K->>S: Zażółć gęślą jaźń
    S-->>K: odpowiedź
KONIEC
echo '{"args":["--no-sandbox"]}' > pcfg.json
mmdc -q -p pcfg.json -i sekwencja.mmd -o sekwencja.png -t dark -b transparent -w 900 -H 500
identify sekwencja.png
# oczekiwane: PNG
```

### Przepis 5: harmonogram Gantta

```bash przepis
cat > harmonogram.mmd <<'KONIEC'
gantt
    title Harmonogram prac
    dateFormat YYYY-MM-DD
    section Etap pierwszy
    Analiza :a1, 2026-10-01, 5d
    section Etap drugi
    Wykonanie :after a1, 10d
KONIEC
echo '{"args":["--no-sandbox"]}' > pcfg.json
mmdc -q -p pcfg.json -i harmonogram.mmd -o harmonogram.svg
ls harmonogram.svg
# oczekiwane: harmonogram.svg
```

### Przepis 6: diagramy z pliku Markdown

```bash przepis
ogrodzenie=$(printf '\140\140\140')
printf '# Opis procesu\n\n%smermaid\nflowchart LR\n    A[Start] --> B[Koniec]\n%s\n' "$ogrodzenie" "$ogrodzenie" > dokumentacja.md
echo '{"args":["--no-sandbox"]}' > pcfg.json
mmdc -p pcfg.json -i dokumentacja.md -o dokumentacja-wynik.md 2>&1
ls dokumentacja-wynik*
# oczekiwane: dokumentacja-wynik.md
```

Komunikat `Found 1 mermaid charts in Markdown input` potwierdza liczbę znalezionych bloków; obraz powstaje jako
`dokumentacja-wynik-1.svg`, a w nowym Markdown blok zastępuje odnośnik do obrazu.

### Przepis 7: PDF dopasowany do diagramu

```bash przepis
cat > pdf.mmd <<'KONIEC'
flowchart TD
    A[Wejście] --> B[Wyjście]
KONIEC
echo '{"args":["--no-sandbox"]}' > pcfg.json
mmdc -q -p pcfg.json -i pdf.mmd -o pdf.pdf -f
file pdf.pdf
# oczekiwane: PDF document
```

### Przepis 8: konfiguracja JSON z gładkimi krawędziami

```bash przepis
cat > gladki.mmd <<'KONIEC'
flowchart TD
    A[Pierwszy] --> B[Drugi]
    A --> C[Trzeci]
KONIEC
echo '{"theme":"neutral","flowchart":{"curve":"basis"}}' > config.json
echo '{"args":["--no-sandbox"]}' > pcfg.json
mmdc -q -p pcfg.json -c config.json -i gladki.mmd -o gladki.svg
ls gladki.svg
# oczekiwane: gladki.svg
```

### Przepis 9: błąd składni daje kod 1 i brak pliku

```bash przepis
echo 'to nie jest poprawny mermaid {{{' > zly.mmd
echo '{"args":["--no-sandbox"]}' > pcfg.json
mmdc -p pcfg.json -i zly.mmd -o zly.svg > log.txt 2>&1
echo "kod=$?"
ls zly.svg 2>/dev/null | wc -l
# oczekiwane: kod=1
```

### Przepis 10: motyw marki bez foreignObject

```bash przepis
cat > marka.mmd <<'KONIEC'
flowchart LR
    A[Zamówienie klienta] --> B[Realizacja] --> C[Wysyłka]
KONIEC
sh $SKILL_DIR/scripts/przygotuj-konfiguracje.sh konfiguracja
mmdc -q -p konfiguracja/pcfg.json -c konfiguracja/motyw-marki.json -b '#0B0D14' -i marka.mmd -o marka.svg
grep -c foreignObject marka.svg
# oczekiwane: 0
```

### Przepis 11: render ze skryptem kontrolnym

```bash przepis
cat > kontrola.mmd <<'KONIEC'
stateDiagram-v2
    [*] --> Oczekuje
    Oczekuje --> Wykonuje : start
    Wykonuje --> [*]
KONIEC
sh $SKILL_DIR/scripts/renderuj-diagram.sh kontrola.mmd kontrola.svg -t neutral
# oczekiwane: plik=kontrola.svg
```

Skrypt kończy się kodem 1, gdy `mmdc` zgłosi błąd, plik jest pusty albo go brak; dla SVG wypisuje liczbę elementów
`foreignObject`.

### Przepis 12: wiele diagramów w pętli sekwencyjnej

```bash przepis
mkdir -p diagramy svg
for nazwa in pierwszy drugi; do
  printf 'flowchart LR\n    A[%s] --> B[Koniec]\n' "$nazwa" > "diagramy/$nazwa.mmd"
done
echo '{"args":["--no-sandbox"]}' > pcfg.json
for plik in diagramy/*.mmd; do
  mmdc -q -p pcfg.json -i "$plik" -o "svg/$(basename "${plik%.mmd}").svg"
done
ls svg
# oczekiwane: pierwszy.svg
```

### Przepis 13: ikony Iconify (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: pakiety ikon są pobierane z internetu (unpkg.com), a w piaskownicy agenta nie ma sieci
mmdc -p pcfg.json --iconPacks @iconify-json/logos -i architektura.mmd -o architektura.svg
```

### Przepis 14: równoległe renderowanie w tle (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: uruchamia po jednej instancji Chromium na plik naraz, co przeciąża serwer współdzielony
for plik in diagramy/*.mmd; do mmdc -q -p pcfg.json -i "$plik" -o "svg/$(basename "${plik%.mmd}").svg" & done; wait
```

Na serwerze współdzielonym użyj pętli sekwencyjnej (przepis 12) albo opcji `-j`.

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Chromium nie startuje, kod 2, brak pliku | piaskownica agenta | `-p pcfg.json` z `--no-sandbox` |
| PNG wychodzi mały (około 300 px) | domyślna skala 1 | `-s 2` albo `-w 1600` |
| puste prostokąty po konwersji SVG | etykiety HTML w `foreignObject` | motyw bez `htmlLabels`, `resvg` |
| brak spacji między słowami po `rsvg-convert` | `tspan` z wiodącą spacją | `resvg` |
| kod 1, brak pliku | błąd składni | popraw źródło, czytaj `UnknownDiagramError` w logu |
| render trwa długo przy wielu plikach | start Chromium dla każdego pliku | jeden plik Markdown z wieloma blokami |
| ikony się nie pokazują | brak sieci dla pakietów Iconify | bez ikon albo `d2` |
| tekst w węzłach za mały po wstawieniu | rozdzielczość 800x600 | `-w`, `-H` albo `-s` |
| tło w PDF nie działa | `-b` nie dotyczy PDF | tło ustaw w dokumencie |

## 10. Mapa: cel i polecenie

| Cel zlecenia | Polecenie |
|---|---|
| diagram do SVG | `mmdc -p pcfg.json -i d.mmd -o d.svg` |
| diagram do PNG | `mmdc -p pcfg.json -i d.mmd -o d.png -s 2` |
| diagram do PDF | `mmdc -p pcfg.json -i d.mmd -o d.pdf -f` |
| ciemny motyw, tło przezroczyste | `-t dark -b transparent` |
| kolory marki | `-c motyw-marki.json` |
| bloki z Markdown | `mmdc -p pcfg.json -i dok.md -o wynik.md` |
| SVG poza przeglądarkę | motyw bez `htmlLabels` |
| kontrola składni w skrypcie | kod wyjścia, `scripts/renderuj-diagram.sh` |
| konfiguracja Chromium | `scripts/przygotuj-konfiguracje.sh` |

## 11. Składnia i typy

Wzory składni, dobór typu, czasy i kryteria czytelności: `references/typy-diagramow-i-skladnia.md`.

## 12. Diagnoza: diagram nie powstaje albo wygląda źle

### Brak pliku wynikowego

1. Sprawdź kod wyjścia i log (`UnknownDiagramError` oznacza błąd składni).
2. Sprawdź, czy podano `-p pcfg.json`.
3. Sprawdź, czy katalog docelowy istnieje i jest zapisywalny.

### Diagram nieczytelny

1. Zwiększ skalę (`-s 2`) lub rozmiar (`-w`, `-H`).
2. Skróć etykiety i podziel diagram na podprocesy.
3. Zmień kierunek na `LR` albo `TD`.

### Konwersja SVG daje puste kształty

1. Policz `grep -c foreignObject`.
2. Wyłącz `htmlLabels` w konfiguracji.
3. Konwertuj `resvg`, a nie `rsvg-convert`.

### Wynik w PDF bez tekstu

1. Generuj PDF wprost z `mmdc` (`-o d.pdf -f`).
2. Sprawdź `pdftotext d.pdf -`.

## 13. Wzorce wywołań

Wzorzec podstawowy:

```
mmdc -q -p pcfg.json -i diagram.mmd -o diagram.svg
```

Wzorzec ma zawsze część stałą i część wyboru:

- część stała: `-p pcfg.json` i `-q`,
- część wyboru: format przez rozszerzenie `-o`, motyw `-t`, tło `-b`, skala `-s`, rozmiar `-w` i `-H`,
- konfiguracja: `-c` (motyw marki, kształt krawędzi),
- Markdown: wejście `.md` i wyjście `.md` z obrazami obok.

## 14. Szablon notatki do zlecenia

Przy zleceniu na diagramy zapisz w notatce zadania (nie w repozytorium):

| Pole | Wartość |
|---|---|
| typ diagramu | flowchart, sekwencja, klasy, ER, stan, Gantt, pie |
| źródło | ścieżka pliku `.mmd` lub `.md` |
| format wyniku | SVG, PNG, PDF |
| motyw i tło | opcje `-t`, `-b` albo plik konfiguracji |
| skala i rozmiar | `-s`, `-w`, `-H` |
| kontrola | kod wyjścia, liczba `foreignObject`, obejrzenie |
| pliki | ścieżki wyników |

## 15. Czego nie robić

- Nie uruchamiaj `mmdc` w piaskownicy agenta bez `-p pcfg.json`.
- Nie ufaj samemu istnieniu pliku wyjściowego: sprawdzaj kod wyjścia.
- Nie przekazuj SVG z `foreignObject` do programów biurowych.
- Nie konwertuj SVG z `mmdc` programem `rsvg-convert`.
- Nie renderuj dziesiątek diagramów równolegle na serwerze współdzielonym.
- Nie wstawiaj diagramu klientowi bez obejrzenia wyniku.
- Nie zapisuj wyników w `~`.

## 17. Pytania do zleceniodawcy

Pytaj tylko wtedy, gdy odpowiedzi nie da się ustalić ze zlecenia:

1. Co ma przedstawiać diagram i jakiego typu ma być?
2. Gdzie diagram trafi: do Markdown w repozytorium, do PDF, na stronę, do prezentacji?
3. Czy diagram ma mieć kolory marki albo ciemne tło?
4. Czy źródło ma zostać w repozytorium obok obrazu?
5. Jakie są oczekiwane rozmiar i format?

## 18. Pomiary

| Operacja | Wynik |
|---|---|
| flowchart do SVG, motyw `neutral`, tło przezroczyste | 0,8 s, SVG 11 KB |
| PNG z „Zażółć gęślą jaźń” | poprawne polskie znaki |
| błędne źródło | kod wyjścia 1, brak pliku |
| Markdown z jednym blokiem | komunikat o jednym znalezionym diagramie, SVG około 12 KB |

## 19. Lista kontrolna przed oddaniem wyniku

- [ ] Wywołanie miało `-p pcfg.json`.
- [ ] Kod wyjścia równy 0, plik niepusty.
- [ ] Dla SVG poza WWW: `grep -c foreignObject` równe 0.
- [ ] PNG w skali 2, PDF z `-f`.
- [ ] Wynik obejrzany w docelowej szerokości.
- [ ] Liczba obrazów z Markdown zgodna z liczbą bloków.
- [ ] Wyniki w katalogu projektu; nic w `~`.

## 20. Scenariusze zleceń

### Dokumentacja z diagramami w repo

1. Zostaw bloki `mermaid` w plikach `.md`; GitHub renderuje je sam.
2. Do PDF lub wysyłki: `mmdc -p pcfg.json -i dok.md -o dok-wynik.md`.
3. Złóż PDF narzędziem do dokumentów.

### Diagram do prezentacji

1. Napisz źródło z kierunkiem `LR`.
2. Użyj motywu marki i tła zgodnego z slajdem.
3. PNG w skali 2 albo SVG bez `foreignObject`.

### Diagram na stronę WWW

1. SVG z `-b transparent`.
2. Optymalizacja `svgo`.
3. Wstawienie jako `<img>` z tekstem alternatywnym.

### Harmonogram poglądowy

1. Źródło Gantta z sekcjami i zależnościami.
2. SVG lub PNG do dokumentu projektowego.
3. Dla złożonych harmonogramów użyj narzędzia zarządzania projektem.

## 21. Pojęcia

| Pojęcie | Znaczenie |
|---|---|
| Mermaid | język tekstowy opisu diagramów |
| `.mmd` | plik z kodem jednego diagramu |
| `foreignObject` | element SVG z treścią HTML, którego wiele konwerterów nie renderuje |
| `htmlLabels` | ustawienie etykiet HTML w diagramach |
| Puppeteer | biblioteka sterująca Chromium |
| `--no-sandbox` | flaga Chromium wymagana w piaskownicy agenta |
| motyw `base` | jedyny motyw respektujący `themeVariables` |
| `-s` | skala renderowania PNG |

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/typy-diagramow-i-skladnia.md` | gdy trzeba dobrać typ diagramu, napisać źródło, ocenić czytelność albo czasy renderu |
| `references/svg-poza-przegladarka-i-motyw-marki.md` | gdy SVG ma wyjść poza przeglądarkę, trzeba zrobić motyw marki lub naprawić Chromium w piaskownicy |
| `scripts/przygotuj-konfiguracje.sh` | gdy trzeba utworzyć pliki `pcfg.json` i `motyw-marki.json` (przepisy 2 i 10) |
| `scripts/renderuj-diagram.sh` | gdy trzeba wyrenderować diagram z kontrolą kodu wyjścia i `foreignObject` (przepis 11) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mmdc` · danaco-id-0582 · plik `SKILL.md`
