---
name: pdfcpu
description: "pdfcpu 0.15 (Go) do codziennej pracy z gotowymi plikami PDF: formularze interaktywne AcroForm (lista pól, eksport i wypełnianie z JSON i CSV, seria z jednego wzorca, blokowanie, wypalenie wartości z polskimi znakami), edycja stron (usuń, wstaw, zbierz w nowej kolejności, obróć, przytnij), łączenie z zakładkami i dzielenie, stemple, znaki wodne i numeracja stron fontem Roboto-Regular, ramki druku TrimBox i BleedBox, n-up i broszura, hasła AES-256, walidacja i optymalizacja, a wynik zawsze kontrolowany zrzutem strony. Używaj zawsze, gdy zadanie dotyczy gotowego PDF: wypełnij formularz, wyeksportuj dane z formularza, zablokuj pola, usuń stronę, połącz, podziel, dodaj numerację albo znak wodny, sprawdź PDF przed wysyłką, także gdy nikt nie wspomina o pdfcpu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pdfcpu; skrypty paczki przez python-dokumenty-2 (pypdf, Pillow); kontrola wzrokowa przez mutool; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0429
  program: pdfcpu
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.15.0"
---

# pdfcpu: gotowe PDF bez okna, z kontrolą wyniku

Paczka uczy trzech rzeczy, których agent sam z siebie nie robi dobrze przy plikach PDF:

1. **Pracować narzędziem na strukturze pliku, a nie przepisywać dokument.** Strona, pole formularza, stempel i ramka
   druku to obiekty, które `pdfcpu` zmienia w kilkadziesiąt milisekund, bez utraty reszty dokumentu.
2. **Dbać o polskie znaki w każdym miejscu, gdzie `pdfcpu` coś pisze**: stempel, numeracja, znak wodny i pole
   formularza. Fonty standardowe PDF gubią ą, ę, ł, ś, ż, ź, ć, ń po cichu, a pole formularza z `WinAnsiEncoding`
   pokazuje je jako puste albo nieczytelne (pomiar: `references/formularze-acroform.md`).
3. **Oglądać wynik.** `Kod 0` i „validation ok” nie mówią, że formularz widać, a numer strony stoi w dobrym miejscu.
   Każda operacja kończy się `scripts/kontrola-pdf.py` (walidacja, frazy, wartości pól, zrzuty PNG, arkusz) i odczytem
   obrazu narzędziem Read.

Trzecia oś katalogu (codzienna praca z gotowymi plikami): dokument z `libreoffice` (DOCX, XLSX, PPTX, ODT do PDF)
trafia do `pdfcpu`, który go łączy, numeruje, oznacza i zabezpiecza; skan ze złą jakością tekstu idzie do `ocrmypdf`.

## Kiedy co

| Zadanie | Sięgnij po |
|---|---|
| lista pól, eksport danych, wypełnienie z JSON, seria z CSV, blokada pól | `pdfcpu form` (`references/formularze-acroform.md`) |
| nowy formularz z opisu w JSON (do prób, wzorców, dokumentów własnych) | `scripts/buduj-formularz.py` |
| formularz wypełniony ma wyglądać tak samo wszędzie i na wydruku | `scripts/wypal-formularz.py` |
| usuń, wstaw, zbierz strony, obróć, przytnij, zmień kolejność | `pdfcpu pages`, `collect`, `rotate`, `crop` (`references/strony-laczenie-dzielenie.md`) |
| połącz pliki, dziel po N stronach | `pdfcpu merge`, `split` |
| numeracja „Strona 2 z 9”, POUFNE, KOPIA, WERSJA ROBOCZA | `pdfcpu stamp`, `watermark` (`references/stemple-i-znaki-wodne.md`) |
| TrimBox, BleedBox, n-up, broszura, hasło AES-256 | `pdfcpu boxes`, `nup`, `booklet`, `encrypt` (`references/druk-i-zabezpieczenia.md`) |
| plik się nie otwiera albo jest za duży | `pdfcpu validate`, `optimize` (`references/walidacja-i-optymalizacja.md`) |
| ocena wyniku przed oddaniem | `scripts/kontrola-pdf.py` (`references/kryteria-jakosci.md`) |
| redakcja danych osobowych, zrzut strony | `mutool` |
| scalanie z zachowaniem zakładek i naprawa uszkodzonego pliku, linearyzacja | `qpdf` |
| CMYK, PDF/A z profilem, zmniejszanie zdjęć | `gs`; zgodność PDF/A i PDF/UA: `verapdf` |
| dokument Office do PDF | `libreoffice` (`references/integracje.md`) |
| skan do tekstu | `ocrmypdf` |

