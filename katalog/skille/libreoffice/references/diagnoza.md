---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: konwersje i procesy LibreOffice, wygląd dokumentu, edycja tekstu i stylów, arkusze, prezentacje, PDF"
---

# Diagnoza

Kiedy czytać ten plik: gdy coś nie działa albo wynik wygląda inaczej, niż zamierzono; najpierw znajdź objaw w tabeli,
potem czytaj odpowiedni plik tematyczny.

## Spis treści

1. Procesy i konwersje
2. Wygląd i układ
3. Edycja tekstu i stylów
4. Arkusze
5. Prezentacje
6. PDF, PDF/A, PDF/UA
7. Szybka diagnoza pliku

## 1. Procesy i konwersje

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi przy 98% CPU, `lu*.tmp` rośnie do gigabajtów | `--convert-to txt:Text` (także `Text (encoded)`) na DOCX | nie używaj; tekst przez `pandoc -t plain` albo PDF i `pdftotext` |
| `timeout` nie kończy procesu | zombie `soffice.bin`, wiszący `oosplash` | `timeout -k 3 N`, potem usuń `lu*.tmp` i `.~lock.*` (`konwertuj.sh` to robi) |
| wynik zniknął przy pracy równoległej | wspólny profil użytkownika | osobny `-env:UserInstallation` na zadanie |
| kod 1, „source file could not be loaded” | brak pliku, zła ścieżka, plik zaszyfrowany albo uszkodzony | sprawdź istnienie i otwarcie; zaszyfrowany: `msoffcrypto` w `python-biuro` |
| `lo.py`: „nie udało się otworzyć” | pozostała blokada `.~lock.nazwa#` po przerwanej sesji albo plik uszkodzony | usuń blokadę (pełna ścieżka), sprawdź plik `unzip -t` |
| `lo.py`: „LibreOffice nie wystartował” | profil w niezapisywalnym miejscu, `TMPDIR` pełny | `TMPDIR` w katalogu zapisywalnym, sprawdź `libreoffice --version` |
| długi ślad `liblangtag` na stderr | brak rejestru znaczników językowych | nieszkodliwy; przekieruj stderr |
| „Overwriting: …” | ta sama nazwa bazowa w jednym `--outdir` | osobne katalogi wyników |
| konwersja do HTML tworzy plik PNG obok | obraz dokumentu wyeksportowany osobno | oczekiwane; zabierz oba pliki |
| `PackageNotFoundError` w python-docx | plik DOC, ODT, uszkodzony albo zaszyfrowany | `konwertuj.sh docx …` albo odszyfruj |
| `docxcompose` zapisał `composed.docx` | brak `-o` | zawsze `-o` |

## 2. Wygląd i układ

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| inny krój w PDF niż w Wordzie | krój źródła nieobecny na serwerze (Aptos, Segoe UI, Georgia) | krój z zamiennikiem metrycznym (Calibri, Cambria, Arial, Times New Roman) albo krój w PDF wyłącznie wynikowym; `pdffonts` |
| inna liczba stron niż w Wordzie | krój bez zamiennika, strona Letter zamiast A4, zmiany śledzone | `kontrola-struktury.py` (format papieru), `kontrola-wizualna.py` (kroje), akceptacja zmian |
| tabela wystaje poza stronę | suma szerokości kolumn większa od bloku tekstu | szerokości jawne w mm, razem 156 mm (raport) |
| nagłówek na dole strony | brak „razem z następnym” | styl nagłówka z `keep_with_next` |
| pojedyncza pozycja listy na nowej stronie | lista rozdarta | `keep_with_next` na pozycjach oprócz ostatniej |
| ostatnia strona z 1–3 wierszami | łamanie | skróć, zmień odstępy w stylu, przenieś nagłówek z listą na nową stronę |
| wiersz tabeli rozdarty między strony | brak `cantSplit` | właściwość wiersza `cantSplit` |
| spacje i tabulatory wyglądają jak tabela | układ na znakach | prawdziwa tabela |
| numeracja nagłówków nie działa lub zaczyna od złej liczby | definicja listy niepowiązana ze stylami nagłówków | `numPr` w stylach Heading 1–3 i `pStyle` w poziomach listy (wzorzec: `buduj-szablony.py`) |
| spis treści ma stare numery stron albo nie ma wpisów | pola nieaktualizowane | `lo.py aktualizuj` albo `lo.py spis` po ostatniej zmianie treści |
| rozmyty obraz | ≤ 120 ppi przy rozmiarze w dokumencie | obraz większy lub mniejszy rozmiar; `kontrola-wizualna.py` zgłasza `obraz-niska-rozdzielczosc` |
| brak polskich liter w PDF | krój bez glifów albo mapy Unicode | `pdffonts` (kolumna `uni`), inny krój |
| tekst w tabeli innym krojem niż w stylu | akapit komórki ma styl Normal z własnym krojem | styl „Tabela tekst” |
| krój ustawiony w stylu nie działa w Wordzie | atrybuty motywu (`asciiTheme`) w stylu mają pierwszeństwo przed nazwą kroju | usuń atrybuty motywu z `w:rFonts` stylu (wzorzec: `oczysc_motyw_kroju`) |
| słowa rozstrzelone w justowanym tekście | brak dzielenia wyrazów | `w:autoHyphenation` w `settings.xml` |
| jednoliterowy spójnik na końcu wiersza | zwykła spacja | `typografia-dokumentu.py` |

