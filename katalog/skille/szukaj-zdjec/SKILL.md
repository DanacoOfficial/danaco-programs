---
name: szukaj-zdjec
description: "Wyszukuje i pobiera zdjęcia na wolnych licencjach z Openverse (Flickr i inne serwisy) i Wikimedia Commons bez klucza, a z kluczem także z Pexels i Unsplash; zwraca ujednolicony JSON z licencją, adresem licencji, autorem, wymiarami i gotowym tekstem uznania autorstwa (pole uznanie), a przy pobieraniu zapisuje .json obok każdego pliku (klient API Danaco). Używaj zawsze, gdy potrzebne jest zdjęcie z udokumentowaną licencją CC do artykułu, posta lub strony, zdjęcie konkretnego polskiego miejsca (Wikimedia), duży oryginał do druku albo zdjęcie z podpisem autora, także gdy użytkownik nie wymienia programu. Pierwszy wybór offline do hero i tła: zdjecia-szukaj; ludzie, biznes, wektory i filmy: pixabay; dzieła dawne: muzea-cc0, europeana; dźwięk i NASA: stock-szukaj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga sieci (api.openverse.org, commons.wikimedia.org); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0614
  program: szukaj-zdjec
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.0 (klient API Danaco)"
---

# szukaj-zdjec — zdjęcia CC z Openverse i Wikimedia Commons

`szukaj-zdjec` (`/danaco-nexus/danaco-programs/grafika/zrodla-zdjec/program/szukaj_zdjec.py`) pyta
wybrane źródła, ujednolica odpowiedzi i wypisuje listę JSON. Z `--pobierz` zapisuje pliki
`<źródło>-NN.jpg` i obok `<plik>.json` z tymi samymi polami — to trwały dowód licencji z dnia
pobrania. Wyszukiwanie trwa około 1 s.

## Który program do czego

| Potrzeba | Pierwszy wybór | Dlaczego ten |
|---|---|---|
| zdjęcie na stronę (hero, tło, wpis): krajobraz, miasto, jedzenie; bez sieci, natychmiast | `zdjecia-szukaj` | lokalny indeks 25 000 zdjęć Unsplash Lite, plik 1920 px bez sieci, licencja Unsplash |
| **zdjęcie z licencją CC i gotowym podpisem, temat polski (miejsca), oryginał do druku** | **`szukaj-zdjec`** | Openverse i Wikimedia Commons, pole `uznanie`, `--duze`, pobieranie z `.json` |
| współczesne zdjęcie stockowe z ludźmi i biznesem, ilustracja, wektor, film | `pixabay` | wektory i filmy MP4; licencja bez obowiązku podpisu |
| dźwięk i efekt CC, materiał NASA, muzyka Jamendo | `stock-szukaj` | jedyny z audio i NASA; JSON z adresami |
| dzieło sztuki, ornament, plakat, grafika dawna z pewnym CC0 | `muzea-cc0` | Met, AIC, Smithsonian; tylko CC0 |
| dzieło z europejskich zbiorów: Rijksmuseum, polskie biblioteki cyfrowe, archiwalne widokówki | `europeana` | filtry kraju i instytucji |
| pozycja archive.org: film archiwalny, nagranie, skan książki | `ia` | pliki źródłowe pozycji z metadanymi licencji |

Wikimedia Commons to jedyne miejsce w tej rodzinie z dobrym pokryciem polskich miejsc (Wawel,
Kołobrzeg, Sopot) w oryginałach 4000–10 000 px — ale prawie zawsze z CC BY lub BY-SA, więc podpis
jest obowiązkowy. Zdjęcie bez obowiązku podpisu szybciej da `zdjecia-szukaj` albo `pixabay`.

## Opcje

```
szukaj-zdjec ZAPYTANIE [-z ŹRÓDŁA] [-n N] [--komercyjne] [--orientacja pozioma|pionowa|kwadrat] [--duze] [--pobierz KATALOG]
```

| Opcja | Znaczenie i uwagi |
|---|---|
| `-z` | lista `openverse,wikimedia,pexels,unsplash` albo `wszystkie`; domyślnie `openverse,wikimedia` |
| `-n` | wyników **z każdego źródła** (domyślnie 10); Openverse bez tokenu przyjmuje najwyżej 20 |
| `--komercyjne` | Openverse: `license_type=commercial`; Wikimedia: odrzuca licencje z NC. ND i SA zostają |
| `--orientacja` | Openverse, Pexels, Unsplash; **Wikimedia ignoruje** |
| `--duze` | Openverse i Pexels; Wikimedia ignoruje (i tak daje duże pliki) |
| `--pobierz KATALOG` | zapis obrazów i `.json`; ścieżki plików na stderr, JSON z polem `plik` na stdout |

Pola wyniku: `zrodlo`, `tytul`, `autor`, `licencja`, `url_licencji`, `url_obrazu`, `url_strony`,
`url_podgladu` (Wikimedia, do 3840 px), `szerokosc`, `wysokosc`, `uznanie`. Klucze Pexels
i Unsplash (`PEXELS_API_KEY`, `UNSPLASH_ACCESS_KEY`, warianty `_FILE` albo `/etc/danaco/klucze/pexels`,
`/etc/danaco/klucze/unsplash`) — na serwerze ich nie ma.

## Przepisy

Przepisy pytają Openverse i Wikimedia (sieć). Pobieranie ogranicza się do Openverse, bo plik
z Wikimedia ma kilka megabajtów i pobiera się kilkanaście sekund.

### 1. Gotowy podpis przy każdym wyniku