## Jak myśleć o zadaniu

1. **Co ma zobaczyć i zrobić odbiorca.** Wypełniony formularz do dalszej edycji (zostaw pola), do archiwum lub druku
   (wypal wartości, usuń pola), do rozesłania z danymi, których nikt nie ma zmieniać (wypal albo `form lock`).
2. **Dane w JSON zamiast pisania po PDF.** Najpierw `form export`, potem edycja wartości, potem `form fill`.
   JSON pisany ręcznie od zera myli typy pól (`checkbox` to `true`/`false`, `radiobuttongroup` to tekst opcji).
3. **Jedna operacja, jeden plik, kontrola.** Łańcuch operacji prowadź plik po pliku (`we.pdf` → `etap1.pdf` →
   `wynik.pdf`) i po każdej, która zmienia wygląd, odczytaj zrzut. Na końcu łańcucha jedno `optimize`.
4. **Zacznij od zmierzenia pliku.** `pdfcpu info`, `form list`, `boxes list -u mm`: liczba stron, rozmiar, pola,
   szyfrowanie. Operacja na złym założeniu (inne rozmiary stron, pola z innego wzorca) daje poprawny technicznie plik,
   który jest zły.
5. **Polskie znaki to osobny krok kontroli.** Fraza z ł, ż i ą musi się znaleźć w tekście strony po operacji
   (`kontrola-pdf.py --fraza`) i być widoczna na zrzucie.
6. **Obejrzyj.** `kontrola-pdf.py` zapisuje `strona-N.png` i `arkusz.png`; odczytaj je narzędziem Read. Maksymalnie
   trzy iteracje poprawek, potem raport z uwagami.
7. **Raport z dowodem:** polecenia, liczba stron, wynik kontroli, co zostało w pliku (pola, hasło, nakładki).

## Zasady każdego wywołania

- `pdfcpu` nie nadpisuje istniejącego pliku wyjściowego (kod 1, `refusing to overwrite`); dodaj `--force` albo nową nazwę.
- Komunikat `writing wynik.pdf...` pojawia się **przed** operacją. Sukces to kod 0 i plik, który przechodzi
  `kontrola-pdf.py`. Przy błędzie walidacji danych wejściowych pliku wynikowego nie ma.
- Opisy nakładek podajesz po `--`: `pdfcpu stamp add -- "tekst" "opis" we.pdf wy.pdf`. Klucze w pełni (`scale:`,
  `rot:`, `op:`); jednostki flagą `-u mm`, nie w opisie.
- Zakres stron to `-p 2-3` (`-p "3,1,1"` dla `collect`). Katalog docelowy `split` i `extract` musi istnieć.
- Konfiguracja i fonty konta: `~/.config/pdfcpu` (`pdfcpu fonts list`; na koncie admin i agent jest Roboto-Regular).
- Sekretów (hasła) nie wpisujesz do poleceń zapisywanych w raporcie; trzymaj je w zmiennej środowiskowej.

## Przepisy

### Formularz od opisu do wypełnienia z polskimi znakami i kontroli pól

```bash przepis
python3 $SKILL_DIR/scripts/buduj-formularz.py $SKILL_DIR/assets/formularz-szkoda-opis.json formularz.pdf
pdfcpu form list formularz.pdf | grep -c Textfield
pdfcpu form fill formularz.pdf $SKILL_DIR/assets/formularz-szkoda-dane.json wypelniony.pdf > /dev/null
python-dokumenty-2 $SKILL_DIR/scripts/kontrola-pdf.py wypelniony.pdf --katalog kw --pole "imie_nazwisko=Zażółć Gęślą-Jaźń" --pole rodzaj_pojazdu=dostawczy --pole miasto=Łódź
# oczekiwane: 3
# oczekiwane: pole imie_nazwisko: 'Zażółć Gęślą-Jaźń'
# oczekiwane: podsumowanie: błędów 0
```

