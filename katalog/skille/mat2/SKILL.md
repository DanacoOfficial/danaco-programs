---
name: mat2
description: "MAT2 (Metadata Anonymisation Toolkit 2) — usuwa ukryte metadane (autor, GPS, oprogramowanie, komentarze, znaczniki czasu) z ponad 30 formatów plików naraz: zdjęcia (JPEG, PNG, TIFF, WebP, HEIC), PDF, dokumenty biurowe (DOCX, XLSX, PPTX, ODT/ODS/ODP), audio (MP3, FLAC, OGG, WAV), wideo (MP4, AVI) i archiwa. Sięgaj po ten skill przed wysyłką dowolnego pliku do klienta albo publikacją materiału na zewnątrz, gdy pada „usuń metadane/dane osobowe z pliku\", „wyczyść EXIF przed wysyłką\", „sprawdź czy plik nie zdradza lokalizacji/autora\", „przygotuj plik do publikacji bez śladów wewnętrznych\"."
license: mat2 — LGPL wersji 3 lub późniejszej (LGPL-3+), pełny tekst w /usr/share/doc/mat2/copyright. Biblioteka libmat2 może być używana i linkowana swobodnie także w oprogramowaniu komercyjnym; modyfikacje samej biblioteki (nie programu ją wywołującego) podlegają warunkom LGPL o udostępnieniu zmian.
---

# mat2 — usuwanie metadanych przed publikacją/wysyłką

## 1. Do czego służy i kiedy sięgać

`mat2` (Metadata Anonymisation Toolkit 2) to narzędzie wiersza poleceń napisane w Pythonie
(`libmat2`), które **wykrywa i usuwa metadane** osadzone w plikach — informacje niewidoczne na pierwszy
rzut oka, ale często ujawniające więcej, niż powinny: autora dokumentu, dokładne współrzędne GPS zdjęcia,
nazwę i wersję oprogramowania, historię edycji, komentarze robocze, a w dokumentach biurowych nawet ślady
poprzednich rewizji czy nazwy kont użytkowników w systemie klienta. To narzędzie stworzone specjalnie do
**przygotowania plików przed przekazaniem na zewnątrz** — dla dziennikarzy, aktywistów i każdego, kto nie
chce, by plik „zdradzał" więcej niż zamierzona treść (projekt rozwijany m.in. przez zespół Tor/Tails).

W praktyce agencyjnej na serwerze Nexusa to **ostatni krok przed wysłaniem finalnego materiału klientowi
albo publikacją**: zdjęcie zrobione telefonem z aktywnym GPS, dokument Word z nazwiskiem pracownika i
komentarzami recenzyjnymi w historii, PDF wyeksportowany z tytułem roboczym projektu — wszystko to trafia
na zewnątrz z ukrytymi danymi, jeśli nikt świadomie ich nie usunie.

**Kontekst prawny (RODO/GDPR):** współrzędne GPS w zdjęciu, imię i nazwisko autora w dokumencie czy
identyfikator konta w metadanych pliku to w rozumieniu RODO **dane osobowe** — mogą pozwolić na
identyfikację konkretnej osoby albo lokalizacji, w której powstał materiał (np. adres domowy z EXIF
zdjęcia zrobionego w biurze pracownika). Czyszczenie metadanych przed przekazaniem pliku poza organizację
(klientowi, do publikacji, do konkursu, do prasy) to praktyczny element minimalizacji danych — jednej z
zasad przetwarzania danych osobowych — niezależnie od tego, czy plik trafia do UE czy poza nią.

**Mocne strony:**
- **Ponad 30 formatów** jednym spójnym poleceniem — obrazy, PDF, pełny pakiet biurowy (DOCX/XLSX/PPTX,
  ODT/ODS/ODP), audio, wideo, archiwa i pliki tekstowe/HTML (pełna lista w sekcji 3).
- **`--show`** pokazuje dokładnie, co zostanie usunięte, **zanim** cokolwiek usuniesz — bramka
  jakości/audytu przed samą operacją.
- Domyślnie **nie nadpisuje oryginału** — tworzy kopię `plik.cleaned.rozszerzenie`, więc pierwsza próba
  na nieznanym pliku jest bezpieczna.
- `--check-dependencies` ujawnia, które biblioteki pomocnicze (Poppler, Mutagen, GdkPixbuf, Cairo) są
  aktywne — część formatów działa tylko z pełnym zestawem zależności.
