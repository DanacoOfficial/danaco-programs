---
name: unar
description: "unar 1.10.8 (silnik XADMaster, z poleceniem lsar) rozpakowuje i pokazuje zawartość rzadkich oraz starych archiwów (LZH, ARJ, StuffIt, stare RAR, a także ZIP) z poprawnym kodowaniem nazw plików, także polskich. Sięgaj po ten skill, gdy zlecenie brzmi: rozpakuj nietypowe lub stare archiwum, podejrzyj zawartość archiwum bez rozpakowania, archiwum ma krzaczące się polskie nazwy plików, zwykły 7z lub unzip odmawia otwarcia pliku klienta, sprawdź czy plik jest rozpoznawalnym archiwum. Zwykłe ZIP rozpakuje unzip, a 7z, RAR5 i archiwa szyfrowane AES to 7z, tar.gz i tar.zst to tar."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program unar i lsar (XADMaster): LGPL-2.1"
compatibility: "danaco-nexus: uruchamianie po nazwie unar i lsar; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0356
  program: unar
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.10.8"
---

# unar i lsar — rozpakowywanie rzadkich i starych archiwów

## 1. Do czego służy i kiedy go użyć

`unar` rozpakowuje archiwa silnikiem XADMaster, a pakiet zawiera także `lsar`, który pokazuje zawartość archiwum bez
rozpakowania. Obsługuje formaty, których typowe narzędzia nie znają albo obsługują słabo: LZH (japońskie i stare
DOS), ARJ, StuffIt (stare Mac), starsze warianty RAR. Odczytuje przy tym kodowanie nazw plików, także polskich.

Użyj `unar` i `lsar`, gdy:

- klient przysłał archiwum w nietypowym formacie;
- `7z` albo `unzip` odmawia otwarcia pliku, a rozszerzenie wskazuje na archiwum;
- po rozpakowaniu starego ZIP nazwy plików zawierają krzaki zamiast polskich znaków;
- trzeba zobaczyć zawartość archiwum bez rozpakowania (lista, JSON z rozmiarami i datami);
- trzeba sprawdzić, czy plik jest rozpoznawalnym archiwum, zanim zacznie się przetwarzanie.

To narzędzia „ostatniej szansy”: do popularnych formatów (zip, tar, 7z, gzip) wystarczą `unzip`, `7z` i `tar`.

## 2. Kiedy innego programu

| Sytuacja | Program |
|---|---|
| zwykłe archiwa ZIP | `unzip` |
| 7z, RAR5, archiwa szyfrowane AES | `7z` |
| tar.gz, tar.zst, tar.xz | `tar` |
| suma kontrolna rozpakowanej zawartości | `b3sum`, `sha256sum` |
| tworzenie archiwów | `7z`, `tar`, `zip` |

Gdy standardowe narzędzia zawodzą (egzotyczny format, złe kodowanie nazw), `unar` jest kolejną próbą, zanim uznasz plik
za nieczytelny.

## 3. Instalacja, ścieżki i warunki pracy

| Element | Wartość |
|---|---|
| polecenia | `/danaco-nexus/danaco-programs/bin/unar`, `/danaco-nexus/danaco-programs/bin/lsar` |
| wersja | 1.10.8 (silnik XADMaster, wspólny dla `unar` i `lsar`) |
| test działania | `unar --version >/dev/null 2>&1` |
| praca | bez okna, bez sieci, jednowątkowo |

`unar` bez `-o` tworzy wynik w bieżącym katalogu, więc uruchamiaj go z `$TMPDIR` albo podawaj `-o "$TMPDIR/…"`.
Narzędzie nie ma pamięci podręcznej. Rozpakowuje na dysk, więc licz się z miejscem na wypakowaną zawartość: archiwa bywają
wielokrotnie większe po dekompresji. Przed rozpakowaniem dużego archiwum sprawdź `df -h "$TMPDIR"`. Archiwa,
wypakowane pliki i manifesty trzymaj w `$TMPDIR`, nie w projekcie ani w katalogu domowym.

Silnik opiera się na GNUstep, który wypisuje na standardowy błąd ostrzeżenie
`Contents of file …/Languages/Polish does not contain a dictionary`. Jest nieszkodliwe (brak tłumaczenia komunikatów),
a lista i rozpakowanie są poprawne. W skryptach kieruj standardowy błąd do `/dev/null`, jeśli parsujesz wyjście.