Wartości w polach są poprawne w danych (`/V`), ale **wygląd pola z polskimi literami zależy od czytnika**: stworzone przez
`pdfcpu` pole używa kodowania `WinAnsiEncoding`, w którym nie ma ą, ę, ł, ś, ż, ź, ć, ń. Dlatego do dokumentu, który
ktoś ma przeczytać lub wydrukować, służy następny przepis.

### Wypalenie wypełnionego formularza (wygląd niezależny od czytnika)

```bash przepis
python3 $SKILL_DIR/scripts/buduj-formularz.py $SKILL_DIR/assets/formularz-szkoda-opis.json formularz.pdf
pdfcpu form fill formularz.pdf $SKILL_DIR/assets/formularz-szkoda-dane.json wypelniony.pdf > /dev/null
python-dokumenty-2 $SKILL_DIR/scripts/wypal-formularz.py wypelniony.pdf stala.pdf
python-dokumenty-2 $SKILL_DIR/scripts/kontrola-pdf.py stala.pdf --katalog kw --bez-pol --stron 1 --fraza "Zażółć Gęślą-Jaźń" --fraza "Łódź" --fraza "Łukasz Żółć"
# oczekiwane: nadrukowano 6 pól, usunięto 6 pól interaktywnych
# oczekiwane: fraza 'Łukasz Żółć': jest
# oczekiwane: podsumowanie: błędów 0
```

Po wypaleniu obejrzyj `kw/strona-1.png` (Read): wartości stoją nad podkreśleniami, znacznik X przy wybranej opcji i
zgodzie, brak pustych prostokątów po polach. Wzorcowy wynik opisuje `references/przyklady-rozpracowane.md`.

### Seria formularzy z CSV (jeden plik wynikowy)

```bash przepis
python3 $SKILL_DIR/scripts/buduj-formularz.py $SKILL_DIR/assets/formularz-szkoda-opis.json wzor.pdf
printf 'imie_nazwisko,numer_polisy,miasto\nZażółć Gęślą,PL/1,Łódź\nŁukasz Żółć,PL/2,Gdańsk\n' > serie.csv
mkdir seria
pdfcpu form multifill -m merge wzor.pdf serie.csv seria > /dev/null
pdfinfo seria/wzor.pdf | grep Pages
pdfcpu form list seria/wzor.pdf | grep -E 'imie_nazwisko|Łukasz' | cut -c1-110
# oczekiwane: Pages:           2
# oczekiwane: Łukasz Żółć
```

Pierwszy wiersz CSV to nazwy pól z `form export`; tryb `-m merge` daje jeden plik z kolejnymi instancjami (pola
kolejnych instancji dostają przedrostek, np. `6.imie_nazwisko`, więc nazw nie szukaj po równości), tryb domyślny osobny
plik na wiersz (`wzor_01.pdf`, `wzor_02.pdf`). Katalog docelowy musi istnieć.

### Blokada pól po wypełnieniu

```bash przepis
python3 $SKILL_DIR/scripts/buduj-formularz.py $SKILL_DIR/assets/formularz-szkoda-opis.json wzor.pdf
pdfcpu form fill wzor.pdf $SKILL_DIR/assets/formularz-szkoda-dane.json wypelniony.pdf > /dev/null
pdfcpu form lock wypelniony.pdf zablokowany.pdf > /dev/null
pdfcpu form export zablokowany.pdf dane-po-blokadzie.json > /dev/null
grep -c '"locked": true' dane-po-blokadzie.json
# oczekiwane: 6
```

`form lock` ustawia pola tylko do odczytu; nie jest zabezpieczeniem kryptograficznym. Dokument, którego treści nikt nie
ma zmienić, dostaje dodatkowo hasło właściciela (`references/druk-i-zabezpieczenia.md`) albo jest wypalony.

### Numeracja stron i stempel z polskimi znakami

