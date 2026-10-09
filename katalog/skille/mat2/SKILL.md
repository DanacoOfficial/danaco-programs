---
name: mat2
description: "MAT2 (Metadata Anonymisation Toolkit 2) usuwa ukryte metadane (autor, GPS, oprogramowanie, komentarze, znaczniki czasu) z ponad 30 formatów plików naraz: zdjęcia (JPEG, PNG, TIFF, WebP, HEIC), PDF, dokumenty biurowe (DOCX, XLSX, PPTX, ODT, ODS, ODP), audio (MP3, FLAC, OGG, WAV), wideo (MP4, AVI) i archiwa. Sięgaj po ten skill przed wysyłką dowolnego pliku do klienta albo publikacją materiału na zewnątrz, gdy pada zlecenie: usuń metadane lub dane osobowe z pliku, wyczyść EXIF przed wysyłką, sprawdź czy plik nie zdradza lokalizacji lub autora, przygotuj plik do publikacji bez śladów wewnętrznych. Selektywną edycję pojedynczych pól robi exiftool."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program mat2: LGPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie mat2; pozostałe serwery: serwer MCP danaco-bezpieczenstwo, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0070
  program: mat2
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.14.0"
---

# mat2 — usuwanie metadanych przed publikacją i wysyłką

## 1. Do czego służy i kiedy go użyć

`mat2` (Metadata Anonymisation Toolkit 2) to narzędzie wiersza poleceń napisane w Pythonie (`libmat2`), które
wykrywa i usuwa metadane osadzone w plikach. To informacje niewidoczne na pierwszy rzut oka, a często
ujawniające więcej, niż powinny: autora dokumentu, dokładne współrzędne GPS zdjęcia, nazwę i wersję
oprogramowania, historię edycji, komentarze robocze, a w dokumentach biurowych nawet ślady poprzednich rewizji
i nazwy kont użytkowników. Narzędzie powstało do przygotowania plików przed przekazaniem na zewnątrz; rozwija je
m.in. zespół projektów Tor i Tails.

W praktyce agencyjnej to ostatni krok przed wysłaniem finalnego materiału klientowi albo publikacją. Użyj
`mat2`, gdy:

- plik wychodzi poza organizację (klient, prasa, konkurs, strona WWW);
- zdjęcie pochodzi z telefonu z aktywnym GPS;
- dokument Word lub PDF powstał w firmie i może nosić nazwisko pracownika, tytuł roboczy lub komentarze;
- trzeba sprawdzić, co plik zdradza, zanim ktokolwiek go wyśle (tryb `--show`);
- trzeba oczyścić całą paczkę materiałów różnych formatów jednym poleceniem.

Mocne strony:

- ponad 30 formatów jednym spójnym poleceniem;
- `--show` pokazuje, co zostanie usunięte, zanim cokolwiek usuniesz;
- domyślnie nie nadpisuje oryginału: tworzy kopię `plik.cleaned.rozszerzenie`;
- `--check-dependencies` ujawnia, które biblioteki pomocnicze są aktywne;
- praca w pełni lokalna, bez sieci, bez modeli AI, wyłącznie CPU.

Metadane takie jak GPS, imię i nazwisko autora czy identyfikator konta są w rozumieniu RODO danymi osobowymi.
Opis tej strony sprawy: `references/pulapki-i-przygotowanie-plikow.md`.

## 2. Kiedy innego programu

| Sytuacja | Program |
|---|---|
| precyzyjna kontrola pole po polu (zachowaj ICC, usuń tylko GPS) | `exiftool`, na przykład `exiftool -gps:all= plik.jpg` |
| tylko zdjęcia, szybka masowa operacja z jednoczesną kompresją | `exiftool -all= *.jpg` albo `caesiumclt` |
| niezależna weryfikacja, że czyszczenie zadziałało | `exiftool` po `mat2` |
| usunięcie treści widocznej (fragment tekstu w dokumencie) | nie jest zadaniem `mat2`; edycja dokumentu |
| usunięcie hasła z PDF przed czyszczeniem | `pdfcpu decrypt` |
| podział lub łączenie PDF | `qpdf` |

`mat2` działa binarnie: usuwa wszystko, co uzna za metadane, albo nic (wyjątkiem jest tryb `--lightweight`).
Odpowiada na pytanie „czy ten plik jest bezpieczny do wysłania”. `exiftool` odpowiada na pytanie „co dokładnie
zachować, a co usunąć”. Pierwsze narzędzie jest szybką, pewną bramką końcową, drugie służy do świadomego,
selektywnego zarządzania metadanymi w trakcie pracy nad materiałem.

