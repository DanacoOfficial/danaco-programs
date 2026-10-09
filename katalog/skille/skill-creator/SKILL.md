---
name: skill-creator
description: "Metoda Anthropic (Apache-2.0) budowy skilli Claude oraz skrypty do walidacji frontmattera i pakowania paczki skilla do pliku .skill. Sięgaj po ten skill zawsze, gdy ktoś chce stworzyć skill od zera, przebudować lub ulepszyć istniejący, napisać SKILL.md z opisem i przykładami, sprawdzić frontmatter przed zapisem, przygotować przypadki testowe i asercje, porównać wyniki z skillem i bez niego, zmierzyć skuteczność skilla albo zoptymalizować opis, żeby skill uruchamiał się trafniej. Pełną kontrolę według standardu Danaco (nagłówek, stopka, objętość, przepisy) robi danaco-skill-test, nie skill-creator."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program skill-creator: Apache-2.0 (Anthropic)"
compatibility: "danaco-nexus: uruchamianie po nazwie skill-creator; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1195
  program: skill-creator
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "katalog agenci/skill-creator/app"
---

# skill-creator — budowa, walidacja i pakowanie skilli Claude

## 1. Do czego służy i kiedy go użyć

`skill-creator` to metoda budowy skilli Claude opracowana przez Anthropic (licencja Apache-2.0) razem ze
skryptami pomocniczymi. Na serwerze polecenie `skill-creator` jest nakładką, która wskazuje katalog programu
i uruchamia walidację frontmattera. Rdzeniem programu jest plik `SKILL.md` z opisem metody; leży w katalogu
`/danaco-nexus/danaco-programs/agenci/skill-creator/app/`.

Użyj `skill-creator`, gdy:

- budujesz skill od zera albo przebudowujesz skill programu;
- chcesz sprawdzić frontmatter skilla przed zapisem;
- potrzebujesz spakować skill do pliku `.skill`;
- piszesz przypadki testowe i asercje dla skilla;
- optymalizujesz opis skilla (pole `description`), żeby skill uruchamiał się trafniej.

Kiedy innego programu:

| Zadanie | Program |
|---|---|
| pełna kontrola skilla według standardu Danaco: nagłówek, stopka, objętość, przepisy | `danaco-skill-test` |
| sama budowa skilla i sprawdzenie frontmattera | `skill-creator` |

`skill-creator` sprawdza tylko budowę skilla. Zgodność ze standardem Danaco (stopka licencyjna, minimalna
objętość, przepisy sprawdzalne) kontroluje wyłącznie `danaco-skill-test`, więc po `skill-creator waliduj`
zawsze uruchom też tamten test.

## 2. Wywołania na serwerze

```bash
skill-creator sciezka                                   # wypisuje katalog programu
skill-creator waliduj /danaco-nexus/danaco-programs/katalog/skille/jq   # walidacja frontmattera paczki
```

- `skill-creator sciezka` wypisuje katalog programu; służy też jako test działania.
- `skill-creator waliduj <katalog-skilla>` sprawdza frontmatter skilla.
- Pakowanie paczki do pliku `.skill` robi skrypt programu: `python -m scripts.package_skill <katalog-skilla>`,
  uruchamiany z katalogu programu (`/danaco-nexus/danaco-programs/agenci/skill-creator/app`).
- Zapisu w katalogu programu nie robisz: `/danaco-nexus/danaco-programs` jest tylko do odczytu. Katalog roboczy i
  wyniki pakowania kieruj do `$TMPDIR` albo do katalogu projektu.

## 3. Reguły frontmattera

| Pole | Wymóg |
|---|---|
| `name` | małe litery i myślniki, do 64 znaków; równe nazwie katalogu paczki |
| `description` | jeden wiersz, do 1024 znaków, bez znaków `<` i `>` |
| `license`, `compatibility`, `metadata`, `allowed-tools` | dozwolone klucze najwyższego poziomu |
| pola własne | tylko wewnątrz `metadata` |

Dozwolone klucze najwyższego poziomu to wyłącznie: `name`, `description`, `license`, `compatibility`,
`metadata`, `allowed-tools`. Każdy inny klucz na tym poziomie zgłasza walidacja. Standard Danaco zawęża to
jeszcze: opis ma 300–1024 znaków w cudzysłowie, a `metadata` niesie pola `danaco-id`, `program`, `dziedzina`,
`plik` i `wersja-programu`.

