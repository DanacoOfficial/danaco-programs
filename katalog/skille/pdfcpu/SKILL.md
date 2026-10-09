---
name: pdfcpu
description: "pdfcpu 0.15 – szybkie operacje na gotowych PDF: walidacja (relaxed/strict), scalanie i dzielenie, znaki wodne i stemple z numeracją stron (z polskimi znakami tylko z fontem użytkownika), ramki druku TrimBox/BleedBox w mm, n-up i broszura na A4, szyfrowanie AES-256 i uprawnienia, optymalizacja, obrót, wyciąganie obrazów, formularze. Sięgaj po ten skill przy „dodaj numerację stron/znak wodny WERSJA ROBOCZA”, „ustaw spady/TrimBox pod drukarnię”, „4 strony na arkuszu A4”, „broszura do zszycia”, „zabezpiecz PDF hasłem”, „sprawdź poprawność PDF przed wysyłką”, „podziel/połącz PDF”. Raster i redakcja – mutool; CMYK i kompresja zdjęć – gs."
---

# pdfcpu — struktura, oznaczenia i przygotowanie PDF

## 1. Do czego i kiedy co innego

`pdfcpu` (Go, jeden plik) operuje na **strukturze** istniejącego PDF: strony, ramki, nakładki,
szyfrowanie, metadane. Operacje na typowym dokumencie trwają 15–40 ms. Nie renderuje, nie zmienia
kolorów, nie edytuje tekstu strony.

| Zadanie | Narzędzie |
|---|---|
| znak wodny, stempel, numeracja stron, boxy, n-up, broszura, hasło | **pdfcpu** |
| podgląd strony, redakcja danych, tekst z pozycjami | `mutool` |
| zmniejszenie zdjęć, CMYK z profilem, PDF/A | `gs` |
| scalanie z zachowaniem zakładek i struktury, linearyzacja, naprawa | `qpdf` |
| impozycja zaawansowana (składki, cięcie) | `pdfimpose` |
| zgodność PDF/A, PDF/UA | `verapdf` |

## 2. Uruchamianie

- `pdfcpu` 0.15.0 (`pdfcpu version`), `/danaco-nexus/danaco-programs/bin/pdfcpu`.
- Konfiguracja i fonty użytkownika: `~/.config/pdfcpu/` (`config.yml`, `fonts/`). Na kontach admin i
  agent jest zainstalowany font **Roboto-Regular** (pełne polskie znaki) – sprawdzone 01.10.2026.
  `-c disable` wyłącza konfigurację (wtedy także fonty użytkownika).
- Opisy (`"klucz:wartość, …"`) zawsze po `--`, jeśli zaczynają się od myślnika lub zawierają spacje
  na początku: `pdfcpu watermark add -- "tekst" "opis" we.pdf wy.pdf`.
- Jednostki: domyślnie punkty; `-u mm` (także `cm`, `in`) dla boxów i marginesów. `"3mm"` w opisie
  to błąd (`strconv.ParseFloat: parsing "3mm"`).
- Katalog docelowy `split`, `extract`, `poster` musi istnieć: inaczej `create temporary output … no
  such file or directory` i kod 1.

## 3. Wiedza: fonty w nakładkach tekstowych

Znaki wodne i stemple tekstowe domyślnie używają fontów standardowych PDF (Helvetica, Times, Courier),
które **nie mają polskich liter**. Sprawdzone 01.10.2026: `"Wersja robocza – zażółć"` domyślnym
fontem dało na stronie „Wersja robocza – za ó” (ż, ł, ć zniknęły bez ostrzeżenia). Z
`fontname:Roboto-Regular` – pełny napis. Zasada: **każda nakładka z polskim tekstem ma
`fontname:` fontu TrueType z polskimi znakami** (`pdfcpu fonts list` pokazuje dostępne; własny krój
marki: `pdfcpu fonts install kroj.ttf`). Po nałożeniu zawsze obejrzyj stronę (`mutool draw`).

## 4. Wiedza: ramki druku i spady

- **MediaBox** – cały arkusz pliku; **TrimBox** – format netto po obcięciu; **BleedBox** – obszar
  spadu (zwykle TrimBox + 3 mm z każdej strony); CropBox – co pokazuje przeglądarka.
- Spad musi być **w treści**: tło i zdjęcia dochodzące do krawędzi muszą wychodzić 3 mm poza format
  netto. Dokument A4 przygotuj jako 216×303 mm (w `typst`: `#set page(width: 216mm, height: 303mm)`),
  potem ustaw TrimBox 3 mm do środka. Ustawienie `trim:3` na zwykłym A4 daje format netto 204×291 mm
  – sprawdzone: `TrimBox (mm) (3.00, 3.00, 207.00, 294.00) w=204.00 h=291.00` – czyli zły produkt.