## 4. Opcje

| Polecenie i opcja | Działanie |
|---|---|
| `lsar archiwum` | lista zawartości bez rozpakowania |
| `lsar -j archiwum` | lista w JSON (nazwy, rozmiary, daty, metoda kompresji) |
| `unar -o KATALOG archiwum` | rozpakuj do katalogu (bez `-o` wynik trafia do bieżącego) |
| `unar -f` | nadpisz istniejące pliki bez pytania |
| `unar -r` | przy konflikcie zmień nazwę nowego pliku |
| `unar -s` | przy konflikcie pomiń plik |
| `unar -d` | zawsze twórz katalog nadrzędny |
| `unar -D` | nigdy nie twórz katalogu nadrzędnego |
| `unar -e KODOWANIE` | jawne kodowanie nazw, gdy autodetekcja zawiedzie |
| `unar -p HASŁO` | archiwum chronione hasłem |
| `unar -nr` | nie rozpakowuj archiwów zagnieżdżonych |
| `unar -i` | wybór plików po indeksie z `lsar` |

Pełny opis opcji, konfliktów nazw, katalogu nadrzędnego, archiwów zagnieżdżonych, haseł i zasobów macOS:
`references/opcje-unar-lsar.md`.

Reguła katalogu nadrzędnego: archiwum z więcej niż jednym elementem w korzeniu rozpakowuje się do podkatalogu
nazwanego jak archiwum (`wynik/test-pl/…`), a archiwum z jednym plikiem u góry bez dodatkowego katalogu. Opcje `-d`
i `-D` to zmieniają.

## 5. Procedura pracy z archiwum klienta

1. `lsar archiwum`: podgląd i sprawdzenie, czy format jest rozpoznany (niezerowy kod oznacza, że nie).
2. Jeśli nazwy wyglądają na uszkodzone (znaki zapytania, krzaki), użyj `unar -e KODOWANIE` z najbardziej prawdopodobnym
   kodowaniem: UTF-8, CP852 (DOS Latin-2), ISO-8859-2, Windows-1250 dla starych polskich Windows.
3. Rozpakuj do katalogu roboczego: `unar -f -o "$TMPDIR/wynik" archiwum`.
4. Sprawdź strukturę: `find "$TMPDIR/wynik" -maxdepth 2` i porównaj liczbę plików z listą `lsar`.
5. Policz sumy zawartości (`b3sum`), jeśli rozpakowane pliki mają trafić do dalszej obróbki lub do klienta.
6. Zapisz w raporcie: format archiwum, kodowanie nazw, liczbę plików i ewentualne problemy.

### 5.1. Który program do którego formatu

| Format archiwum | Narzędzie |
|---|---|
| LZH (japońskie, stare DOS) | `unar` |
| ARJ | `unar` |
| StuffIt (stare Mac) | `unar` |
| starsze warianty RAR | `unar` |
| RAR5 | `7z` |
| 7z | `7z` |
| ZIP, zwykły | `unzip` (albo `unar`, gdy nazwy się psują) |
| ZIP ze starym kodowaniem nazw | `unar -e` |
| tar.gz, tar.zst, tar.xz | `tar` (`unar` rozpakowuje też zagnieżdżenie automatycznie) |
| archiwa szyfrowane AES | `7z` |
| nieznany format | `lsar` jako rozpoznanie, potem decyzja |

### 5.2. Kodowania nazw plików

| Pochodzenie archiwum | Kodowanie do `-e` |
|---|---|
| nowoczesne narzędzia, znacznik UTF-8 w ZIP | `UTF-8` (zwykle wykrywane samo) |
| stare polskie Windows | `CP1250` (Windows-1250) |
| DOS | `CP852` (DOS Latin-2) |
| stare systemy Unix i niektóre archiwa | `ISO-8859-2` |

Gdy nie wiesz, które kodowanie wybrać, uruchom `lsar -e list`, aby zobaczyć dostępne kodowania, i wypróbuj po kolei,
oglądając listę poleceniem `lsar -e KODOWANIE archiwum`. Dobre kodowanie daje czytelne polskie nazwy bez znaków zapytania.

