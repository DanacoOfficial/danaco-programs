---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/przyklady-rozpracowane.md
temat: "Pełne zlecenia: zgłoszenie szkody, seria z CSV, paczka dla klienta z dokumentów Office"
---

# Przykłady rozpracowane

Kiedy czytać ten plik: gdy zlecenie jest złożone z kilku operacji i chcesz zobaczyć całe rozumowanie: zlecenie, decyzje,
polecenia, kontrolę i ocenę z pomiarami. Wszystkie przykłady wykonano 10.10.2026, a zrzuty obejrzano.

## Przykład 1: formularz zgłoszenia szkody, polskie imiona, wersja do archiwum

**Zlecenie.** Wypełnić formularz zgłoszenia szkody danymi z systemu (Zażółć Gęślą-Jaźń, opis z „Świadek: Łukasz Żółć”),
dostarczyć plik do archiwum i zachować dane do dalszej obróbki.

**Rozumowanie.** Archiwum i druk oznaczają, że wygląd ma być taki sam w każdym czytniku, więc samo `form fill` nie wystarczy
(pole z kodowaniem `WinAnsiEncoding` nie pokazuje ą, ę, ł). Potrzebne są dwa pliki: z polami (dane) i wypalony (odbiorca).

**Wykonanie.**

```bash
pdfcpu form export formularz.pdf pola.json
# w pola.json: imie_nazwisko, numer_polisy, opis_zdarzenia (z \n), zgoda_kontakt: true,
# rodzaj_pojazdu: "dostawczy" (opcja z listy), miasto: "Łódź"
pdfcpu form fill formularz.pdf pola.json wypelniony.pdf
python-dokumenty-2 "$SKILL_DIR/scripts/kontrola-pdf.py" wypelniony.pdf --katalog kw1 --pole imie_nazwisko="Zażółć Gęślą-Jaźń" --pole miasto=Łódź
python-dokumenty-2 "$SKILL_DIR/scripts/wypal-formularz.py" wypelniony.pdf do-archiwum.pdf
python-dokumenty-2 "$SKILL_DIR/scripts/kontrola-pdf.py" do-archiwum.pdf --katalog kw2 --bez-pol --stron 1 --fraza "Zażółć Gęślą-Jaźń" --fraza "Łukasz Żółć"
```

**Wynik i ocena.** Pierwsza kontrola: pola mają wartości z polskimi znakami (dane poprawne). Zrzut `wypelniony.pdf` (`mutool`,
`pdftoppm`): pola z polskim tekstem puste albo z jednym znakiem zastępczym, `poppler` zgłasza `couldn't find a font for
character U+0141`. Drugi plik, `do-archiwum.pdf`: zrzut pokazuje „Zażółć Gęślą-Jaźń”, „PL/2026/00417”, „Łódź”, opis w dwóch
wierszach z „Łukasz Żółć”, znacznik X przy „dostawczy” i przy zgodzie, brak pól (`--bez-pol`), wszystkie trzy frazy w
tekście. Zaoszczędzony wysiłek: ręczne przepisanie 6 pól i sprawdzenie ich wyglądu w trzech czytnikach zastąpiły dwa
polecenia i jedna kontrola.

**Czego nie zrobiono celowo.** Nie oddano wypełnionego formularza jako jedynego pliku i nie uznano „filling…” za dowód.

## Przykład 2: pięćdziesiąt umów z jednej tabeli

**Zlecenie.** Wygenerować zgłoszenia dla 50 osób z arkusza (imię i nazwisko, polisa, miasto, zgoda).

**Rozumowanie.** Ręczne `form fill` w pętli to 50 plików JSON i 50 poleceń; `multifill` czyta CSV i robi to jednym
poleceniem. Arkusz eksportuje `libreoffice` do CSV z separatorem przecinek i UTF-8 (filtr
`CSV:44,34,76,1`); pierwszy wiersz musi nazywać pola dokładnie jak w `form list`.

```bash
mkdir -p seria
pdfcpu form multifill formularz.pdf osoby.csv seria          # 50 osobnych plików
pdfcpu form multifill -m merge formularz.pdf osoby.csv seria # jeden plik 50-stronicowy
```

**Kontrola (próba na dwóch wierszach CSV, 10.10.2026).** Tryb domyślny: pliki `formularz_01.pdf` i `formularz_02.pdf`; tryb
`merge`: jeden plik dwustronicowy, w którym `form list` pokazuje kolejne instancje z przedrostkiem nazw (`6.imie_nazwisko`),
a wartości „Zażółć Gęślą” i „Łukasz Żółć” są poprawne. Przy pełnej tabeli sprawdź `pdfinfo` (liczba stron równa liczbie
wierszy) oraz frazy z pierwszego i ostatniego wiersza. Plik do archiwum powstaje po `wypal-formularz.py` dla każdego pliku
w pętli powłoki.

## Przykład 3: paczka dla klienta z dokumentów Office

**Zlecenie.** Pismo przewodnie (DOCX) i raport kwartalny (DOCX) mają trafić do klienta jako jeden plik PDF z zakładkami,
oznaczeniem poufności, hasłem i prawem druku.

**Rozumowanie.** Dokument Office do PDF robi `libreoffice`; łączenie, oznaczenie i hasło robi `pdfcpu`. Kolejność
(strukturalne najpierw, szyfrowanie ostatnie): konwersja, `merge`, stemple, `optimize`, `encrypt`.

```bash
bash "$LIBREOFFICE_SKILL_DIR/scripts/konwertuj.sh" pdf pdf pismo.docx raport.docx
pdfcpu merge -b paczka.pdf pdf/pismo.pdf pdf/raport.pdf
pdfcpu stamp add -p 2- -- "POUFNE – oferta dla klienta" "fontname:Roboto-Regular, points:9, pos:tr, off:-40 -24, scale:1 abs, rot:0, fillcolor:#B42318" paczka.pdf ozn.pdf
pdfcpu optimize ozn.pdf opt.pdf
pdfcpu encrypt --key 256 --upw "$HASLO_KLIENTA" --opw "$HASLO_WLASCICIELA" --perm print opt.pdf dla-klienta.pdf
```

**Pomiar.** Wynik: 3 strony (pismo 1, raport 2), A4 595 × 842 pt, `Encrypted: Yes`, po podaniu `--upw` liczba stron 3.
`kontrola-pdf.py` na pliku przed szyfrowaniem: walidacja ok, fraza „POUFNE – oferta dla klienta” obecna.

**Co pokazał zrzut i zmieniło decyzję.** Raport z szablonu `libreoffice` ma własną stopkę „Strona 1 z 2”. Dodane przez `pdfcpu`
„Strona 2 z 3” stanęło tuż pod nią: dwie numeracje w jednym miejscu. Dopiero zrzut to ujawnił (`kontrola-pdf.py` samo
potwierdziło frazy). Poprawka: w paczce zostawić tylko jedną numerację: albo w źródłach (wyłączyć numer w stopce i
numerować po złączeniu przez `pdfcpu`), albo bez stempla `Strona %p z %P`. Pismo przewodnie nie miało numeru, raport miał,
więc numeracja ciągła całej paczki wymaga usunięcia numerów ze źródeł albo pominięcia stempla.

**Czego nie zrobiono.** Hasła nie zapisano w poleceniach raportu (zmienne środowiskowe), a pliku przed szyfrowaniem nie
usunięto (potrzebny do poprawek).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/przyklady-rozpracowane.md`
