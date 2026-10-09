---
name: 7z
description: "Pakuje i rozpakowuje archiwa 7z, zip, tar, gzip, bzip2, xz, wxz oraz odczytuje rar, iso, dmg i wiele innych formatów jednym poleceniem. Sięgaj po ten skill przy „spakuj to do archiwum„, „skompresuj katalog”, „rozpakuj to zip/7z/rar„, „archiwum z hasłem”, „podziel plik na części„, „zweryfikuj sumę kontrolną archiwum”, przy przygotowaniu paczki materiałów do wysyłki klientowi (grafika, wideo, dokumenty Danaco) albo przy kopiach zapasowych katalogu projektu. Silniejsza kompresja niż standardowy zip (LZMA2), obsługa AES-256 i archiwów wielotomowych."
license: 7-Zip — GNU LGPL (rdzeń) + domena publiczna (moduł AES); moduł odczytu RAR ma odrębną licencję unRAR (bez prawa użycia kodu do budowy programu kompresującego DO formatu RAR — samo narzędzie jest darmowe komercyjnie).
---

# 7z (7-Zip) — pakowanie i rozpakowywanie archiwów

## 1. Do czego służy i kiedy sięgać

`7z` to wiersz poleceń 7-Zip: tworzy i czyta archiwum `.7z` (własny format z kompresją LZMA2,
zwykle najlepszy stosunek rozmiaru do czasu ze wszystkich ogólnych kompresorów na serwerze), a
także czyta i zapisuje `.zip`, `.tar`, `.gzip`, `.bzip2`, `.xz`, `.wim`, oraz **czyta** (bez zapisu)
`.rar`, `.iso`, `.dmg`, `.cab`, `.deb`, `.rpm`, `.msi` i dziesiątki innych. Pojedyncze polecenie
zastępuje osobne narzędzia do każdego formatu.

**Mocne strony:**
- Format `.7z` z LZMA2 kompresuje zwykle wyraźnie mocniej niż standardowy `zip -9` przy podobnym
  albo krótszym czasie na typowych danych tego serwera (tekst, kod, dokumenty).
- Szyfrowanie AES-256 zawartości, opcjonalnie też nazw plików w nagłówku (`-mhe=on`, tylko `.7z`).
- Archiwa wielotomowe (`-v`) do przesyłania przez kanały z limitem rozmiaru.
- Wielowątkowa kompresja (`-mmt`) — na tym serwerze widoczne 32 wątki.
- Jedno narzędzie do rozpakowania niemal każdego formatu, jaki może przyjść od klienta.

**Kiedy NIE używać:**
- Docelowy odbiorca ma otworzyć archiwum bez 7-Zipa/narzędzia obsługującego `.7z` (np. tylko
  wbudowany „Wyślij jako ZIP” w Eksploratorze Windows bez dodatków) → użyj `-tzip`, nie domyślnego
  `.7z`.
- Tworzenie archiwum RAR → **7z nie potrafi pisać RAR**, tylko czytać (moduł unRAR). Nie ma na
  serwerze narzędzia do tworzenia RAR — jeśli klient wymaga RAR, trzeba to zgłosić jako ograniczenie.
- Kopiowanie z zachowaniem pełnych uprawnień/dowiązań uniksowych w sposób pewny → natywny format
  `.7z`/`.zip` zapisuje bit symlinka (`-snl`) i podstawowe atrybuty, ale najpewniejsze dla pełnej
  wierności systemu plików Linuksa jest `tar` (już w PATH), ewentualnie `tar` + `7z` na osobnym pliku
  `.tar` jako drugi krok kompresji (patrz pułapki w sekcji 5 — bezpośrednie łączenie potokiem `tar |
  7z a -si` zawiodło w testach na tym serwerze).
- Bardzo duże pojedyncze pliki wideo/audio, które już są skompresowane (mp4, mp3, flac) →
  dodatkowa kompresja `.7z` prawie nic nie da, a zajmie czas; wystarczy `-mx1` albo `tar` bez
  kompresji, jeśli chodzi tylko o zgrupowanie plików.

