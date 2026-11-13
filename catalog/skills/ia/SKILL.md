---
name: ia
description: "Klient wiersza poleceń Internet Archive (internetarchive 5.11.1): wyszukiwanie pozycji archive.org składnią Lucene, metadane pozycji, lista plików pozycji i pobieranie wybranych plików (filmy archiwalne Prelinger, nagrania i zdjęcia NASA w pełnej jakości WAV i FLAC, skany książek, dawne czasopisma, kolekcje audio). Używaj zawsze, gdy zadanie wymaga materiału z archive.org, filmu lub nagrania archiwalnego do montażu, pliku źródłowego wyższej jakości niż podgląd z wyszukiwarki stockowej, albo pobrania plików pozycji po identyfikatorze, także gdy użytkownik nie wymienia ia. Wysyłanie i zmiany metadanych wymagają konta. Zdjęcia stockowe: zdjecia-szukaj, szukaj-zdjec, pixabay; dzieła muzealne: muzea-cc0, europeana; dźwięki i NASA w JSON: stock-szukaj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga sieci (archive.org); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0570
  program: ia
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "5.11.1"
---

# ia — Internet Archive z wiersza poleceń

`ia` to oficjalny klient Internet Archive (pakiet Pythona `internetarchive` 5.11.1 w środowisku
`/danaco-nexus/danaco-programs/assets/stock-api/srodowisko`). Odczyt — `search`, `metadata`, `list`,
`download` — działa bez konta. Pozycja (item) archive.org to katalog plików pod jednym
identyfikatorem: oryginał (np. WAV, MPEG2), wersje pochodne (MP3, MP4, OGG), miniatury i metadane.

## Który program do czego

| Potrzeba | Pierwszy wybór | Dlaczego ten |
|---|---|---|
| zdjęcie na stronę (hero, tło, wpis): krajobraz, miasto, jedzenie; bez sieci, natychmiast | `zdjecia-szukaj` | lokalny indeks 25 000 zdjęć Unsplash Lite, plik 1920 px bez sieci |
| zdjęcie z gotowym podpisem autora, temat polski (miejsca), oryginał do druku | `szukaj-zdjec` | Openverse i Wikimedia Commons, pole `uznanie`, `--duze` |
| współczesne zdjęcie stockowe z ludźmi i biznesem, ilustracja, wektor, film | `pixabay` | wektory i filmy MP4 |
| dźwięk i efekt CC, materiał NASA, muzyka Jamendo | `stock-szukaj` | jedyny z audio i NASA w jednym JSON; podgląd, nie oryginał |
| dzieło sztuki, ornament, plakat, grafika dawna | `muzea-cc0` | Met, AIC, Smithsonian |
| dzieło z europejskich zbiorów: Rijksmuseum, polskie biblioteki cyfrowe, archiwalne widokówki | `europeana` | filtry kraju i instytucji |
| **pozycja archive.org: film archiwalny, nagranie, skan książki, oryginał WAV lub FLAC** | **`ia`** | pliki źródłowe pozycji, wybór po wzorcu i formacie, metadane pozycji |

`ia` wyszukuje i pobiera; pełne metadane pozycji pokazuje `ia metadata ID`. Do szybkiego „wolnego dźwięku deszczu” lepszy jest `stock-szukaj`.

## Polecenia

| Polecenie | Do czego | Najważniejsze opcje |
|---|---|---|
| `ia search ZAPYTANIE` | wyszukiwanie (JSON w wierszach) | `-f POLE` (powtarzalne), `-n` liczba trafień, `-i` same identyfikatory, `-s 'downloads desc'` |
| `ia metadata ID` | pełne metadane pozycji (JSON) | `-F` lista formatów plików, `-e` czy pozycja istnieje (kod 1, gdy nie) |
| `ia list ID` | pliki pozycji | `-c name,size,format`, `-g WZORZEC`, `-f FORMAT`, `-l` pełne adresy |
| `ia download ID [PLIK ...]` | pobranie | `--glob`, `--format`, `--destdir`, `--dry-run`, `--no-directories`, `-q` |

Składnia zapytań to Lucene z archive.org/advancedsearch: `collection:nasa AND title:apollo`,
`mediatype:movies AND year:[1950 TO 1959]`, `subject:"world war"`. Typy `mediatype`: `movies`,
`audio`, `texts`, `image`, `software`, `collection`. Przydatne kolekcje: `prelinger` (filmy
użytkowe i reklamowe USA, ponad 10 000 pozycji), `nasa`, `nasaaudiocollection`,
`americana`, `opensource_audio`.

