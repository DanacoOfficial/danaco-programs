---
name: unoserver
description: "unoserver 3.7 + unoconvert – LibreOffice 26.2 jako stała usługa konwersji: DOCX/ODT/RTF/PPTX/XLSX → PDF (także PDF/A-2b i PDF/UA z opcjami filtra), konwersje między formatami biurowymi, CSV z arkuszy; 0,13 s na plik zamiast 1,2 s startu soffice. Sięgaj po ten skill przy „zamień te dokumenty Word na PDF”, „PDF/A z DOCX do archiwum”, „dostępny PDF z Worda”, „konwersja setek plików biurowych”, „dlaczego PDF z Worda wygląda inaczej”. Pojedynczy plik – wystarczy soffice --headless --convert-to; skład od zera – typst/weasyprint."
---

# unoserver — konwersje dokumentów biurowych przez LibreOffice

## 1. Kiedy i co decyduje o wierności

`unoserver` uruchamia LibreOffice raz i nasłuchuje (XML-RPC); `unoconvert` zleca mu konwersje.
Sprawdzone 01.10.2026: start serwera ok. 5 s, potem **0,12–0,14 s na DOCX → PDF** (3 strony);
pojedyncze `soffice --headless --convert-to pdf` – 1,2 s. Serwer opłaca się od kilku plików wzwyż.

Wierność wyniku zależy od trzech rzeczy:
1. **Kroje.** Brakujący krój LibreOffice podmienia. Na serwerze są zamienniki o identycznych
   metrykach (układ wierszy i stron się nie zmienia): Calibri → **Carlito**, Cambria → **Caladea**,
   Arial/Helvetica → Liberation Sans, Times New Roman → Liberation Serif, Courier New → Liberation
   Mono. Kroje bez zamiennika (np. **Aptos** – domyślny w nowym Office, kroje firmowe) dostają krój
   zastępczy o innych metrykach → inne łamanie wierszy i liczba stron. Sprawdzone: DOCX w Calibri →
   `Carlito-Regular/Bold`; akapit w Aptos → `NotoSerif-Regular`.
2. **Śledzone zmiany i komentarze** – LibreOffice drukuje je do PDF. Sprawdzone: DOCX z poprawkami dał
   w PDF `dniu 21 października` i `12001000 zł` (stara i nowa wartość obok siebie). Przed konwersją
   dokumentu dla klienta zmiany muszą być zaakceptowane, a komentarze usunięte.
3. **Elementy specyficzne dla Worda** – pola, SmartArt, makra, zaawansowane obiekty: renderują się
   przybliżeniem. Zawsze porównaj liczbę stron i obejrzyj strony z tabelami i grafiką.

| Zadanie | Wybór |
|---|---|
| wiele plików biurowych → PDF/ODT/DOCX | **unoserver** |
| jeden plik | `soffice --headless --convert-to pdf plik.docx` (z `timeout -k 3`) |
| dokument z szablonu z danymi | `carbone-render` |
| Markdown → DOCX/PDF | `pandoc` |
| PDF → edytowalny dokument | nie LibreOffice; tekst: `pdftotext`, struktura: `docling` |

## 2. Uruchamianie

- `unoserver`, `unoconvert` 3.7 w `/danaco-nexus/danaco-programs/bin`; LibreOffice 26.2.5.2.
- Porty: dwa wolne z zakresu przydzielonego zadaniu (`--port` XML-RPC, `--uno-port` wewnętrzny),
  nasłuch tylko `--interface 127.0.0.1`.
- Kilka serwerów naraz (równoległe zadania) – każdy z własnymi portami i własnym profilem:
  `--user-installation $TMPDIR/lo-profil-N` (ścieżka bezwzględna, bez `file://` – względna kończy się
  `ValueError: relative paths can't be expressed as file URIs`; sprawdzone 01.10.2026).
- Zatrzymanie po PID z `ss -ltnp` (nie `pkill -f` – może zabić własną powłokę).

### Przepis 1. Start, czekanie na gotowość, praca, stop
```bash
unoserver --port 13031 --uno-port 13030 --interface 127.0.0.1 > uno.log 2>&1 &
for i in $(seq 1 40); do ss -ltn | grep -q ':13031 ' && break; sleep 0.5; done
timeout 120 unoconvert --quiet --port 13031 umowa.docx umowa.pdf
PID=$(ss -ltnp | grep ':13031 ' | sed 's/.*pid=\([0-9]*\).*/\1/'); kill "$PID"
ss -ltn | grep -E ':1303[01] ' || echo "porty zwolnione"
```
Sprawdzone 01.10.2026: gotowość po ok. 5 s; po `kill` oba porty zwolnione (proces `soffice`
kończy się razem z serwerem). **`unoconvert` do złego portu nie zwraca błędu, tylko wisi** – zawsze
`timeout`.

## 3. Przepisy konwersji

### Przepis 2. PDF do archiwum (PDF/A-2b)
```bash
timeout 120 unoconvert --quiet --port 13031 --filter-option SelectPdfVersion=2 umowa.docx umowa-pdfa.pdf
verapdf -f 2b umowa-pdfa.pdf | grep -o 'isCompliant="[a-z]*"'
```
Sprawdzone: `isCompliant="true"`. `SelectPdfVersion`: 1 = PDF/A-1b, 2 = PDF/A-2b, 3 = PDF/A-3b.
Opcje podaje się jako `--filter-option nazwa=wartość` (powtarzalne); `--filter-options` jest
przestarzałe.

