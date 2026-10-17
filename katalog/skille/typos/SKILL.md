---
name: typos
description: "Wykrywa i poprawia literówki angielskie w kodzie źródłowym, identyfikatorach camelCase i snake_case, komentarzach, nazwach plików i dokumentacji (typos-cli 1.50.0, wbudowany słownik par błąd → poprawka, mało fałszywych alarmów); --diff pokazuje poprawki, -w je nanosi, formaty brief, json, sarif, wyjątki w _typos.toml. Używaj zawsze przed commitem i przy przeglądzie PR, przy porządkowaniu repozytorium i jako kontroli pisowni w CI, gdy tekst lub nazwy są po angielsku. Polskiego tekstu nie sprawdza — do tego hunspell, languagetool, copy-sprawdz."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/typos), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0904
  program: typos
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.50.0"
---

# typos — literówki w kodzie i tekście angielskim

Skaner literówek w Rust z wbudowanym słownikiem wyselekcjonowanych par „błąd → poprawka”
(`recieve` → `receive`, `lenght` → `length`). Rozbija identyfikatory `camelCase` i `snake_case` na
słowa, sprawdza też nazwy plików, pomija pliki binarne, `.git` i wpisy z `.gitignore`. Statyczne
binarium, offline, tysiące plików w ułamku sekundy, niczego nie zapisuje poza poprawkami z `-w`.

## Kiedy sięgać, a kiedy po inny program

- Przed commitem i przy przeglądzie PR — cały katalog albo tylko zmienione pliki.
- Audyt starego repozytorium (zestawienie per plik) i hurtowa poprawka po przejrzeniu `--diff`.
- Kontrola pisowni w CI (`--format silent` albo `sarif`).
- Polszczyzna: ortografia — `hunspell -d pl_PL`, gramatyka i interpunkcja — `languagetool`,
  redakcja — `copy-sprawdz`. typos nie zna polskiego i milczy na „zwaraca warotść”.
- Styl i terminologia dokumentacji — `vale`; struktura Markdown — `markdownlint-cli2`.

## Sposób użycia

Bez argumentów sprawdza katalog bieżący. `--format brief` daje jedną linię na literówkę
(`plik:wiersz:kolumna: error: \`błąd\` should be \`poprawka\``).

```bash przepis
mkdir -p src
printf 'def recieve_data(lenght):\n    totalAmountRecieved = 0\n    # seperate the values\n' > src/r.py
typos --format brief . || echo "kod=$?"
# oczekiwane: ./src/r.py:1:5: error: `recieve` should be `receive`
# oczekiwane: `Recieved` should be `Received`
# oczekiwane: `seperate` should be `separate`
# oczekiwane: kod=2
```

Kody wyjścia: 0 — czysto, **2 — znaleziono literówki** (normalny wynik kontroli), 64 — błąd użycia
(zła ścieżka: `argument … is not found`, zła flaga). `--diff` i `-w` kończą się kodem 0 nawet przy
literówkach — nie nadają się na kontrolę.

### Podgląd i poprawka

`--diff` pokazuje poprawki bez zmiany pliku; `-w` (`--write-changes`) je nanosi w miejscu, bez kopii
zapasowej, także w identyfikatorach — nazwa funkcji zmieni się w definicji, ale nie u wywołujących
w plikach, których nie sprawdzano. Zawsze najpierw `--diff`, po `-w` — `git diff`.

```bash przepis
printf 'This documentaion describes teh proccess.\nFunkcja zwaraca warotść.\n' > o.md
typos --diff o.md
typos -w o.md && cat o.md
# oczekiwane: +This documentation describes the process.
# oczekiwane: Funkcja zwaraca warotść.
```

Polskie zdanie zostało nietknięte — typos nie „poprawia” słów, których nie zna.

### Wyniki maszynowe i stdin

`--format json` — obiekt na linię z polami `path`, `line_num`, `byte_offset`, `typo`, `corrections`
(lista; bywa kilka propozycji — pokaż wszystkie). `--format sarif` — SARIF 2.1.0 z propozycjami
poprawek dla code scanning. `--format silent` — tylko kod wyjścia. `-` sprawdza stdin.

```bash przepis
printf 'x = recieve\n' > a.py
typos --format json a.py > wynik.json || true
python3 -c "import json; d=[json.loads(l) for l in open('wynik.json')]; print([(x['typo'], x['corrections']) for x in d])"
echo "recieve teh" | typos --format silent - || echo "stdin kod=$?"
# oczekiwane: [('recieve', ['receive'])]
# oczekiwane: stdin kod=2
```

Tylko pliki ze zmiany (hak przed commitem):
`git diff --cached --name-only --diff-filter=ACMR | typos --file-list - --force-exclude`.

### Wyjątki w `_typos.toml`

Plik `_typos.toml` (także `typos.toml`, `.typos.toml`, `[tool.typos]` w `pyproject.toml`) szukany od
katalogu bieżącego w górę. Wyciszaj najwęższym narzędziem: `[default.extend-words]` — słowo po
rozbiciu identyfikatora, `[default.extend-identifiers]` — cały identyfikator, `extend-ignore-re` —
wzorzec tekstu (tokeny, skróty), `[files] extend-exclude` — ścieżki. Wzór w `assets/typos.toml`.

```bash przepis
mkdir -p src docs
printf 'ND = 3\ntotalAmountRecieved = 0\nlenght = 1\n' > src/r.py
printf 'teh\n' > docs/o.md
printf '[default.extend-words]\nND = "ND"\n[default.extend-identifiers]\ntotalAmountRecieved = "totalAmountRecieved"\n[files]\nextend-exclude = ["docs/"]\n' > _typos.toml
typos --format brief . || true
typos --format brief docs/o.md || echo "jawna ścieżka kod=$?"
typos --force-exclude docs/o.md && echo "z --force-exclude: pominięty"
# oczekiwane: `lenght` should be `length`
# oczekiwane: jawna ścieżka kod=2
# oczekiwane: z --force-exclude: pominięty
```

Plik podany jawnie w wywołaniu jest sprawdzany mimo `extend-exclude` — w hakach i skryptach
z listą plików dodawaj `--force-exclude`. `typos --dump-config -` pokazuje scaloną konfigurację,
`--files .` — które pliki zostaną sprawdzone, `--isolated` — pracę bez plików konfiguracji.

## Pułapki

- Kod 2 typos to wynik kontroli, a kod 2 `danaco-quality-check` to błąd użycia — łącząc je w CI, sprawdzaj, który
  program zwrócił kod.
- `ND` → `AND`, nazwy własne i skróty dają fałszywe alarmy — wyjątek w `_typos.toml`, nie flaga przy
  każdym uruchomieniu.
- Pliki z `.gitignore` (np. `dist/`) są pomijane — przed publikacją katalogu wynikowego `--no-ignore`.
- `--locale` zna tylko odmiany angielskiego (`en-us`, `en-gb`: `organisation`); polskiego nie ma.
- Próby rób w `$TMPDIR`; `~` jest zamknięty do zapisu (typos nic w nim nie zapisuje).

## Pliki paczki

- `references/integracje.md` — czytaj, gdy wpinasz typos w hak lefthook lub pre-commit, krok CI
  z SARIF, sprawdzasz tylko zmiany względem gałęzi albo robisz audyt literówek per plik.
- `assets/typos.toml` — wzorcowy `_typos.toml` z typowymi wykluczeniami (pliki blokad, kod
  zminifikowany, długie skróty i tokeny); skopiuj do korzenia repozytorium.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typos` · danaco-id-0904 · plik `SKILL.md`
