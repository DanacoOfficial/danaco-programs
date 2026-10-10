---
name: diffenator2
description: "Porównuje dwie wersje tego samego kroju pisma (diffenator2 0.5.0, Google Fonts): zmienione tabele (glyf, hmtx, cmap, OS/2, hhea, name), glify narysowane inaczej, słowa wyglądające inaczej po kształtowaniu i kerningu — raport HTML plus podsumowanie w terminalu skryptem paczki z kodem wyjścia do automatycznej bramki. Używaj zawsze, gdy pada: co się zmieniło w nowej wersji kroju, sprawdź poprawki fontu przed wydaniem, czy kompilacja zmieniła wygląd, regresja kroju marki, porównaj dwa buildy fontu, także gdy użytkownik nie wymienia diffenator2. Kontrola jakości jednego pliku: fontspector; wgląd w tabele: fonttools ttx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0545
  program: diffenator2
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.5.0"
---

# diffenator2 — co się zmieniło między wersjami kroju

Narzędzie zespołu Google Fonts do kontroli regresji: bierze kroje „przed” i „po”, dopasowuje style
(Regular do Regular), porównuje tabele OpenType i renderuje glify oraz tysiące słów testowych obu
wersji, pokazując te, które zmieniły kształt lub odstępy. Dzięki temu poprawka jednej litery nie
przemyca niezamierzonej zmiany metryk, kerningu czy mapy znaków.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `diffenator2` (środowisko `grafika/kroje-python`, wspólne z `nanoemoji` i `pyftfeatfreeze`) |
| tryby | `diffenator2 diff` (dwie wersje), `diffenator2 proof` (karta próbna jednej wersji) |
| wynik | katalog `-o`: `<styl>-diffenator.html`, `diffenator2-report.html`, kopie `old-*.ttf`, `new-*.ttf` |
| czas | z `--no-words` 8–15 s na styl; ze słowami ok. 65–80 s (594 760 par kerningu, 4798 słów) |
| uboczne pliki | `build.ninja`, `.ninja_log` w **bieżącym** katalogu — uruchamiaj w katalogu roboczym |

## Kiedy diffenator2, a kiedy inny program

| Zadanie | Program |
|---|---|
| różnice dwóch buildów tego samego stylu przed wydaniem | **diffenator2 diff** |
| czy krój spełnia wymagania (metadane, polskie znaki, kontury) | `fontspector` |
| podgląd jednej tabeli, ręczna analiza | `fonttools ttx -t TABELA -o -` |
| próbka wizualna kilku krojów obok siebie | `hb-view` |
| kompilacja kroju ze źródeł | `fontc`, `fontmake` (python-druk) |

## Opcje

| Opcja | Działanie |
|---|---|
| `-fb PLIK…`, `-fa PLIK…` | kroje przed i po (może być kilka stylów) |
| `-o KATALOG` | katalog raportu |
| `--no-diffbrowsers` | **obowiązkowo** — inaczej próbuje uruchomić przeglądarki |
| `--no-words` | bez słów testowych: tylko tabele i glify, kilka razy szybciej |
| `--no-tables` | bez tabel |
| `--filter-styles Regular` | tylko wybrane style (krój zmienny ma wiele instancji) |
| `--user-wordlist plik.txt` | własne słowa (np. nazwa marki, polskie wyrazy) |
| `--threshold N` | próg zmienionych pikseli dla uznania słowa za zmienione |

## Przepisy

Przepisy budują drugą wersję kroju same: `pyftfeatfreeze` (inne „0” w `cmap`) albo `fonttools
varLib.instancer` (grubszy rysunek).

### 1. Zmiana mapy znaków po zamrożeniu cechy

```bash przepis
# limit: 300
mkdir -p przed po
cp /danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/ibmplexserif/IBMPlexSerif-Regular.ttf przed/Kroj-Regular.ttf
pyftfeatfreeze -f zero przed/Kroj-Regular.ttf po/Kroj-Regular.ttf
diffenator2 diff -fb przed/Kroj-Regular.ttf -fa po/Kroj-Regular.ttf -o raport --no-diffbrowsers --no-words > d2.log 2>&1
"$SKILL_DIR/scripts/podsumuj-raport.py" raport || echo "kod=$?"
# oczekiwane: tabela cmap: 0x0030
# oczekiwane: wizualnie Modified encoded Glyphs: 1 pozycji
# oczekiwane: kod=1
```