### Przepis 3. Dostępny PDF (PDF/UA) z dokumentu Word
```bash
timeout 120 unoconvert --quiet --port 13031 \
  --filter-option SelectPdfVersion=2 --filter-option UseTaggedPDF=true --filter-option PDFUACompliance=true \
  umowa.docx umowa-ua.pdf
verapdf -f ua1 umowa-ua.pdf | grep -o 'isCompliant="[a-z]*"\|failedRules="[0-9]*"'
```
Sprawdzone 01.10.2026: dokument bez tytułu – `isCompliant="false"`, reguła **7.1-9** („Metadata …
shall contain a dc:title”); po ustawieniu tytułu w DOCX (`core_properties.title`, w Wordzie: Plik →
Właściwości) – PDF/UA-1 **i** PDF/A-2b zgodne, 0 błędów. Zwykły eksport (bez opcji) – 3 błędy UA.
Dostępność zależy też od źródła: nagłówki stylami (nie pogrubieniem), teksty alternatywne obrazów,
tabele z wierszem nagłówka, język dokumentu.

Tytuł w DOCX bez Worda:
```bash
python-biuro -c "from docx import Document; d=Document('umowa.docx'); d.core_properties.title='Umowa współpracy'; d.core_properties.language='pl-PL'; d.save('umowa.docx')"
```

### Przepis 4. Seria plików
```bash
for f in wejscie/*.docx; do
  timeout 120 unoconvert --quiet --port 13031 "$f" "wyjscie/$(basename "${f%.docx}").pdf" || echo "BŁĄD: $f" >> bledy.txt
done
```
Konwersje wysyłaj **kolejno**. Sprawdzone: 5 kolejnych konwersji po 0,12–0,14 s; 4 wysłane
równolegle do jednego serwera trwały łącznie 1,68 s (serwer i tak je szereguje, a rywalizacja
spowalnia). Większa przepustowość = kilka serwerów z osobnymi profilami i portami.

### Przepis 5. Inne kierunki
```bash
unoconvert --port 13031 --convert-to odt umowa.docx umowa.odt          # migracja do ODF
unoconvert --port 13031 --convert-to docx umowa.odt umowa.docx
unoconvert --port 13031 --convert-to csv dane.xlsx dane.csv            # tylko pierwszy arkusz
unoconvert --port 13031 --convert-to pdf prezentacja.pptx slajdy.pdf
unoconvert --port 13031 --convert-to pdf - wynik.pdf < plik.docx       # stdin → plik
```
CSV z konkretnym separatorem i kodowaniem: `--filter-option 59,34,76` (średnik, cudzysłów, UTF-8) –
sprawdzone: `FV/1/10/2026;01.10.2026;1 000,50 zł;230,12 zł;…` (wartości po przeliczeniu formuł, w
formacie wyświetlania). Przekierowanie `- wynik.pdf < plik.docx` też sprawdzone (3 strony).
Indeksy i spis treści DOCX odświeża `--update-index` (wolniej).

## 4. Kontrola wyniku

| Co | Jak | Oczekiwanie |
|---|---|---|
| liczba stron | `pdfinfo wynik.pdf \| grep Pages` vs strony w Wordzie/u klienta | zgodna |
| kroje | `pdffonts wynik.pdf` | zamienniki metryczne (Carlito, Liberation…), brak niespodziewanego NotoSerif/DejaVu |
| śledzone zmiany | `pandoc plik.docx --track-changes=all -t plain \| grep -c 'insertion\|deletion'` przed konwersją | 0 |
| zgodność archiwalna | `verapdf -f 2b` / `-f ua1` | `isCompliant="true"` |
| wygląd | `mutool draw -q -r 80 -o podglad-%d.png wynik.pdf` – strony z tabelami i grafiką | bez przesunięć i ucięć |

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| PDF ma więcej stron niż w Wordzie | krój bez zamiennika metrycznego (Aptos, firmowy) | dostarcz plik kroju (`~/.local/share/fonts` konta lub katalog fontów projektu) albo zmień krój w źródle |
| w PDF widać poprawki i dwie wersje kwot | śledzone zmiany w DOCX | zaakceptuj zmiany przed konwersją |
| `unoconvert` wisi po `Connecting.` | zły port albo serwer jeszcze startuje | `timeout`, pętla oczekiwania z przepisu 1 |
| `Fault 1 … does not exist` | zła ścieżka wejścia (sprawdza serwer) | sprawdź plik przed wywołaniem |
| PDF/UA: reguła 7.1-9 | brak tytułu dokumentu | `core_properties.title` |
| równoległe konwersje wolniejsze niż kolejne | jeden serwer szereguje żądania | kolejno albo kilka serwerów |
| po zadaniu działa `soffice.bin` | serwer nie zatrzymany | `kill` PID z `ss -ltnp`, sprawdź `pgrep -u $USER soffice` |

## 6. Łączenie z innymi programami

- `docx` od klienta → `pandoc --track-changes=all` (czy są poprawki) → `unoconvert` → `verapdf`.
- `carbone-render` (oferty z szablonu) korzysta z LibreOffice – te same zasady krojów.
- `unoconvert` → `pdfcpu stamp` (numeracja, znak wodny) → `qpdf --linearize` (publikacja WWW).
- PDF dla drukarni: wynik → `gs` (CMYK z profilem, skill `gs`).

## 7. Licencja

unoserver – MIT; LibreOffice – MPL-2.0. Bez ograniczeń w konwersji dokumentów klienta.
