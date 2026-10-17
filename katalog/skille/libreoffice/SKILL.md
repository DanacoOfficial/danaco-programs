---
name: libreoffice
description: "Codzienna praca z gotowymi plikami DOCX, XLSX, PPTX i ODT silnikiem LibreOffice 26.2 bez okna: edycja tekstu, stylów, pól i formuł z zachowaniem formatowania, szablony i seria pism z danych, łączenie, porównanie wersji ze zmianami śledzonymi, konwersje, PDF/A i PDF/UA z walidacją, a przy tym dokument ma dobrze wyglądać: typografia polska, style, tabele, arkusze, slajdy, wzorce i kontrola wizualna ze zrzutów stron. Używaj zawsze, gdy zadanie dotyczy pliku Office: popraw, wypełnij, zamień, połącz, porównaj, sformatuj, zamień na PDF, zrób ofertę, raport, umowę, pismo, zestawienie albo prezentację, także gdy nikt nie wspomina o LibreOffice."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (libreoffice, alias soffice; bez okna, bez sieci), skrypty paczki przez python-dokumenty-2 i /usr/bin/python3 (moduł uno); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0413
  program: libreoffice
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "26.2.6.3"
---

# libreoffice: pliki Office bez okna, z dobrym wyglądem

Ta paczka uczy trzech rzeczy, których model sam z siebie nie robi dobrze przy plikach Office:

1. **Edytować bez okna i bez niszczenia pliku.** Zmiana tekstu, stylu, pola, formuły, porównanie wersji i eksport
   robisz narzędziem, które zachowuje resztę dokumentu, a nie przepisywaniem całości przez model.
2. **Dbać o wygląd.** Dokument ma hierarchię, polską typografię, style zamiast formatowania ręcznego i krój, który
   odbiorca zobaczy tak samo. Wzorce w `assets/` są punktem wyjścia, nie ozdobą.
3. **Mierzyć wynik, a nie zgadywać.** Każdy plik przechodzi kontrolę struktury i kontrolę wizualną (strony jako PNG,
   które oglądasz, plus pomiary), a wynik poprawiasz do progów.

Wersja silnika: LibreOffice 26.2.6.3 (pakiet systemowy). Polecenie `libreoffice` (alias `soffice`) startuje cały
pakiet biurowy bez interfejsu; start kosztuje 1,3–2 s na wywołanie.

## Kiedy co

| Zadanie | Sięgnij po |
|---|---|
| zamiana tekstu lub pól `{{pole}}` z zachowaniem formatowania (DOCX, PPTX, XLSX) | `scripts/zamien-tekst.py` |
| seria pism z listy CSV | `zamien-tekst.py` w pętli, potem jedna konwersja wsadowa (`references/szablony-i-laczenie.md`) |
| spis treści, pola, numery stron, przeliczenie formuł, porównanie, zmiany śledzone, PDF/A i PDF/UA | `scripts/lo.py` (`references/uno-edycja-bez-okna.md`) |
| plik od klienta wygląda źle, trzeba go uporządkować | `scripts/przelej-do-szablonu.py` do wzorca z `assets/` |
| Markdown do dokumentu w stylach wzorca | `scripts/md-do-szablonu.py` |
| nowy dokument: raport, oferta, pismo, umowa, zestawienie, prezentacja | wzorzec z `assets/` + `references/koncepcja-dokumentu.md` |
| polska typografia w DOCX i PPTX | `scripts/typografia-dokumentu.py` |
| ocena dokumentu przed oddaniem | `scripts/kontrola-struktury.py` i `scripts/kontrola-wizualna.py` |
| konwersja DOCX, XLSX, PPTX, ODT do PDF, PDF/A, CSV | `scripts/konwertuj.sh`, dla serii `unoconvert` z usługą `unoserver` |
| dziesiątki konwersji w pętli | `unoconvert` przez `unoserver` |
| dokument z szablonu z pętlami i formatami kwot | `carbone-render`, `docxtpl` (w `python-dokumenty-2`) |
| łączenie plików DOCX | `docxcompose` |
| tekst z DOCX | `pandoc -t plain`, nie `--convert-to txt` |
| edycja PDF, formularze interaktywne | `pdfcpu`; skan do tekstu `ocrmypdf` |