- Wartość spadu, minimalny margines bezpieczny (zwykle 3–5 mm od linii cięcia) i format podaje drukarnia.

## 5. Przepisy (sprawdzone 01.10.2026)

### Przepis 1. Bramka poprawności przed wysyłką
```bash
pdfcpu validate dokument.pdf; echo $?            # relaxed – kod 0 = do przyjęcia
pdfcpu validate --mode strict dokument.pdf; echo $?
pdfcpu info dokument.pdf                          # strony, rozmiar, szyfrowanie, formularz, tagi
```
**Interpretacja strict:** pliki z `typst` i `img2pdf` dały w trybie strict `validation error …
date object: <D:20261001233439Z> invalid date` (kod 1), choć daty w tej postaci są poprawne w
PDF 2.0 i akceptowane przez przeglądarki; ten sam dokument po `gs` (PDF/A) – `validation ok`.
Błąd strict czytaj: daty i drobne odstępstwa metadanych = zwykle bez znaczenia; uszkodzone obiekty,
brak fontów, błędny xref = do naprawy (`qpdf`, `mutool clean`). Kod wyjścia relaxed traktuj jako
twardą bramkę, strict – jako raport do oceny.

### Przepis 2. Numeracja stron i znak wodny wersji roboczej
```bash
pdfcpu stamp add -- "Strona %p z %P" \
  "fontname:Roboto-Regular, points:9, pos:bc, off:0 20, scale:1 abs, rot:0, fillcolor:#555555" \
  raport.pdf raport-num.pdf
pdfcpu watermark add -- "WERSJA ROBOCZA – do akceptacji" \
  "fontname:Roboto-Regular, scale:0.6 rel, rot:45, op:0.3" raport-num.pdf raport-robocza.pdf
```
Sprawdzone: `Strona 1 z 4` … `Strona 4 z 4` w tekście PDF; znak wodny z polskimi znakami. `stamp`
rysuje **nad** treścią, `watermark` **pod** (zasłonięty przez nieprzezroczyste tła i zdjęcia – na
katalogach ze zdjęciami użyj `stamp` z `op:0.3`). Nakładka tekstowa jest tekstem: `pdftotext` ją
wyciąga, a usunięcie to `pdfcpu watermark remove` / `stamp remove`. Do znaku, którego nie da się
łatwo usunąć – nałożenie i rasteryzacja (`gs`/`mutool`), kosztem jakości.

### Przepis 3. Spady pod drukarnię
```bash
pdfcpu boxes add -u mm -- "trim:3" ulotka-216x303.pdf ulotka-boxy.pdf
pdfcpu boxes list -u mm ulotka-boxy.pdf
```
Wynik oczekiwany dla A4 ze spadem: MediaBox 216×303, TrimBox `(3, 3, 213, 300)` = 210×297.

### Przepis 4. Kilka stron na arkuszu i broszura
```bash
pdfcpu nup -- "form:A4, border:off, margin:5" podglad-4up.pdf 4 katalog.pdf
pdfcpu booklet -- "formsize:A4" broszura.pdf 2 katalog-a5.pdf
```
Sprawdzone: `nup` 4 strony → 1 arkusz 595×842 pt, 0,03 s; `booklet` 4 strony → 2 arkusze A4 w
kolejności do złożenia i zszycia. **Zawsze podawaj format arkusza** (`form:`/`formsize:`) – bez
niego pdfcpu bierze wymiar pierwszej strony wejścia. Broszura: liczba stron wejścia powinna być
wielokrotnością 4 (dopełnij pustymi: `pdfcpu pages insert -p 4 -m after we.pdf wy.pdf` – sprawdzone: strona dodana). Strony A4 na broszurze A4 są
pomniejszane do A5 – projektuj od razu w A5.