```bash przepis
cat > r.json <<'EOF2'
{"paper": "A4P", "pages": {
 "1": {"content": {"text": [{"value": "Raport kwartalny", "anchor": "tl", "dx": 50, "dy": -60, "font": {"name": "Roboto-Regular", "size": 18}}]}},
 "2": {"content": {"text": [{"value": "Wyniki – zażółć gęślą jaźń", "anchor": "tl", "dx": 50, "dy": -60, "font": {"name": "Roboto-Regular", "size": 18}}]}}}}
EOF2
pdfcpu create r.json raport.pdf > /dev/null
pdfcpu stamp add -- "Strona %p z %P" "fontname:Roboto-Regular, points:9, pos:bc, off:0 20, scale:1 abs, rot:0" raport.pdf num.pdf > /dev/null
pdfcpu stamp add -p 2 -- "POUFNE – Łódź" "fontname:Roboto-Regular, points:14, pos:tr, off:-30 -30, scale:1 abs, rot:0, fillcolor:#B42318" num.pdf kopia.pdf > /dev/null
python-dokumenty-2 $SKILL_DIR/scripts/kontrola-pdf.py kopia.pdf --katalog kw --fraza "Strona 2 z 2" --fraza "POUFNE – Łódź" --stron 2
# oczekiwane: fraza 'Strona 2 z 2': jest
# oczekiwane: fraza 'POUFNE – Łódź': jest
# oczekiwane: podsumowanie: błędów 0
```

`stamp` rysuje nad treścią, `watermark` pod treścią (zasłaniają go zdjęcia i tła). Nakładkę usuwa `stamp remove`.

### Strony: usuń, zbierz w nowej kolejności, połącz z zakładkami, podziel

```bash przepis
cat > s.json <<'EOF2'
{"paper": "A4P", "pages": {
 "1": {"content": {"text": [{"value": "Okładka", "anchor": "tl", "dx": 50, "dy": -60, "font": {"name": "Roboto-Regular", "size": 18}}]}},
 "2": {"content": {"text": [{"value": "Wstęp", "anchor": "tl", "dx": 50, "dy": -60, "font": {"name": "Roboto-Regular", "size": 18}}]}},
 "3": {"content": {"text": [{"value": "Aneks", "anchor": "tl", "dx": 50, "dy": -60, "font": {"name": "Roboto-Regular", "size": 18}}]}}}}
EOF2
pdfcpu create s.json dokument.pdf > /dev/null
pdfcpu pages remove -p 2 dokument.pdf bez-wstepu.pdf > /dev/null
pdfcpu collect -p "3,1" dokument.pdf odwrotnie.pdf > /dev/null
pdfcpu merge -b razem.pdf bez-wstepu.pdf odwrotnie.pdf > /dev/null
mkdir czesci
pdfcpu split razem.pdf czesci > /dev/null
echo "bez=$(pdfinfo bez-wstepu.pdf | awk '/^Pages/ {print $2}') razem=$(pdfinfo razem.pdf | awk '/^Pages/ {print $2}') pliki=$(ls czesci | wc -l)"
mutool draw -F txt -o - odwrotnie.pdf 2>/dev/null | head -1
# oczekiwane: bez=2 razem=4 pliki=4
# oczekiwane: Aneks
```

### Kontrola poprawności

```bash przepis
cat > b.json <<'EOF2'
{"paper": "A4P", "pages": {"1": {"content": {"text": [{"value": "Oferta", "anchor": "tl", "dx": 50, "dy": -60, "font": {"name": "Roboto-Regular", "size": 18}}]}}}}
EOF2
pdfcpu create b.json oferta.pdf > /dev/null
pdfcpu validate oferta.pdf
printf '%%PDF-1.7\nuszkodzony plik' > zly.pdf
pdfcpu validate zly.pdf 2>&1 | tail -1 || true
# oczekiwane: validation ok
# oczekiwane: read context
```

Tryb `relaxed` jest twardą kontrolą. Tryb `strict` zgłasza w plikach z `typst` i `img2pdf` poprawne daty jako `invalid date`;
nie traktuj tego jako uszkodzenia (`references/walidacja-i-optymalizacja.md`).

### Spady pod drukarnię