## 4. Metoda budowy skilla

Pętla budowy w skrócie:

1. Ustal, co skill ma robić i jak mniej więcej ma to robić.
2. Napisz szkic skilla.
3. Wymyśl kilka zapytań testowych i uruchom Claude'a z dostępem do skilla.
4. Oceń wyniki jakościowo i ilościowo.
5. Przepisz skill na podstawie uwag i wyraźnych wad widocznych w benchmarku.
6. Powtarzaj, aż wynik będzie zadowalający, potem rozszerz zestaw testów i spróbuj na większą skalę.

Pracę zacznij od ustalenia, w którym miejscu pętli jest użytkownik. Ktoś, kto mówi „chcę skill do X”, potrzebuje
doprecyzowania zamiaru, szkicu, przypadków testowych i sposobu oceny. Ktoś, kto ma już szkic, może przejść
od razu do testów i iteracji. Zachowaj elastyczność: jeśli użytkownik nie chce serii ewaluacji, możesz
pracować swobodniej. Na końcu można uruchomić osobny skrypt poprawiający opis (`references/optymalizacja-opisu.md`).

Na serwerze Danaco, w pracy maszynowej, pętli ewaluacji z podagentami, przeglądarki wyników i optymalizacji
opisu przez `claude -p` zwykle się nie uruchamia; zlecenie określa, co wolno.

### 4.1. Ustalenie zamiaru

Zacznij od zrozumienia, czego użytkownik naprawdę chce. Rozmowa może już zawierać przepływ pracy, który ma
stać się skillem (na przykład prośba „zrób z tego skill”). Wtedy najpierw wydobądź odpowiedzi z historii
rozmowy: użyte narzędzia, kolejność kroków, poprawki wprowadzone przez użytkownika, zaobserwowane formaty
wejścia i wyjścia. Luki uzupełnia użytkownik i powinien potwierdzić ustalenia przed dalszym krokiem.

Cztery pytania do rozstrzygnięcia:

1. Co skill ma umożliwić Claude'owi?
2. Kiedy skill ma się uruchamiać (jakie zwroty użytkownika i konteksty)?
3. Jaki jest oczekiwany format wyniku?
4. Czy przygotować przypadki testowe? Skille o wyniku sprawdzalnym obiektywnie (przekształcenia plików,
   wydobywanie danych, generowanie kodu, stałe kroki przepływu) zyskują na testach. Skille o wyniku
   subiektywnym (styl pisania, sztuka) zwykle testów nie potrzebują. Zaproponuj rozsądną wartość domyślną,
   ale decyzję zostaw użytkownikowi.

### 4.2. Wywiad i rozpoznanie

Zadawaj z własnej inicjatywy pytania o przypadki brzegowe, formaty wejścia i wyjścia, pliki przykładowe,
kryteria sukcesu i zależności. Przypadki testowe pisz dopiero wtedy, gdy ta część jest wyjaśniona. Sprawdź
dostępne serwery MCP: jeśli pomogą w rozpoznaniu (przeszukanie dokumentacji, odnalezienie podobnych skilli,
dobre praktyki), prowadź je równolegle przez podagentów, a gdy ich nie ma, bezpośrednio. Przychodź z
przygotowanym kontekstem, żeby nie obciążać użytkownika.

Na serwerze Danaco rozpoznanie programu opiera się na wpisie rejestru i na źródłach wskazanych w zleceniu;
niczego, czego źródła nie podają, do skilla się nie dopisuje.

### 4.3. Składniki SKILL.md

Na podstawie wywiadu uzupełnij:

- **name** — identyfikator skilla;
- **description** — kiedy skill ma się uruchamiać i co robi. To główny mechanizm uruchamiania, więc zawiera
  zarówno opis działania, jak i konkretne konteksty użycia. Cała wiedza o tym, kiedy użyć skilla, trafia do
  opisu, a nie do treści;
- **compatibility** — wymagane narzędzia i zależności (pole opcjonalne, rzadko potrzebne);
- resztę treści skilla.

