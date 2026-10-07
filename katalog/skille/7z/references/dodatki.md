# 7z — materiały dodatkowe

## Pełna lista formatów obsługiwanych do odczytu (z `7z i`)

Z uruchomienia `7z i` na tym serwerze (wersja 26.00): zapis pełny do `xz/txz`, `zip/z01/zipx/jar/xpi/
odt/ods/docx/xlsx/epub/ipa/apk/appx`, `zstd/zst/tzst`, `7z`, `tar`, `gzip/gz/tgz`, `bzip2/bz2/tbz2`,
`wim`. Wyłącznie odczyt (rozpakowanie/listowanie, bez tworzenia): `rar`, `iso`, `dmg`, `cab`, `chm`,
`cpio`, `deb`, `rpm`, `msi`, `nsis`, `udf`, `vhd`, `xar`, `z` (stary Unix compress), `lzh`, `arj`. To
oznacza, że pliki instalacyjne Windows (`.msi`), obrazy dysków (`.iso`, `.dmg`) i pakiety Linuksa
(`.deb`, `.rpm`) można **przejrzeć i wyciągnąć zawartość** poleceniem `7z x plik.iso -owyjscie`, co
bywa szybszym sposobem sprawdzenia zawartości paczki niż jej instalacja.

## Kodeki i ich zastosowanie

| Kodek | Kiedy używać |
|---|---|
| LZMA2 (domyślny `.7z`) | ogólny wybór — najlepszy kompromis dla tekstu, kodu, dokumentów |
| PPMD | tekst naturalny (długie dokumenty prozy) bywa nieznacznie lepszy niż LZMA2, kosztem czasu |
| BZip2 | rzadko lepszy niż LZMA2 na tym zestawie danych; ma sens głównie dla zgodności z narzędziami oczekującymi `.bz2` |
| Delta | preprocessor przed głównym kodekiem, pomaga przy danych z powtarzalnym wzorcem bajtowym (np. surowe próbki audio, nieskompresowane obrazy) — `-m0=delta:4 -m1=lzma2` |
| Copy (`-mx0`) | zero kompresji — czyste grupowanie plików, najszybsze, do już skompresowanych danych |

## `-slt` — format do przetwarzania maszynowego

```
7z l -slt archiwum.7z
```
Zwraca blok `klucz = wartość` per plik (`Path =`, `Size =`, `Packed Size =`, `Modified =`,
`Attributes =`, `CRC =`), rozdzielony pustą linią. Łatwe do sparsowania:
```bash
7z l -slt archiwum.7z | awk -F' = ' '/^Path/{p=$2} /^Size/{print p, $2}'
```
Wygodniejsze niż parsowanie tabeli tekstowej z domyślnego `l` (kolumny o zmiennej szerokości).

## Porównanie z alternatywami dostępnymi na serwerze

| Potrzeba | 7z | Alternatywa |
|---|---|---|
| maksymalna kompresja ogólna | tak (LZMA2/PPMD) | `gzip`/`bzip2` słabsze, ale szybsze i wszędobylsze |
| pełna wierność uniksowa (uprawnienia, twarde dowiązania, właściciel) | częściowa (symlinki z `-snl`, NTFS-owe atrybuty z `-sni`/`-sns` nieistotne na Linuksie) | `tar` — natywnie zachowuje wszystko, zero niespodzianek |
| szyfrowanie z hasłem | AES-256, też nazw plików (`.7z`) | `gpg -c` (symetryczne, inna otoczka — patrz osobny skill `gpg`) |
| kompresja PDF | nieskuteczna na już skompresowanej treści PDF | `gs`/`qpdf` (kompresja strumieni wewnątrz PDF, inny mechanizm) |
| paczka do instalacji na Windows z podwójnym kliknięciem | SFX zbudowany tu jest binarny Linux, nieprzenośny | zwykły `.zip` — otwiera się natywnie w Eksploratorze |

## Szczegóły testu wykluczeń (`-x`/`-xr`) — dlaczego zawodzi z jawną listą plików

7-Zip przetwarza argumenty w dwóch fazach: najpierw buduje wewnętrzną listę plików do przetworzenia
(albo ze skanowania katalogu z uwzględnieniem masek `-i`/`-ai`, albo z jawnie podanych nazw na
linii poleceń), a dopiero potem stosuje filtr `-x`/`-xr` **do wyniku skanowania rekurencyjnego**.
Gdy plik trafił na listę jako jawny, dosłowny argument (bo powłoka rozwinęła glob przed
przekazaniem go programowi — to robi sama powłoka `bash`, nie 7z), 7z traktuje go jako świadomie
wybrany przez użytkownika i nie odfiltrowuje. Reguła praktyczna: **`-x`/`-xr` mają sens tylko wtedy,
gdy 7z sam skanuje katalog** (argument to nazwa katalogu, np. `dane/`, nie rozwinięty przez powłokę
wzorzec `dane/*.txt`).

## Benchmark wbudowany

```
7z b
```
Uruchamia standardowy test kompresji/dekompresji LZMA na syntetycznych danych i zwraca wynik w
MIPS oraz ocenę wykorzystania wątków — przydatne do szybkiej diagnozy, czy obciążenie serwera przez
inne usługi wpływa akurat teraz na wydajność kompresji, zanim zaplanuje się duże zadanie pakowania.

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | sukces |
| 1 | ostrzeżenie (np. plik pominięty, ale reszta się powiodła) |
| 2 | błąd krytyczny |
| 7 | błędna składnia linii poleceń |
| 8 | brak pamięci |
| 255 | przerwane przez użytkownika (sygnał) |

Warto sprawdzać `$?` po każdym `7z a`/`7z x` w skrypcie automatyzującym — kod 1 (ostrzeżenie) często
umyka przy sprawdzaniu tylko „czy > 0”, a bywa istotny (np. pominięty plik z powodu braku uprawnień
do odczytu).

## Licencja — szczegóły

- Rdzeń kompresji (LZMA/LZMA2/PPMD/BZip2) i program `7z`/`7za`/`7zr`: **GNU LGPL 2.1+**, można używać
  komercyjnie, modyfikować, redystrybuować pod warunkiem zachowania licencji dla zmodyfikowanych
  części biblioteki.
- Implementacja AES: kod w **domenie publicznej** (na bazie referencyjnej implementacji Brian
  Gladman), bez żadnych ograniczeń.
- Moduł unRAR (odczyt `.rar`): licencja unRAR — bezpłatny do użycia, ale z wyraźnym zakazem użycia
  kodu źródłowego do stworzenia **kompresora** do formatu RAR (odczyt i tworzenie innych formatów
  przez 7z pozostaje bez ograniczeń, w tym komercyjnie).
