# Standard skilli i opisów katalogu programów Danaco

Wiążący wzór dla każdego skilla w `katalog/skille/` i dla opisów w rejestrze. Kontrolę wykonują
programy `danaco-skill-test` (skille) i `danaco-opisy-test` (opisy). Skill albo opis, który nie
przechodzi testu, nie trafia do gałęzi `main` repozytorium `DanacoGroup/danaco-programs`.

Metoda budowy skilla: `skill-creator` (polecenie `skill-creator sciezka` wskazuje jego `SKILL.md`).
Ten standard dodaje do niej wymagania Danaco: nagłówek z indeksem, stopkę licencyjną, minimalną
objętość i sprawdzalne przepisy.

## 1. Jeden zasób — jeden skill

- Każdy program z rejestru i każda maszyna wirtualna ma **własną paczkę skilla**:
  `katalog/skille/<nazwa-skilla>/`.
- `<nazwa-skilla>` powstaje z polecenia: małe litery, każdy ciąg znaków spoza `a-z0-9` → `-`,
  `+` → `plus`, bez myślnika na początku i końcu (`pg_dump` → `pg-dump`, `MP4Box` → `mp4box`,
  `hfuzz-g++` → `hfuzz-gplusplus`). Maszyny: `maszyna-windows`, `maszyna-linux`, `maszyna-android`.
- Programy bardzo podobne (rodzina) mogą mieć tę samą treść, ale każdy dostaje osobną paczkę
  dopasowaną do siebie: własna nazwa, własny `danaco-id`, przepisy na własnym poleceniu.

## 2. Pliki paczki

| Plik | Wymagany | Treść |
|---|---|---|
| `SKILL.md` | tak | główna instrukcja według skill-creator |
| `references/<temat>.md` | gdy temat wymaga | rozszerzenia: pełne opcje, scenariusze, rozwiązywanie problemów |
| `scripts/<nazwa>` | opcjonalnie | skrypty pomocnicze używane w przepisach |
| `assets/<nazwa>` | opcjonalnie | szablony i małe pliki wzorcowe (do 1 MB każdy) |

- **Każdy plik `.md` paczki ma co najmniej 20 000 znaków** (znaków, nie bajtów; licząc nagłówek
  i stopkę). Treść merytoryczna, bez wypełniaczy i powtórzeń dla objętości.
- Każdy plik `.md` w `references/` jest wskazany odnośnikiem w `SKILL.md`.
- Bez katalogów `proby/`, plików wynikowych prób, `__pycache__`, kopii (`*.bak`, `*-old`).
- Jeden `SKILL.md` na paczkę, tylko w jej katalogu głównym.

## 3. Nagłówek

### 3.1. `SKILL.md` — frontmatter skill-creator

```yaml
---
name: ffmpeg
description: "Jednowierszowy opis 300–1024 znaków: co program robi i kiedy OBOWIĄZKOWO po niego sięgnąć (sytuacje, słowa zlecenia). Bez znaków < i >."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program ffmpeg: LGPL-2.1-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-wideo, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0412
  program: ffmpeg
  dziedzina: wideo
  plik: SKILL.md
  wersja-skilla: 1.0.0
  wersja-programu: "7.1"
  aktualizacja: 2026-10-07
  autor: Danaco Group
---
```

- Dozwolone klucze najwyższego poziomu: `name`, `description`, `license`, `compatibility`,
  `metadata`, `allowed-tools` (skill-creator). Pola własne Danaco tylko w `metadata`.
- `description` w jednym wierszu, w cudzysłowie (czytnik MCP czyta frontmatter wierszami).
- `name` = nazwa katalogu paczki. `metadata.danaco-id` = numer zasobu z `katalog/indeksy.json`.
- Maszyny wirtualne mają dodatkowo w `metadata`: `strefa`, `system`, `opis_maszyny` i, jeśli maszyna
  ma własne polecenie, `nakladka` (czyta je `zbuduj_indeks.py`).

### 3.2. `references/*.md` — ten sam indeks

```yaml
---
skill: ffmpeg
danaco-id: danaco-id-0412
program: ffmpeg
plik: references/filtry.md
temat: "Filtry wideo i audio: graf filtrów, skalowanie, nakładki, normalizacja"
wersja-skilla: 1.0.0
aktualizacja: 2026-10-07
---
```

