---
name: zdjecia-szukaj
description: "Wyszukuje offline zdjęcia stockowe w lokalnym indeksie 25 000 fotografii Unsplash Lite po słowach polskich i angielskich, orientacji, minimalnej szerokości i kolorze, a opcją --pobierz wydaje plik na stronę (1920 px JPG z kopii lokalnej bez sieci, inne szerokości i formaty WebP lub AVIF z Unsplash), zawsze z plikiem .licencja.txt z autorem i licencją; --online dokłada wyniki szukaj-zdjec i pixabay. Używaj jako pierwszego wyboru zawsze, gdy strona, wpis lub makieta potrzebuje zdjęcia hero, tła sekcji, krajobrazu, miasta, przyrody albo jedzenia, także gdy użytkownik nie wymienia programu. Ludzie przy pracy i biznes: pixabay; licencja CC z podpisem lub polskie miejsca: szukaj-zdjec; dzieła dawne: muzea-cc0, europeana; dźwięk i NASA: stock-szukaj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; wyszukiwanie i plik 1920 px bez sieci, inne rozmiary i --online wymagają sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0625
  program: zdjecia-szukaj
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.1"
---

# zdjecia-szukaj — zdjęcia stockowe offline z Unsplash Lite

`zdjecia-szukaj` (`/danaco-nexus/danaco-programs/zasoby/zdjecia/program/zdjecia_szukaj.py`) czyta
indeks `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/indeks.tsv` (Unsplash Lite
Dataset 1.4.0, 25 000 zdjęć z opisami, do 25 słów kluczowych i kolorami dominującymi). Wyszukiwanie
trwa około 2,5 s i nie potrzebuje sieci ani kluczy. `--pobierz ID` wydaje plik na stronę i obok
`<plik>.licencja.txt` z autorem, adresem, licencją, wymiarami oryginału i `blur_hash`.

## Który program do czego

| Potrzeba | Pierwszy wybór | Dlaczego ten |
|---|---|---|
| **zdjęcie na stronę (hero, tło, wpis): krajobraz, miasto, jedzenie; bez sieci, natychmiast** | **`zdjecia-szukaj`** | lokalny indeks, plik 1920 px bez sieci, licencja Unsplash bez obowiązku podpisu |
| zdjęcie z licencją CC i gotowym podpisem, temat polski (miejsca), oryginał do druku | `szukaj-zdjec` | Openverse i Wikimedia Commons, pole `uznanie`, `--duze` |
| współczesne zdjęcie stockowe z ludźmi i biznesem, ilustracja, wektor, film | `pixabay` | wektory i filmy MP4; licencja bez obowiązku podpisu |
| dźwięk i efekt CC, materiał NASA, muzyka Jamendo | `stock-szukaj` | jedyny z audio i NASA; JSON z adresami |
| dzieło sztuki, ornament, plakat, grafika dawna z pewnym CC0 | `muzea-cc0` | Met, AIC, Smithsonian; tylko CC0 |
| dzieło z europejskich zbiorów: Rijksmuseum, polskie biblioteki cyfrowe, archiwalne widokówki | `europeana` | filtry kraju i instytucji |
| pozycja archive.org: film archiwalny, nagranie, skan książki | `ia` | pliki źródłowe pozycji z metadanymi licencji |

Zbiór jest przyrodniczo-miejski: krajobrazy, góry, morze, miasto, architektura, zwierzęta, jedzenie.
Biura, ludzi przy pracy i konkretnych polskich miejsc jest mało — wtedy `--online`, `pixabay` albo
`szukaj-zdjec`.

## Opcje

| Opcja | Znaczenie i uwagi |
|---|---|
| słowa | polskie lub angielskie; wszystkie muszą pasować (I), przy mniej niż 5 trafieniach program sam przechodzi na „którekolwiek” |
| `--lub` | od razu „którekolwiek słowo” |
| `--orientacja` | `pozioma`, `pionowa`, `kwadratowa` (uwaga: w `szukaj-zdjec` jest `kwadrat`) |
| `--min-szer N` | minimalna szerokość oryginału |
| `--kolor NAZWA` | angielska nazwa koloru z kolumny `kolory` (`brown`, `darkslategray`, `teal`) |
| `-n N` | liczba wyników (domyślnie 20) |
| `--podglad` | ścieżki miniatur 640 px do obejrzenia narzędziem Read (tylko wewnętrznie) |
| `--json` | pełne wiersze indeksu: słowa kluczowe, kolory z kodem hex, `blur_hash`, autor |
| `--pobierz ID` | wydanie pliku i `.licencja.txt` |
| `--szer N`, `--format jpg\|webp\|avif` | rozmiar i format pliku; tylko `1920` + `jpg` działa bez sieci |
| `-o KATALOG` | katalog wyniku (powstaje sam) |
| `--online`, `--zrodla LISTA` | dokłada `szukaj-zdjec` (`openverse,wikimedia,pexels,unsplash`, zawsze z `--komercyjne`) i `pixabay` |

Polskie słowa tłumaczy słownik około 150 wyrazów (las, góry, biuro, kawa, miasto, zima, jedzenie).
Słowo spoza słownika idzie bez zmian i w angielskim indeksie zwykle nic nie znajduje.

## Przepisy

Przepisy 1–5 działają offline; 6 i 7 pobierają z sieci.

### 1. Wyszukanie i liczba trafień

```bash przepis
zdjecia-szukaj gory jezioro -n 2 > gory.txt
head -1 gory.txt
grep -c 'pozi\|pion\|kwad' gory.txt | sed 's/^/pokazano: /'
# oczekiwane: 854 trafien dla ['mountain', 'lake']
# oczekiwane: pokazano: 2
```