## 3. Instalacja, zależności i warunki pracy

`/usr/bin/mat2` to pakiet systemowy (Debian i Ubuntu, `mat2` 0.14.0-1ubuntu1): skrypt Pythona wywołujący
`libmat2`, poza `/danaco-nexus/danaco-programs`. Test działania:

```bash
mat2 --version
mat2 --check-dependencies
```

Zależności potwierdzone poleceniem `--check-dependencies` na serwerze: Cairo, GLib/GdkPixbuf/PyGObject (obrazy),
Mutagen (audio), Poppler/PyGObject (PDF), a opcjonalnie Exiftool i Ffmpeg (audio i wideo). Wszystkie mają wartość
`yes`, czyli pełen zestaw formatów jest aktywny.

Warunki pracy:

- Katalog roboczy zadania to jedyne miejsce zapisu. `mat2` tworzy plik `.cleaned.*` obok oryginału w tym
  samym katalogu, chyba że użyjesz `--inplace`.
- `/danaco-nexus/danaco-programs`, `/usr` i `/etc` są tylko do odczytu; `mat2` niczego z nich nie potrzebuje poza samym
  uruchomieniem binarium.
- Sieć jest niepotrzebna. Limity `run_program` (600 s, 40 plików, 1,5 GB, 6000 znaków wyjścia z ostatniego
  wywołania) są dla tego narzędzia praktycznie nieosiągalne: nawet duże pliki wideo i PDF czyszczą się w
  czasie liczonym w pojedynczych sekundach.
- Typowe pliki klienckie (JPEG, PNG, PDF kilkudziesięciu KB) czyszczą się w ułamkach sekundy. `nice`, `ionice` i
  `timeout` są niepotrzebne.

Zmiana wersji: starsze wersje izolowały parsowanie plików w piaskownicy `bubblewrap`, a flaga `--no-sandbox` ją
wyłączała. W wersji 0.14.0 piaskownicę z projektu usunięto; flaga nadal istnieje, wypisuje
`DeprecationWarning: sandboxing support has been removed` i nie zmienia działania. Nie dodawaj jej.

## 4. Opcje

Składnia: `mat2 [opcje] PLIK [PLIK...]`.

| Opcja | Działanie |
|---|---|
| `mat2 PLIK [PLIK...]` | wyczyść: tworzy `plik.cleaned.rozszerzenie` obok oryginału |
| `-s`, `--show` | nie zmienia pliku: wypisuje wykryte metadane per plik |
| `-l`, `--list` | pełna lista obsługiwanych formatów (typ MIME i rozszerzenia) |
| `--check-dependencies` | status bibliotek pomocniczych |
| `-L`, `--lightweight` | usuwa tylko część metadanych: szybszy, płytszy przebieg |
| `--inplace` | czyści bez kopii, nadpisuje oryginał; nieodwracalne |
| `--unknown-members POLITYKA` | co robić z nieznanymi składnikami archiwów typu ZIP: `abort`, `omit`, `keep` |
| `-V`, `--verbose` | więcej szczegółów o przebiegu |
| `--no-sandbox` | przestarzała, bez efektu w wersji 0.14.0 |

Dwie decyzje, które trzeba podjąć przy każdym zleceniu:

1. **Tryb pełny czy lekki.** Pełny (domyślny) usuwa wszystkie wykryte metadane, ale re-koduje obraz, więc plik
   wynikowy bywa większy od oryginału. `--lightweight` jest szybszy i zachowuje rozmiar, ale czyści tylko część
   danych. Do danych osobowych i lokalizacji zawsze tryb pełny.
2. **Kopia czy nadpisanie.** Domyślna kopia jest bezpieczna. `--inplace` stosuj tylko na kopii materiału, bo nie
   ma mechanizmu cofnięcia.

Szczegóły formatów, zależności i polityk archiwów: `references/formaty-i-opcje.md`.

### 4.1. Jak czytać wynik --show

`mat2 --show` drukuje tekst, nie JSON. Przy wielu plikach każdy z nich zaczyna się nagłówkiem
`[+] Metadata for ...:`, a pod nim leżą wiersze `Pole: wartość`. Do automatycznego raportu audytu sparsuj ten
format samodzielnie (`grep`, `awk`).

Pola wykryte w próbach na serwerze:

| Plik | Wykryte pola |
|---|---|
| JPEG z GPS | `Artist`, `Comment`, `GPSLatitude`, `GPSLongitude`, `GPSPosition`, `Software`, `GPSVersionID`, `YCbCrPositioning` |
| PDF | `Author`, `Title` oraz blok XMP (`dc:title`, `pdf:Author` zagnieżdżone w XML) |

Pole `GPSPosition` to pełne współrzędne w jednym wierszu. Jego obecność oznacza, że zdjęcie wskazuje miejsce.

### 4.2. Wyniki prób

Próby na plikach wygenerowanych `magick` i otagowanych `exiftool`, serwer o 32 wątkach:

| Operacja | Czas | Rozmiar przed | Rozmiar po |
|---|---|---|---|
| czyszczenie JPEG, tryb pełny | 0,267 s | 18 357 B | 26 355 B |
| czyszczenie JPEG, `--lightweight` | poniżej 0,01 s | 18 357 B | 18 042 B |
| czyszczenie PDF | poniżej 1 s | 11 296 B | 5018 B |
| `--inplace` na JPEG | poniżej 1 s | — | plik pod tą samą nazwą |

Wszystkie testowane pliki (JPEG ok. 20 KB, PNG kilkaset bajtów, PDF ok. 11 KB) czyszczą się poniżej 0,3 s. Dla
dużych plików audio i wideo (dziesiątki do setek MB) spodziewaj się sekund, nie minut: `mat2` operuje na
strukturze kontenera i nie transkoduje treści.

### 4.3. Scenariusze zleceń

| Zlecenie | Polecenie |
|---|---|
| „sprawdź, co zdjęcie zdradza” | `mat2 --show zdjecie.jpg` |
| „wyślij zdjęcia klientowi bez GPS” | `mat2 zdjecie.jpg`, wyślij `zdjecie.cleaned.jpg` |
| „przygotuj paczkę materiałów” | `bash $SKILL_DIR/scripts/czysc-katalog.sh katalog` |
| „PDF bez autora” | `mat2 oferta.pdf`, weryfikacja `exiftool` |
| „szybka kosmetyka dużej liczby plików” | `mat2 --lightweight pliki` |
| „zostaw tylko licencję, usuń resztę” | nie `mat2`; `exiftool` z listą pól |
| „czy ten format jest obsługiwany” | `mat2 -l` |
| „plik chroniony hasłem” | zdjąć hasło, `mat2`, nałożyć hasło (przepis 14) |

### 4.4. Kopia a nadpisanie

- Domyślnie `mat2 plik.ext` tworzy `plik.cleaned.ext` obok oryginału. Oryginał zostaje, więc pierwsza próba na
  nieznanym pliku jest bezpieczna.
- `--inplace` czyści bez kopii i nadpisuje oryginał. Operacja jest nieodwracalna: program nie ma mechanizmu
  cofnięcia. Na jedynym egzemplarzu materiału (skan podpisanej umowy, oryginał od klienta bez kopii) nie używaj
  `--inplace`; pracuj na kopii wykonanej wcześniej własnym narzędziem.
- `--show` (`-s`) niczego nie zmienia i jest właściwym pierwszym krokiem przy każdym nieznanym pliku.

### 4.5. Nieznane składniki archiwów

Opcja `--unknown-members POLITYKA` dotyczy formatów opartych na ZIP (DOCX, ODT, EPUB), które zawierają
nietypowe, nierozpoznane wewnętrzne pliki:

| Polityka | Zachowanie |
|---|---|
| `abort` | domyślna: przerywa czyszczenie takiego pliku zamiast ryzykować utratę nieznanej zawartości |
| `omit` | pomija nierozpoznane składniki, usuwając je z wyniku |
| `keep` | zachowuje nierozpoznane składniki bez zmian, a więc razem z ich ewentualnymi metadanymi |

Dla dokumentów biurowych z niestandardowymi wtyczkami lub makrami najpierw wykonaj `--show` i dopiero potem
wybierz politykę. `keep` zostawia nieznane składniki w całości, więc nie gwarantuje usunięcia metadanych z nich.

### 4.6. Przykładowe polecenia

Poniższe wywołania są ilustracją i nie są uruchamiane przez test.

```bash
mat2 --show *.jpg
mat2 zdjecie.jpg plan.pdf umowa.docx
mat2 --lightweight --verbose duzy-katalog
mat2 -l
```