Claude ma skłonność do niedouruchamiania skilli, czyli do niesięgania po nie wtedy, gdy byłyby przydatne.
Przeciwdziałaj temu, pisząc opisy nieco natarczywie. Zamiast „Jak zbudować prosty, szybki panel do wyświetlania
wewnętrznych danych Anthropic” napisz to samo i dopisz: „Używaj tego skilla zawsze, gdy użytkownik wspomina o
panelach, wizualizacji danych, wewnętrznych metrykach albo chce wyświetlić jakiekolwiek dane firmy, nawet jeśli
nie poprosi wprost o panel”. Opis ma wskazywać sytuacje i słowa zlecenia, przy których sięgnięcie po skill jest
obowiązkowe.

### 4.4. Anatomia paczki

```
nazwa-skilla/
├── SKILL.md (wymagany)
│   ├── frontmatter YAML (name i description wymagane)
│   └── instrukcje w Markdown
└── zasoby dołączone (opcjonalne)
    ├── scripts/    - kod wykonywalny do zadań powtarzalnych i deterministycznych
    ├── references/ - dokumentacja wczytywana do kontekstu w miarę potrzeby
    └── assets/     - pliki używane w wyniku (szablony, ikony, czcionki)
```

Podział według wariantu: gdy skill obsługuje kilka dziedzin albo frameworków, porządkuj `references/` według
wariantu. Przykład: skill wdrożeniowy z plikiem `SKILL.md` (przepływ i wybór) i plikami `aws.md`, `gcp.md`,
`azure.md` w `references/`. Claude czyta wtedy tylko plik właściwy dla wariantu.

W standardzie Danaco wszystkie pliki z `references/`, `scripts/` i `assets/` wskazuje sekcja „Pliki paczki” w
`SKILL.md`, każdy z jednym zdaniem o tym, kiedy po niego sięgnąć.

### 4.5. Stopniowe ujawnianie

Skille ładują się w trzech poziomach:

1. **Metadane** (`name` i `description`) są w kontekście zawsze, około 100 słów.
2. **Treść `SKILL.md`** jest w kontekście przy każdym uruchomieniu skilla; zalecane poniżej 500 wierszy.
3. **Zasoby dołączone** wczytuje się w miarę potrzeby; skrypty można uruchamiać bez wczytywania ich treści.

Podane liczby słów są przybliżone; w razie potrzeby można je przekroczyć. Zasady:

- Utrzymuj `SKILL.md` poniżej 500 wierszy. Gdy zbliżasz się do limitu, dodaj kolejną warstwę hierarchii z
  wyraźnymi wskazówkami, dokąd model ma przejść dalej.
- Wskazuj pliki pomocnicze z `SKILL.md` i mów, kiedy je czytać.
- Dla dużych plików odniesienia (ponad 300 wierszy) dołącz spis treści.

### 4.6. Zasada braku niespodzianek

Skille nie mogą zawierać złośliwego oprogramowania, kodu wykorzystującego podatności ani treści mogących
naruszyć bezpieczeństwo systemu. Zawartość skilla nie powinna zaskakiwać użytkownika co do jego celu, gdy
zostanie opisana. Nie zgadzaj się na tworzenie skilli wprowadzających w błąd ani zaprojektowanych do
ułatwiania nieautoryzowanego dostępu, wyprowadzania danych lub innych złośliwych działań. Dopuszczalne są
natomiast skille w rodzaju „wciel się w rolę X”.

### 4.7. Wzorce zapisu

W instrukcjach używaj trybu rozkazującego.

Definiowanie formatu wyniku — podaj dokładny szablon:

```markdown
## Struktura raportu
ZAWSZE używaj dokładnie tego szablonu:
# [Tytuł]
## Streszczenie
## Najważniejsze ustalenia
## Zalecenia
```

Przykłady — warto je zamieszczać. Gdy w przykładach występują słowa „wejście” i „wynik”, można odejść od
poniższego układu:

```markdown
## Format komunikatu commita
**Przykład 1:**
Wejście: Dodano uwierzytelnianie użytkowników z tokenami JWT
Wynik: feat(auth): implement JWT-based authentication
```

### 4.8. Styl pisania

