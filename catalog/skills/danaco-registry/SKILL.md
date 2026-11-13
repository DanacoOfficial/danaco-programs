---
name: danaco-registry
description: "danaco-registry (catalog/entry.py): jedyna dozwolona droga zapisu do rejestru katalogu programów Danaco (registry/*.json, aliases.json, categories.json, indexes.json): pokaz, ustaw, usun-pole, zastap, dodaj, usun, przenies, alias, usun-alias, dzial. Każda zmiana idzie pod blokadą catalog/.registry-lock, z kontrolą zmienianego wpisu według schematu i standardu 2 oraz zapisem atomowym, więc wielu agentów może równolegle zmieniać wpisy tego samego pliku. Skrypt paczki tworzy kopię rejestru do bezpiecznych prób. Sięgaj po ten skill przy zleceniach: zmień opis albo pole programu w rejestrze, zastąp wpis po przepisaniu opisów w standardzie 2, dodaj nowy program, usuń program, przenieś do innej dziedziny, zamień na alias, opis dziedziny, dlaczego wpis został odrzucony."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie danaco-registry (zapis wymaga prawa zapisu do katalog/, konto `danaco-official`); pozostałe serwery: nie dotyczy"
metadata:
  danaco-id: danaco-id-1240
  program: danaco-registry
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "catalog/entry.py 2026-10"
---
<!-- Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official -->
<!-- Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official -->

# danaco-registry — zapis do rejestru katalogu programów

Rejestr katalogu programów (`/danaco-nexus/danaco-programs/catalog/registry/<dziedzina>.json`) opisuje
każdy program: ścieżkę, opisy dla modelu, próbę działania, paczkę skilla, danaco-id. Czyta go serwer MCP
`danaco-programy` i Nexus. `danaco-registry` (nakładka na `catalog/entry.py`) to jedyna dozwolona droga
zmiany: plik rejestru wczytywany jest dopiero pod blokadą `catalog/.registry-lock`, zmieniany wpis
sprawdzany według `registry-schema.json` i standardu 2, a zapis jest atomowy. Edycja plików rejestru
edytorem, `sed` albo własnym skryptem gubi równoległe zapisy innych agentów i jest zakazana.

## 1. Polecenia

| Polecenie | Działanie |
|---|---|
| `pokaz <polecenie>` | wpis jako JSON (kod 1 i pusto, gdy nie ma) |
| `ustaw <polecenie> <pole> <wartość> [--json]` | jedno pole; `--json` dla list i liczb |
| `usun-pole <polecenie> <pole>` | usunięcie pola |
| `zastap <plik.json>` | cały wpis z pliku; `polecenie`, `id`, `dzial` bez zmian; `skill_opcjonalny` przeniesiony, gdy plik go nie ma |
| `dodaj <plik.json>` | nowy wpis; `id` = numer zarezerwowany `indexes.py reserve program <nazwa>` |
| `usun <polecenie>` | usunięcie wpisu; indeks dostaje stan `retired` |
| `przenies <polecenie> <dział>` | przeniesienie do `registry/<dział>.json` |
| `alias <nazwa> <alias_of> <rodzaj> [<ścieżka>]` | wpis w `aliases.json` (`alias`, `wersja`, `polecenie-pakietu`) |
| `usun-alias <nazwa>` | usunięcie aliasu |
| `dzial <dział> <opis>` | opis dziedziny w `categories.json` (450–500 znaków) |

Kody wyjścia: 0 zapisano, 1 odrzucono (powód na stderr, pliki bez zmian), 2 błędne wywołanie.

## 2. Wpis w standardzie 2

Pole `"standard": 2` włącza kontrolę: `krotki_opis` 450–500 znaków w jednym wierszu, `opis_szczegolowy`
1200–3000 w stałym układzie sekcji (`Do czego:`, `Kiedy używać:`, `Kiedy nie używać:`,
`Wywołanie (przykład):`, `Test działania:`, `Pułapki:`, `Powiązane programy:`, opcjonalnie `Aliasy:`,
na końcu `Pełna instrukcja: skill <nazwa> — …/SKILL.md`), `skill` = własna paczka, opis bez nazwy
programu na początku. Pełny opis: `/danaco-nexus/danaco-programs/catalog/skill-standard.md`, rozdziały „Opisy w rejestrze” i „Zapis do rejestru”.