### 5.3. Scenariusze zleceń

| Zlecenie | Polecenie |
|---|---|
| „co jest w tym archiwum” | `lsar archiwum` |
| „rozpakuj stare archiwum klienta” | `unar -f -o "$TMPDIR/wynik" archiwum` |
| „nazwy plików mają krzaki” | `unar -e CP852 -o "$TMPDIR/wynik" archiwum` (lub inne kodowanie) |
| „lista z rozmiarami do raportu” | `lsar -j archiwum \| jq …` |
| „czy to w ogóle archiwum” | `lsar plik >/dev/null 2>&1 \|\| echo nierozpoznane` |
| „rozpakuj bez dodatkowego katalogu” | `unar -D -o wynik archiwum` |
| „rozpakuj wiele archiwów” | pętla z `-f` i osobnym katalogiem na archiwum |
| „archiwum zawiera archiwum” | `unar -nr`, jeśli wewnętrzne ma zostać nierozpakowane |

## 6. Przepisy

Przepisy uruchamiane zaczynają od skryptu `$SKILL_DIR/scripts/zrob-archiwa-testowe.py`, który tworzy `test-pl.zip` (katalog
`Faktury` z jednym plikiem i dwa pliki w korzeniu, nazwy z polskimi znakami) oraz `pojedynczy.zip` (jeden plik w
korzeniu). Standardowy błąd kierujemy do `/dev/null`, żeby pominąć ostrzeżenie GNUstep.

**Przepis 1. Wersje programów**

```bash przepis
unar --version
lsar --version
# opcja-spoza-pomocy: --version — test działania z rejestru programu
# oczekiwane: v1.10.8
```

**Przepis 2. Podgląd zawartości bez rozpakowania**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
lsar test-pl.zip 2>/dev/null
# oczekiwane: Faktury/faktura-żółć.txt
# oczekiwane: dane-księgowość.txt
# oczekiwane: raport-kwiecień.txt
```

`lsar` poprawnie wypisuje polskie znaki bez ręcznej konfiguracji kodowania.

**Przepis 3. Lista w JSON do skryptowego audytu**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
lsar -j test-pl.zip 2>/dev/null | jq -r '.lsarContents[].XADFileName'
# oczekiwane: raport-kwiecień.txt
```

JSON ma tablicę `lsarContents`, a w każdym elemencie między innymi `XADFileName` i `XADFileSize`.

**Przepis 4. Rozpakowanie z zachowaniem polskich nazw**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -o wynik test-pl.zip 2>/dev/null
test -f wynik/test-pl/dane-księgowość.txt && echo odtworzono
# oczekiwane: Successfully extracted
# oczekiwane: odtworzono
```

Archiwum ma kilka elementów w korzeniu, więc `unar` tworzy podkatalog `test-pl` wewnątrz `-o`.

**Przepis 5. Liczba rozpakowanych plików zgadza się z listą**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -o wynik test-pl.zip >/dev/null 2>&1
find wynik -type f | wc -l
# oczekiwane: 3
```

**Przepis 6. Jawne kodowanie nazw**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -e UTF-8 -o wynik test-pl.zip 2>/dev/null
test -f wynik/test-pl/Faktury/faktura-żółć.txt && echo nazwy-ok
# oczekiwane: nazwy-ok
```

Gdy autodetekcja zawiedzie (stare archiwa DOS bez metadanych kodowania), wskaż `UTF-8`, `CP852` albo `ISO-8859-2`.

**Przepis 7. Bez katalogu nadrzędnego**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -D -o wynik test-pl.zip >/dev/null 2>&1
test -f wynik/dane-księgowość.txt && echo bez-podkatalogu
# oczekiwane: bez-podkatalogu
```

**Przepis 8. Archiwum z jednym plikiem nie dostaje katalogu nadrzędnego**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -o bez-d pojedynczy.zip >/dev/null 2>&1
unar -d -o z-d pojedynczy.zip >/dev/null 2>&1
test -f bez-d/jedyny.txt && echo bez-katalogu-nadrzednego
test -f z-d/pojedynczy/jedyny.txt && echo katalog-wymuszony
# oczekiwane: bez-katalogu-nadrzednego
# oczekiwane: katalog-wymuszony
```

**Przepis 9. Powtórne rozpakowanie z nadpisaniem**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -f -o wynik test-pl.zip >/dev/null 2>&1
unar -f -o wynik test-pl.zip >/dev/null 2>&1; echo kod=$?
# oczekiwane: kod=0
```

