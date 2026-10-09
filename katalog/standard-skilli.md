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

Skill jest zestawem plików. `SKILL.md` to rdzeń i mapa, szczegóły leżą w plikach tematycznych,
które agent czyta dopiero wtedy, gdy zadanie ich wymaga.

| Plik | Wymagany | Treść |
|---|---|---|
| `SKILL.md` | tak | rdzeń według skill-creator, do 500 wierszy: do czego i kiedy, ścieżki, najważniejsze opcje, przepisy sprawdzalne, najczęstsze pułapki, weryfikacja, licencja, sekcja „Pliki paczki” |
| `references/<temat>.md` | tak, co najmniej jeden plik | jeden temat na plik: pełne opcje, scenariusze pracy, pułapki, wydajność, integracje |
| `scripts/<nazwa>` | tak, gdy paczka używa skryptów | skrypty używane w przepisach i w treści |
| `assets/<nazwa>` | opcjonalnie | szablony, pliki wzorcowe i obrazy przykładowe (do 1 MB każdy) |

- **Cała paczka ma co najmniej 20 000 znaków** w plikach `.md` razem (znaków, nie bajtów; licząc
  nagłówki i stopki). Treść merytoryczna, bez wypełniaczy, bez powtórzeń dla objętości i bez tej
  samej treści w dwóch plikach paczki.
- `SKILL.md` ma co najmniej 6000 znaków i najwyżej 500 wierszy. Plik `references/` ma co najmniej
  3000 znaków; krótszy temat zostaje w `SKILL.md` albo łączy się z pokrewnym.
- Każdy plik `.md` w `references/` zaczyna się akapitem „Kiedy czytać ten plik”, a dłuższy niż 300
  wierszy ma na początku spis treści.
- Każdy plik z `references/`, `scripts/` i `assets/` jest wskazany odnośnikiem w sekcji „Pliki
  paczki” w `SKILL.md`, z jednym zdaniem, kiedy po niego sięgnąć.
- Skrypt to kod uruchamiany przez agenta albo przepis, który ma więcej niż 15 wierszy albo występuje
  w paczce więcej niż raz. Taki kod leży w `scripts/` i treść oraz przepisy wywołują go przez
  `$SKILL_DIR/scripts/<nazwa>`, zamiast wklejać go w bloku kodu. Krótkie fragmenty do jednorazowego
  użycia (do 15 wierszy) mogą zostać w treści albo w heredocu przepisu.
- Liczba plików wynika z programu: program prosty — `SKILL.md` i 1–2 pliki `references/`; program
  duży — zwykle 5–12 plików.
- Paczka jest samowystarczalna: nie odwołuje się do plików w katalogach innych skilli.
- Bez katalogów `proby/` i `examples/`, plików wynikowych prób, `__pycache__`, kopii (`*.bak`, `*-old`).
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
  wersja-programu: "7.1"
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
---
```

### 3.3. Skrypty i pozostałe pliki tekstowe

Komentarz na początku pliku (po wierszu `#!`, jeśli jest) z tymi samymi polami: `skill`,
`danaco-id`, `program`, `plik`.

## 4. Stopka

Ostatnie wiersze każdego pliku `.md`:

```markdown
---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-0412 · plik `SKILL.md`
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
  `/danaco-nexus/danaco-programs`, usuwanie poza katalogiem przepisu, uruchamianie maszyn wirtualnych.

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
ilustracją i nie są uruchamiane; opcję (`--opcja`), której nie ma w pomocy programu, test zgłasza
jako ostrzeżenie do sprawdzenia.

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
Standard skilli katalogu programów