**Zamienniki na serwerze:** `tar`/`gzip` (prostsze archiwa bez szyfrowania, pełna wierność uniksowa),
`qpdf`/`gs` (kompresja samych PDF-ów, nie ogólne archiwum), `oxipng`/`pngquant`/`jpegoptim` (kompresja
zawartości obrazów przed spakowaniem — spakowanie już skompresowanych obrazów niewiele da).

## 2. Uruchamianie na serwerze Danaco

```
7z 2>&1 | head -2
# 7-Zip 26.00 (x64) : Copyright (c) 1999-2026 Igor Pavlov : 2026-02-12
```

Polecenie `7z` jest w PATH pod `/usr/bin/7z` — pakiet systemowy, nie część `/danaco-nexus/danaco-programs`, więc
układ katalogów programów Danaco nie ma na niego wpływu. Moduł SFX (`chronione_sfx.exe`, patrz 4.9)
korzysta z `/usr/lib/7zip/7zCon.sfx` — również systemowy, bez potrzeby kopiowania.

Praca zawsze bez okna, wyłącznie CPU. `-mmt[N]` kontroluje liczbę wątków — na współdzielonym
serwerze produkcyjnym (ograniczone miejsce na dysku, inne usługi działają równolegle) nie zostawiaj domyślnego
`-mmt` bez limitu przy dużych archiwach: ustaw `-mmt4` (jak w teście 4.1), żeby nie zająć wszystkich
32 wątków kosztem innych usług. Do bardzo dużych paczek (setki MB+) dodatkowo `nice -n 19 ionice -c3`.

## 3. Przegląd poleceń i przełączników istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `a` | dodaj pliki do archiwum (tworzy, jeśli nie istnieje) |
| `x` | rozpakuj z zachowaniem struktury katalogów |
| `e` | rozpakuj bez struktury katalogów (wszystko płasko do jednego katalogu) |
| `l` | wylistuj zawartość; `-slt` — pełne metadane techniczne per plik |
| `t` | test integralności archiwum |
| `u` | dopisz/zaktualizuj pliki w istniejącym archiwum |
| `d` | usuń pliki z archiwum |
| `h` | policz sumę kontrolną (`-scrc{CRC32\|SHA256\|...}`, **bez spacji** przed nazwą algorytmu) |
| `b` | wbudowany benchmark kompresji/CPU |
| `i` | lista obsługiwanych formatów i kodeków zainstalowanych w tej wersji |

| Przełącznik | Działanie |
|---|---|
| `-mx0`…`-mx9` | poziom kompresji: 0 = tylko kopiowanie, 9 = ultra (wolniej, mocniej) |
| `-mmt[N]` | liczba wątków kompresji |
| `-mhe=on` | (tylko `.7z`) szyfruje też nagłówek z nazwami plików, nie tylko treść |
| `-p{hasło}` | hasło — **podawaj zawsze wprost w poleceniu** w skryptach; bez `-p` program pyta
interaktywnie i w piaskownicy bez terminala się zawiesza (patrz pułapki) |
| `-tzip`, `-t7z`, `-ttar` | wymuszenie formatu archiwum niezależnie od rozszerzenia nazwy pliku |
| `-o{katalog}` | katalog docelowy przy rozpakowaniu (bez spacji po `-o`) |
| `-v{rozmiar}` | dzieli na woluminy, np. `-v100k`, `-v50m`, `-v4g` |
| `-x!wzorzec` / `-xr!wzorzec` | wyklucza pliki pasujące do wzorca; `-xr` wyklucza rekurencyjnie po samej nazwie, bez podawania ścieżki — **działa tylko na plikach, które 7z sam znajduje skanując katalog, nie na plikach jawnie wypisanych w poleceniu** (patrz pułapki) |
| `-snl` | zachowaj dowiązania symboliczne jako dowiązania (nie podążaj za nimi) |
| `-si` / `-so` | czytaj dane wejściowe / pisz wynik na stdin/stdout — do potoków |
| `-sfx` | utwórz archiwum samorozpakowujące (plik wykonywalny ELF na Linuksie) |
| `-bd` | wyłącz pasek postępu (czystszy log w automatyzacji) |
| `-y` | zawsze odpowiadaj „tak” na pytania (nadpisywanie itp.) — **wymagane w skryptach bez TTY** |

## 4. Przepisy krok po kroku

