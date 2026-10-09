---
name: pdftk
description: "pdftk-java 3.3.3 – operacje na gotowych PDF: składanie stron z wielu plików (uchwyty A=, B=), rozbijanie na strony, obrót, papier firmowy i nakładki (background/stamp/multi*), metadane i zakładki z polskimi znakami (update_info_utf8), formularze AcroForm (dump_data_fields_utf8, generate_fdf, fill_form z XFDF, flatten), załączniki, hasła. Sięgaj po ten skill przy „nałóż papier firmowy na pismo”, „ustaw tytuł i zakładki PDF”, „wypełnij formularz PDF danymi”, „spłaszcz formularz”, „złóż PDF ze stron kilku plików”, „rozbij PDF na strony”. Uwaga: pdftk gubi polskie litery w wyglądzie wypełnianych pól – przepis z pypdf w skillu."
---

# pdftk — strony, papier firmowy, metadane, formularze

## 1. Kiedy pdftk, a kiedy inne narzędzie

`pdftk` (port Java, JDK 21 z `/danaco-nexus/danaco-programs/kod/java`; start ok. 0,2 s) operuje na stronach i
strukturze PDF. Jego mocne strony na tle innych narzędzi serwera:

| Zadanie | Najlepszy wybór | Uwagi |
|---|---|---|
| papier firmowy / tło pod treścią każdej strony | **pdftk `background`/`multibackground`** | `pdfcpu stamp` z PDF też możliwe |
| metadane i zakładki z pliku tekstowego | **pdftk `update_info_utf8`** | edycja „jak w notatniku” |
| szkielet danych formularza (FDF), spłaszczanie formularza | **pdftk** | |
| wypełnianie formularza **polskimi znakami** | **pypdf** + `pdftk … flatten` | pdftk sam gubi ż, ł, ś, ń (przepis 6) |
| scalanie, cięcie z zachowaniem struktury, szyfrowanie AES-256, linearyzacja, naprawa | `qpdf` | szybszy, natywny |
| numeracja stron, znaki wodne tekstowe, spady | `pdfcpu` | |
| redakcja danych, podgląd | `mutool` | |

## 2. Składnia – jak myśli pdftk

`pdftk WEJŚCIA [input_pw HASŁA] OPERACJA [ARGUMENTY] output WYJŚCIE [OPCJE]`

- Uchwyty plików: `A=oferta.pdf B=regulamin.pdf`, potem zakresy `A1-3 B2 A4-end`.
- Zakresy: `1-5`, `3-end`, `r1` (ostatnia), `even`/`odd`, obrót przy zakresie: `1-endeast`
  (90° w prawo), `south` (180°), `west` (90° w lewo).
- Operacje mają nazwy jednowyrazowe: `dump_data_fields` (pola), `dump_data` (metadane) – `dump_data
  fields` ze spacją to błąd (`expecting "output" keyword`).
- `output -` pisze na standardowe wyjście; `burst` używa wzorca nazw (`output strona_%03d.pdf`).

## 3. Przepisy (sprawdzone 01.10.2026)

### Przepis 1. Papier firmowy pod treścią pisma
```bash
pdftk pismo.pdf background papier-firmowy.pdf output pismo-firmowe.pdf     # 1. strona papieru pod każdą stroną
pdftk pismo.pdf multibackground papier-firmowy.pdf output pismo.pdf        # strona N papieru pod stroną N
pdftk pismo.pdf stamp naklejka.pdf output pismo-stempel.pdf                 # na wierzchu treści
```
Sprawdzone: papier z typst (nagłówek z adresem, stopka z NIP) pod ofertą, 0,23 s, tekst
`Danaco · ul. Źródlana 7, Warszawa` i treść oferty czytelne, polskie znaki zachowane (pochodzą z
osadzonych krojów obu plików). Warunki dobrego wyniku: papier w tym samym formacie co pismo (A4),
treść pisma z marginesami zostawiającymi miejsce na nagłówek i stopkę, tło pisma przezroczyste
(PDF z edytora tekstu zwykle jest; skan nie – zasłoni papier, wtedy `stamp`).

### Przepis 2. Metadane i zakładki
```bash
pdftk katalog.pdf dump_data_utf8 output info.txt        # obecne metadane, zakładki, liczba stron
# edytuj info.txt lub przygotuj własny:
cat > info.txt <<'EOF'
InfoBegin
InfoKey: Title
InfoValue: Katalog produktów – październik
InfoBegin
InfoKey: Author
InfoValue: Danaco Spółka z o.o.
BookmarkBegin
BookmarkTitle: Wstęp i zażółć
BookmarkLevel: 1
BookmarkPageNumber: 1
EOF
pdftk katalog.pdf update_info_utf8 info.txt output katalog-opisany.pdf
pdfinfo katalog-opisany.pdf | grep -E 'Title|Author'
```
Sprawdzone: `Title: Katalog produktów – październik`, zakładki `"Wstęp i zażółć"` (`mutool show
plik.pdf outline`). Tytuł dokumentu pokazuje przeglądarka zamiast nazwy pliku i jest wymagany w
PDF/UA – ustawiaj go w każdym PDF dla klienta.

### Przepis 3. Składanie i rozbijanie
```bash
pdftk A=oferta.pdf B=cennik.pdf C=regulamin.pdf cat A1-2 B1 A3-end C output pakiet.pdf
pdftk skan.pdf cat 1-endeast output skan-obrocony.pdf
pdftk dokument.pdf burst output strona_%03d.pdf         # + plik doc_data.txt z metadanymi
pdftk skany-nieparzyste.pdf skany-parzyste.pdf shuffle output dwustronny.pdf   # przeplatanie A1 B1 A2 B2…
```
`shuffle` składa skan dwustronny z dwóch przebiegów podajnika (parzyste zwykle w odwrotnej
kolejności: `B=… shuffle A Bend-1`). `burst` zostawia w katalogu `doc_data.txt` – usuń go, jeśli
nie jest potrzebny.