- Prosta integracja w skryptach wsadowych: wiele plików jednym wywołaniem, kod wyjścia sygnalizuje
  powodzenie.

**Kiedy NIE używać i czym zastąpić:**
- **Precyzyjna, selektywna kontrola** — zachowaj profil ICC, usuń tylko GPS, zostaw resztę EXIF →
  `exiftool` daje znacznie drobniejszą kontrolę pole po polu (`exiftool -gps:all= plik.jpg`); `mat2`
  działa binarnie: usuwa **wszystko**, co uzna za metadane, albo nic (poza trybem `--lightweight`, patrz
  sekcja 3). Innymi słowy: `mat2` odpowiada na pytanie „czy ten plik jest bezpieczny do wysłania na
  zewnątrz", `exiftool` na pytanie „co dokładnie chcę zachować, a co usunąć" — pierwsze narzędzie do
  szybkiej, pewnej bramki końcowej, drugie do świadomego, selektywnego zarządzania metadanymi w trakcie
  pracy nad materiałem.
- **Tylko zdjęcia, szybka masowa operacja z dodatkową kompresją naraz** → `exiftool -all= *.jpg` albo
  `caesiumclt` z opcją zachowania/usunięcia EXIF są szybsze i łączą krok czyszczenia z optymalizacją
  rozmiaru w jednym przebiegu.
- **Weryfikacja, czy czyszczenie faktycznie zadziałało** → zawsze dogrywaj `exiftool` jako niezależną
  kontrolę po `mat2` (różne biblioteki, różne parsery — podwójna weryfikacja jest tańsza niż wyciek danych
  klienta).
- **Usuwanie treści widocznej** (np. fragmentu tekstu w dokumencie) — to nie jest zadanie `mat2`, który
  rusza wyłącznie metadanymi, nie treścią głównego dokumentu.

## 2. Uruchamianie na serwerze Nexusa

```
mat2 --version
# mat2 0.14.0
mat2 --check-dependencies
```

`/usr/bin/mat2` — pakiet systemowy (Debian/Ubuntu `mat2` 0.14.0-1ubuntu1, skrypt Pythona wywołujący
`libmat2`), poza `/danaco/programy`. Zależności potwierdzone `--check-dependencies` na serwerze: Cairo,
Exiftool (opcjonalnie — wzbogaca metadane wykrywane w niektórych formatach), Ffmpeg (opcjonalnie, audio/
wideo), GLib/GdkPixbuf/PyGObject (obrazy), Mutagen (audio), Poppler/PyGObject (PDF) — wszystkie oznaczone
`yes`, czyli pełen zestaw formatów jest aktywny. Program nie potrzebuje modeli AI, nie łączy się z siecią,
praca w pełni bezokienna, wyłącznie CPU. Operacje na pojedynczych plikach (JPEG, PNG, PDF kilkudziesięciu
KB) trwają ułamki sekundy — `nice`/`ionice`/`timeout` niepotrzebne przy typowych rozmiarach plików
klienckich.

**Ważna zmiana wersji potwierdzona testem:** starsze wersje `mat2` izolowały parsowanie plików wewnątrz
piaskownicy `bubblewrap` (flaga `--no-sandbox` ją wyłączała). W wersji **0.14.0 zainstalowanej na
serwerze mechanizm bubblewrap został z projektu całkowicie usunięty** — flaga `--no-sandbox` nadal
istnieje w CLI, ale przy użyciu wypisuje `DeprecationWarning: sandboxing support has been removed` i **nie
zmienia zachowania programu**. Nie ma potrzeby jej dodawać; zwykłe `mat2 plik` działa identycznie.

**Warunki pracy agenta:** katalog roboczy zadania to jedyne miejsce zapisu (`mat2` tworzy plik
`.cleaned.*` obok oryginału w tym samym katalogu, chyba że użyjesz `--inplace`); `/danaco/programy`,
`/usr`, `/etc` tylko do odczytu — bez znaczenia, `mat2` nie potrzebuje niczego z tych ścieżek poza samym
uruchomieniem binarium; sieć niepotrzebna (praca w pełni lokalna); limity `run_program` (600 s, 40
plików, 1,5 GB, 6000 znaków wyjścia z ostatniego wywołania) praktycznie nieosiągalne dla tego narzędzia —
nawet duże pliki wideo/PDF czyszczą się w czasie liczonym w pojedynczych sekundach.