Przepisy pochodzą z prób 28.09.2026 (katalog z trzema plikami: tekst ~64 KB, losowy 300 KB, powtarzalny 120 KB); 01.10.2026 ponownie sprawdzono 4.5, 4.6, 4.12, test integralności i hasła oraz zmierzono poziomy kompresji na realnych danych (sekcja 5a).
~64 KB, plik losowy nieściśliwy 300 KB, plik tekstowy powtarzalny 120 KB).

### 4.1 Archiwum `.7z` na maksymalnej kompresji, ograniczone wątki
```
7z a -mx9 -mmt4 archiwum.7z dane/
```
**Wynik próby:** 483 800 B danych → 319 567 B archiwum (66 % oryginału — głównie dzięki dobrze
ściskającemu się tekstowi; plik losowy praktycznie się nie skompresował, co jest oczekiwane), czas
0,02 s dla małego zbioru testowego.

### 4.2 Archiwum ZIP z hasłem AES-256 (dla odbiorcy bez 7-Zipa)
```
7z a -tzip -mem=AES256 -p'TestHaslo123' chronione.zip dane/tekst.txt
```
**Wynik próby:** 120 001 B → 429 B (tekst wysoce powtarzalny), archiwum otwiera się w standardowych
programach zip po podaniu hasła. Format `.zip` z AES-256 to najbezpieczniejsza opcja, gdy odbiorca
nie ma 7-Zipa (natywny zip Windows/macOS obsługuje AES-256, w przeciwieństwie do starszego
szyfrowania ZipCrypto).

### 4.3 Lista zawartości archiwum bez rozpakowania
```
7z l archiwum.7z
```
**Wynik próby:** czytelna tabela dat, rozmiarów oryginalnych i skompresowanych, nazw z pełną ścieżką
wewnątrz archiwum. Do przetwarzania maszynowego użyj `7z l -slt archiwum.7z` (pola `Path = `,
`Size = ` w formacie łatwym do sparsowania `grep`/`awk`).

### 4.4 Test integralności przed dalszym użyciem/wysyłką
```
7z t archiwum.7z
```
**Wynik próby:** `Everything is Ok`. Zawsze uruchamiaj `t` po utworzeniu archiwum przeznaczonego do
wysyłki klientowi lub do przechowania — to jedyny pewny sposób odróżnienia uszkodzonego zapisu (np.
przerwanego przez brak miejsca na dysku) od poprawnego.

### 4.5 Rozpakowanie z zachowaniem struktury katalogów do wskazanego miejsca
```
7z x archiwum.7z -owypakowane -y
```
**Wynik próby:** struktura `wypakowane/dane/{CLAUDE.md,losowy.bin,tekst.txt}` odtworzona wiernie.
Flaga `-y` jest konieczna w skrypcie — bez niej 7z potrafi zapytać o nadpisanie i zawiesić się
czekając na odpowiedź, której w piaskownicy zadania nikt nie poda.

### 4.6 Szyfrowanie treści i nazw plików w nagłówku (`.7z`)
```
7z a -mhe=on -p'Sekret!2026' zaszyfr.7z dane/tekst.txt
7z l -p'Sekret!2026' zaszyfr.7z
```
**Wynik próby:** bez hasła `7z l zaszyfr.7z` pyta o hasło; z terminalem albo otwartym wejściem
**czeka w nieskończoność**, a z wejściem `/dev/null` kończy się od razu `Break signaled`, kod 255
(sprawdzone 01.10.2026) — w skrypcie zawsze podawaj hasło do `-p` również przy samym listowaniu, nie tylko przy
tworzeniu. Z hasłem lista pokazuje poprawnie nazwę i rozmiar; sam plik `zaszyfr.7z` bez `-p` przy
listowaniu ujawnia tylko rozmiar archiwum, żadnych nazw wewnętrznych — to działający efekt `-mhe=on`.

### 4.7 Archiwum podzielone na tomy (do kanałów z limitem rozmiaru)
```
7z a -v100k dzielone.7z dane/losowy.bin
```
**Wynik próby:** 300 160 B danych → trzy pliki `dzielone.7z.001` (100 KB), `.002` (100 KB), `.003`
(94 KB, resztka). Rozpakowanie: `7z x dzielone.7z.001` (wskazujesz **pierwszy** tom, reszta musi być
w tym samym katalogu).