## Przepisy

Przepisy pytają archive.org (sieć) i pobierają tylko pliki poniżej 200 KB.

### 1. Liczba trafień przed przeglądaniem

```bash przepis
ia search 'collection:nasa AND title:apollo' -n > liczba.txt
awk '{ print ($1 > 100) ? "trafień ponad 100" : "trafień mało" }' liczba.txt
ia search 'collection:nasa AND title:apollo' -f identifier -f title -s 'downloads desc' > pozycje.jsonl
sed -n 1,3p pozycje.jsonl | grep -c '"identifier"'
# oczekiwane: trafień ponad 100
# oczekiwane: 3
```

### 2. Lista plików z rozmiarem i formatem

Pozycja nagrania Apollo 11 ma oryginał WAV o rozmiarze ponad 1 GB obok MP3 i OGG. Zawsze najpierw
`ia list`, potem pobranie wybranych plików — `ia download ID` bez filtra ściąga wszystko.

```bash przepis
ia list Apollo11AudioHighlights -c name,size,format > pliki.tsv
awk -F'\t' '$3 == "WAVE" { printf "WAV: %.0f MB\n", $2 / 1048576 }' pliki.tsv
ia metadata -F Apollo11AudioHighlights | grep -x 'VBR MP3'
# oczekiwane: WAV: 1013 MB
# oczekiwane: VBR MP3
```

### 3. Pobranie wybranych plików

`--destdir` musi istnieć (`is not a valid directory`). Pliki trafiają do podkatalogu o nazwie
identyfikatora; `--no-directories` kładzie je bezpośrednio w katalogu bieżącym.

```bash przepis
mkdir -p pobrane
ia download Apollo11AudioHighlights --glob='*_spectrogram.png' --destdir pobrane -q
file pobrane/Apollo11AudioHighlights/Apollo11Highlights_spectrogram.png | grep -o 'PNG image data'
# oczekiwane: PNG image data
```

### 4. Adresy zamiast pobierania i kontrola istnienia

`--dry-run` wypisuje adresy plików — przydatne, gdy plik ma pobrać inny program (`ffmpeg`,
`aria2c`) albo trzeba ocenić skalę wsadu.

```bash przepis
ia download Apollo11AudioHighlights --format PNG --dry-run > adresy.txt
sed -n 1p adresy.txt
kod=0; ia metadata -e pozycja-ktorej-nie-ma-123 || kod=$?; echo "kod: $kod"
# oczekiwane: https://archive.org/download/Apollo11AudioHighlights/
# oczekiwane: kod: 1
```

### Konto, wysyłanie i zmiany

```bash przepis-bez-uruchomienia
# powód: wymaga konta archive.org; na serwerze nie ma konfiguracji ia, a katalog domowy jest zamknięty do zapisu
# opcja-spoza-pomocy: --metadata — pomoc podpolecenia ia upload --help
ia -c "/danaco-nexus/danaco-cache/accounts/$USER/ia.ini" configure
ia -c "/danaco-nexus/danaco-cache/accounts/$USER/ia.ini" upload moja-pozycja-2026 plik.mp4 --metadata="mediatype:movies"
```

Plik konfiguracji z kluczami S3 trzymaj z prawami 0600 poza repozytorium; `ia configure` bez `-c`
próbuje pisać do `~/.config/internetarchive` i zawodzi.

### Wsad po wyszukiwaniu

```bash przepis-bez-uruchomienia
# powód: pobiera kilkadziesiąt pozycji (gigabajty); wzorzec do pracy w projekcie
mkdir -p "$PROJEKT/archiwum"
ia download --search 'collection:prelinger AND subject:automobiles' --glob='*.mp4' --destdir "$PROJEKT/archiwum"
```

## Pułapki

- Bez `--glob`/`--format`/listy plików `ia download` ściąga całą pozycję (oryginały wideo mają gigabajty).
- `--glob` dopasowuje nazwę pliku, nie format; format MP4 w pozycjach filmowych bywa nazwany
  `h.264`, `512Kb MPEG4` — sprawdź `ia metadata -F ID`.
- Wyniki `search` to JSON w wierszach (jeden obiekt na wiersz), nie tablica — parsuj wiersz po wierszu.
- Pliki pobrane zachowują datę z archiwum (np. 2023), nie datę pobrania.
- Pobieraj do katalogu projektu albo `$TMPDIR`; katalog domowy jest zamknięty do zapisu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ia` · danaco-id-0570 · plik `SKILL.md`