## Jak myśleć o zadaniu

1. **Zrozum, co oddajesz i komu.** Plik edytowalny wymaga krojów z metrycznym zamiennikiem (Calibri, Cambria, Arial,
   Times New Roman); PDF może mieć dowolny zainstalowany krój. Cel (czytanie, archiwum, druk, ekran) wybiera format
   i opcje (`references/przeplyw-pracy.md`).
2. **Przed dokumentem koncepcja.** Czytelnik, co ma zrobić, jeden wniosek; kilka różnych struktur w zdaniu każda;
   wybór po funkcji. Banał: poprawny technicznie dokument z nagłówkami „Wprowadzenie” i „Podsumowanie”
   (`references/koncepcja-dokumentu.md`).
3. **Najmniej cudzego silnika.** Zmiana tekstu przez XML (`zamien-tekst.py`), treści przez python-docx na istniejących
   akapitach, silnik LibreOffice tylko tam, gdzie potrzebny jest układ (pola, spis, porównanie, PDF).
4. **Styl zamiast formatowania ręcznego.** Jeden styl poprawiony naprawia setki akapitów; krój, rozmiar i kolor w stylu,
   a nie w przebiegu; wzorzec z `assets/` zamiast `Document()` z domyślnego szablonu biblioteki
   (`references/uklad-i-style.md`).
5. **Polska typografia na końcu zmian treści**: twarde spacje po jednoliterowych spójnikach, cudzysłowy „”, półpauza,
   liczby i jednostki (`references/typografia-dokumentu.md`).
6. **Zmierz i obejrzyj.** `kontrola-struktury.py` (kod 1 = błąd), `kontrola-wizualna.py` (kod 1 = błąd), odczyt `arkusz.png`
   narzędziem Read; strona 1 zawsze w całości. Maksymalnie trzy iteracje poprawek, potem raport z uwagami pozostałymi.
7. **Dowód w raporcie.** Liczby zmian, wyniki kontroli, co przeniesiono i czego nie, założenia przy braku danych.

## Przepływ w skrócie

| Krok | Plik |
|---|---|
| cel, wybór metody, kolejność, pętla kontroli | `references/przeplyw-pracy.md` |
| koncepcja, banały, test koncepcji | `references/koncepcja-dokumentu.md` |
| progi liczbowe, lista kontrolna przed oddaniem | `references/kryteria-jakosci.md` |
| typowe błędy agenta ze skutkiem zmierzonym | `references/bledy-typowe-agenta.md` |
| krój, skala, interlinia, spacje, cudzysłowy | `references/typografia-dokumentu.md` |
| marginesy, nagłówki, listy, tabele, obrazy, wzorce i zmiana identyfikacji | `references/uklad-i-style.md` |
| edycja silnikiem LibreOffice: `lo.py`, własne skrypty UNO | `references/uno-edycja-bez-okna.md` |
| edycja bez silnika: XML, python-docx, python-pptx, openpyxl | `references/edycja-bezposrednia-ooxml.md` |
| szablony, seria dokumentów, łączenie, cudza treść do wzorca | `references/szablony-i-laczenie.md` |
| porównanie wersji, zmiany śledzone | `references/porownanie-i-zmiany.md` |
| arkusze: formuły, formaty, druk, wykres | `references/arkusze-xlsx.md` |
| prezentacje: tytuł-wniosek, układy, budowa z wzorca | `references/prezentacje-pptx.md` |
| konwersje, PDF/A, PDF/UA, kroje | `references/konwersje-i-pdf.md` |
| całe zlecenia krok po kroku | `references/przyklady-rozpracowane.md` |
| coś nie działa | `references/diagnoza.md` |
| współpraca z innymi programami, potoki | `references/integracje.md` |

## Zasady każdego wywołania silnika