Bez `-f` w automatyzacji `unar` czeka na odpowiedź albo pomija plik przy konflikcie nazw.

**Przepis 10. Plik, który nie jest archiwum**

```bash przepis
echo "to nie jest archiwum" > zepsute.zip
unar -o wynik zepsute.zip 2>&1 | grep -v 'Polish'; echo kod=$?
# oczekiwane: Couldn't recognize the archive format
```

`unar` sprawdza rzeczywistą zawartość pliku, a nie rozszerzenie, więc `.zip` z losowym tekstem jest odrzucony jako
nierozpoznany.

**Przepis 11. Tania bramka: czy to rozpoznawalne archiwum**

```bash przepis
echo "tekst" > plik.txt
lsar plik.txt >/dev/null 2>&1 || echo nierozpoznane
# oczekiwane: nierozpoznane
```

**Przepis 12. Wsad wielu archiwów do osobnych katalogów**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
for a in *.zip; do unar -f -o "rozpak/$(basename "$a" .zip)" "$a" >/dev/null 2>&1; done
ls rozpak | wc -l
# oczekiwane: 2
```

**Przepis 13. Manifest sum po rozpakowaniu**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -o wynik test-pl.zip >/dev/null 2>&1
(cd wynik/test-pl && find . -type f -print0 | xargs -0 b3sum) | wc -l
# oczekiwane: 3
```

Połączenie z `b3sum` potwierdza, że rozpakowane pliki są kompletne i niezmienione.

**Przepis 14. Przy konflikcie nazw opcja -s pomija pliki**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -o wynik test-pl.zip >/dev/null 2>&1
unar -s -o wynik test-pl.zip >/dev/null 2>&1
find wynik -type f | wc -l
# oczekiwane: 3
```

Drugi przebieg z `-s` pomija pliki, które już istnieją, więc liczba plików się nie zmienia.

**Przepis 15. Rozmiar elementu w JSON**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
lsar -j pojedynczy.zip 2>/dev/null | jq '.lsarContents[] | select(.XADFileName == "jedyny.txt") | .XADFileSize'
# oczekiwane: 12
```

Plik zawiera dwanaście bajtów: tekst „jedyny plik” i znak nowej linii.

**Przepis 16. Zawartość pliku po rozpakowaniu**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -o wynik test-pl.zip >/dev/null 2>&1
cat wynik/test-pl/Faktury/faktura-żółć.txt
# oczekiwane: faktura żółć
```

**Przepis 17. Kod wyjścia po udanym rozpakowaniu**

```bash przepis
python3 $SKILL_DIR/scripts/zrob-archiwa-testowe.py
unar -o wynik test-pl.zip >/dev/null 2>&1; echo kod=$?
# oczekiwane: kod=0
```

**Przepis 18. Rzadkie formaty LZH i ARJ**

```bash przepis-bez-uruchomienia
# powód: wymaga archiwów LZH i ARJ, których tego skilla nie tworzy (brak narzędzia pakującego w tych formatach na serwerze)
lsar stary.lzh
unar -o wynik stary.arj
```

**Przepis 19. Archiwum z hasłem**

```bash przepis-bez-uruchomienia
# powód: wymaga archiwum zaszyfrowanego hasłem, którego skill nie tworzy
unar -p "haslo" -o wynik archiwum.zip
```

Hasło w wierszu poleceń trafia do listy procesów i historii. W automatyzacji przekazuj je zmienną lub plikiem 0600.

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nazwy plików z krzakami po rozpakowaniu | zła autodetekcja kodowania | `unar -e UTF-8`, `CP852` albo `ISO-8859-2` |
| `unar` czeka na odpowiedź w skrypcie | kolizja nazw bez `-f` | dodaj `-f` w automatyzacji |
| pliki zniknęły bez błędu | kolizja nazw, plik pominięty | `-f` albo `-r` jawnie |
| wypakowana zawartość w projekcie | brak `-o`, wynik w bieżącym katalogu | `unar -o "$TMPDIR/…"` |
| zawartość o poziom głębiej niż oczekiwano | automatyczny katalog nadrzędny | `-D` albo sprawdź strukturę `find` |
| `7z` lub `unzip` odmawia archiwum | egzotyczny lub stary format | spróbuj `unar` |
| `Couldn't recognize the archive format` | plik nie jest archiwum | `lsar` jako bramka przed przetwarzaniem |
| ostrzeżenie `Languages/Polish does not contain a dictionary` | GNUstep bez tłumaczenia komunikatów | nieszkodliwe; pomiń standardowy błąd |
| brak miejsca przy rozpakowaniu | zawartość większa niż archiwum | `df -h "$TMPDIR"` przed rozpakowaniem |
| wsad archiwów wolny | `unar` jest jednowątkowy | `xargs -P N`, jeden proces na archiwum |

