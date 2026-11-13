---
name: danaco-descriptions-test
description: "danaco-descriptions-test: kontrola opisów katalogu programów Danaco według standardu 2 (catalog/skill-standard.md, rozdziały „Trzy poziomy informacji dla modelu” i „Opisy w rejestrze”): opisy dziedzin w categories.json (450–500 znaków, kiedy obowiązkowo użyć programów, polecenie narzędzia lista), short_description wpisów (450–500 znaków, jeden wiersz, polski, nie zaczyna się nazwą programu) i detailed_description (1200–3000 znaków, stały układ sekcji, wskazanie własnej paczki skilla). --dzial i --polecenie zawężają, --komplet wymaga przepisania wszystkich wybranych wpisów, --json daje raport maszynowy. Sięgaj po ten skill przy zleceniach: sprawdź opisy programów, czy dziedzina jest w całości przepisana, dlaczego wpis jest niezgodny, kontrola po danaco-registry zastap."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie danaco-descriptions-test (tylko odczyt); pozostałe serwery: nie dotyczy"
metadata:
  danaco-id: danaco-id-1197
  program: danaco-descriptions-test
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "agenci/narzedzia-danaco 2026-10"
---

# danaco-descriptions-test — kontrola opisów w rejestrze

Model czyta katalog programów na trzech poziomach: opis dziedziny (`categories.json`, narzędzie `dzialy`),
`short_description` programu (narzędzie `lista`) i `detailed_description` z paczką skilla (narzędzie `opis`).
`danaco-descriptions-test` sprawdza dwa pierwsze poziomy i opis szczegółowy wprost w plikach rejestru, bez
budowania indeksu. Niczego nie zmienia.

## 1. Co sprawdza

| Tekst | Wymaganie |
|---|---|
| opis dziedziny | 450–500 znaków, jeden wiersz, polski, mówi, kiedy obowiązkowo użyć programów dziedziny, poleca narzędzie `lista` |
| `short_description` | 450–500 znaków, jeden wiersz, bez spacji na brzegach, polskie litery, nie zaczyna się nazwą programu, bez emoji i tekstu zastępczego |
| `detailed_description` | 1200–3000 znaków, sekcje od początku wiersza w kolejności: `Do czego:`, `Kiedy używać:`, `Kiedy nie używać:`, (`Wejście i wyjście:`), `Wywołanie (przykład):`, `Test działania:`, `Pułapki:`, `Powiązane programy:`, (`Aliasy:`), `Pełna instrukcja: skill <nazwa> — …/SKILL.md` |
| `skill` | własna paczka programu |
| zapisy o prawach | w każdym wybranym wpisie (także bez standardu 2) i w opisie dziedziny: żadnych zapisów z rozdziału „Zapisy licencyjne” standardu; wyjątki i wzorce: `/danaco-nexus/danaco-programs/agents/narzedzia-danaco/licencje_kontrola.py` |

Wpisy bez `"standard": 2` są w okresie przejściowym pomijane; z `--komplet` stają się błędem.

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `--dzial D[,D]` | tylko wskazane dziedziny (opis dziedziny i jej wpisy) |
| `--polecenie P [P ...]` | tylko wskazane programy (bez opisu dziedziny) |
| `--komplet` | każdy wybrany wpis musi mieć standard 2 |
| `--katalog K` | inny katalog z `registry/` i `categories.json` (np. kopia robocza) |
| `--json` | raport `zgodne`, `dziedziny`, `wpisy_standard_2`, `wpisy_przejsciowe`, `bledy` |

Kod wyjścia: 0 — ZGODNE, 1 — NIEZGODNE.

## 3. Szybki start

```bash
danaco-descriptions-test --polecenie jq
danaco-descriptions-test --dzial diagnostyka --komplet
danaco-descriptions-test --dzial kod --json | jq '.bledy[:5]'
```

## 4. Przepisy

### Przepis 1: pomoc

```bash przepis
danaco-descriptions-test --help
# oczekiwane: --komplet
# oczekiwane: --polecenie
```

### Przepis 2: dwa wpisy przepisane

```bash przepis
danaco-descriptions-test --polecenie rm danaco-descriptions-test
# oczekiwane: wpisy w standardzie 2: 2
# oczekiwane: ZGODNE
```

### Przepis 3: raport JSON

```bash przepis
danaco-descriptions-test --polecenie rm --json > raport.json
python3 -c 'import json; r=json.load(open("raport.json")); print("zgodne", r["zgodne"], "bledy", len(r["bledy"]))'
# oczekiwane: zgodne True bledy 0
```

### Przepis 4: zepsuty opis w kopii rejestru

```bash przepis
python3 $SKILL_DIR/scripts/psuj-opis.py kat rm
danaco-descriptions-test --katalog "$PWD/kat" --polecenie rm || echo "kod=$?"
# oczekiwane: NIEZGODNE
# oczekiwane: zaczyna się nazwą programu
# oczekiwane: kod=1
```

### Przepis 5: zapis o prawach programu we wpisie kopii rejestru

```bash przepis
python3 $SKILL_DIR/scripts/psuj-opis.py kat rm --adnotacja
danaco-descriptions-test --katalog "$PWD/kat" --polecenie rm || echo "kod=$?"
# oczekiwane: zakazany zapis „License”
# oczekiwane: kod=1
```

## 5. Pułapki

1. `--polecenie` nie sprawdza opisu dziedziny; do kontroli dziedziny w całości używaj `--dzial … --komplet`.
2. Długość liczona jest w znakach Unicode (polskie litery to jeden znak), po usunięciu niczego — spacja
   na początku lub końcu jest osobnym błędem.
3. Opis nie może zaczynać się nazwą programu („cut wycina…”) — zacznij od czynności („Wycina…”).
4. Sekcja spoza listy (np. „Odpowiednik na danaco-kvm-gra2:”) narusza układ — przenieś treść do
   `Pułapki` albo `Powiązane programy`.
5. Test czyta pliki bez blokady rejestru; przy równoległych zapisach powtórz go po zakończeniu zapisów.

## 6. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/psuj-opis.py](scripts/psuj-opis.py) | gdy chcesz bez ruszania rejestru zobaczyć, jak test reaguje na niezgodny `short_description` albo zakazany zapis w `do_czego` (`--adnotacja`, kopia robocza) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-descriptions-test` · danaco-id-1197 · plik `SKILL.md`