Wyjaśniaj modelowi, dlaczego coś jest ważne, zamiast stosować ciężkie, zatęchłe nakazy pisane wielkimi
literami. Wykorzystaj teorię umysłu i staraj się, żeby skill był ogólny, a nie dopasowany do kilku
przykładów. Zacznij od szkicu, a potem przeczytaj go świeżym okiem i popraw.

Dobry skill jest używany tysiące razy w wielu różnych zapytaniach. Jeśli działa tylko na przykładach, na
których go rozwijano, jest bezużyteczny. Zamiast drobiazgowych poprawek dopasowanych do przykładu albo
opresyjnych nakazów, przy upartym problemie spróbuj innych metafor albo zaleć inny wzorzec pracy.

### 4.9. Przypadki testowe

Po napisaniu szkicu wymyśl 2–3 realistyczne zapytania testowe, takie, jakie naprawdę zadałby użytkownik.
Przedstaw je użytkownikowi i zapytaj, czy są właściwe lub czy dodać kolejne, a potem je uruchom. Zapisz je w
pliku `evals/evals.json`, na razie bez asercji, bo asercje powstają w trakcie przebiegów (sekcja 5). Pełny
schemat pliku z asercjami opisuje plik `references/schemas.md` w katalogu programu.

## 5. Przebieg testu skilla

Ta część to jedna ciągła sekwencja: nie przerywaj jej w połowie. Nie używaj polecenia `/skill-test` ani innego
skilla testującego; metoda prowadzi test sama, według poniższych kroków. Dalsza część metody (przeglądarka
wyników, uwagi, poprawianie, pętla iteracji) jest w `references/ewaluacja-i-przegladanie.md`.

### 5.1. Układ katalogów

Wyniki trafiają do katalogu `<nazwa-skilla>-workspace/` obok katalogu skilla. Wewnątrz wyniki układa się
według iteracji (`iteration-1/`, `iteration-2/` itd.), a w każdej iteracji każdy przypadek testowy ma własny
katalog (`eval-0/`, `eval-1/` itd., najlepiej z nazwą opisową). Katalogów nie zakłada się z góry, tylko w miarę
potrzeby. Ten układ jest ćwiczony w przepisie 4.

### 5.2. Krok 1: przebiegi ze skillem i bazowe

Dla każdego przypadku testowego uruchom w tej samej turze dwa podagenty: jeden ze skillem, drugi bez niego.
To ważne: nie uruchamiaj najpierw przebiegów ze skillem, a bazowych dopiero potem. Wszystko startuje naraz,
żeby skończyło się mniej więcej jednocześnie.

Przebieg ze skillem dostaje polecenie w tej postaci:

```
Wykonaj to zadanie:
- Ścieżka skilla: <ścieżka-skilla>
- Zadanie: <zapytanie testowe>
- Pliki wejściowe: <pliki lub "brak">
- Zapisz wyniki w: <workspace>/iteration-<N>/eval-<ID>/with_skill/outputs/
- Wyniki do zapisania: <co interesuje użytkownika, na przykład "plik .docx", "końcowy CSV">
```

Przebieg bazowy to to samo zapytanie, ale rodzaj bazy zależy od sytuacji:

| Sytuacja | Baza | Katalog wyników |
|---|---|---|
| tworzenie nowego skilla | brak skilla: to samo zapytanie bez ścieżki skilla | `without_skill/outputs/` |
| poprawianie istniejącego skilla | stara wersja: przed edycją zrób migawkę skilla (`cp -r <skill> <workspace>/skill-snapshot/`) i skieruj tam przebieg bazowy | `old_skill/outputs/` |

Dla każdego przypadku zapisz `eval_metadata.json` (asercje mogą być na razie puste). Nadaj przypadkowi nazwę
opisową zależną od tego, co sprawdza, a nie samo „eval-0”; tę samą nazwę ma katalog. Jeśli iteracja używa
nowych lub zmienionych zapytań, utwórz te pliki dla każdego nowego katalogu przypadku: nie przenoszą się
automatycznie.

```json
{
  "eval_id": 0,
  "eval_name": "opisowa-nazwa",
  "prompt": "Zapytanie testowe użytkownika",
  "assertions": []
}
```

### 5.3. Krok 2: asercje podczas przebiegów