## 3. Edycja tekstu i stylów

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zamiana ma 0 trafień | wzorzec rozbity na przebiegi, twarda spacja w tekście, tekst w polu | `zamien-tekst.py` (łączy przebiegi, spacja pasuje do twardej); pole formularza i obraz wymagają innej drogi |
| po zapisie stylu wszystko wygląda tak samo | formatowanie ręczne w akapitach nadpisuje styl | usuń formatowanie ręczne (`przelej-do-szablonu.py`) |
| `KeyError: no style with name …` | nazwa stylu inna niż zakładana (polska zamiast angielskiej) | `[s.name for s in doc.styles]` |
| lista bez punktorów po wstawieniu | akapit bez stylu listy i bez numeracji | styl „List Bullet” lub „List Number” z wzorca |
| pandoc ze wzorcem `--reference-doc` rozsypał listy i tabele (numery nagłówków w komórkach) | wzorzec nie ma stylów, do których pandoc się odwołuje (Compact, First Paragraph, Table) | `md-do-szablonu.py` zamiast pandoc dla wzorców z `assets/` |
| wstawiona treść trafiła do ostatniej komórki tabeli | wstawianie na końcu dokumentu kończącego się tabelą | wstawiaj przed akapitem; `docxcompose` |
| `lo.py polacz` odmawia | pierwszy plik kończy się tabelą | `docxcompose` |
| format komórki Calca się nie zmienia | dokument otwarty do odczytu | otwórz do zapisu |
| porównanie daje 0 zmian | dokument do odczytu albo zmiana tylko wyglądu | otwórz do zapisu; wygląd sprawdź `diff-pdf` |
| styl tabeli i opis obrazu zniknęły | konwersja przez DOC albo ODT | zostań w OOXML; sprawdź `kontrola-struktury.py` |
| obraz z dokumentu nie trafił do wzorca | obraz zakotwiczony (poza tekstem) | `przelej-do-szablonu.py` zgłasza go; wstaw obraz w tekście |
| stopka ma tekst wzorca | stopka wzorca nie jest zmieniana przez wypełnianie | `--stopka` w `md-do-szablonu.py` i `przelej-do-szablonu.py`, albo edycja stopki |

## 4. Arkusze

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pandas widzi `NaN` w kolumnie z formułą | brak wartości zbuforowanych (openpyxl) | `lo.py przelicz` |
| LibreOffice pokazuje 0 w komórce z formułą | xlsxwriter bez `value=` | `value=` albo `lo.py przelicz` |
| `#NAME?` | polska nazwa funkcji albo przecinek jako separator w UNO | angielskie nazwy, średnik w UNO |
| `###` w komórce | kolumna za wąska dla formatu | szerokość kolumny; `kontrola-wizualna.py` zgłasza `kratki-w-komorce` |
| CSV w jednej kolumnie albo liczby pocięte | domyślny separator `,` | `--infilter="CSV:59,34,76,1,,1045"` |
| pasek danych zmienił się w gradient | openpyxl obciął rozszerzenie formatowania | edycja w UNO lub xlsxwriter od nowa |
| wydruk ucięty po prawej | brak dopasowania do szerokości strony | `fit_to_pages(1, 0)`, orientacja pozioma |
| liczby sortują się jak tekst | liczby zapisane jako tekst | typ liczbowy z formatem |

## 5. Prezentacje

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tytuł niewidoczny na ciemnym slajdzie | styl tytułu w `a:pPr/a:defRPr` zamiast `lstStyle` pola układu | styl w `lstStyle` |
| pola układu w złych miejscach po zmianie rozmiaru | geometria nieprzeliczona | pozycje w każdym układzie |
| brak numeru slajdu | `add_slide` nie kopiuje pola numeru | skopiuj pole numeru z układu |
| w edytorze „Kliknij, aby dodać tekst” | puste pole zastępcze | usuń puste pola |
| tekst wystaje ze slajdu | za dużo słów | skróć (60 słów), nie zmniejszaj czcionki |
| `createReplaceDescriptor` zgłasza AttributeError | metoda jest na stronie, nie w dokumencie | `doc.getDrawPages().getByIndex(i).createReplaceDescriptor()` |
| `--convert-to png` daje jeden plik | tylko pierwszy slajd | przez PDF i `pdftoppm` |

## 6. PDF, PDF/A, PDF/UA

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `verapdf --flavour ua1`: klauzula 7.3-1 | obraz bez tekstu alternatywnego | opis obrazu w źródle, eksport od nowa |
| `verapdf --flavour ua1`: brak tytułu | pusta właściwość Tytuł | tytuł dokumentu w źródle |
| PDF/A niezgodny | krój nieosadzony, brak identyfikacji PDF/A | eksport `--pdfa 2` z LibreOffice, nie przeróbka gotowego PDF; raport `verapdf --format xml` i `podsumuj-raport.py` |
| PDF pokazuje tekst wstawiony i usunięty | zmiany śledzone w źródle | `lo.py zmiany … akceptuj` |
| PDF z nieaktualnym spisem treści | pola nieodświeżone | `lo.py aktualizuj` przed eksportem |
| krój zastępczy w PDF | krój źródła bez zamiennika | `kontrola-wizualna.py` (`kroj-bez-zamiennika`) |
| `pdftotext` zwraca pusty tekst | PDF to skan | `ocrmypdf` |

## 7. Szybka diagnoza pliku

```
unzip -l plik.docx                                   # budowa, rozmiary części
python-dokumenty-2 kontrola-struktury.py plik.docx   # style, formatowanie ręczne, obrazy, zmiany
python-dokumenty-2 kontrola-wizualna.py plik.docx --katalog kw   # strony, kroje, pomiary
/usr/bin/python3 -I lo.py info plik.docx             # strony, style, kroje w akapitach
```

Brak wyniku lub dziwny wynik: sprawdź kolejno, czy plik się otwiera (`unzip -t`), czy konwersja daje kod 0 i niepusty
plik, czy proces nie został zombie (`pgrep -a soffice`), czy blokada `.~lock.*` nie została po przerwanej sesji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/diagnoza.md`
