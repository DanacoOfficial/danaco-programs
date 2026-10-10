---
name: czkawka-cli
description: "Znajduje duplikaty plików po zawartości, podobne obrazy i filmy, puste katalogi i pliki, największe pliki, martwe dowiązania i pliki o złym rozszerzeniu (czkawka_cli 10.0.0). Używaj zawsze, gdy trzeba posprzątać archiwum, dysk albo materiały klienta przed migracją, policzyć miejsce do odzyskania, wskazać kopie tych samych zdjęć lub dokumentów, znaleźć puste katalogi albo zepsute symlinki, także gdy użytkownik mówi tylko „porządki w plikach” albo „co tu zajmuje miejsce”. Wyniki zapisuje wyłącznie do pliku, a usuwanie prowadź planem przez rm (kosz), nigdy opcją -D."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0262
  program: czkawka_cli
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "10.0.0"
---

# czkawka_cli

Wiersz poleceń programu Czkawka (Rust). Jedno polecenie z podpoleceniami: `dup` (identyczne pliki),
`image` i `video` (podobne wizualnie), `music` (te same tagi), `empty-folders`, `empty-files`, `big`,
`temp`, `symlinks` (martwe dowiązania), `broken` (uszkodzone pliki), `ext` (rozszerzenie niezgodne
z treścią).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `czkawka_cli` → `/danaco-nexus/danaco-programs/bin/czkawka_cli` |
| wersja | czkawka 10.0.0 |
| kody wyjścia | 0 nic nie znaleziono; **11 coś znaleziono**; 2 błąd argumentów; z `-W` zawsze 0 przy sukcesie |
| wydajność | `dup -m 1` na 50 005 plikach (16 GB) w 0,24 s; `image` na tym samym drzewie 267 s na 8 wątkach |

Kiedy co innego: same największe pliki albo pliki starsze niż data — `find` lub `du`; porównanie
dwóch katalogów plik po pliku — `diff -r` albo `rsync -n`; tagi i porządek biblioteki muzyki — `beet`;
poczta z archiwum Outlooka — `readpst`.

## Trzy zasady, bez których wyniki giną

1. **Wynik nie trafia na ekran.** Bez `-f wynik.txt`, `-p wynik.json` (JSON czytelny) albo
   `-C wynik.json` (JSON zwarty) program kończy się bez śladu. Zawsze podawaj plik wyniku.
2. **Kod 11 oznacza sukces z trafieniami.** Skrypt z `set -e` przerwie się na pierwszym
   znalezionym duplikacie; dodaj `-W` albo sprawdzaj kod jawnie (`[ $? -eq 11 ]`).
3. **Kilka katalogów to powtórzone `-d`** (`-d A -d B`). Zapis `-d A B` kończy się
   `unexpected argument`, kod 2.

Domyślny próg `dup` pomija pliki mniejsze niż 8192 B — drobne duplikaty (konfiguracje, teksty)
znajdziesz dopiero z `-m 1`.

## Przepisy

### Duplikaty do pliku tekstowego i kod 11

```bash przepis
mkdir -p d/a d/b
head -c 20000 /dev/urandom > d/a/x.bin && cp d/a/x.bin d/b/kopia.bin
czkawka_cli dup -d d -f wynik.txt || echo "kod=$?"
grep -c '^"' wynik.txt
# oczekiwane: kod=11
# oczekiwane: 2
```

Bez `-m 1` dwa identyczne pliki po 5 B nie trafiłyby do raportu.

### Plan usunięcia z JSON (niczego nie kasuje)

```bash przepis
mkdir -p d/archiwum d/robocze
echo "umowa v1" > d/archiwum/umowa.txt && cp d/archiwum/umowa.txt d/robocze/umowa-kopia.txt
head -c 9000 /dev/urandom > d/robocze/foto.jpg && cp d/robocze/foto.jpg d/archiwum/foto.jpg
czkawka_cli dup -d d -m 1 -p dup.json -W
python3 "$SKILL_DIR/scripts/plan_usuniecia.py" dup.json --zachowaj-w "$PWD/d/archiwum" > plan.sh
grep -c '^rm -- ' plan.sh
grep ZACHOWAJ plan.csv | grep -c archiwum
# oczekiwane: 2
# oczekiwane: 2
```