### 3.3. Skrypty i pozostałe pliki tekstowe

Komentarz na początku pliku (po wierszu `#!`, jeśli jest) z tymi samymi polami: `skill`,
`danaco-id`, `program`, `plik`, `wersja-skilla`, `aktualizacja`.

## 4. Stopka

Ostatnie wiersze każdego pliku `.md`:

```markdown
---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-0412 · plik `SKILL.md` · wersja 1.0.0
```

Skrypty: te same dwa wiersze jako komentarz na końcu pliku. Licencja samego programu jest w polu
`license` nagłówka i w sekcji „Licencja programu” w `SKILL.md`.

## 5. Przepisy sprawdzalne

Przepis to blok kodu, który `danaco-skill-test` naprawdę uruchamia:

````markdown
```bash przepis
ffmpeg -hide_banner -f lavfi -i testsrc=duration=2:size=320x240:rate=25 -c:v libx264 wynik.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 wynik.mp4
# oczekiwane: 2.0
```
````

- Uruchamiany w pustym katalogu tymczasowym (`$TMPDIR`), bez dostępu do plików spoza niego poza
  programami serwera; zmienna `SKILL_DIR` wskazuje katalog paczki (`assets/`, `scripts/`).
- Dane wejściowe przepis tworzy sam (generator, heredoc, plik z `assets/`).
- Kod wyjścia całego bloku musi być 0. Wiersz `# oczekiwane: <tekst>` wymaga, żeby `<tekst>`
  wystąpił w wyjściu bloku (można podać kilka).
- Limit czasu 180 s; wiersz `# limit: <sekundy>` podnosi go najwyżej do 900 s.
- Zakazane w przepisie uruchamianym: `sudo`, `systemctl`, `git push`, zapis do `/etc`, `/usr`,
  `/danaco/programy`, usuwanie poza katalogiem przepisu, uruchamianie maszyn wirtualnych.

Polecenie, którego nie da się sprawdzić na serwerze (wymaga GPU, konta zewnętrznego, uruchomionej
maszyny, zmiany systemu), oznacza się i uzasadnia:

````markdown
```bash przepis-bez-uruchomienia
# powód: wymaga tokenu klienta CEIDG_TOKEN
api-pl ceidg --nip 5250001009
```
````

Wymagania na paczkę: **co najmniej 5 przepisów uruchamianych, wszystkie przechodzą**, co najmniej
połowa z nich ma wiersz `# oczekiwane:` z konkretnym wynikiem, a przepisy uruchamiane stanowią co
najmniej połowę wszystkich przepisów. Bloki `bash` bez znacznika są
ilustracją i nie są uruchamiane, ale ich opcje (`--opcja`) muszą istnieć w pomocy programu.

## 6. Treść

- Język polski z polskimi znakami; nazwy poleceń, opcji, plików i kod w oryginale.
- Bez emoji, bez wymyślonych nazw, bez tekstu zastępczego (`TODO`, `lorem`, `…reszta`),
  bez liczenia aplikacji platformy („trzy aplikacje”).
- Wszystkie wersje, ścieżki i wyniki sprawdzone na serwerze, nie przepisane z pamięci.
- `SKILL.md` ma nagłówek pierwszego stopnia z nazwą programu i co najmniej 10 razy wymienia
  polecenie programu (w treści i przepisach).

## 7. Opisy w rejestrze (serwery MCP dziedzin)

| Pole | Gdzie | Długość | Treść |
|---|---|---|---|
| opis dziedziny | `katalog/dzialy.json` | 360–450 znaków | do czego służą programy dziedziny, kiedy obowiązkowo ich użyć, polecenie: „wywołaj lista i dociągnij pełny wykaz” |
| `opis_wykaz` | wpis programu w rejestrze | 160–200 znaków | co program robi i do czego go użyć; jedno, dwa zdania |
| `opis_pelny` | wpis programu w rejestrze | 360–450 znaków | pełny opis: zastosowania, wejście i wyjście, ograniczenia, kiedy inny program |

Wszystkie w jednym wierszu, po polsku, bez emoji i bez nazwy programu jako pierwszego słowa.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Standard skilli katalogu programów · wersja 1.0.0