### 4.8 Wykluczanie plików podczas skanowania katalogu
```
7z a -mx1 bez_bin.7z dane/ -xr!losowy.bin
```
**Wynik próby:** archiwum zawiera tylko `CLAUDE.md` i `tekst.txt` — `losowy.bin` wykluczony
poprawnie. **Pułapka potwierdzona testem:** ta sama reguła wykluczenia (`-x!*.bin`) **nie zadziała**,
jeśli pliki podałeś jawnie rozwinięte przez powłokę (np. `dane/*.bin` rozwinięte przez bash w
konkretną nazwę pliku jeszcze przed przekazaniem do 7z) — `-x`/`-xr` filtrują tylko to, co 7z sam
znajduje skanując wskazany katalog/maskę, nie usuwają z listy plików, które dostał jako gotowe,
jawne argumenty. Wniosek: wykluczenia rób na katalogu (`dane/` + `-xr!wzorzec`), nie na już
rozwiniętej przez powłokę liście plików.

### 4.9 Archiwum samorozpakowujące (SFX) — dystrybucja bez wymogu posiadania 7-Zipa
```
7z a -sfx paczka.exe dane/tekst.txt
```
**Wynik próby:** powstał plik `paczka.exe` — mimo rozszerzenia `.exe` to natywny plik ELF na tym
serwerze (`file` pokazuje `ELF 64-bit ... pie executable`), bo moduł SFX jest platformowy
(`/usr/lib/7zip/7zCon.sfx`, wersja konsolowa). **Uwaga:** SFX zbudowany na Linuksie uruchomi się
tylko na Linuksie — do dystrybucji na Windows trzeba by osobnego modułu SFX Windows, którego na tym
serwerze nie ma; dla klienta pracującego na Windows użyj zwykłego `.zip` (4.2), nie SFX.

### 4.10 Suma kontrolna SHA-256 pliku/archiwum
```
7z h -scrcSHA256 dane/tekst.txt
```
**Wynik próby:** poprawny skrót SHA-256. Uwaga składniowa potwierdzona testem: nazwa algorytmu
doklejona bez spacji do `-scrc` (`-scrcSHA256`), spacja (`-scrc SHA256`) kończy się błędem
`errno=2 : No such file or directory`, bo 7z próbuje potraktować `SHA256` jako osobną nazwę pliku.

### 4.11 Dopisanie/aktualizacja plików w istniejącym archiwum
```
7z u archiwum.7z dane/tekst.txt
```
**Wynik próby:** po edycji `dane/tekst.txt` (dopisana linia) archiwum zaktualizowane bez odtwarzania
całości od zera — szybciej niż `a` na dużych archiwach, gdy zmienia się tylko część plików.

### 4.12 Zachowanie dowiązań symbolicznych (`.7z`)
```
7z a -snl linki.7z link_test.txt
```
gdzie `link_test.txt` to dowiązanie symboliczne. **Wynik próby:** `7z l -slt` pokazuje
`Attributes = A lrwxrwxrwx` — atrybut symlinka zachowany. Bez `-snl` 7z domyślnie **podąża** za
dowiązaniem i pakuje docelowy plik zamiast samego linku — przy katalogach z dowiązaniami (częste w
środowiskach Pythona/Node z `.venv`/`node_modules` linkowanymi) to może nieoczekiwanie rozdąć
archiwum; zawsze dodawaj `-snl` przy pakowaniu drzew, które mogą zawierać dowiązania.

## 5. Jakość, wydajność, limity, typowe błędy

- **Wydajność mierzona na tym serwerze:** dla małych zbiorów testowych (do ~500 KB) różnica między
  `-mx1` a `-mx9` jest w praktyce niemierzalna (oba < 25 ms); na realnych zbiorach roboczych (dziesiątki–
  setki MB tekstu/kodu) różnica poziomu kompresji staje się widoczna w czasie liniowo, a w rozmiarze
  wyniku zwykle kilka–kilkanaście procent — dla dużych paczek testuj `-mx5` jako rozsądny kompromis
  zamiast od razu `-mx9`, zwłaszcza przy długich operacjach I/O na współdzielonym dysku serwera.