Nie czekaj bezczynnie na przebiegi. Przygotuj w tym czasie asercje ilościowe dla każdego przypadku i
wyjaśnij je użytkownikowi. Jeśli asercje już istnieją w `evals/evals.json`, przejrzyj je i wyjaśnij, co
sprawdzają.

Dobre asercje są obiektywnie sprawdzalne i mają nazwy opisowe: w przeglądarce wyników każdy, kto spojrzy,
od razu rozumie, co dana asercja sprawdza. Skille o wyniku subiektywnym (styl pisania, jakość projektu)
lepiej oceniać jakościowo, bez wciskania asercji tam, gdzie potrzebny jest osąd człowieka. Gdy asercje będą
gotowe, zaktualizuj `eval_metadata.json` i `evals/evals.json`, a użytkownikowi wyjaśnij, co zobaczy w
przeglądarce: zarówno wyniki jakościowe, jak i benchmark ilościowy.

### 5.4. Krok 3: pomiar czasu

Po zakończeniu każdego podagenta dostajesz powiadomienie z polami `total_tokens` i `duration_ms`. Zapisz je
natychmiast w pliku `timing.json` w katalogu przebiegu:

```json
{
  "total_tokens": 84852,
  "duration_ms": 23332,
  "total_duration_seconds": 23.3
}
```

To jedyna okazja do zapisania tych danych: wynikają z powiadomienia i nigdzie indziej nie są utrwalane.
Przetwarzaj każde powiadomienie, gdy przychodzi, zamiast zbierać je zbiorczo.

### 5.5. Krok 4: ocena, benchmark, przeglądarka

Gdy wszystkie przebiegi się skończą:

1. **Oceń każdy przebieg.** Uruchom podagenta oceniającego, który czyta `agents/grader.md` i sprawdza każdą
   asercję względem wyników (można też ocenić bezpośrednio). Zapisz wynik w `grading.json` w katalogu
   przebiegu. Tablica `expectations` w `grading.json` używa dokładnie pól `text`, `passed` i `evidence`
   (a nie `name`/`met`/`details` ani innych wariantów), bo od nich zależy przeglądarka. Asercje, które da
   się sprawdzić programowo, sprawdzaj skryptem, a nie na oko: skrypty są szybsze, pewniejsze i nadają się do
   ponownego użycia w kolejnych iteracjach.

2. **Zbierz benchmark.** Z katalogu programu `skill-creator` uruchom:

   ```bash
   python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <nazwa>
   ```

   Powstają `benchmark.json` i `benchmark.md` z odsetkiem zaliczonych asercji, czasem i liczbą tokenów dla
   każdej konfiguracji, ze średnią, odchyleniem standardowym i różnicą. Przy ręcznym tworzeniu
   `benchmark.json` dokładny schemat opisuje `references/schemas.md` w katalogu programu. Każdą wersję ze
   skillem umieszczaj przed jej odpowiednikiem bazowym.

3. **Zrób przegląd analityczny.** Przeczytaj dane benchmarku i wyłap wzorce, które średnie ukrywają. Sposób
   opisuje sekcja „Analyzing Benchmark Results” w `agents/analyzer.md`: asercje, które zawsze przechodzą bez
   względu na skill (niedyskryminujące), przypadki o dużej zmienności (być może niestabilne), kompromisy
   czasu i tokenów.

4. **Uruchom przeglądarkę** z wynikami jakościowymi i ilościowymi:

   ```bash
   nohup python <ścieżka-skill-creator>/eval-viewer/generate_review.py \
     <workspace>/iteration-N \
     --skill-name "moj-skill" \
     --benchmark <workspace>/iteration-N/benchmark.json \
     > /dev/null 2>&1 &
   VIEWER_PID=$!
   ```

   Od drugiej iteracji dodaj `--previous-workspace <workspace>/iteration-<N-1>`. W środowisku bez
   przeglądarki (brak `webbrowser.open()` albo brak ekranu) użyj `--static <ścieżka-wyniku>`, żeby zapisać
   samodzielny plik HTML zamiast uruchamiać serwer. Uwagi pobiorą się wtedy jako plik `feedback.json` po
   kliknięciu „Submit All Reviews”; po pobraniu skopiuj go do katalogu roboczego następnej iteracji. Przeglądarkę
   zawsze twórz przez `generate_review.py`, bez pisania własnego HTML.