- `--headless --norestore` zawsze; wynik do `--outdir` w katalogu projektu lub `$TMPDIR`.
- **Własny profil** `-env:UserInstallation=file://<katalog zadania>/profil`. Kilka wywołań na wspólnym profilu gubi
  pliki (w próbie 1 z 3 równoległych konwersji skończyła się kodem 1 bez wyniku).
- **`timeout -k 3 N`**, nie samo `timeout N`: po SIGTERM `soffice.bin` zostaje zombie, a `oosplash` wisi.
- **Sukces = kod 0 i plik wynikowy.** Brak pliku wejściowego daje „source file could not be loaded” i kod 1;
  ostrzeżenia na stderr (ślad `liblangtag`) nic nie znaczą.
- Wiele plików w jednym poleceniu (`--convert-to pdf --outdir pdf *.docx`) kosztuje jeden start silnika.

`scripts/konwertuj.sh` łączy te zasady (profil tymczasowy, `timeout -k 3`, sprzątanie `lu*.tmp` i `.~lock.*`, kontrola
każdego wyniku). `scripts/lo.py` robi to samo dla operacji UNO.

## Przepisy

### DOCX i PPTX do PDF wsadowo z kontrolą wyników

```bash przepis
printf '# Umowa\n\nZażółć gęślą jaźń – test.\n' > umowa.md
pandoc umowa.md -o umowa.docx
printf '## Slajd pierwszy\n\nTreść\n\n## Slajd drugi\n\nWięcej\n' > prez.md
pandoc prez.md -o prez.pptx
bash "$SKILL_DIR/scripts/konwertuj.sh" pdf pdf umowa.docx prez.pptx brak.docx || echo "kod=$?"
pdftotext pdf/umowa.pdf - | grep Zażółć
pdfinfo pdf/prez.pdf | grep -E 'Pages|Page size'
# oczekiwane: ok: pdf/umowa.pdf
# oczekiwane: brak wyniku: brak.pdf
# oczekiwane: kod=1
# oczekiwane: Zażółć gęślą jaźń – test.
# oczekiwane: Pages:           2
# oczekiwane: 720 x 405
# limit: 300
```

### CSV ze średnikiem: domyślny import psuje kolumny

```bash przepis
printf 'Produkt;Ilość;Cena\nKubek;2;39,99\n' > dane.csv
bash "$SKILL_DIR/scripts/konwertuj.sh" xlsx zle dane.csv > /dev/null
unzip -p zle/dane.xlsx xl/sharedStrings.xml | grep -o 'Kubek;2;39<'
LO_INFILTER="CSV:59,34,76,1,,1045" bash "$SKILL_DIR/scripts/konwertuj.sh" xlsx dobre dane.csv
bash "$SKILL_DIR/scripts/konwertuj.sh" 'csv:Text - txt - csv (StarCalc):59,34,76,1,,1045' wyj dobre/dane.xlsx > /dev/null
cat wyj/dane.csv
# oczekiwane: Kubek;2;39<
# oczekiwane: ok: dobre/dane.xlsx
# oczekiwane: Kubek;2;39,99
# limit: 300
```

Parametry filtra: `59` separator `;`, `34` cudzysłów, `76` UTF-8, `1` od pierwszego wiersza, puste: format kolumn domyślny,
`1045` język polski (przecinek dziesiętny). Format komórki nie przechodzi przez CSV: „4,50” wraca jako „4,5”.

### Zamiana pola rozbitego na przebiegi z zachowaniem pogrubienia

```bash przepis
python-dokumenty-2 -c "
from docx import Document
d = Document(); p = d.add_paragraph('Wynagrodzenie wynosi ')
p.add_run('{{kw').bold = True; p.add_run('ota}} zł'); d.save('u.docx')"
python-dokumenty-2 "$SKILL_DIR/scripts/zamien-tekst.py" u.docx w.docx '{{kwota}}' '1 234,00'
python-dokumenty-2 -c "
from docx import Document
print([(r.text, r.bold) for r in Document('w.docx').paragraphs[0].runs])"
# oczekiwane: '{{kwota}}'
# oczekiwane: ('1 234,00', True)
```