## 8. Weryfikacja wyniku

1. Kod wyjścia `unar`: 0 sukces, 1 problem (na przykład nierozpoznany format).
2. Komunikat `Successfully extracted to "…"` na końcu rozpakowania.
3. Liczba plików po rozpakowaniu zgodna z listą `lsar`.
4. Nazwy z polskimi znakami odtworzone poprawnie; w razie krzaków powtórz z `-e`.
5. Struktura katalogów zgodna z oczekiwaniem (`find wynik -maxdepth 2`).
6. Sumy kontrolne zawartości zapisane (`b3sum`), jeśli pliki idą dalej.
7. Wynik w `$TMPDIR`, nie w projekcie.

## 9. Wydajność

`unar` jest jednowątkowy, więc rozpakowanie dużego archiwum to koszt sekwencyjny. Przy wielu archiwach równoległość
uzyskasz pętlą powłoki z `&` albo `xargs -P N` (każde archiwum w osobnym procesie), nie samym `unar`. `lsar`, czyli
sama lista, jest tani i nadaje się do podglądu lub bramki przed kosztownym rozpakowaniem.

## 10. Pytania, które padają najczęściej

**Dlaczego `unar` utworzył dodatkowy katalog?**
Archiwum ma więcej niż jeden element w korzeniu. Użyj `-D`, jeśli zawartość ma trafić bezpośrednio do `-o`.

**Jak odczytać polskie nazwy ze starego archiwum DOS?**
`unar -e CP852 -o wynik archiwum`; dla starych polskich Windows `-e CP1250` (Windows-1250).

**Jak sprawdzić zawartość bez rozpakowania?**
`lsar archiwum`, a dla skryptów `lsar -j archiwum | jq …`.

**Czy `unar` zastąpi `7z`?**
Nie. Do popularnych formatów `7z`, `unzip` i `tar` są standardem. `unar` sięga tam, gdzie tamte zawodzą.

**Jak rozpakować wiele archiwów naraz?**
Pętlą z `-f` i osobnym katalogiem na archiwum (przepis 12), a dla równoległości `xargs -P`.

### 10.1. Czego nie robić

- Nie rozpakowuj archiwów klienta do katalogu projektu ani do katalogu domowego: używaj `$TMPDIR`.
- Nie uruchamiaj `unar` w pętli bez `-f`, `-r` albo `-s`: przy konflikcie nazw program pyta albo pomija plik.
- Nie wpisuj hasła do archiwum w wierszu poleceń w skryptach współdzielonych.
- Nie zakładaj kodowania nazw: sprawdź listę `lsar` przed rozpakowaniem.
- Nie ufaj rozszerzeniu pliku: `lsar` sprawdza rzeczywisty format.
- Nie rozpakowuj dużych archiwów bez sprawdzenia wolnego miejsca (`df -h "$TMPDIR"`).
- Nie traktuj ostrzeżenia GNUstep o słowniku Polish jako błędu rozpakowania.
- Nie przekazuj rozpakowanej zawartości dalej bez kontroli: archiwa z niepewnego źródła mogą zawierać niepożądane pliki.

### 10.2. Procedura rozpakowania archiwum o nieznanym kodowaniu