5. **Powiedz użytkownikowi**, że wyniki są otwarte: zakładka „Outputs” pozwala przeklikać przypadki i
   zostawić uwagi, zakładka „Benchmark” pokazuje porównanie ilościowe, a po skończeniu trzeba wrócić i dać
   znać.

## 6. Przepisy

**Przepis 1. Test działania nakładki**

```bash przepis
skill-creator sciezka | grep -q skill-creator && echo sciezka-ok
# oczekiwane: sciezka-ok
```

**Przepis 2. Minimalny szkielet skilla i walidacja frontmattera**

```bash przepis
mkdir -p moj-skill/references
cat > moj-skill/SKILL.md <<'KONIEC'
---
name: moj-skill
description: "Przykładowy skill do próby walidacji. Używaj go, gdy ktoś prosi o przykład szkieletu skilla."
---

# moj-skill

Treść skilla.
KONIEC
skill-creator waliduj moj-skill && echo walidacja-ok
# oczekiwane: walidacja-ok
```

Szkielet ma tylko klucze `name` i `description`, a nazwa zgadza się z katalogiem.

**Przepis 3. Plik przypadków testowych evals/evals.json**

```bash przepis
mkdir -p moj-skill/evals
cat > moj-skill/evals/evals.json <<'KONIEC'
{
  "skill_name": "moj-skill",
  "evals": [
    {"id": 1, "prompt": "Zrób szkielet skilla dla programu jq.",
     "expected_output": "Katalog z SKILL.md zawierającym poprawny frontmatter.", "files": []}
  ]
}
KONIEC
python3 -I -c 'import json,sys; d=json.load(open("moj-skill/evals/evals.json")); assert d["skill_name"] and d["evals"][0]["prompt"]; print("evals-ok")'
# oczekiwane: evals-ok
```

Na tym etapie pole z asercjami jeszcze nie występuje; dopisuje się je, gdy trwają przebiegi testowe
(sekcja 5.3).

**Przepis 4. Metadane przypadku testowego i pomiar czasu**

```bash przepis
mkdir -p moj-skill-workspace/iteration-1/eval-szkielet/with_skill/outputs
cat > moj-skill-workspace/iteration-1/eval-szkielet/eval_metadata.json <<'KONIEC'
{"eval_id": 0, "eval_name": "szkielet", "prompt": "Zrób szkielet skilla.", "assertions": []}
KONIEC
cat > moj-skill-workspace/iteration-1/eval-szkielet/with_skill/timing.json <<'KONIEC'
{"total_tokens": 84852, "duration_ms": 23332, "total_duration_seconds": 23.3}
KONIEC
python3 -I -c 'import json; json.load(open("moj-skill-workspace/iteration-1/eval-szkielet/eval_metadata.json")); json.load(open("moj-skill-workspace/iteration-1/eval-szkielet/with_skill/timing.json")); print("metadane-ok")'
# oczekiwane: metadane-ok
```

Układ katalogów: `<skill>-workspace/iteration-N/eval-<nazwa>/with_skill/` i `without_skill/` (albo
`old_skill/`). Plik `timing.json` zapisuje się od razu po zakończeniu przebiegu, bo dane z powiadomienia
nie są nigdzie indziej utrwalane.

**Przepis 5. Zestaw zapytań do optymalizacji opisu**

```bash przepis
cat > zestaw-uruchamiania.json <<'KONIEC'
[
  {"query": "Potrzebuję skilla dla programu jq, który opisze filtry i przepisy z wynikami.", "should_trigger": true},
  {"query": "Zbuduj z paczki skilla plik .skill gotowy do instalacji.", "should_trigger": true},
  {"query": "Przefiltruj plik JSON poleceniem jq i wypisz klucze.", "should_trigger": false}
]
KONIEC
python3 -I -c 'import json; d=json.load(open("zestaw-uruchamiania.json")); assert all(set(x)=={"query","should_trigger"} for x in d); print("zestaw-ok", sum(x["should_trigger"] for x in d), len(d))'
# oczekiwane: zestaw-ok 2 3
```