Naiwna zamiana w `run.text` nie znajduje `{{kwota}}`, bo leży w dwóch przebiegach; skrypt składa tekst akapitu,
wstawia zamiennik w pierwszym przebiegu i zostawia jego formatowanie.

### Zły dokument do wzorca i kontrola

```bash przepis
python-dokumenty-2 "$SKILL_DIR/scripts/przyklad-zly-dokument.py" zly.docx
python-dokumenty-2 "$SKILL_DIR/scripts/kontrola-struktury.py" zly.docx 2>/dev/null | grep -E "brak-stylow|podsumowanie" || true
python-dokumenty-2 "$SKILL_DIR/scripts/przelej-do-szablonu.py" zly.docx "$SKILL_DIR/assets/szablon-raport.docx" nap.docx
python-dokumenty-2 "$SKILL_DIR/scripts/typografia-dokumentu.py" nap.docx nap.docx
python-dokumenty-2 "$SKILL_DIR/scripts/kontrola-struktury.py" nap.docx 2>/dev/null | grep -E "style:|podsumowanie" || true
# oczekiwane: brak-stylow
# oczekiwane: klasyfikacja:
# oczekiwane: Heading 1: 4
# oczekiwane: podsumowanie: błędów 1, uwag 0
```

Po przelaniu zostaje jeden błąd: obraz bez opisu. Opis dopisujesz w `docPr` (`descr`), a nie zgadujesz, że „wygląda dobrze”.

### Wzorzec raportu: kontrola wizualna i pomiar

```bash przepis
cp "$SKILL_DIR/assets/szablon-raport.docx" raport.docx
python-dokumenty-2 "$SKILL_DIR/scripts/kontrola-wizualna.py" raport.docx --katalog kw
test -s kw/arkusz.png && test -s kw/strona-1.png && echo "zrzuty-sa"
# oczekiwane: kroje-w-pdf: Caladea
# oczekiwane: strony: 2 stron
# oczekiwane: podsumowanie: błędów 0, uwag 0
# oczekiwane: zrzuty-sa
```

Wynik oglądasz narzędziem Read na `kw/arkusz.png` (przegląd) i `kw/strona-1.png` (strona 1 w całości, 110 ppi).

### Pułapka kroju: Aptos wraca jako krój z szeryfami

```bash przepis
python-dokumenty-2 -c "
from docx import Document
d = Document(); d.styles['Normal'].font.name = 'Aptos'
for i in range(6): d.add_paragraph('Termin płatności wynosi czternaście dni od doręczenia faktury. ' * 4)
d.save('aptos.docx')"
python-dokumenty-2 "$SKILL_DIR/scripts/kontrola-wizualna.py" aptos.docx --katalog kw | grep -E "kroj-bez-zamiennika|kroje-w-pdf" | cut -c1-90
# oczekiwane: kroje-w-pdf: NotoSerif
# oczekiwane: kroj-bez-zamiennika: krój Aptos
```

Kroje z metrycznym zamiennikiem na tym serwerze: Calibri (Carlito), Cambria (Caladea), Arial (Arimo, Liberation Sans),
Times New Roman (Tinos, Liberation Serif), Courier New (Cousine, Liberation Mono). Reszta zmienia łamanie wierszy
i liczbę stron (zmierzone: 7 stron zamiast 6).

### PDF/A-2b z tagami przez opcje eksportu

```bash przepis
printf '# Pismo\n\nTreść pisma do archiwum.\n' > pismo.md
pandoc pismo.md -o pismo.docx
bash "$SKILL_DIR/scripts/konwertuj.sh" 'pdf:writer_pdf_Export:{"SelectPdfVersion":{"type":"long","value":"2"},"UseTaggedPDF":{"type":"boolean","value":"true"}}' pdfa pismo.docx
pdfinfo pdfa/pismo.pdf | grep Tagged
grep -a -o 'pdfaid:part>2' pdfa/pismo.pdf
# oczekiwane: ok: pdfa/pismo.pdf
# oczekiwane: Tagged:          yes
# oczekiwane: pdfaid:part>2
# limit: 300
```