## 3. Przegląd opcji i formatów

| Opcja | Działanie |
|---|---|
| `mat2 PLIK [PLIK...]` | wyczyść — tworzy `plik.cleaned.rozszerzenie` obok oryginału |
| `-s, --show` | **nie zmienia pliku** — wypisuje wykrytą „szkodliwą" metadanę per plik |
| `-l, --list` | pełna lista obsługiwanych formatów (typ MIME + rozszerzenia) |
| `--check-dependencies` | status bibliotek pomocniczych (które formaty są w pełni obsłużone) |
| `-L, --lightweight` | usuwa **tylko część** metadanych (szybszy, płytszy przebieg — patrz przepis 8) |
| `--inplace` | czyść **bez kopii** — nadpisuje oryginał; nieodwracalne, używaj świadomie |
| `--unknown-members POLICY` | co robić z nieznanymi składnikami archiwów typu zip (`abort`\|`omit`\|`keep`) |
| `-V, --verbose` | więcej szczegółów o przebiegu |
| `--no-sandbox` | **przestarzała, bez efektu** w wersji 0.14.0 (patrz sekcja 2) |

**Obsługiwane formaty (potwierdzone `mat2 -l` na serwerze, 35 typów MIME):** obrazy — JPEG, PNG, GIF,
BMP, TIFF, WebP, HEIC, SVG, PPM; dokumenty — PDF, DOCX, XLSX, PPTX, ODT, ODS, ODP, ODG, ODI, ODF, ODC,
EPUB, XHTML, HTML, CSS, TXT; audio — MP3, FLAC, OGG/Opus, WAV, AIFF; wideo — MP4, AVI, WMV; archiwa —
ZIP, TAR, TORRENT. Format spoza tej listy kończy się czytelnym błędem `[-] plik's format (None) is not
supported` bez żadnej modyfikacji pliku.

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/mat2/` na plikach testowych wygenerowanych `magick` i otagowanych `exiftool`
(GPS Warszawy, autor fikcyjny, komentarz „dane wewnętrzne klienta"). Serwer testowy: 32 wątki, operacje
poniżej sekundy dla wszystkich testowanych plików.

**1. Sprawdzenie, co plik zdradza, zanim cokolwiek zmienisz**
```
mat2 --show zdjecie.jpg
```
Wynik próby: lista pełna — `Artist: Jan Kowalski`, `Comment: dane wewnetrzne klienta`, `GPSLatitude`,
`GPSLongitude`, `GPSPosition` (pełne współrzędne złożone), `Software: Danaco Nexus Test`,
`GPSVersionID`, `YCbCrPositioning`. To pierwszy krok każdej realnej pracy z tym narzędziem — pokazuje
dokładnie skalę problemu przed decyzją o czyszczeniu, bez ryzyka.

**2. Czyszczenie zdjęcia JPEG (domyślnie, z kopią)**
```
mat2 zdjecie.jpg
```
Wynik próby: **0,267 s**, powstał `zdjecie.cleaned.jpg` (26 355 B, oryginał 18 357 B pozostał
nietknięty). **Plik wynikowy jest większy od oryginału** — `mat2` re-koduje obraz przez własną bibliotekę
zamiast chirurgicznie wycinać tylko segmenty EXIF, więc rozmiar końcowy zależy od jej ustawień kompresji,
nie od oryginalnego kodera. Do materiału, gdzie liczy się też rozmiar pliku, dogrywaj kompresję jako
kolejny krok (`caesiumclt`/`jpegoptim`/`oxipng` — patrz sekcja 6).

**3. Weryfikacja niezależnym narzędziem po czyszczeniu**
```
exiftool zdjecie.cleaned.jpg | grep -E "Artist|GPS|Software|Comment"
```
Wynik próby: **brak jakiegokolwiek dopasowania** — wszystkie cztery kategorie danych z przepisu 1
faktycznie zniknęły. Nigdy nie polegaj wyłącznie na komunikacie samego `mat2` o sukcesie — niezależna
kontrola innym parserem (`exiftool`) wychwyci ewentualne pole, które jeden z dwóch programów interpretuje
inaczej.

**4. Czyszczenie PDF-a z metadanymi dokumentu**
```
mat2 --show oferta.pdf
mat2 oferta.pdf
```
Wynik próby: `--show` ujawnił `Author: Jan Kowalski`, `Title: Oferta wewnetrzna - tajne` **oraz** pełny
blok XMP w metadanych (`dc:title`, `pdf:Author` zagnieżdżone w XML) — PDF potrafi nosić te same dane w
**dwóch niezależnych miejscach** (słownik Info i strumień XMP) i `mat2` czyści oba naraz. Po czyszczeniu
(`oferta.cleaned.pdf`, 5018 B z 11 296 B — tu za to **mniejszy**, bo usunięty blok XMP był objętościowo
znaczący) `exiftool oferta.cleaned.pdf` nie zwraca już `Author`/`Title`.

**5. Tryb `--lightweight` — szybszy, płytszy przebieg**
```
mat2 --lightweight lekki.jpg
```
Wynik próby: **<0,01 s**, `lekki.cleaned.jpg` 18 042 B (niemal identyczny rozmiar do oryginału 18 357 B,
w przeciwieństwie do pełnego czyszczenia w przepisie 2). Tryb lekki usuwa **tylko część** metadanych bez
pełnego re-kodowania — szybszy i zachowuje rozmiar bliższy oryginałowi, kosztem mniej dokładnego
czyszczenia. Do materiałów naprawdę wrażliwych (dane osobowe, lokalizacja) używaj trybu **pełnego**
(domyślnego); `--lightweight` do masowej, szybkiej „kosmetyki" plików bez twardych wymagań prywatności.

**6. Czyszczenie w miejscu, bez kopii (`--inplace`)**
```
mat2 --inplace naklient.jpg
```
Wynik próby: **plik pozostał pod oryginalną nazwą** `naklient.jpg`, ale `exiftool` po operacji nie
znajduje już `Artist`/`GPS` — czyszczenie nadpisało oryginał bezpowrotnie. Używaj świadomie: bez kopii
zapasowej nie ma odwrotu, jeśli plik był jedynym egzemplarzem materiału.

**7. Czyszczenie wielu plików różnych formatów jednym poleceniem**
```
mat2 partia1.jpg partia2.png
```
Wynik próby: **oba pliki przetworzone w jednym wywołaniu** (`partia1.cleaned.jpg`, `partia2.cleaned.png`)
mimo różnych formatów źródłowych — `mat2` rozpoznaje typ każdego pliku niezależnie po zawartości, nie po
rozszerzeniu z góry ustalonym dla całego wywołania. Naturalny sposób czyszczenia całej paczki materiałów
przed wysyłką jednym poleceniem zamiast pętli.

**8. `mat2` przyjmuje też ścieżkę katalogu bezpośrednio**
```
mat2 podkatalog
```
Wynik próby: plik `w_katalogu.jpg` wewnątrz `podkatalog/` został wyczyszczony bez rozwijania globu przez
powłokę — `mat2` sam wchodzi do podanego katalogu. **Pułapka przy łączeniu z globem w kolejnym kroku:**
uruchomienie zaraz potem `mat2 podkatalog/*.jpg` dopasowuje **także** świeżo utworzony
`w_katalogu.cleaned.jpg`, produkując `w_katalogu.cleaned.cleaned.jpg` — nieszkodliwe (podwójnie czysty
plik), ale marnujące czas i miejsce. W skryptach wsadowych czyszczących powtórnie ten sam katalog filtruj
pattern, żeby pomijać pliki już zawierające `.cleaned.` w nazwie.

**9. `--show` na wielu plikach naraz (audyt przed wysyłką całej paczki)**
```
mat2 --show partia1.jpg partia2.png
```
Wynik próby: osobny nagłówek `[+] Metadata for ...:` per plik z pełną listą wykrytych pól — jedno
polecenie jako bramka audytu całego katalogu materiałów przed decyzją o wysyłce, bez modyfikowania
niczego.

**10. Sprawdzenie zależności przed poleganiem na mniej typowym formacie**
```
mat2 --check-dependencies
```
Wynik próby: `Cairo: yes`, `Exiftool: yes (optional)`, `Ffmpeg: yes (optional)`, `GLib/GdkPixbuf/
PyGObject: yes`, `Mutagen: yes`, `Poppler/PyGObject: yes` — pełen komplet aktywny na tym serwerze, czyli
wszystkie 35 formatów z sekcji 3 są w pełni funkcjonalne, nie tylko częściowo.

**11. Próba na formacie nieobsługiwanym**
```
mat2 plik.xyz123
```
Wynik próby: `[-] plik.xyz123's format (None) is not supported` — błąd natychmiastowy, czytelny, plik
pozostaje nietknięty. Dobra bramka do wstępnego filtrowania paczki plików przed właściwym czyszczeniem
(uruchom najpierw na wszystkim, sprawdź, które pliki zgłosiły brak wsparcia).

**12. Pełna lista formatów jako dokumentacja dla zespołu**
```
mat2 -l
```
Wynik próby: pełne 35 wpisów typ MIME + rozszerzenia (sekcja 3) — przydatne jako szybka ściągawka przy
ustalaniu, czy dany format klienta w ogóle nadaje się do automatycznego czyszczenia tym narzędziem, zanim
zaczniesz szukać obejścia dla formatu spoza listy.

**13. PDF zabezpieczony hasłem — ograniczenie potwierdzone testem**
```
pdfcpu encrypt --force -k 128 --upw "tajne123" --opw "admin123" oferta.pdf oferta_chroniona.pdf
mat2 --show oferta_chroniona.pdf
mat2 oferta_chroniona.pdf
```
Wynik próby: `pdfcpu` poprawnie zaszyfrował plik (AES-128), ale **`mat2` na zaszyfrowanym PDF-ie kończy
się błędem** `[-] something went wrong when processing oferta_chroniona.pdf:` (bez dalszego opisu przyczyny)
zarówno przy `--show`, jak i przy właściwym czyszczeniu — plik pozostaje nietknięty, bez pliku
`.cleaned.pdf`. **Obejście:** najpierw zdejmij hasło (`pdfcpu decrypt --upw "tajne123" oferta_chroniona.pdf
jawny.pdf`), wyczyść metadane (`mat2 jawny.pdf`), dopiero potem — jeśli plik ma trafić do klienta nadal
zaszyfrowany — nałóż hasło ponownie na już wyczyszczonej wersji (`pdfcpu encrypt ...`). Kolejność ma
znaczenie: szyfrowanie **po** czyszczeniu, nigdy odwrotnie, bo `mat2` nie potrafi zajrzeć do zaszyfrowanej
struktury.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Re-kodowanie może zwiększyć rozmiar pliku** (przepis 2) — dla materiałów, gdzie rozmiar końcowy ma
  znaczenie (strona WWW, e-mail z załącznikiem), zawsze traktuj `mat2` jako krok **przed** finalną
  kompresją, nigdy po niej — inaczej optymalizacja rozmiaru z poprzedniego kroku przepada.
- **PDF nosi metadane w dwóch miejscach naraz** (przepis 4: słownik Info i strumień XMP) — narzędzia,
  które czyszczą tylko jedno z nich (niektóre proste skrypty na bazie samego `pikepdf` bez dodatkowej
  logiki XMP), zostawiają dane widoczne dla każdego, kto sprawdzi plik dokładniej niż pobieżnym
  podglądem właściwości w czytniku PDF; `mat2` czyści oba automatycznie.
- **`--lightweight` to kompromis, nie pełne czyszczenie** (przepis 5) — do danych naprawdę wrażliwych
  (adres, lokalizacja GPS, tożsamość autora) zawsze pełny tryb domyślny.
- **Brak selektywności** — jeśli trzeba zachować konkretne pole (np. prawa autorskie/licencja w
  komentarzu, które MAJĄ zostać), `mat2` nie da tej precyzji; przejdź na `exiftool` z jawną listą pól do
  usunięcia zamiast całościowego czyszczenia.
- **`--inplace` jest nieodwracalne** (przepis 6) — brak w programie mechanizmu cofnięcia; na materiałach
  jednorazowych (skan podpisanej umowy, oryginał od klienta bez kopii) zawsze pracuj na kopii, nigdy
  `--inplace` na jedynym egzemplarzu.
- **Pułapka podwójnego czyszczenia przy globach** (przepis 8) — filtruj `.cleaned.` z wzorców w
  powtarzalnych skryptach wsadowych.
- **Wydajność:** wszystkie testowane pliki (JPEG ~20 KB, PNG kilkaset B, PDF ~11 KB) czyszczą się poniżej
  0,3 s; dla dużych plików wideo/audio (dziesiątki–setki MB) spodziewaj się czasu rzędu sekund, nie minut
  — `mat2` operuje na strukturze kontenera, nie transkoduje treści audio/wideo.
- **PDF zaszyfrowany hasłem nie da się wyczyścić bezpośrednio** (przepis 13) — komunikat błędu jest
  lakoniczny i nie mówi wprost „plik jest zaszyfrowany", co przy pierwszym kontakcie łatwo pomylić z
  usterką programu; zawsze podejrzewaj szyfrowanie jako pierwszą przyczynę, gdy `mat2` zwraca `something
  went wrong` bez dalszych szczegółów, i sprawdź `pdfcpu info plik.pdf` (pole `Encrypted`) zanim zaczniesz
  szukać innej przyczyny.
- **Brak wyjścia maszynowego (JSON)** — `--show` drukuje tekst do parsowania `grep`/wyrażeniami
  regularnymi, nie ma trybu `--json`; przy integracji z automatycznym raportem audytu trzeba samemu
  sparsować format `klucz: wartość` per plik (nagłówek `[+] Metadata for ...:` oddziela pliki w
  wywołaniach wieloplikowych, przepis 9).
- **`--unknown-members`** dotyczy formatów opartych na ZIP (DOCX, ODT, EPUB) zawierających nietypowe,
  nierozpoznane wewnętrzne pliki — domyślne `abort` przerywa czyszczenie takiego pliku zamiast ryzykować
  utratę nieznanej zawartości; `omit` pomija te składniki, `keep` zachowuje je bez zmian. Do dokumentów
  biurowych z niestandardowymi wtyczkami/makrami warto najpierw sprawdzić `--show`, zanim zdecydujesz o
  polityce.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Kolejność w potoku przygotowania materiału do wysyłki:** obróbka właściwa (`magick`/`gimp`/edycja) →
  finalna kompresja rozmiaru (`caesiumclt`/`jpegoptim`/`oxipng`/`cwebp`) → **na samym końcu** `mat2` jako
  ostatni krok przed wysyłką, żeby żaden kolejny program nie dopisał z powrotem metadanych (np. własnej
  wersji w polu `Software`).
- **Podwójna weryfikacja niezależnym narzędziem:** `mat2 plik` → `exiftool plik.cleaned.*` (obrazy, PDF,
  audio) — różne biblioteki parsujące, więc zgodny wynik „brak metadanych" z obu stron daje realną
  pewność, nie tylko zaufanie do jednego narzędzia.
- **Dokumenty biurowe:** jeśli plik pochodzi z `libreoffice`/`weasyprint`/`scribus`, uruchom `mat2` na
  wyeksportowanym pliku końcowym (DOCX/PDF), nie na pliku roboczym — te programy same dopisują własne
  metadane produktu (`Producer`, `Creator`) przy każdym eksporcie.
- **Audyt przed publikacją całej paczki:** `mat2 --show *` na katalogu materiałów przed wysyłką jako
  ostatnia bramka jakości — przegląd tekstowy bez ryzyka przypadkowej modyfikacji, zanim zdecydujesz się
  na właściwe czyszczenie.
- **Kontrola kodu wyjścia w skrypcie:** `mat2 plik.jpg || echo "BŁĄD CZYSZCZENIA"` — przy przetwarzaniu
  wsadowym wielu plików klienta pojedynczy nieobsługiwany format nie powinien przejść niezauważony.

## 7. Licencja

`mat2` (pakiet Debian/Ubuntu 0.14.0-1ubuntu1): **LGPL wersji 3 lub późniejszej** (potwierdzone
`/usr/share/doc/mat2/copyright`). Biblioteka `libmat2` może być swobodnie używana i linkowana w
oprogramowaniu własnościowym/komercyjnym — warunki LGPL dotyczą udostępniania zmian **w samej
bibliotece**, jeśli ktoś ją modyfikuje, nie w programie, który ją wywołuje jako zewnętrzne narzędzie
(dokładnie tak, jak korzysta z niej agent Nexusa). Brak modeli AI ani danych z osobną licencją — czysto
programistyczne narzędzie oparte na Pythonie i bibliotekach systemowych (Poppler, Mutagen, GdkPixbuf,
Cairo), z których każda ma własną, niezależną licencję open source (odpowiednio głównie GPL/LGPL, GPL-2+,
LGPL, LGPL) — dotyczy to jednak tych zewnętrznych bibliotek systemowych, nie samego `mat2`; wywołanie ich
jako zależności przez `mat2` nie zmienia licencji ani warunków użycia samego narzędzia ani plików
wynikowych, które są zwykłymi plikami użytkownika bez żadnych dodatkowych zastrzeżeń.