### Przepis 4. Formularz – rozpoznanie pól
```bash
pdftk formularz.pdf dump_data_fields_utf8
pdftk formularz.pdf generate_fdf output szkielet.fdf
```
Sprawdzone na formularzu z polami `imie`, `miasto` (tekst) i `zgoda` (pole wyboru): typy pól,
`FieldStateOption: Off / Yes` dla pola wyboru – **wartość „zaznaczone” jest specyficzna dla
formularza** (`Yes`, `On`, `1`, `Tak`…), zawsze odczytaj ją z `FieldStateOption`.

### Przepis 5. Formularz z danymi bez polskich znaków (pdftk wystarczy)
```bash
pdftk formularz.pdf fill_form dane.xfdf output wypelniony.pdf flatten
```
XFDF (XML, UTF-8) wygodniej generować niż FDF:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<xfdf xmlns="http://ns.adobe.com/xfdf/" xml:space="preserve"><fields>
<field name="miasto"><value>Warszawa</value></field>
<field name="zgoda"><value>Yes</value></field>
</fields></xfdf>
```
`flatten` zamienia pola w treść (nie da się ich już edytować) – wersja do wysyłki i archiwum.

### Przepis 6. Formularz z polskimi znakami (pypdf + pdftk flatten)
Sprawdzone 01.10.2026: `pdftk fill_form` z XFDF UTF-8 zapisuje poprawne **wartości** pól
(`FieldValue: Żaneta Łęcka-Ściborska`), ale **wygląd** generuje fontem bez polskich liter – na
stronie i w `pdftotext` zostaje `aneta` i `Gdask` (także z `flatten`; z `need_appearances`
przeglądarka poppler zgłasza `couldn't find a font for character U+017B`). Działa:
```python
from pypdf import PdfWriter                     # python-dokumenty-2
w = PdfWriter(clone_from="formularz.pdf")
w.update_page_form_field_values(w.pages[0], {"imie": "Żaneta Łęcka-Ściborska", "miasto": "Gdańsk"},
                                auto_regenerate=False)
w.set_need_appearances_writer(True)
w.write("wypelniony.pdf")
```
```bash
pdftk wypelniony.pdf output wypelniony-plaski.pdf flatten
pdftotext wypelniony-plaski.pdf - | grep -c 'Żaneta'        # 1
```
Sprawdzone: po spłaszczeniu `Gdańsk`, `Łęcka-Ściborska`, `Żaneta` w tekście strony. Warunek: font
pola w formularzu musi mieć polskie znaki (tak jest w formularzach z Worda/LibreOffice z krojami
systemowymi; przy Helvetica/Times bez osadzenia – popraw formularz).

### Przepis 7. Załączniki i hasło
```bash
pdftk raport.pdf attach_files dane.csv output raport-z-danymi.pdf
pdftk raport-z-danymi.pdf unpack_files output wypakowane/
pdftk umowa.pdf output umowa-haslo.pdf owner_pw "$H_WL" user_pw "$H_ODCZ" allow printing
```
Sprawdzone: szyfrowanie `R = 4` (AES-128 – maksimum pdftk; do AES-256 `qpdf --encrypt … 256` lub
`pdfcpu encrypt --key 256`), odszyfrowanie `input_pw` + `cat`. pdftk ostrzega `Using a password on the
command line interface can be insecure` – w skryptach hasło ze zmiennej odczytanej z pliku 600 albo
słowo `PROMPT` (hasło ze standardowego wejścia).

## 4. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w wypełnionym formularzu brak ż, ł, ś, ń | pdftk generuje wygląd pól fontem bez polskich znaków | przepis 6 |
| pole wyboru nie zaznacza się | wartość inna niż `FieldStateOption` | odczytaj dopuszczalne wartości (przepis 4) |
| `expecting "output" keyword` | `dump_data fields` ze spacją, brak `output` | `dump_data_fields`, sprawdź kolejność |
| `OWNER PASSWORD REQUIRED` | plik z hasłem właściciela | `input_pw HASŁO` po pliku wejściowym |
| papier firmowy niewidoczny | strona pisma ma nieprzezroczyste tło (skan) | `stamp` zamiast `background` |
| podpis cyfrowy nieważny po operacji | pdftk przepisuje plik | wszystkie operacje przed podpisem |
| zakładki prowadzą do złych stron po `cat` | numery stron w zakładkach sprzed składania | po składaniu `update_info_utf8` z nowymi numerami |

## 5. Kontrola wyniku

- `pdfinfo` (tytuł, liczba stron), `mutool show plik.pdf outline` (zakładki).
- Formularz: `pdftk … dump_data_fields_utf8` (wartości) **i** `pdftotext` (to, co widać) – oba muszą
  zawierać polskie znaki.
- Podgląd strony: `pdftoppm -r 80 -png -f 1 -l 1 wynik.pdf podglad`.

## 5a. Łączenie z innymi programami

- `typst`/`pandoc` (pismo) → przepis 1 (papier firmowy) → przepis 2 (tytuł) → `pyhanko` (podpis).
- `pdfcpu form export` / przepis 4 → dane z CSV/bazy → przepis 6 → archiwum (`gs` PDF/A).
- Skan dwustronny: `scanimage --batch` (dwa przebiegi) → `img2pdf` → przepis 3 (`shuffle`) → `ocrmypdf`.

## 6. Licencja

pdftk-java – GPL-2.0-or-later (użycie jako narzędzia bez ograniczeń dla dokumentów).