Opcje JSON odpowiadają oknu „Eksportuj jako PDF”: `SelectPdfVersion` (1: PDF/A-1b, 2: 2b, 3: 3b), `UseTaggedPDF`,
`PDFUACompliance`, `PageRange`, `Quality`, `ReduceImageResolution`. Zgodność potwierdzaj `verapdf`, nie metadanymi
(`references/konwersje-i-pdf.md`).

### Prezentacja: `--convert-to png` daje tylko pierwszy slajd

```bash przepis
printf '## Jeden\n\nA\n\n## Dwa\n\nB\n' > p.md
pandoc p.md -o p.pptx
bash "$SKILL_DIR/scripts/konwertuj.sh" png png p.pptx
ls png | wc -l
bash "$SKILL_DIR/scripts/konwertuj.sh" pdf pdf p.pptx > /dev/null
pdftoppm -png -r 40 pdf/p.pdf slajd
ls slajd-*.png | wc -l
# oczekiwane: ok: png/p.png
# oczekiwane: 1
# oczekiwane: 2
# limit: 300
```

Wszystkie slajdy jako obrazy: przez PDF i `pdftoppm` (`kontrola-wizualna.py` robi to sama i składa arkusz podglądu).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi przy 98% CPU, `lu*.tmp` rośnie do gigabajtów | `--convert-to txt:Text` (także `Text (encoded)`) dla DOCX | nie używaj; tekst przez `pandoc -t plain` albo PDF i `pdftotext` |
| `timeout` nie kończy procesu | zombie `soffice.bin`, wiszący `oosplash` | `timeout -k 3 N`, potem usuń `lu*.tmp` i `.~lock.*` |
| plik zniknął przy pracy równoległej | wspólny profil użytkownika | osobny `-env:UserInstallation` na zadanie |
| CSV w jednej kolumnie albo liczby pocięte | domyślny separator `,` | `--infilter="CSV:59,34,76,1,,1045"` |
| „Overwriting: …” | ta sama nazwa bazowa w jednym `--outdir` | osobne katalogi wyników |
| kod 1, „source file could not be loaded” | brak pliku, zła ścieżka, blokada `.~lock.*` | sprawdzaj kod i istnienie wyniku, usuń blokadę |
| inny krój i liczba stron w PDF niż w Wordzie | krój bez zamiennika (Aptos, Segoe UI, Georgia) | krój z listy albo PDF z dowolnym krojem; `kontrola-wizualna.py` |
| zamiana tekstu daje 0 trafień | pole rozbite na przebiegi albo twarda spacja | `zamien-tekst.py` (spacja pasuje do twardej) |
| formuły puste w pandas lub pokazują 0 | brak wartości zbuforowanych | `lo.py przelicz` |
| do PDF trafia tekst wstawiony i usunięty | zmiany śledzone w pliku | `lo.py zmiany … akceptuj` |
| styl tabeli i opis obrazu zniknęły | konwersja przez DOC albo ODT | zostań w OOXML; `kontrola-struktury.py` |
| `lo.py polacz` odmawia | pierwszy plik kończy się tabelą | `docxcompose` |
| długi ślad `liblangtag` na stderr | brak rejestru znaczników językowych | nieszkodliwy; przekieruj stderr |