## 3. Szybki start

```bash
danaco-registry pokaz jq > "$TMPDIR/jq.json"
# edycja pliku $TMPDIR/jq.json (Write albo python3), potem:
danaco-registry zastap "$TMPDIR/jq.json"
danaco-descriptions-test --polecenie jq
flock /danaco-nexus/danaco-programs/catalog/.registry-lock python3 /danaco-nexus/danaco-programs/catalog/build_index.py --sprawdz
```

Wpis zawsze buduj z bieżącego (`pokaz` tuż przed zapisem): pola, których nie zmieniasz (np.
`skill_opcjonalny`, `aliasy`, `proba_zapisu`), przechodzą bez zmian.

## 4. Nowy program

1. Program w `/danaco-nexus/danaco-programs/<dziedzina>/<program>` i polecenie w `bin/`.
2. `python3 /danaco-nexus/danaco-programs/catalog/indexes.py reserve program <nazwa> --category <kategoria>` — numer `danaco-id-NNNN`.
3. Paczka `catalog/skills/<nazwa>/` (`danaco-skill-test` = ZGODNY).
4. `danaco-registry dodaj wpis.json` od razu w standardzie 2, potem `build_index.py --sprawdz`.

## 5. Przepisy

Przepisy zapisujące pracują na kopii rejestru w katalogu przepisu (`scripts/kopia-katalogu.sh`),
nigdy na prawdziwym rejestrze.

### Przepis 1: odczyt wpisu

```bash przepis
danaco-registry pokaz rm | python3 -c 'import json,sys; w=json.load(sys.stdin); print(w["polecenie"], w["dzial"], w.get("standard"))'
# oczekiwane: rm devops
```

### Przepis 2: zapis pola w kopii rejestru

```bash przepis
bash $SKILL_DIR/scripts/kopia-katalogu.sh kat
PY=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python3
"$PY" kat/entry.py ustaw rm zweryfikowano 2026-10-10
"$PY" kat/entry.py pokaz rm | grep zweryfikowano
# oczekiwane: rm: zweryfikowano zapisane
# oczekiwane: "zweryfikowano": "2026-10-10"
```

### Przepis 3: odrzucenie niezgodnego wpisu

```bash przepis
bash $SKILL_DIR/scripts/kopia-katalogu.sh kat > /dev/null
PY=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python3
"$PY" kat/entry.py ustaw rm krotki_opis "za krótki" 2>&1 || echo "kod=$?"
# oczekiwane: odrzucono
# oczekiwane: kod=1
```

### Przepis 4: brak wpisu i błędne wywołanie

```bash przepis
danaco-registry pokaz program-ktorego-nie-ma || echo "kod=$?"
danaco-registry nieznane-polecenie > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
# oczekiwane: kod=2
```

### Przepis 5: kontrola całego rejestru

```bash przepis
# limit: 300
flock /danaco-nexus/danaco-programs/catalog/.registry-lock python3 /danaco-nexus/danaco-programs/catalog/build_index.py --sprawdz > indeks.txt 2>&1; echo "kod=$?"
# oczekiwane: kod=
```

## 6. Pułapki

1. Nie edytuj `registry/*.json` niczym poza `danaco-registry` — równoległy zapis innego agenta zginie.
2. `zastap` nie zmienia `polecenie`, `id` ani `dzial`; dziedzinę zmienia tylko `przenies`.
3. Wpis odrzucony zostawia pliki bez zmian; powód (np. `za krotkie (444 < 450 znakow)`) jest na stderr.
4. `danaco-skill-test` wymaga, by pole `skill` wskazywało paczkę — przy nowej paczce najpierw
   `ustaw <polecenie> skill <nazwa>`, potem test paczki, na końcu pełny wpis.
5. Hak trybu pracy właściciela (`/edit-off`) może zablokować zapis przy pracy masowej — nie obchodź go;
   przygotuj plik wpisu i ponów zapis po odblokowaniu.

## 7. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/kopia-katalogu.sh](scripts/kopia-katalogu.sh) | gdy chcesz bezpiecznie wypróbować zapis albo odrzucenie wpisu na kopii rejestru |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-registry` · danaco-id-1240 · plik `SKILL.md`