- **Dane już skompresowane** (JPEG, PNG, MP4, MP3, ZIP zagnieżdżony) praktycznie się nie skurczą —
  nie trać na nie `-mx9`; użyj `-mx1`/`-mx0` (samo grupowanie plików) i oszczędź czas CPU.
- **Brak hasła w skrypcie = zawieszenie albo przerwanie.** Polecenie na zaszyfrowanym archiwum
  (`l`, `x`, `t`) bez `-p` pyta o hasło: przy otwartym wejściu (terminal, potok) czeka bez końca, przy
  `< /dev/null` kończy się `Break signaled`, kod 255. W skryptach zawsze `-p` (hasło ze zmiennej) i
  `< /dev/null`.
- **`-x`/`-xr` a jawnie podane pliki:** patrz pułapka w przepisie 4.8 — częsty błąd, który wygląda na
  działający (7z nie zgłasza błędu), a mimo to wykluczony plik trafia do archiwum.
- **`-y` w automatyzacji:** bez tej flagi pytania o nadpisanie/kontynuację blokują proces tak samo
  jak brak hasła.
- **Woluminy (`-v`):** rozpakowanie wymaga wszystkich części w jednym katalogu i wskazania **tylko**
  pierwszej (`.001`) — reszta jest dociągana automatycznie; brakująca część kończy się czytelnym
  błędem integralności, nie cichym obcięciem danych.
- **Piping `tar | 7z a -si`:** w testach na tym serwerze kombinacja `-si -ttar` z nazwą pliku
  archiwum kończyła się błędem `E_INVALIDARG` — nie polegaj na tym wzorcu bez dalszych testów pod
  konkretną wersję; prostszym i sprawdzonym rozwiązaniem zachowania pełnej wierności uniksowej
  (uprawnienia, właściciel, dowiązania twarde) jest zwykły `tar czf plik.tar.gz katalog/` (już
  dostępny w PATH), ewentualnie dodatkowa kompresja gotowego `.tar` osobnym poleceniem `7z a
  plik.tar.7z plik.tar`.

## 5a. Który format i poziom — pomiar na realnych danych (01.10.2026)

Katalog skilli Danaco (26 MB tekstu Markdown, ~560 katalogów), 4 wątki:

| Polecenie | Wynik | Czas |
|---|---|---|
| `7z a -mx1 -mmt4` | 13,28 MB | 0,35 s |
| `7z a -mx5 -mmt4` (domyślny) | 11,76 MB | 5,35 s |
| `7z a -mx9 -mmt4` | 11,74 MB | 5,01 s |
| `7z a -tzip -mx5` | 15,74 MB | 0,14 s |
| `tar --zstd` (zstd -3) | 14,68 MB | 0,05 s |
| `tar -I 'zstd -19 -T4'` | 12,84 MB | 10,05 s |

Wnioski: `-mx9` nie daje nic ponad `-mx5` (0,1%); `-mx1` jest 15× szybsze za 13% większy plik —
dobry wybór dla dużych paczek roboczych. Najmniejszy plik daje `.7z` (LZMA2), najszybszy `tar
--zstd`; zip jest największy, ale otworzy go każdy system bez dodatków. Decyzja: dla klienta na
Windows bez 7-Zipa — zip (`-tzip`, z hasłem `-mem=AES256`); archiwum do przechowania — `.7z -mx5`
albo `tar --zstd` (gdy liczą się prawa i właściciel); paczka robocza do szybkiego przesłania — `-mx1`
albo `tar --zstd`.

Integralność (sprawdzone): archiwum obcięte o 100 B → `7z t` kod 2; złe hasło → kod 2; poprawne →
`Everything is Ok`, kod 0.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Przed wysyłką do klienta:** `7z t archiwum.7z` (integralność) + `7z l archiwum.7z` (ręczna
  kontrola listy — czy nie ma zbędnych plików roboczych, `.git`, `node_modules`).
- **Suma kontrolna do przekazania razem z plikiem** (żeby klient sam zweryfikował pobranie):
  `7z h -scrcSHA256 archiwum.7z` albo systemowe `sha256sum archiwum.7z` — wynik identyczny, `7z h`
  wygodny gdy i tak pracujesz w 7z.