### 2. Za wąskie zapytanie: samoczynne „którekolwiek”

```bash przepis
zdjecia-szukaj biuro zespół -n 3 2> uwaga.txt > biuro.txt
cat uwaga.txt; head -1 biuro.txt
# oczekiwane: pokazuje dopasowanie OR
# oczekiwane: ['office', 'team']
```

Komunikat na stderr znaczy, że wyniki pasują tylko do części słów — obejrzyj je, zanim wybierzesz.

### 3. Filtry hero: poziome, szerokie, w kolorze marki

```bash przepis
zdjecia-szukaj morze --orientacja pozioma --min-szer 5000 --kolor teal -n 5 --json > morze.json
grep -c '"orientacja": "pozioma"' morze.json | sed 's/^/poziomych: /'
grep -o '"kolory": "[^"]*"' morze.json | grep -c teal | sed 's/^/z kolorem teal: /'
# oczekiwane: poziomych: 5
# oczekiwane: z kolorem teal: 5
```

### 4. Plik na stronę bez sieci

```bash przepis
zdjecia-szukaj --pobierz ZNkvxIPPVeE -o public/img 2> skad.txt
cat skad.txt
file public/img/unsplash-ZNkvxIPPVeE-1920.jpg | grep -o '1920x[0-9]*'
grep -o 'Unsplash License' public/img/unsplash-ZNkvxIPPVeE-1920.jpg.licencja.txt
# oczekiwane: kopia lokalna 1920 px, bez sieci
# oczekiwane: 1920x1153
# oczekiwane: Unsplash License
```

### 5. Kilka rozmiarów skryptem

`scripts/pobierz-zdjecie.sh ID KATALOG [SZEROKOŚĆ[:FORMAT] ...]` pobiera każdą parę po kolei
i wypisuje katalog; bez szerokości bierze 1920 px offline.

```bash przepis
sh "$SKILL_DIR/scripts/pobierz-zdjecie.sh" ZNkvxIPPVeE hero
ls hero | grep -c 'licencja.txt$' | sed 's/^/plików licencji: /'
# oczekiwane: unsplash-ZNkvxIPPVeE-1920.jpg
# oczekiwane: plików licencji: 1
```

### 6. AVIF w innej szerokości (sieć)

```bash przepis
zdjecia-szukaj --pobierz ZNkvxIPPVeE --szer 1280 --format avif -o public/img 2> skad.txt
cat skad.txt
file public/img/unsplash-ZNkvxIPPVeE-1280.avif | grep -o 'AVIF'
# oczekiwane: pobrano z images.unsplash.com
# oczekiwane: AVIF
```

Plik AVIF 1280 px miał 195 KB wobec 501 KB JPG 1920 px. Zestaw `1920`, `1280:avif`, `768:webp`
pobierz skryptem i wstaw w `<picture>` (szczegóły w `references/zdjecie-hero-na-stronie.md`).

### 7. Brak w zbiorze: tryb online (sieć)

```bash przepis
zdjecia-szukaj latarnia --online --zrodla wikimedia -n 1 > online.txt 2> /dev/null
grep -o '0 trafien' online.txt | head -1
grep -o '"zrodlo": "wikimedia"' online.txt | head -1
# oczekiwane: 0 trafien
# oczekiwane: "zrodlo": "wikimedia"
```

Bez `--zrodla` tryb online pyta Openverse, Wikimedia i Pixabay; Pexels i Unsplash pomija, dopóki
na serwerze nie ma ich kluczy (wypisuje wtedy `brak PEXELS_API_KEY`).

## Licencja i zasady wydawania

- Każde zdjęcie: Unsplash License — użycie komercyjne bez opłat i bez obowiązku podpisu; nie wolno
  sprzedawać niezmienionych kopii ani budować z nich konkurencyjnego serwisu.
- Zbiór: Unsplash Dataset Terms — przechowywanie i użytek wewnętrzny. Nie publikuj miniatur
  `podglad/` ani katalogu `1920/`; plik na stronę wydawaj wyłącznie przez `--pobierz`.
- `.licencja.txt` kopiuj razem ze zdjęciem; podpis „Fot. autor / Unsplash” jest dobrą praktyką.
- Licencja nie daje zgody osób na zdjęciu — w reklamie unikaj rozpoznawalnych twarzy.

## Pułapki

- `--pobierz` kończy się błędem „zdjecie moglo zostac usuniete z Unsplash” tylko przy pobraniu
  z sieci — wybierz inne zdjęcie; wariant 1920 px offline działa zawsze.
- Słowa kluczowe pochodzą z automatycznego opisu; przy nietrafnych wynikach spróbuj synonimów
  i obejrzyj miniatury (`--podglad`).
- `--kolor` porównuje fragment nazwy (`brown` łapie też `saddlebrown`, `rosybrown`).
- Wyniki zapisuj w katalogu projektu (np. `public/img`), nigdy w `~` ani w `zasoby/`.

## Pliki paczki

- `scripts/pobierz-zdjecie.sh` — kilka szerokości i formatów jednym wywołaniem (przepis 5).
- `references/zdjecie-hero-na-stronie.md` — kadr, zestaw rozmiarów, HTML `<picture>`, placeholder
  z `blur_hash`, błędy; czytaj, gdy zdjęcie ma trafić na stronę.
- `references/zbior-zdjec-i-licencje.md` — budowa zbioru, kolumny indeksu, porównanie licencji
  stockowych, zasady dla osób na zdjęciach; czytaj przy wątpliwości, co wolno opublikować.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zdjecia-szukaj` · danaco-id-0625 · plik `SKILL.md`