1. Wypisz zawartość bez opcji: `lsar archiwum 2>/dev/null`. Jeśli nazwy są czytelne, rozpakuj bez `-e`.
2. Jeśli nazwy mają krzaki, sprawdź kodowania: `lsar -e list`.
3. Wypróbuj `lsar -e CP1250 archiwum`, potem `-e CP852`, potem `-e ISO-8859-2`, aż polskie znaki będą poprawne.
4. Rozpakuj z wybranym kodowaniem: `unar -e CP852 -f -o "$TMPDIR/wynik" archiwum`.
5. Porównaj liczbę plików z listą z `lsar`.
6. Zapisz w raporcie wybrane kodowanie, żeby następne archiwum z tego samego źródła rozpakować od razu.

### 10.3. Ścieżka nauki

1. **Podgląd.** Przepisy 2 i 3: `lsar` i `lsar -j`; sprawdzenie, czy format jest rozpoznany (przepis 11).
2. **Rozpakowanie.** Przepisy 4 i 5: `unar -o`, struktura wyniku i liczba plików.
3. **Kodowanie nazw.** Przepis 6 i sekcja 5.2: `-e`, tabela kodowań.
4. **Katalog nadrzędny.** Przepisy 7 i 8: `-D`, `-d`, zachowanie dla archiwum z jednym plikiem.
5. **Konflikty nazw.** Przepisy 9 i 14: `-f`, `-s`; zasada, że w automatyzacji zawsze wybieraj jawnie.
6. **Wsad i integralność.** Przepisy 12 i 13: pętla po archiwach i manifest sum z `b3sum`.
7. **Opcje zaawansowane.** `references/opcje-unar-lsar.md`: archiwa zagnieżdżone, indeksy, hasła, zasoby macOS.

### 10.4. Dodatkowe pytania

**Co oznacza komunikat `Successfully extracted to`?**
Rozpakowanie się udało, a ścieżka w komunikacie wskazuje katalog z wynikiem, wraz z ewentualnym podkatalogiem
nazwanym jak archiwum.

**Czy `unar` zachowuje daty plików?**
Informacje o datach są w liście `lsar -j`; rozpakowanie odtwarza pliki z zawartością i nazwami, a szczegóły metadanych
sprawdź na rozpakowanym katalogu, jeśli mają znaczenie dla zlecenia.

**Co zrobić z archiwum, które `lsar` rozpoznał, ale `unar` rozpakowuje częściowo?**
Zapisz komunikaty błędów, sprawdź kod wyjścia i liczbę plików względem listy. Archiwum może być uszkodzone; poproś klienta o
nową kopię i porównaj sumy kontrolne po obu stronach.

**Jak zapewnić, że rozpakowane pliki są kompletne?**
Policz sumy `b3sum` na rozpakowanej zawartości (przepis 13) i porównaj liczbę plików z listą `lsar`.

## 11. Łączenie z innymi programami

- `7z`, `unzip`, `tar`: popularne archiwa; `unar` gdy zawodzą.
- `jq`: obróbka `lsar -j` (audyt zawartości archiwum).
- `find`, `xargs`: wsad archiwów i równoległość.
- `b3sum`, `sha256sum`: sumy kontrolne rozpakowanej zawartości.
- `exiftool`, `magick`: dalsza obróbka wypakowanych plików.

Typowy scenariusz: klient przysyła stare archiwum, `lsar` sprawdza format i zawartość, `unar -e` rozpakowuje z właściwym
kodowaniem, `b3sum` liczy manifest, a pliki idą do dalszej obróbki.

## 12. Licencja programu

`unar` i `lsar` (XADMaster): LGPL-2.1. Swobodne użycie, także komercyjne. Licencja programu nie obejmuje zawartości
rozpakowywanych archiwów, która pozostaje własnością ich autorów.

## 13. Pliki paczki

- `references/opcje-unar-lsar.md` — sięgnij, gdy rozpakowanie w skrypcie zachowuje się niespodziewanie: konflikty nazw, katalog nadrzędny, archiwa zagnieżdżone, indeksy, hasła i lista w JSON.
- `scripts/zrob-archiwa-testowe.py` — tworzy archiwa ZIP z polskimi nazwami do przepisów; użyj go, gdy potrzebujesz wejścia bez zewnętrznych plików.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unar` · danaco-id-0356 · plik `SKILL.md`
