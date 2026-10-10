---
name: torchfrtrace
description: "torchfrtrace z PyTorch 2.14 (środowisko wiedza) analizuje zrzuty Flight Recordera z każdego procesu zadania rozproszonego i wskazuje pierwszą operację zbiorczą (all_reduce, broadcast, barrier), której nie wywołały wszystkie procesy, z numerem sekwencji, brakującymi procesami, rozmiarami tensorów i linią w skrypcie. Paczka ma skrypt naprawiający zrzuty z backendu gloo (bez niego narzędzie kończy się KeyError) i skrypt próbny zadania z celową niezgodnością. Sięgaj po ten skill przy zleceniach: trening rozproszony wisi bez błędu, torchrun albo accelerate w kilku procesach się zatrzymał, który proces nie doszedł do all_reduce, analiza śladów flight recorder. Pomiar wątków i wsadów modeli na CPU to torchrun i onnxruntime_test, profil czasu py-spy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (backend gloo na CPU); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0050
  program: torchfrtrace
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "torch 2.14.0"
---

# torchfrtrace — dlaczego zadanie rozproszone wisi

Zadanie w kilku procesach (`torchrun`, `accelerate` z `ACCELERATE_USE_CPU=true`) wisi bez wyjątku,
gdy jeden proces wywołał operację zbiorczą, a inny nie. Flight Recorder w każdym procesie pamięta
ostatnie operacje; `torchfrtrace` porównuje zrzuty i wskazuje pierwszą rozbieżność.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/torchfrtrace` (skrypt pakietu torch w środowisku `kod/python/srodowiska/wiedza`) |
| wersja | torch 2.14.0+cpu, format zrzutu 2.10 |
| backend | tylko `gloo` (brak GPU i NCCL) — zrzut wywołuje sam skrypt (`_dump_fr_trace`) |
| znana usterka | zrzut z gloo ma grupę o pustej nazwie → `KeyError` w `torchfrtrace`; naprawa: `scripts/uzupelnij-pg-config.py` |
| `tabulate` | brak — ostrzeżenie, tabele w prostszym układzie |

## Kiedy torchfrtrace, a kiedy inny program

| Zadanie | Program |
|---|---|
| zawieszone zadanie rozproszone, niezgodne operacje zbiorcze | `torchfrtrace` |
| uruchomienie wielu procesów, podział wsadu | `torchrun`, `accelerate` |
| pomiar opóźnienia modelu ONNX | `onnxruntime_test` |
| gdzie proces Pythona traci czas | `py-spy` |

## Przepisy

### Zrzut zgodnego zadania i analiza bez zgłoszeń

```bash przepis
# limit: 200
TORCH_FR_BUFFER_SIZE=2000 OMP_NUM_THREADS=1 torchrun --standalone --nproc-per-node 2 "$SKILL_DIR/scripts/proba-zrzutu.py" > zadanie.log 2>&1
python-wiedza "$SKILL_DIR/scripts/uzupelnij-pg-config.py" "[0, 1]" slady/slad_0 slady/slad_1
torchfrtrace slady -p slad_ > raport.txt 2>&1
grep -c 'Not all ranks' raport.txt || true
# oczekiwane: wpisów 3
# oczekiwane: 0
```

### Niezgodność: jeden proces wywołał dodatkowe all_reduce

```bash przepis
# limit: 200
TORCH_FR_BUFFER_SIZE=2000 OMP_NUM_THREADS=1 torchrun --standalone --nproc-per-node 2 "$SKILL_DIR/scripts/proba-zrzutu.py" --niezgodnosc > zadanie.log 2>&1
python-wiedza "$SKILL_DIR/scripts/uzupelnij-pg-config.py" "[0, 1]" slady/slad_0 slady/slad_1 > /dev/null
torchfrtrace slady -p slad_ > raport.txt 2>&1
grep -E 'Not all ranks|missing ranks|proba-zrzutu.py' raport.txt
# oczekiwane: Not all ranks joining collective, sequence number: 4
# oczekiwane: missing ranks: {1}
# oczekiwane: proba-zrzutu.py
```

Raport wskazuje operację numer 4 w grupie `trening`, brakujący proces 1 i linię w skrypcie, która
ją wywołała tylko w procesie 0.

### Zrzut bez naprawy kończy się błędem

```bash przepis
# limit: 200
TORCH_FR_BUFFER_SIZE=2000 OMP_NUM_THREADS=1 torchrun --standalone --nproc-per-node 2 "$SKILL_DIR/scripts/proba-zrzutu.py" > zadanie.log 2>&1
torchfrtrace slady -p slad_ > surowe.txt 2>&1 || echo "kod=$?"
grep -o 'KeyError' surowe.txt | head -n 1
# oczekiwane: kod=1
# oczekiwane: KeyError
```

Jak wpiąć zrzut do własnego skryptu (zrzut po przekroczeniu czasu `barrier`) i jak czytać raport:
`references/zrzuty-w-zadaniu.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `KeyError: ('0', 0)` także z `-j` | zrzut gloo z pustą nazwą grupy | `scripts/uzupelnij-pg-config.py` |
| `no files loaded … with prefix` | zły przedrostek albo pusty katalog | `-p` zgodny z nazwami plików bez numeru procesu |
| `Unable to automatically determine the common prefix` | brak `-p` | podaj `-p slad_` |
| analiza wymaga wszystkich procesów | brak zrzutu jednego procesu | `--allow-incomplete-ranks` |
| brak zrzutu po zawieszeniu | gloo nie zrzuca sam | zrzut w `except` po `barrier(timeout=…)` |
| pusty bufor | `TORCH_FR_BUFFER_SIZE` nieustawione | zmienna przed startem procesów |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/zrzuty-w-zadaniu.md` | zbieranie zrzutów w prawdziwym zadaniu, zmienne, czytanie raportu, opcje |
| `scripts/uzupelnij-pg-config.py` | zawsze przed `torchfrtrace` na zrzutach z backendu gloo |
| `scripts/proba-zrzutu.py` | wzorzec zrzutu w skrypcie i próba narzędzia (z `--niezgodnosc` celowo rozbieżna) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `torchfrtrace` · danaco-id-0050 · plik `SKILL.md`