### Przepis 5. Hasło dla klienta
```bash
pdfcpu encrypt --key 256 --upw "$HASLO_ODCZYTU" --opw "$HASLO_WLASCICIELA" --perm print oferta.pdf oferta-haslo.pdf
pdfcpu info --upw "$HASLO_ODCZYTU" oferta-haslo.pdf | grep -A3 Permissions
pdfcpu decrypt --upw "$HASLO_ODCZYTU" oferta-haslo.pdf oferta-jawna.pdf
```
Sprawdzone 01.10.2026: `using AES-256`, `Encrypted: Yes`; po `decrypt` – `Encrypted: No`. Hasła to
opcje długie (`--upw`; `-upw` kończy się `unknown shorthand flag: 'u'`). **Domyślne uprawnienia to
`none`** (`permission bits: 000000000000`) – klient z hasłem otworzy plik, ale jego program może
odmówić druku. Ofertę i umowę szyfruj z `--perm print` lub `--perm all` (sprawdzone: `Bit 3: true
(print…)`). Hasła trzymaj w zmiennych/plikach 600, nie w historii poleceń; hasło przekaż innym
kanałem niż plik. Same **uprawnienia bez hasła odczytu** nie chronią treści – programy mogą je
zignorować. Szyfrowanie po podpisie unieważnia podpis cyfrowy.

### Przepis 6. Scalanie, dzielenie, obrót, optymalizacja
```bash
pdfcpu merge -- wynik.pdf a.pdf b.pdf c.pdf            # tryb create; -m append dokleja do istniejącego
mkdir -p strony && pdfcpu split katalog.pdf strony     # strony/katalog_1.pdf … _N.pdf
pdfcpu split katalog.pdf strony 2                      # po 2 strony
pdfcpu rotate katalog.pdf 90 obrocony.pdf              # tylko wielokrotności 90°
pdfcpu optimize wynik.pdf wynik-opt.pdf                # usuwa duplikaty zasobów po wielu operacjach
mkdir -p obrazy && pdfcpu extract -mode image katalog.pdf obrazy
```
`merge -b` dodaje zakładki z nazw plików. Kolejność: najpierw scalanie i nakładki, na końcu `optimize`.

### Przepis 7. Formularze
```bash
pdfcpu form list formularz.pdf                          # pola, typy, identyfikatory
pdfcpu form export formularz.pdf pola.json              # szkielet danych
pdfcpu form fill formularz.pdf dane.json wypelniony.pdf
pdfcpu form lock wypelniony.pdf zablokowany.pdf         # pola tylko do odczytu
```
Do masowego wypełniania z CSV: `pdfcpu form multifill`. Polskie znaki w polach wymagają fontu pola z
tymi znakami – sprawdź wypełniony formularz podglądem. Spłaszczenie pól do treści: `mutool bake`.

Pełna tabela podkomend i składnia opisów: `references/opisy-i-polecenia.md`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak ż, ł, ć w znaku wodnym/stemplu | font standardowy bez polskich liter | `fontname:Roboto-Regular` lub `fonts install` |
| znak wodny niewidoczny na zdjęciach | `watermark` jest pod treścią | `stamp … op:0.3` |
| `parsing "3mm": invalid syntax` | jednostka w opisie | `-u mm` i same liczby |
| format netto 204×291 zamiast A4 | TrimBox na dokumencie bez spadu | dokument 216×303, potem `trim:3` |
| `n-up` w rozmiarze pierwszej strony | brak `form:` | `form:A4` |
| `create temporary output … no such file or directory` | brak katalogu wyjściowego | `mkdir -p` |
| strict: `invalid date` | pedantyczna kontrola dat | patrz przepis 1 – zwykle bez znaczenia |
| „writing …” a pliku nie ma | błąd po wypisaniu komunikatu (np. złe hasło) | sprawdzaj kod wyjścia |
| plik wynikowy się nie zmienił, kod 0 | istniejący plik wyjściowy: `Use --force to overwrite.` i **kod 0** (sprawdzone) | `--force` albo nowa nazwa; w skryptach sprawdzaj datę/rozmiar pliku |

## 7. Kontrola wyniku

- Kod wyjścia 0, `pdfcpu info` – liczba i rozmiar stron, `Encrypted`, `Form`.
- Podgląd strony z nakładką: `mutool draw -q -r 80 -o podglad.png wynik.pdf 1`.
- Numeracja: `pdftotext wynik.pdf - | grep -c 'Strona'` = liczba stron.
- Boxy: `pdfcpu boxes list -u mm` – TrimBox = format zamówiony.

## 8. Łańcuchy

- `typst` (A4 + 3 mm spadu) → przepis 3 → `gs` CMYK z profilem (skill `gs`) → `pdfcpu validate` → drukarnia.
- `pandoc`/`typst` (raport) → przepis 2 (numeracja, WERSJA ROBOCZA) → akceptacja → wersja bez znaku.
- `pdfcpu merge` → `pdfcpu optimize` → `qpdf --linearize` (publikacja WWW).

## 9. Licencja

pdfcpu – Apache-2.0 (`/danaco-nexus/danaco-programs/dokumenty/pdfcpu/program/LICENSE.txt`).
