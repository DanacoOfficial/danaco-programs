---
name: danaco-rejestr
description: "danaco-rejestr (katalog/wpis.py): jedyna dozwolona droga zapisu do rejestru katalogu programów Danaco (rejestr/*.json, aliasy.json, dzialy.json, indeksy.json): pokaz, ustaw, usun-pole, zastap, dodaj, usun, przenies, alias, usun-alias, dzial. Każda zmiana idzie pod blokadą katalog/.blokada-rejestru, z kontrolą zmienianego wpisu według schematu i standardu 2 oraz zapisem atomowym, więc wielu agentów może równolegle zmieniać wpisy tego samego pliku. Skrypt paczki tworzy kopię rejestru do bezpiecznych prób. Sięgaj po ten skill przy zleceniach: zmień opis albo pole programu w rejestrze, zastąp wpis po przepisaniu opisów w standardzie 2, dodaj nowy program, usuń program, przenieś do innej dziedziny, zamień na alias, opis dziedziny, dlaczego wpis został odrzucony."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie danaco-rejestr (zapis wymaga prawa zapisu do katalog/, konta admin i agent); pozostałe serwery: nie dotyczy"
metadata:
  danaco-id: danaco-id-1240
  program: danaco-rejestr
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "katalog/wpis.py 2026-10"
---

# danaco-rejestr — zapis do rejestru katalogu programów

Rejestr katalogu programów (`/danaco-nexus/danaco-programs/katalog/rejestr/<dziedzina>.json`) opisuje
każdy program: ścieżkę, opisy dla modelu, próbę działania, paczkę skilla, danaco-id. Czyta go serwer MCP
`danaco-programy` i Nexus. `danaco-rejestr` (nakładka na `katalog/wpis.py`) to jedyna dozwolona droga
zmiany: plik rejestru wczytywany jest dopiero pod blokadą `katalog/.blokada-rejestru`, zmieniany wpis
sprawdzany według `schemat-rejestru.json` i standardu 2, a zapis jest atomowy. Edycja plików rejestru
edytorem, `sed` albo własnym skryptem gubi równoległe zapisy innych agentów i jest zakazana.

## 1. Polecenia

| Polecenie | Działanie |
|---|---|
| `pokaz <polecenie>` | wpis jako JSON (kod 1 i pusto, gdy nie ma) |
| `ustaw <polecenie> <pole> <wartość> [--json]` | jedno pole; `--json` dla list i liczb |
| `usun-pole <polecenie> <pole>` | usunięcie pola |
| `zastap <plik.json>` | cały wpis z pliku; `polecenie`, `id`, `dzial` bez zmian; `skill_opcjonalny` przeniesiony, gdy plik go nie ma |
| `dodaj <plik.json>` | nowy wpis; `id` = numer zarezerwowany `indeksy.py zarezerwuj` |
| `usun <polecenie>` | usunięcie wpisu; indeks dostaje stan „wycofany” |
| `przenies <polecenie> <dział>` | przeniesienie do `rejestr/<dział>.json` |
| `alias <nazwa> <alias_of> <rodzaj> [<ścieżka>]` | wpis w `aliasy.json` (`alias`, `wersja`, `polecenie-pakietu`) |
| `usun-alias <nazwa>` | usunięcie aliasu |
| `dzial <dział> <opis>` | opis dziedziny w `dzialy.json` (450–500 znaków) |

Kody wyjścia: 0 zapisano, 1 odrzucono (powód na stderr, pliki bez zmian), 2 błędne wywołanie.

## 2. Wpis w standardzie 2

Pole `"standard": 2` włącza kontrolę: `krotki_opis` 450–500 znaków w jednym wierszu, `opis_szczegolowy`
1200–3000 w stałym układzie sekcji (`Do czego:`, `Kiedy używać:`, `Kiedy nie używać:`,
`Wywołanie (przykład):`, `Test działania:`, `Pułapki:`, `Powiązane programy:`, opcjonalnie `Aliasy:`,
na końcu `Pełna instrukcja: skill <nazwa> — …/SKILL.md`), `skill` = własna paczka, opis bez nazwy
programu na początku. Pełny opis: `/danaco-nexus/danaco-programs/katalog/standard-skilli.md`, rozdz. 7–8.

## 3. Szybki start

```bash
danaco-rejestr pokaz jq > "$TMPDIR/jq.json"
# edycja pliku $TMPDIR/jq.json (Write albo python3), potem:
danaco-rejestr zastap "$TMPDIR/jq.json"
danaco-opisy-test --polecenie jq
flock /danaco-nexus/danaco-programs/katalog/.blokada-rejestru python3 /danaco-nexus/danaco-programs/katalog/zbuduj_indeks.py --sprawdz
```

Wpis zawsze buduj z bieżącego (`pokaz` tuż przed zapisem): pola, których nie zmieniasz (np.
`skill_opcjonalny`, `aliasy`, `proba_zapisu`), przechodzą bez zmian.

## 4. Nowy program

1. Program w `/danaco-nexus/danaco-programs/<dziedzina>/<program>` i polecenie w `bin/`.
2. `python3 /danaco-nexus/danaco-programs/katalog/indeksy.py zarezerwuj …` — numer `danaco-id-NNNN`.
3. Paczka `katalog/skille/<nazwa>/` (`danaco-skill-test` = ZGODNY).
4. `danaco-rejestr dodaj wpis.json` od razu w standardzie 2, potem `zbuduj_indeks.py --sprawdz`.

## 5. Przepisy

Przepisy zapisujące pracują na kopii rejestru w katalogu przepisu (`scripts/kopia-katalogu.sh`),
nigdy na prawdziwym rejestrze.

### Przepis 1: odczyt wpisu

```bash przepis
danaco-rejestr pokaz rm | python3 -c 'import json,sys; w=json.load(sys.stdin); print(w["polecenie"], w["dzial"], w.get("standard"))'
# oczekiwane: rm devops
```

### Przepis 2: zapis pola w kopii rejestru

```bash przepis
bash $SKILL_DIR/scripts/kopia-katalogu.sh kat
PY=/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python3
"$PY" kat/wpis.py ustaw rm zweryfikowano 2026-10-10
"$PY" kat/wpis.py pokaz rm | grep zweryfikowano
# oczekiwane: rm: zweryfikowano zapisane
# oczekiwane: "zweryfikowano": "2026-10-10"
```

### Przepis 3: odrzucenie niezgodnego wpisu

```bash przepis
bash $SKILL_DIR/scripts/kopia-katalogu.sh kat > /dev/null
PY=/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python3
"$PY" kat/wpis.py ustaw rm krotki_opis "za krótki" 2>&1 || echo "kod=$?"
# oczekiwane: odrzucono
# oczekiwane: kod=1
```

### Przepis 4: brak wpisu i błędne wywołanie

```bash przepis
danaco-rejestr pokaz program-ktorego-nie-ma || echo "kod=$?"
danaco-rejestr nieznane-polecenie > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
# oczekiwane: kod=2
```

### Przepis 5: kontrola całego rejestru

```bash przepis
# limit: 300
flock /danaco-nexus/danaco-programs/katalog/.blokada-rejestru python3 /danaco-nexus/danaco-programs/katalog/zbuduj_indeks.py --sprawdz > indeks.txt 2>&1; echo "kod=$?"
# oczekiwane: kod=
```

## 6. Pułapki

1. Nie edytuj `rejestr/*.json` niczym poza `danaco-rejestr` — równoległy zapis innego agenta zginie.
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
Skill `danaco-rejestr` · danaco-id-1240 · plik `SKILL.md`