Pierwszy wiersz robi audyt wszystkich zdjęć w katalogu, drugi czyści trzy pliki różnych formatów, trzeci pokazuje
szczegóły przebiegu w trybie lekkim, czwarty wypisuje obsługiwane formaty.

## 5. Formaty

Polecenie `mat2 -l` wypisuje 35 typów MIME. Grupy:

- obrazy: JPEG, PNG, GIF, BMP, TIFF, WebP, HEIC, SVG, PPM;
- dokumenty: PDF, DOCX, XLSX, PPTX, ODT, ODS, ODP, ODG, ODI, ODF, ODC, EPUB, XHTML, HTML, CSS, TXT;
- audio: MP3, FLAC, OGG/Opus, WAV, AIFF;
- wideo: MP4, AVI, WMV;
- archiwa: ZIP, TAR, TORRENT.

Format spoza listy kończy się błędem `[-] plik's format (None) is not supported` bez żadnej modyfikacji pliku.
Przed czyszczeniem paczki od klienta uruchom `mat2` na wszystkim i zbierz pliki bez wsparcia.

## 6. Przepisy

Przepisy uruchamiane zaczynają się od skryptu `$SKILL_DIR/scripts/przygotuj-pliki.sh`, który tworzy pliki
testowe z metadanymi: `zdjecie.jpg` (autor Jan Kowalski, komentarz „dane wewnetrzne klienta”, oprogramowanie
„Danaco Nexus Test” i GPS Warszawy) z kopiami `lekki.jpg`, `naklient.jpg`, `partia1.jpg`, a także `partia2.png`
i `oferta.pdf` (autor i tytuł).

**Przepis 1. Wersja programu**

```bash przepis
mat2 --version
# oczekiwane: 0.14.0
```

**Przepis 2. Co plik zdradza, zanim cokolwiek zmienisz**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mat2 --show zdjecie.jpg
# oczekiwane: Jan Kowalski
# oczekiwane: GPS
```

To pierwszy krok każdej realnej pracy z tym narzędziem: pokazuje skalę problemu bez ryzyka. W próbie wynik
zawierał autora, komentarz, współrzędne GPS (szerokość, długość, pozycja złożona), oprogramowanie oraz pola
techniczne EXIF.

**Przepis 3. Czyszczenie zdjęcia z kopią**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mat2 zdjecie.jpg
test -s zdjecie.cleaned.jpg && test -s zdjecie.jpg && echo kopia-powstala
# oczekiwane: kopia-powstala
```

Czas w próbie: 0,267 s. Oryginał pozostaje nietknięty. Plik wynikowy był większy od oryginału (26 355 B wobec
18 357 B), bo tryb pełny re-koduje obraz własną biblioteką.

**Przepis 4. Weryfikacja niezależnym narzędziem**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mat2 zdjecie.jpg
exiftool zdjecie.cleaned.jpg | grep -E "Artist|GPS|Software|Comment" || echo brak-metadanych
# oczekiwane: brak-metadanych
```

Nigdy nie polegaj wyłącznie na komunikacie `mat2` o sukcesie. `exiftool` to inny parser, więc zgodny wynik z
obu programów daje realną pewność.

**Przepis 5. PDF z metadanymi dokumentu**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mat2 --show oferta.pdf
mat2 oferta.pdf
exiftool oferta.cleaned.pdf | grep -E "Author|Title" || echo pdf-czysty
# oczekiwane: Jan Kowalski
# oczekiwane: pdf-czysty
```

PDF potrafi nosić te same dane w dwóch niezależnych miejscach: w słowniku Info i w strumieniu XMP. `mat2` czyści
oba naraz. W próbie plik po czyszczeniu był mniejszy (5018 B z 11 296 B), bo usunięty blok XMP był objętościowo
znaczący.

**Przepis 6. Tryb lekki**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mat2 --lightweight lekki.jpg
test -s lekki.cleaned.jpg && echo plik-utworzony
# oczekiwane: plik-utworzony
```

W próbie czas był krótszy niż 0,01 s, a plik niemal tego samego rozmiaru co oryginał (18 042 B wobec 18 357 B).
Tryb lekki usuwa tylko część metadanych. Do materiałów wrażliwych używaj trybu pełnego.

**Przepis 7. Czyszczenie w miejscu, bez kopii**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mat2 --inplace naklient.jpg
exiftool naklient.jpg | grep -E "Artist|GPS" || echo brak-metadanych
test ! -e naklient.cleaned.jpg && echo bez-kopii
# oczekiwane: brak-metadanych
# oczekiwane: bez-kopii
```