- **Materiały graficzne/wideo Danaco:** przed spakowaniem dużego eksportu zoptymalizuj same pliki
  (`oxipng`/`pngquant` dla PNG, `jpegoptim` dla JPEG, `ffmpeg9` dla wideo) — kompresja `7z` na
  już zoptymalizowanych plikach binarnych da niewiele; sens ma głównie zgrupowanie w jeden plik do
  wysyłki, nie dodatkowa redukcja rozmiaru.
- **Kopia zapasowa katalogu projektu:** `7z a -mx5 -mmt4 -xr!.git -xr!node_modules
  -xr!__pycache__ kopia-$(date +%Y%m%d).7z katalog/` — pamiętaj o pułapce z 4.8, jeśli katalog
  podajesz razem z jawnie rozwiniętymi ścieżkami zamiast samej nazwy katalogu.

## 6a. Zweryfikowany przepływ: pakowanie, szyfrowanie, weryfikacja

Sprawdzone na serwerze (7-Zip 26.00, 32 wątki):
```bash
export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp; cd "$TMPDIR"
7z a arch.7z proj                       # utwórz -> "Everything is Ok", "Archive size: 191 bytes"
7z l arch.7z                            # listuj -> tabela plików + "2 files, 1 folders"
7z a -p'haslo123' -mhe=on szyfr.7z proj # AES-256 + zaszyfrowane NAGŁÓWKI (nazwy plików ukryte)
7z l szyfr.7z                           # -> "Enter password" (bo -mhe=on szyfruje też listę)
7z t arch.7z                            # test integralności
```
Zweryfikowano wszystkie kroki: tworzenie, listowanie, szyfrowanie z ukryciem nazw (listowanie
zaszyfrowanego archiwum PROSI o hasło — to skutek `-mhe=on`, który szyfruje nagłówki, nie tylko treść;
w zwykłym zip nazwy plików są widoczne mimo hasła). Dla danych poufnych klienta to istotna przewaga
formatu 7z nad zip: `-t7z -p -mhe=on` daje AES-256 i ukrywa, JAKIE pliki są w archiwum. Hasło podawaj
tak, by nie trafiło do historii powłoki (np. `-p` bez wartości pyta interaktywnie, albo ze zmiennej).
`7z i` wypisuje wszystkie obsługiwane formaty (7z, zip, tar, rar, xz i dziesiątki innych) — jeden
program czyta i tworzy je wszystkie.

## 7. Pliki tymczasowe i cache

- **Archiwa i rozpakowane pliki do `$TMPDIR`** = `/danaco-nexus/danaco-cache/konta/admin/tmp` (próby) albo do
  katalogu projektu; NIGDY do `~` (0750) ani `/danaco-nexus/danaco-programs`. Duże archiwa sprzątaj (`/danaco` zajęty w 82%, 01.10.2026).
- **7z zachowuje prawa i dowiązania, ale nie właściciela ani dowiązań twardych** (sprawdzone 01.10.2026:
  plik `750` wrócił jako `-rwxr-x---`, dowiązanie spakowane z `-snl` wróciło jako dowiązanie; właściciel
  to zawsze rozpakowujący, ACL i xattr giną) —
  do archiwum zachowującego metadane Unix użyj `tar` (skill `tar`). 7z do KOMPRESJI i formatów
  wieloplatformowych (zip/rar/7z), tar do wiernej archiwizacji drzewa Unix.
- **Rozpakowując niezaufane archiwum:** `x` do PUSTEGO podkatalogu `$TMPDIR`; najpierw `l` (listuj),
  by zobaczyć zawartość i ścieżki. `x` zachowuje ścieżki, `e` rozpakowuje płasko (wszystko do jednego
  katalogu — uwaga na kolizje nazw).