Raport pokazuje dokładnie to, co zrobiono: znak U+0030 wskazuje teraz glif `zero.alt01`. Inne tabele
poza `head` (data, suma kontrolna) się nie zmieniły.

### 2. Identyczne kroje: bramka przechodzi

```bash przepis
# limit: 300
mkdir -p przed po
cp /danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/ibmplexserif/IBMPlexSerif-Regular.ttf przed/Kroj-Regular.ttf
cp przed/Kroj-Regular.ttf po/Kroj-Regular.ttf
diffenator2 diff -fb przed/Kroj-Regular.ttf -fa po/Kroj-Regular.ttf -o raport --no-diffbrowsers --no-words > d2.log 2>&1
"$SKILL_DIR/scripts/podsumuj-raport.py" raport && echo "bez zmian"
# oczekiwane: razem pozycji wizualnych: 0
# oczekiwane: bez zmian
```

Skrypt kończy się kodem 0, gdy nie ma pozycji wizualnych, 1 — gdy są, 2 — gdy w katalogu nie ma
raportu. Tak wpinasz porównanie w skrypt wydania kroju.

### 3. Zmiana grubości: glify, metryki i słowa

```bash przepis
# limit: 600
K=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
mkdir -p a b
fonttools varLib.instancer "$K" wght=400 -o a/SG-Regular.ttf > /dev/null 2>&1
fonttools varLib.instancer "$K" wght=430 -o b/SG-Regular.ttf > /dev/null 2>&1
diffenator2 diff -fb a/SG-Regular.ttf -fa b/SG-Regular.ttf -o raport --no-diffbrowsers > d2.log 2>&1
"$SKILL_DIR/scripts/podsumuj-raport.py" raport | grep -E 'glyf|hmtx|Latin words' || true
# oczekiwane: tabela glyf: glyphs: There are 789 changes, check manually!
# oczekiwane: tabela hmtx: metrics:
# oczekiwane: wizualnie Misshapen Latin words:
```

Przy setkach zmian diffenator2 nie wylicza ich w JSON („check manually”), ale sekcje wizualne mają
wszystkie pozycje z odsetkiem zmienionych pikseli — otwórz `raport/*-diffenator.html` i obejrzyj
pozycje z największym odsetkiem.

## Jak ocenić raport przed wydaniem

- `glyf`/`gvar` zmienione, choć projekt miał się nie zmienić (np. sama rekompilacja, zmiana narzędzia)
  — wyjaśnij przed wydaniem; refaktoryzacja bez zmian wizualnych daje tylko `head` i ewentualnie
  strukturę komponentów, bez sekcji „Misshapen”.
- `hmtx`, `hhea`, `OS/2` (szerokości, metryki pionowe) — u klienta zmieni się łamanie tekstu
  i interlinia w gotowych dokumentach; zgłoś to jako zmianę niezgodną wstecz.
- `cmap` — znaki dodane lub usunięte; sprawdź, czy nie zniknęła któraś z 18 polskich liter.
- „Misshapen words” niepuste — obejrzyj każde słowo; kerning i ligatury psują się właśnie tu.

## Pułapki

- Style muszą się zgadzać: Regular kontra Light kończy się `ValueError: Matcher was not able to detect
  any matching styles`. Nazwa pliku nie ma znaczenia, liczy się styl w tabeli `name`.
- Paski postępu zalewają stderr — przekieruj wyjście do pliku i czytaj raport skryptem.
- `diffenator2 --version` nie istnieje (błąd argumentów); wersja z pakietu: 0.5.0.
- Raport HTML ma ponad 1 MB przy dużych zmianach — nie wklejaj go do kontekstu, używaj skryptu.

## Pliki paczki

- `scripts/podsumuj-raport.py` — zmienione tabele i liczba pozycji w sekcjach wizualnych z kodem
  wyjścia 0/1/2; sięgnij po każdym `diffenator2 diff` i przy wpinaniu porównania w skrypt wydania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `diffenator2` · danaco-id-0545 · plik `SKILL.md`