`scripts/plan_usuniecia.py` w każdej grupie zostawia egzemplarz z pierwszego katalogu
`--zachowaj-w`, potem najstarszy, potem o najkrótszej ścieżce; grupy z różnymi skrótami pomija.
Pisze `plan.sh` (`rm --`, czyli kosz `/danaco-nexus/danaco-trash`) i `plan.csv` do akceptacji.
Po akceptacji: `sh plan.sh`, potem ponowny `dup` — powinien dać kod 0.

### Katalog wzorcowy: kopie poza nim

```bash przepis
mkdir -p d/oryginal d/kopie
head -c 15000 /dev/urandom > d/oryginal/raport.pdf && cp d/oryginal/raport.pdf "d/kopie/raport(1).pdf"
czkawka_cli dup -d "$PWD/d" -r "$PWD/d/oryginal" -f ref.txt -W
grep -A1 'Reference file' ref.txt | tail -1
# oczekiwane: kopie/raport(1).pdf
```

Pliki z `-r` nigdy nie są kandydatami do usunięcia — używaj, gdy wiadomo, która wersja obowiązuje.

### Puste katalogi, puste pliki, martwe dowiązania, największe pliki

```bash przepis
mkdir -p d/pusty d/pliki
: > d/pliki/zero.txt
head -c 30000 /dev/urandom > d/pliki/duzy.bin
ln -s /nie/ma d/martwy
czkawka_cli empty-folders -d d -f puste.txt -W
czkawka_cli empty-files -d d -f zero.txt -W
czkawka_cli symlinks -d d -f linki.txt -W
czkawka_cli big -d d -n 1 -f duze.txt -W
tail -1 puste.txt; tail -1 zero.txt; cat linki.txt | tail -1; tail -1 duze.txt
# oczekiwane: d/pusty
# oczekiwane: zero.txt"
# oczekiwane: Non Existent File
# oczekiwane: duzy.bin"
```

### Błąd składni wielu katalogów

```bash przepis
mkdir -p a b
czkawka_cli dup -d a b -f w.txt 2> blad.txt || echo "kod=$?"
head -1 blad.txt
czkawka_cli dup -d a -d b -f w.txt && echo "kod=$?"
# oczekiwane: unexpected argument 'b'
# oczekiwane: kod=2
# oczekiwane: kod=0
```

## Decyzje: co wolno usunąć

- `dup` (identyczne bajty, ten sam skrót) — można objąć automatycznym planem po akceptacji listy.
- `image` i `video` (podobieństwo percepcyjne) — **tylko przegląd przez człowieka**: miniatura,
  kadr i wersja po retuszu to dla klienta różne pliki. Zachowuj największą rozdzielczość i oryginał
  z EXIF. Ciężkie obliczeniowo: uruchamiaj z `nice -n 19 ionice -c3` i `-T 4`.
- Ta sama nazwa i inna treść to nie duplikat — nie porządkuj po nazwach.
- **Nie używaj `-D` (`AEN`, `AEO`, `ON`, `OO`, `HARD`, `SOFT`)** na danych klienta: program kasuje
  pliki bezpośrednio, z pominięciem kosza. `HARD` zamienia kopie na twarde dowiązania, więc edycja
  jednego pliku zmienia wszystkie. Do podglądu skutków `-D` służy `--dry-run`.

## Łańcuch porządkowania archiwum klienta

1. Stan wyjściowy: `du -sh KATALOG`, `find KATALOG -type f | wc -l`.
2. Raporty z `-W`: `dup -m 1 -p dup.json`, `empty-folders -f`, `empty-files -f`, `big -n 50 -f`,
   `symlinks -f`, `broken -f`.
3. `scripts/plan_usuniecia.py` → `plan.csv` z sumą odzyskanego miejsca do akceptacji.
4. Po akceptacji `sh plan.sh`, ponowny `dup` (kod 0), stan końcowy i raport przed/po.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak jakiegokolwiek wyniku | brak `-f`, `-p` albo `-C` | zawsze podaj plik wyniku |
| skrypt przerywa się „bez błędu” | kod 11 przy trafieniach i `set -e` | `-W` |
| małe duplikaty pominięte | domyślne `-m 8192` | `-m 1` |
| `unexpected argument` | `-d A B` | `-d A -d B` |
| pliki znikają bez kosza | `-D` | plan `plan.sh` przez `rm` |

## Pliki paczki

- `scripts/plan_usuniecia.py` — sięgaj po niego, gdy z raportu `dup -p` ma powstać lista do
  akceptacji i skrypt usunięcia przez kosz.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `czkawka-cli` · danaco-id-0262 · plik `SKILL.md`
