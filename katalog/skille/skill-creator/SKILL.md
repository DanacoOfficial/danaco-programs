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
`/danaco/programy/agenci/skill-creator/app/`.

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
skill-creator waliduj /danaco/programy/katalog/skille/jq   # walidacja frontmattera paczki
```

- `skill-creator sciezka` wypisuje katalog programu; służy też jako test działania.
- `skill-creator waliduj <katalog-skilla>` sprawdza frontmatter skilla.
- Pakowanie paczki do pliku `.skill` robi skrypt programu: `python -m scripts.package_skill <katalog-skilla>`,
  uruchamiany z katalogu programu (`/danaco/programy/agenci/skill-creator/app`).
- Zapisu w katalogu programu nie robisz: `/danaco/programy` jest tylko do odczytu. Katalog roboczy i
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
`plik` i `wersja-programu`. Opis tych wymagań: `references/tworzenie-skilla.md`.

## 4. Przebieg budowy skilla w skrócie

1. Ustal zamiar: co skill ma umożliwić, kiedy ma się uruchamiać (jakie zwroty i konteksty), jaki jest
   oczekiwany wynik, czy potrzebne są przypadki testowe.
2. Przepytaj o przypadki brzegowe, formaty wejścia i wyjścia, pliki przykładowe, kryteria sukcesu i
   zależności. Dopiero potem pisz przypadki testowe.
3. Napisz `SKILL.md`: `name`, `description` (główny mechanizm uruchamiania), ewentualnie `compatibility` i
   treść. Wszystko o tym, kiedy użyć skilla, trafia do `description`, nie do treści.
4. Wymyśl 2–3 realistyczne zapytania testowe i zapisz je w `evals/evals.json`.
5. Uruchom wersję ze skillem i wersję bazową, oceń wyniki, popraw skill i powtórz.
6. Na końcu zoptymalizuj opis i spakuj paczkę.

Metoda opisuje też pętlę ewaluacji z podagentami, przeglądarkę wyników `eval-viewer/generate_review.py` i
skrypt optymalizacji opisu przez `claude -p`. Na serwerze Danaco, w pracy maszynowej, tych elementów zwykle
się nie uruchamia; ich opis jest w `references/ewaluacja-i-przegladanie.md` i `references/optymalizacja-opisu.md`.

## 5. Przepisy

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
    {
      "id": 1,
      "prompt": "Zrób szkielet skilla dla programu jq.",
      "expected_output": "Katalog z SKILL.md zawierającym poprawny frontmatter.",
      "files": []
    }
  ]
}
KONIEC
python3 -I -c 'import json,sys; d=json.load(open("moj-skill/evals/evals.json")); assert d["skill_name"] and d["evals"][0]["prompt"]; print("evals-ok")'
# oczekiwane: evals-ok
```

Na tym etapie pole z asercjami jeszcze nie występuje; dopisuje się je, gdy trwają przebiegi testowe
(`references/ewaluacja-i-przegladanie.md`).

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
# powód: skrypt pakujący leży w katalogu programu w /danaco/programy (tylko do odczytu); wynik trzeba skierować poza katalog programu
cd /danaco/programy/agenci/skill-creator/app && python -m scripts.package_skill /danaco/programy/katalog/skille/jq
```

**Przepis 8. Przeglądarka wyników testów**

```bash przepis-bez-uruchomienia
# powód: uruchamia serwer HTTP i wymaga wyników przebiegów oraz przeglądarki albo opcji --static
python /danaco/programy/agenci/skill-creator/app/eval-viewer/generate_review.py moj-skill-workspace/iteration-1 --skill-name moj-skill --static przeglad.html
```

**Przepis 9. Pętla optymalizacji opisu**

```bash przepis-bez-uruchomienia
# powód: wymaga polecenia claude i wielu wywołań modelu
python -m scripts.run_loop --eval-set zestaw-uruchamiania.json --skill-path moj-skill --model claude-sonnet-5-5 --max-iterations 5 --verbose
```

## 6. Najczęstsze pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| walidacja odrzuca frontmatter | klucz spoza dozwolonych na najwyższym poziomie | przenieś pole do `metadata` |
| walidacja odrzuca opis | znak `<` lub `>`, ponad 1024 znaków | usuń znaki, skróć opis |
| walidacja odrzuca `name` | wielkie litery, spacje, ponad 64 znaki | małe litery z myślnikami |
| skill nie uruchamia się mimo dobrej treści | opis za mało „natarczywy” | dopisz do `description` konteksty uruchomienia i zwroty zlecenia |
| `SKILL.md` rozrasta się ponad 500 wierszy | wszystko w jednym pliku | rozdziel na pliki w `references/` z odnośnikami |
| wyniki testów wyglądają dobrze, a skill działa tylko na przykładach | dopasowanie do kilku zapytań | uogólnij zmiany, wyjaśnij przyczyny zamiast dodawać sztywne nakazy |
| nie ma gdzie zapisać pakietu | katalog programu tylko do odczytu | pakuj kopię roboczą, wynik do `$TMPDIR` |

## 7. Weryfikacja wyniku

Po zbudowaniu skilla: uruchom `skill-creator waliduj <katalog>`, a potem `danaco-skill-test <katalog>`.
Pierwsze potwierdza budowę frontmattera, drugie zgodność ze standardem Danaco. Oba muszą zwrócić sukces,
zanim paczka trafi do repozytorium.

## 8. Licencja programu

`skill-creator` pochodzi od Anthropic i jest udostępniony na licencji Apache-2.0. Treść tego skilla jest
własnością Danaco Holding Group Sp. z o.o.; licencja programu nie obejmuje treści skilli zbudowanych jego
metodą.

## 9. Pliki paczki

- `references/tworzenie-skilla.md` — sięgnij przy pisaniu `SKILL.md`: anatomia paczki, stopniowe ujawnianie, opis jako mechanizm uruchamiania, styl i wzorce zapisu.
- `references/ewaluacja-i-przegladanie.md` — sięgnij, gdy testujesz skill: przebiegi z skillem i bazowe, asercje, ocena, benchmark, przeglądarka wyników i zbieranie uwag.
- `references/optymalizacja-opisu.md` — sięgnij, gdy poprawiasz trafność uruchamiania: zestaw 20 zapytań, pętla optymalizacji, jak działa wywoływanie skilla.
- `references/pulapki-i-srodowiska.md` — sięgnij przy pracy w Claude.ai, w Cowork albo przy aktualizacji istniejącego skilla: co się zmienia i czego nie robić.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `skill-creator` · danaco-id-1195 · plik `SKILL.md`