Plik zostaje pod oryginalną nazwą, a dane znikają bezpowrotnie. Używaj świadomie.

**Przepis 8. Wiele plików różnych formatów jednym poleceniem**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mat2 partia1.jpg partia2.png
test -s partia1.cleaned.jpg && test -s partia2.cleaned.png && echo oba-pliki
# oczekiwane: oba-pliki
```

`mat2` rozpoznaje typ każdego pliku niezależnie, po zawartości.

**Przepis 9. Katalog podany wprost**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mkdir podkatalog
cp zdjecie.jpg podkatalog/w_katalogu.jpg
mat2 podkatalog
test -s podkatalog/w_katalogu.cleaned.jpg && echo katalog-wyczyszczony
# oczekiwane: katalog-wyczyszczony
```

`mat2` sam wchodzi do podanego katalogu, bez rozwijania globu przez powłokę.

**Przepis 10. Wsad bez podwójnego czyszczenia**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mkdir paczka
cp partia1.jpg partia2.png paczka/
bash $SKILL_DIR/scripts/czysc-katalog.sh paczka
bash $SKILL_DIR/scripts/czysc-katalog.sh paczka
# oczekiwane: wyczyszczono=2 bledy=0
```

Skrypt pomija pliki `*.cleaned.*`, więc drugie uruchomienie nie tworzy nazw `*.cleaned.cleaned.*`. Pierwsze
uruchomienie czyści dwa pliki, drugie — również dwa oryginały, bo kopie są pomijane.

**Przepis 11. Audyt wielu plików przed wysyłką**

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-pliki.sh
mat2 --show partia1.jpg partia2.png
# oczekiwane: Metadata for
```

Osobny nagłówek `[+] Metadata for ...:` dla każdego pliku. To bramka audytu całego katalogu bez modyfikowania
czegokolwiek.

**Przepis 12. Format nieobsługiwany**

```bash przepis
echo tekst > plik.xyz123
mat2 plik.xyz123 2>&1 | grep -o "is not supported"
# oczekiwane: is not supported
```

Błąd jest natychmiastowy i czytelny, a plik pozostaje nietknięty.

**Przepis 13. Lista formatów i zależności**

```bash przepis
mat2 -l | grep -q "image/jpeg" && echo jpeg-na-liscie
mat2 --check-dependencies
# oczekiwane: jpeg-na-liscie
# oczekiwane: Mutagen
```

**Przepis 14. PDF zabezpieczony hasłem**

```bash przepis-bez-uruchomienia
# powód: wymaga programu pdfcpu; wynik błędu zależy od wersji i nie jest zweryfikowany w tym skillu na nowo
pdfcpu encrypt --force -k 128 --upw "tajne123" --opw "admin123" oferta.pdf oferta_chroniona.pdf
mat2 --show oferta_chroniona.pdf
pdfcpu decrypt --upw "tajne123" oferta_chroniona.pdf jawny.pdf
mat2 jawny.pdf
```

Zaobserwowano, że `mat2` na zaszyfrowanym PDF kończy się błędem `something went wrong when processing` bez opisu
przyczyny. Najpierw zdejmij hasło, potem czyść, a ewentualne szyfrowanie nałóż na wyczyszczonej wersji.

**Przepis 15. Polityka dla nierozpoznanych składników archiwów**

```bash przepis-bez-uruchomienia
# powód: wymaga dokumentu ZIP z nierozpoznanym składnikiem, którego przepis nie tworzy
mat2 --unknown-members omit dokument.docx
```

## 7. Procedura przed wysyłką materiału

1. Zbierz pliki do wysłania w jednym katalogu.
2. Zrób kopię katalogu własnym narzędziem, jeśli jakikolwiek plik nie ma innego egzemplarza.
3. Uruchom `mat2 --show` na wszystkich plikach i zapisz, które pola zostały wykryte. To audyt wejściowy.
4. Uruchom czyszczenie: `bash $SKILL_DIR/scripts/czysc-katalog.sh katalog`. Zwraca `wyczyszczono=N bledy=M`.
5. Sprawdź, czy wszystkie pliki zostały obsłużone: `bledy=0`. Pliki bez wsparcia obsłuż osobno (`exiftool`).
6. Zweryfikuj wyniki `exiftool` (przepis 4) i uruchom `mat2 --show` na plikach `*.cleaned.*`. Nie powinny
   zgłosić metadanych.