```bash przepis
printf '#set page(width: 216mm, height: 303mm)\n= Ulotka\n' > u.typ
typst compile u.typ ulotka.pdf
pdfcpu boxes add -u mm -- "trim:3" ulotka.pdf ulotka-boxy.pdf > /dev/null
pdfcpu boxes list -u mm ulotka-boxy.pdf | grep TrimBox
# oczekiwane: w=210.00 h=297.00
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| puste pole albo krzaki po `form fill` z ł, ż, ą | pole `WinAnsiEncoding` | wartości w `/V` są dobre; dla wyglądu `wypal-formularz.py` |
| pola puste na zrzucie z `mutool` i `pdftoppm` | `pdfcpu create` nie rysuje pustego pola tekstowego bez wartości | to cecha plików pdfcpu; własną ramkę rysuje wzorzec (`buduj-formularz.py` stawia linie) |
| brak ż, ł, ć w stemplu | font standardowy | `fontname:Roboto-Regular` |
| `ambiguous parameter prefix` | skrót klucza (`sc:`) | pełny klucz: `scale:` |
| `parsing "3mm": invalid syntax` | jednostka w opisie | `-u mm` i same liczby |
| `refusing to overwrite existing file` | plik wyjściowy istnieje | `--force` |
| `form fill` nic nie zmienia | nazwy pól z innego wzorca | `form list`, potem własny `form export` |
| format netto 204 × 291 zamiast A4 | TrimBox na dokumencie bez spadu | dokument 216 × 303, potem `trim:3` |
| n-up w rozmiarze pierwszej strony | brak `form:` | `form:A4` |
| strict: `invalid date` | pedantyczna kontrola dat | relaxed jako kontrola |

Szersza tabela z objawami i naprawami: `references/diagnoza.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | na początku zlecenia: wybór drogi, kolejność kroków, decyzje i pętla kontroli |
| `references/formularze-acroform.md` | każde zadanie z polami interaktywnymi: typy pól, JSON, CSV, blokada, polskie znaki i ich pomiar |
| `references/stemple-i-znaki-wodne.md` | numeracja, POUFNE, KOPIA, znak wodny, położenie, przezroczystość, kroje marki |
| `references/strony-laczenie-dzielenie.md` | usuwanie, wstawianie, kolejność, obrót, przycięcie, łączenie z zakładkami, dzielenie, wyciąganie obrazów |
| `references/druk-i-zabezpieczenia.md` | TrimBox, BleedBox, n-up, broszura, hasła AES-256 i uprawnienia |
| `references/walidacja-i-optymalizacja.md` | plik budzi wątpliwości, jest za duży albo trzeba wybrać tryb walidacji |
| `references/kryteria-jakosci.md` | przed oddaniem: progi i lista kontrolna dla każdego rodzaju wyniku |
| `references/bledy-typowe-agenta.md` | gdy wynik „zapisał się”, a nie masz dowodu, że jest dobry |
| `references/przyklady-rozpracowane.md` | pełne zlecenia: zgłoszenie szkody, seria umów, paczka dla klienta |
| `references/diagnoza.md` | komunikat błędu albo dziwny wynik: objaw, przyczyna, naprawa |
| `references/integracje.md` | potoki z libreoffice, qpdf, mutool, pdftk, verapdf, ocrmypdf, gs |
| `references/opisy-i-polecenia.md` | pełna lista podkomend i składnia opisów nakładek, układów i ramek |
| `scripts/buduj-formularz.py` | nowy formularz A4 z opisu JSON (wzorzec do prób, własne dokumenty) |
| `scripts/wypal-formularz.py` | wypełniony formularz ma być stałym dokumentem z poprawnym wyglądem polskich liter |
| `scripts/kontrola-pdf.py` | po każdej operacji: walidacja, frazy, pola, zrzuty PNG i arkusz do obejrzenia |
| `assets/formularz-szkoda-opis.json` | wzorzec opisu formularza dla `buduj-formularz.py` |
| `assets/formularz-szkoda.pdf` | gotowy formularz do prób `form list`, `export`, `fill`, `multifill`, `lock` |
| `assets/formularz-szkoda-dane.json` | dane z polskimi znakami do `form fill` na formularzu wzorcowym |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `SKILL.md`