- **Bezstanowy** — brak pamięci podręcznej; 7z czyta wejście, pisze archiwum.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| właściciel/ACL zgubione, dowiązanie zamienione w kopię pliku | 7z nie przechowuje właściciela i ACL; bez `-snl` pakuje cel dowiązania | użyj `tar` do archiwum drzewa Unix; 7z do kompresji/wieloplatformowo |
| listowanie zaszyfrowanego archiwum prosi o hasło | `-mhe=on` zaszyfrował też NAGŁÓWKI (nazwy plików) | podaj `-p` przy `l`/`x`; to zaleta (ukrywa nazwy), nie błąd |
| `e` wymieszał pliki z podkatalogów | `e` rozpakowuje PŁASKO (bez ścieżek) | użyj `x` (zachowuje strukturę katalogów) |
| archiwum większe niż oczekiwano | domyślny poziom kompresji | `-mx=9` (maks.), `-t7z` (lepszy niż zip); dla już skompresowanych danych zysk mały |
| wolne pakowanie dużych danych | nie wykorzystano wątków | `-mmt=on`/`-mmt=N` (serwer ma 32 wątki) |
| słabe szyfrowanie ZIP | format zip ma słabszy schemat niż 7z AES-256 | użyj `-t7z -p -mhe=on` (AES-256 + ukryte nazwy) do poufnych danych |
| `Permission denied` przy zapisie | zapis do `~` (0750) | archiwum do `$TMPDIR`/projektu |
| nadpisanie plików przy `x` | domyślne pytanie/nadpisanie | `-aoa` (nadpisz)/`-aos` (pomiń istniejące) świadomie; rozpakuj do izolacji |

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; archiwa i rozpakowanie tam, nie w `~`.
2. Właściciel, ACL, dowiązania twarde ważne? → `tar`, nie 7z (prawa i dowiązania z `-snl` 7z zachowuje). Kompresja/wieloplatformowo/silne szyfrowanie? → 7z.
3. Tworzenie: `7z a -t7z -mx=9 -mmt=on wynik.7z katalog` (format, kompresja, wątki).
4. Poufne dane: `-p'haslo' -mhe=on` (AES-256 + zaszyfrowane nazwy plików); hasło nie w historii.
5. Rozpakowanie: `x` (ze ścieżkami) do PUSTEGO katalogu; `e` tylko gdy świadomie chcesz płasko.
6. Niezaufane archiwum: najpierw `l` (listuj), potem `x` do izolacji, `-aos` by nie nadpisać.
7. Format wyjścia: `-t7z` (najlepsza kompresja), `-tzip` (zgodność), `-ttar` (dalej do gzip/zstd).
8. Weryfikacja: `t` (test integralności), `l` (zawartość), rozmiar.
9. Duże dane: `-mmt` (32 wątki), ale dla już skompresowanych (JPEG/wideo) zysk mały.
10. Sprzątanie dużych archiwów po użyciu.

## 10. Ścieżka nauki

1. **Podstawa.** `7z a arch.7z katalog` (create), `7z l arch.7z` (list), `7z x arch.7z` (extract) —
   zweryfikowane. Zrozum `x` (ścieżki) vs `e` (płasko).
2. **Formaty.** `-t7z`/`-tzip`/`-ttar`; kiedy który (kompresja vs zgodność vs metadane→tar).
3. **Kompresja i wątki.** `-mx=9`, `-mmt` (32 wątki); granica zysku dla już skompresowanych danych.
4. **Szyfrowanie.** `-p -mhe=on` (AES-256 + ukryte nazwy) — silniejsze niż zip; zweryfikowano prompt hasła.
5. **Bezpieczne rozpakowanie.** `l` przed `x`; izolacja; `-aos`/`-aoa`.
6. **Granica z tar.** Sekcja 7/8: 7z nie zachowuje właściciela, ACL i dowiązań twardych — tar do drzewa Unix, 7z do
   kompresji/wieloplatformowo/szyfrowania.
7. **Integracja.** `tar` (metadane Unix), `unzip`/`zip` (proste zip), `rclone`/`rsync` (transfer);
   7z jako uniwersalny pakowacz wielu formatów z silnym szyfrowaniem.

## 11. Licencja

Rdzeń 7-Zip: GNU LGPL. Moduł AES: domena publiczna. Moduł odczytu RAR (unRAR): osobna licencja z
zastrzeżeniem, że kodu nie wolno użyć do napisania kompresora **do** formatu RAR (samo używanie 7z
do odczytu i tworzenia innych formatów jest bez ograniczeń, także komercyjnie).