7. Wyślij pliki `*.cleaned.*` (albo zmień nazwy na docelowe), a nie oryginały.
8. Zapisz w raporcie, które pola usunięto i jakie pliki wymagały obsługi poza `mat2`.

Kolejność w potoku obróbki: obróbka właściwa, finalna kompresja, na końcu `mat2`, żeby żaden kolejny program nie
dopisał metadanych z powrotem. Dokumenty z `libreoffice`, `weasyprint` i `scribus` czyść po eksporcie.

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik po czyszczeniu większy od oryginału | tryb pełny re-koduje obraz | kompresja jako osobny krok; `--lightweight` dla materiałów niewrażliwych |
| `plik.cleaned.cleaned.jpg` | glob dopasował wynik poprzedniego uruchomienia | `scripts/czysc-katalog.sh` |
| oryginał zniknął | użyto `--inplace` | brak cofnięcia; kopia przed operacją |
| `something went wrong` bez opisu | PDF zaszyfrowany hasłem | zdjąć hasło, wyczyścić, zaszyfrować ponownie |
| `format (None) is not supported` | format spoza listy | inne narzędzie dla tego pliku |
| zostają dane o autorze | czyszczenie tylko jednej warstwy | `mat2` czyści Info i XMP razem; zweryfikuj `exiftool` |
| nie da się zachować jednego pola | `mat2` działa binarnie | `exiftool` z jawną listą pól do usunięcia |
| `DeprecationWarning` po `--no-sandbox` | piaskownica usunięta w 0.14.0 | usuń flagę |
| brak wyjścia JSON | `--show` drukuje tekst | parsuj format `klucz: wartość` |

Pełny opis każdej pułapki: `references/pulapki-i-przygotowanie-plikow.md`.

## 9. Weryfikacja wyniku

1. Kod wyjścia: `mat2 plik.jpg || echo BLAD-CZYSZCZENIA`; w skryptach wsadowych pojedynczy nieobsługiwany format
   nie powinien przejść niezauważony.
2. Obecność kopii: `test -s plik.cleaned.jpg`.
3. Niezależny parser: `exiftool plik.cleaned.jpg` bez pól `Artist`, `GPS`, `Software`, `Comment`.
4. Dla PDF: `exiftool plik.cleaned.pdf` bez pól `Author` i `Title`.
5. Ponowny `mat2 --show plik.cleaned.ext` nie powinien wypisywać metadanych.
6. Zawartość widoczna: otwórz wynik i sprawdź, że nie zniknęły warstwy ani komentarze, na których klientowi
   zależy. Niektóre formaty tracą przy czyszczeniu takie elementy.

## 10. Licencja programu

`mat2` (pakiet Debian i Ubuntu 0.14.0-1ubuntu1) jest udostępniony na licencji LGPL w wersji 3 lub późniejszej;
pełny tekst w `/usr/share/doc/mat2/copyright`. Bibliotekę `libmat2` można używać i linkować swobodnie także w
oprogramowaniu komercyjnym. Warunki LGPL o udostępnianiu zmian dotyczą modyfikacji samej biblioteki, a nie
programu, który ją wywołuje jako zewnętrzne narzędzie, tak jak robi to serwer Nexus. Biblioteki systemowe, z
których korzysta `mat2` (Poppler, Mutagen, GdkPixbuf, Cairo), mają własne, niezależne licencje otwarte. Pliki
wynikowe są zwykłymi plikami użytkownika bez dodatkowych zastrzeżeń.

## 11. Pliki paczki

- `references/formaty-i-opcje.md` — sięgnij, gdy trzeba ustalić, czy format klienta jest obsługiwany, wybrać tryb pełny lub lekki, kopię lub nadpisanie, albo politykę dla nierozpoznanych składników archiwów.
- `references/pulapki-i-przygotowanie-plikow.md` — sięgnij przy planowaniu całego procesu przed wysyłką, przy błędzie bez opisu, przy zaszyfrowanym PDF i gdy trzeba uzasadnić czyszczenie względem danych osobowych.
- `scripts/przygotuj-pliki.sh` — tworzy pliki testowe z metadanymi do przepisów; użyj go, gdy potrzebujesz wejścia bez zewnętrznych plików.
- `scripts/czysc-katalog.sh` — czyści wszystkie pliki katalogu z pominięciem `*.cleaned.*`; użyj go przy wsadzie, żeby uniknąć podwójnego czyszczenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mat2` · danaco-id-0070 · plik `SKILL.md`