```bash przepis
szukaj-zdjec "coffee cup" -z openverse --komercyjne -n 3 > kawa.json
grep -c '"uznanie"' kawa.json | sed 's/^/z podpisem: /'
{ grep -c '"licencja": "CC BY-NC' kawa.json || true; } | sed 's/^/z NC: /'
# oczekiwane: z podpisem: 3
# oczekiwane: z NC: 0
```

### 2. Pobranie z plikiem licencji

```bash przepis
szukaj-zdjec "lighthouse" -z openverse --komercyjne -n 1 --pobierz zdjecia > wynik.json 2> pliki.txt
ls zdjecia | sed 's/^openverse-01\.[a-z]*$/obraz/; s/^openverse-01\.[a-z]*\.json$/metadane/' | sort | tr '\n' ' '; echo
grep -c '"plik"' wynik.json | sed 's/^/pole plik: /'
# oczekiwane: metadane obraz
# oczekiwane: pole plik: 1
```

### 3. Orientacja działa tylko w Openverse

```bash przepis
szukaj-zdjec "lighthouse" -z openverse --orientacja pionowa -n 5 > pion.json
paste <(grep -o '"szerokosc": [0-9]*' pion.json | grep -o '[0-9]*$') <(grep -o '"wysokosc": [0-9]*' pion.json | grep -o '[0-9]*$') \
  | awk '$2 > $1 { n++ } END { print "pionowych: " n " z " NR }'
# oczekiwane: pionowych: 5 z 5
```

Ta sama opcja z `-z wikimedia` zwróciła same zdjęcia poziome — przy Wikimedia filtruj wymiary sam
(pola `szerokosc` i `wysokosc`).

### 4. Polskie miejsce w dużym oryginale (Wikimedia)

```bash przepis
szukaj-zdjec "Wawel" -z wikimedia -n 3 > wawel.json
grep -o '"szerokosc": [0-9]*' wawel.json | grep -o '[0-9]*$' | awk '$1 >= 3000 { n++ } END { print (n > 0) ? "oryginał ≥ 3000 px: jest" : "brak" }'
grep -o '"licencja": "[^"]*"' wawel.json | head -1 | grep -o 'CC BY[^"]*\|CC0\|Public domain'
# oczekiwane: oryginał ≥ 3000 px: jest
# oczekiwane: CC
```

`--pobierz` z Wikimedia zapisuje `url_podgladu` (do 3840 px), a mniejszy oryginał — w całości
(8,7 MB, 19 s dla jednego zdjęcia). Pełny oryginał większy niż 3840 px ściągnij z `url_obrazu`.

### 5. Granice: wszystkie źródła bez kluczy i limit Openverse

`-z wszystkie` zatrzymuje się na pierwszym źródle bez klucza i **nie wypisuje żadnych wyników**,
także tych z Openverse i Wikimedia. Bez kluczy podawaj źródła jawnie.

```bash przepis
kod=0; szukaj-zdjec "coffee" -z wszystkie -n 1 > puste.json 2> blad.txt || kod=$?
grep -o 'brak klucza Pexels' blad.txt; echo "kod: $kod, wyjście: $(wc -c < puste.json) B"
kod=0; szukaj-zdjec forest -z openverse -n 21 2> blad2.txt > /dev/null || kod=$?
grep -o 'page_size may not exceed 20' blad2.txt
# oczekiwane: brak klucza Pexels
# oczekiwane: kod: 1, wyjście: 0 B
# oczekiwane: page_size may not exceed 20
```

### Pexels i Unsplash

```bash przepis-bez-uruchomienia
# powód: na serwerze nie ma kluczy Pexels ani Unsplash (darmowe: pexels.com/api, unsplash.com/developers)
PEXELS_API_KEY_FILE="$PLIK_Z_KLUCZEM" szukaj-zdjec "business meeting" -z pexels,openverse --orientacja pozioma --duze -n 5
```

Pobranie z Unsplash program zgłasza do API (wymóg regulaminu Unsplash) — nie pobieraj zdjęć
Unsplash z `url_obrazu` innym narzędziem.

## Licencje i podpis

| Licencja w wyniku | Do materiału klienta | Podpis |
|---|---|---|
| `CC0`, `PDM`, „Public domain” | tak | zalecany |
| `CC BY` | tak | obowiązkowy: pole `uznanie` w stopce lub przy zdjęciu |
| `CC BY-SA` | tylko gdy przeróbka może mieć tę samą licencję (zwykle nie w reklamie) | obowiązkowy |
| zawiera `ND` | tylko bez zmian (bez napisu, kadru, filtra) | obowiązkowy |
| zawiera `NC` | nie (filtr `--komercyjne` je usuwa) | — |
| `Pexels License`, `Unsplash License` | tak, bez sprzedaży niezmienionego pliku | zalecany |

Pole `uznanie` z Openverse jest po angielsku („… is licensed under CC BY 2.0 …”); do materiału po
polsku przepisz je na „Fot. autor, tytuł, licencja z odnośnikiem”. Licencja zdjęcia nie daje zgody
na wizerunek osób ani na znaki towarowe w kadrze.

## Pułapki

- Zapytania po angielsku; polskie trafiają prawie wyłącznie w Wikimedia (dobre dla miejsc,
  przypadkowe dla pojęć: „kawa” dało niepasujące wyniki).
- Openverse bez `--duze` zwraca często pliki 500–1024 px (Flickr); do tła i druku dodaj `--duze`.
- Chwilowy `JSONDecodeError` z Openverse — powtórz wywołanie.
- `-n` mnoży się przez liczbę źródeł, a każde pobranie to dwa pliki.
- Pobieraj do katalogu projektu albo `$TMPDIR`; katalog domowy jest zamknięty do zapisu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `szukaj-zdjec` · danaco-id-0614 · plik `SKILL.md`