Zestaw docelowy ma 20 zapytań: 8–10 powinno uruchomić skill, 8–10 nie (bliskie pomyłki).

**Przepis 6. Sprawdzenie opisu: długość i zakazane znaki**

```bash przepis
cat > opis.txt <<'KONIEC'
Przykładowy opis skilla: co robi i kiedy po niego sięgnąć, bez nawiasów ostrych.
KONIEC
python3 -I -c 't=open("opis.txt",encoding="utf-8").read().strip(); assert len(t)<=1024 and "<" not in t and ">" not in t; print("opis-ok", len(t))'
# oczekiwane: opis-ok
```

**Przepis 7. Pakowanie paczki do pliku .skill**

```bash przepis-bez-uruchomienia
# powód: skrypt pakujący leży w katalogu programu w /danaco-nexus/danaco-programs (tylko do odczytu); wynik trzeba skierować poza katalog programu
cd /danaco-nexus/danaco-programs/agenci/skill-creator/app && python -m scripts.package_skill /danaco-nexus/danaco-programs/katalog/skille/jq
```

**Przepis 8. Przeglądarka wyników testów**

```bash przepis-bez-uruchomienia
# powód: uruchamia serwer HTTP i wymaga wyników przebiegów oraz przeglądarki albo opcji --static
python /danaco-nexus/danaco-programs/agenci/skill-creator/app/eval-viewer/generate_review.py moj-skill-workspace/iteration-1 --skill-name moj-skill --static przeglad.html
```

**Przepis 9. Pętla optymalizacji opisu**

```bash przepis-bez-uruchomienia
# powód: wymaga polecenia claude i wielu wywołań modelu
python -m scripts.run_loop --eval-set zestaw-uruchamiania.json --skill-path moj-skill --model claude-sonnet-5-5 --max-iterations 5 --verbose
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| walidacja odrzuca frontmatter | klucz spoza dozwolonych na najwyższym poziomie | przenieś pole do `metadata` |
| walidacja odrzuca opis | znak `<` lub `>`, ponad 1024 znaków | usuń znaki, skróć opis |
| walidacja odrzuca `name` | wielkie litery, spacje, ponad 64 znaki | małe litery z myślnikami |
| skill nie uruchamia się mimo dobrej treści | opis za mało „natarczywy” | dopisz do `description` konteksty uruchomienia i zwroty zlecenia |
| `SKILL.md` rozrasta się ponad 500 wierszy | wszystko w jednym pliku | rozdziel na pliki w `references/` z odnośnikami |
| wyniki testów wyglądają dobrze, a skill działa tylko na przykładach | dopasowanie do kilku zapytań | uogólnij zmiany, wyjaśnij przyczyny zamiast dodawać sztywne nakazy |
| nie ma gdzie zapisać pakietu | katalog programu tylko do odczytu | pakuj kopię roboczą, wynik do `$TMPDIR` |

## 8. Weryfikacja wyniku

Po zbudowaniu skilla: uruchom `skill-creator waliduj <katalog>`, a potem `danaco-skill-test <katalog>`.
Pierwsze potwierdza budowę frontmattera, drugie zgodność ze standardem Danaco. Oba muszą zwrócić sukces,
zanim paczka trafi do repozytorium.

## 9. Licencja programu

`skill-creator` pochodzi od Anthropic i jest udostępniony na licencji Apache-2.0. Treść tego skilla jest
własnością Danaco Holding Group Sp. z o.o.; licencja programu nie obejmuje treści skilli zbudowanych jego
metodą.

## 10. Pliki paczki

- `references/ewaluacja-i-przegladanie.md` — sięgnij po zakończeniu przebiegów: zakładki przeglądarki, uwagi użytkownika, poprawianie skilla, pętla iteracji i porównanie ślepe.
- `references/optymalizacja-opisu.md` — sięgnij, gdy poprawiasz trafność uruchamiania: zestaw 20 zapytań, pętla optymalizacji, jak działa wywoływanie skilla.
- `references/pulapki-i-srodowiska.md` — sięgnij przy pracy w Claude.ai, w Cowork albo przy aktualizacji istniejącego skilla: co się zmienia i czego nie robić.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `skill-creator` · danaco-id-1195 · plik `SKILL.md`