Szerzej, z objawami arkuszy, prezentacji i PDF: `references/diagnoza.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/konwertuj.sh` | każda konwersja silnikiem: profil tymczasowy, limit czasu z SIGKILL, sprzątanie, kontrola wyników; `LO_INFILTER` dla CSV |
| `scripts/lo.py` | operacje wymagające silnika układu: `info`, `zamien`, `spis`, `aktualizuj`, `zmiany`, `lista-zmian`, `porownaj`, `polacz`, `przelicz`, `eksport` (PDF/A, PDF/UA), `wykonaj` własnego skryptu UNO |
| `scripts/zamien-tekst.py` | zamiana tekstu i pól w DOCX, PPTX, XLSX bez przepisywania pliku; seria pism w pętli |
| `scripts/typografia-dokumentu.py` | polska typografia w DOCX i PPTX po ostatniej zmianie treści; `--sprawdz` jako kontrola |
| `scripts/kontrola-struktury.py` | przed oddaniem każdego pliku: style, formatowanie ręczne, obrazy bez opisu, formuły bez wartości, slajdy bez tytułu |
| `scripts/kontrola-wizualna.py` | przed oddaniem i po każdej poprawce wyglądu: strony PNG, arkusz podglądu, kroje, nagłówki osierocone, `###`; kilka plików daje porównanie wariantów |
| `scripts/przelej-do-szablonu.py` | cudzy plik DOCX ze złym formatowaniem do wzorca ze stylami; `--plan` pokazuje klasyfikację |
| `scripts/md-do-szablonu.py` | treść w Markdown do dokumentu w stylach wzorca raportu |
| `scripts/buduj-szablony.py` | odbudowa wzorców z `assets/` w identyfikacji klienta (zmienne `SZABLON_*`) |
| `scripts/prezentacja-z-wzorca.py` | prezentacja z planu JSON na wzorcu: układy, wykres natywny, tabela, notatki, numer slajdu |
| `scripts/przyklad-zly-dokument.py` | materiał do ćwiczeń i przepisów: dokument z typowymi wadami |
| `assets/szablon-raport.docx` | raport, oferta, notatka: tytuł, pole wniosków, nagłówki numerowane, wykres, tabela, listy |
| `assets/szablon-pismo.docx` | pismo urzędowe i firmowe w układzie polskim |
| `assets/szablon-umowa.docx` | umowa i regulamin: numeracja §, ust., pkt, lit., dzielenie wyrazów, podpisy |
| `assets/szablon-zestawienie.xlsx` | zestawienie z formułami, formatami liczb, paskami danych, wykresem i ustawieniem druku |
| `assets/szablon-prezentacja.pptx` | prezentacja 16:9: układy tytułowy, treści, dwóch kolumn, tytułu, sekcji |
| `references/przeplyw-pracy.md` | na początku zlecenia: wybór metody, kolejność kroków, pętla kontroli |
| `references/koncepcja-dokumentu.md` | przy nowym dokumencie, zanim wybierzesz układ: rdzeń, kierunki, test koncepcji, banały |
| `references/kryteria-jakosci.md` | przed oddaniem: progi liczbowe i lista kontrolna dla DOCX, XLSX, PPTX, PDF |
| `references/bledy-typowe-agenta.md` | gdy wynik „zapisał się”, a nie masz dowodu, że jest dobry |
| `references/typografia-dokumentu.md` | krój, skala rozmiarów, interlinia, twarde spacje, cudzysłowy, liczby |
| `references/uklad-i-style.md` | marginesy, nagłówki, listy, tabele, obrazy, stopka, wzorce i zmiana identyfikacji |
| `references/uno-edycja-bez-okna.md` | edycja silnikiem: podpolecenia `lo.py`, własne skrypty UNO, jednostki, pułapki |
| `references/edycja-bezposrednia-ooxml.md` | zmiana pliku bez silnika: budowa ZIP, python-docx, python-pptx, openpyxl, co gubią |
| `references/szablony-i-laczenie.md` | szablony, seria dokumentów z danych, łączenie DOCX i PDF, cudza treść do wzorca |
| `references/porownanie-i-zmiany.md` | co zmienił klient, zmiany śledzone, różnice tekstu i wyglądu |
| `references/arkusze-xlsx.md` | arkusz jako produkt: formuły żywe i policzone, formaty, druk, wykres |
| `references/prezentacje-pptx.md` | prezentacja: tytuł-wniosek, układy, budowa z wzorca, wykres natywny |
| `references/konwersje-i-pdf.md` | zmiana formatu, starsze formaty, PDF z opcjami, PDF/A, PDF/UA, wierność układu |
| `references/przyklady-rozpracowane.md` | pełne zlecenia z poleceniami, pomiarami i oceną |
| `references/diagnoza.md` | objaw, przyczyna, naprawa |
| `references/integracje.md` | współpraca z unoserver, carbone-render, docxcompose, pandoc, pdfcpu, ocrmypdf, verapdf |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `SKILL.md`
