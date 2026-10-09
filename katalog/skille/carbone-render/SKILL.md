---
name: carbone-render
description: "Generuje gotowy dokument (fakturę, raport, umowę, certyfikat, serię pism) z gotowego szablonu DOCX/ODT/XLSX zawierającego znaczniki `{d.pole}` oraz pliku danych JSON, zapisując wynik do PDF/DOCX/ODT/XLSX. Szablon obsługuje pętle po tablicach, warunki, formatery dat/liczb/walut wprost w treści dokumentu edytowalnej w Wordzie/LibreOffice — bez pisania kodu. Sięgaj po ten skill przy „wygeneruj fakturę/raport/umowę z danych\", „seria pism do wielu klientów z jednego szablonu\", „wypełnij dokument Word/Excel danymi i zapisz jako PDF\", „mail merge\", gdy klient ma już gotowy wzór dokumentu i potrzeba tylko podstawić dane."
license: >
  Rdzeń Carbone (pakiet npm `carbone` 3.8.2) — Carbone Community License (CCL), NIE MIT/Apache/AGPL —
  patrz sekcja 9, ograniczenie dotyczy oferowania Carbone jako usługi konkurencyjnej wobec Carbone
  Cloud, nie zwykłego użycia wewnętrznego. Zależności carbone (dayjs, debug, yauzl, yazl) — MIT;
  `which` — ISC.
---

# carbone-render — dokumenty z szablonu biurowego i danych JSON

```
carbone-render szablon.(docx|odt|xlsx) dane.json wynik.(pdf|docx|odt|xlsx)
```
Nakładka `/danaco-nexus/danaco-programs/bin/carbone-render` → `/danaco-nexus/danaco-programs/dokumenty/carbone/program/carbone-render.mjs`
nad biblioteką Carbone 3.8.2. Format wyjścia wynika z rozszerzenia; ustawienia na stałe: `lang: 'pl'`,
strefa `Europe/Warsaw`, waluta PLN. Konwersja do innego formatu niż szablon idzie przez LibreOffice
bez okna. Kody wyjścia: 0 — zapisano, 1 — błąd (komunikat `Blad: …`), 2 — złe argumenty.

**Naprawione 02.10.2026** (kopia `kopie-programow/carbone-render.mjs.przed`): nakładka podawała
`lang: 'pl-pl'`, którego Carbone nie zna (tabela locale ma klucz `pl`) — liczby i kwoty wychodziły po
angielsku (`1,234,567.89 zł`). Teraz: `1 234 567,89 zł`. Sprawdzone 02.10.2026 na szablonie faktury
z pętlą (pandoc → DOCX) — wszystkie przykłady niżej.

## 1. Kiedy Carbone, a kiedy coś innego

| Zadanie | Narzędzie |
|---|---|
| klient ma wzór w Wordzie/Excelu, trzeba podstawić dane (faktury, umowy, certyfikaty, seria pism) | **carbone-render** |
| dokument projektowany od zera z układem CSS | `weasyprint`, `typst`, `quarto` |
| sama konwersja DOCX → PDF bez danych | `soffice --headless --convert-to pdf` |
| e-faktura do KSeF | skill `ksef` (XML FA(3)); Carbone tylko wizualizacja dla nabywcy |
| obraz zmienny per rekord (zdjęcie, logo oddziału) | Carbone 3.8.2 **nie podmienia obrazów** — sekcja 6 |

## 2. Język szablonu

Znacznik `{d.ścieżka:formater(arg):formater(arg)}`; `d.` = korzeń JSON.

| Konstrukcja | Przykład |
|---|---|
| pole, pole zagnieżdżone | `{d.numer}`, `{d.nabywca.adres.miasto}` |
| pętla (wiersz tabeli, akapit) | **dwa** kolejne wiersze: `{d.pozycje[i].nazwa}` i `{d.pozycje[i+1].nazwa}` — drugi wiersz Carbone usuwa |
| liczba, kwota | `{d.ilosc:formatN(2)}` → `1 234 567,89`; `{d.cena:formatC()}` → `1 234 567,89 zł` |
| data | `{d.data:formatD(LL)}` → `2 października 2026`; `formatD(DD.MM.YYYY)` → `02.10.2026`; `formatD(dddd)` → `piątek` |
| warunek w tekście | `{d.zaplacono:ifEQ(true):show(Zapłacono):elseShow(Niezapłacono)}` — **spacje w tekście `show()` znikają** (`Do zapłaty` → `Dozapłaty`, sprawdzone); tekst ze spacjami — blok warunkowy niżej |
| blok warunkowy | `{d.rabat:ifGT(0):showBegin}Rabat {d.rabat} proc.{d.rabat:showEnd}` (sprawdzone) |
| tekst | `:upperCase`, `:ucFirst`, `:substr(0,40)`, `:padl(6,0)` (`42` → `000042`) |
| arytmetyka | `{d.netto:mul(1.23):round(2):formatN(2)}` → `1 230,00` |
| tablica w jednym polu | `{d.tagi:arrayJoin()}` → `a, b, c` |

Formatery wersji 3.8.2: `add addD and arrayJoin arrayMap convCRLF convCurr convDate convEnum count div
elseShow endOfD formatC formatD formatN hideBegin hideEnd ifContain ifEM ifEQ ifGT ifGTE ifIN ifLT
ifLTE ifNE ifNEM ifNIN len lowerCase md5 mul or padl padr parse prepend print round show showBegin
showEnd startOfD sub subD substr ucFirst ucWords unaccent upperCase` (pliki
`/danaco-nexus/danaco-programs/dokumenty/carbone/srodowisko/node_modules/carbone/formatters/*.js`). Nieznany
formater → `Error: Formatter "x" does not exist. Do you mean "formatD"?`. Brak agregacji (suma
pozycji) — sumy licz w danych.

**Pułapki składni (sprawdzone):**
- **Pętla z jednym wierszem `[i]`** renderuje tylko pierwszy element — bez błędu, kod 0.
- **Spacje wewnątrz znacznika są usuwane**, także w argumentach: `formatD(D MMMM YYYY)` →
  `2październik2026`, `show(Do zapłaty)` → `Dozapłaty`. Do dat słownych używaj `LL` (i ma właściwy przypadek: „października”);
  `MMMM` daje mianownik („październik”), który w dacie jest błędem.
- **Brakujące pole → pusto** (kod 0): literówka w nazwie pola zostawia „Termin: ” bez wartości.
- Znacznik musi być w Wordzie jednolicie sformatowany — zmiana kroju/koloru w środku `{d.po|le}`
  dzieli go na kilka biegów XML; Carbone zwykle to scala, ale niedomknięty `}` zostaje w wyniku jako
  tekst (kontrola w sekcji 4 to wychwytuje).
- `convCurr` przelicza po **statycznych, wbudowanych kursach** — kursów walut nie bierz z Carbone;
  kurs NBP (`nbp-kursy`, skill `api-pl`) przelicz w danych.

## 3. Co odróżnia dobry dokument wynikowy od przeciętnego

1. **Dane przygotowane, szablon głupi.** Wszystko, co wymaga logiki (sumy, VAT, słowne kwoty,
   odmiana, „do zapłaty pozostało”), licz w skrypcie budującym `dane.json`, nie formaterami.
   Szablon tylko wyświetla. Wtedy jeden JSON da się sprawdzić testem, zanim powstanie 500 PDF-ów.
2. **Polskie formaty**: kwoty `1 234,56 zł`, daty `2 października 2026` albo `02.10.2026`, NIP bez
   kresek albo z kreskami konsekwentnie, numery dokumentów z danych 1:1.
3. **Tabele**: szerokości kolumn ustawione w szablonie (w wyniku testowym długie nazwy pozycji
   łamały się w wąskiej kolumnie — popraw w Wordzie: stałe szerokości, liczby wyrównane do prawej),
   powtarzany wiersz nagłówka przy tabelach wielostronicowych (właściwość wiersza w Wordzie).
4. **Kompletność dokumentu prawnie wymaganego.** Faktura VAT musi mieć m.in.: datę wystawienia,
   kolejny numer, nazwy i adresy stron, NIP-y, datę dostawy (jeśli inna), nazwę towaru/usługi, miarę
   i ilość, cenę jednostkową netto, wartości netto, stawki, sumy netto według stawek, VAT, kwotę
   należności ogółem; przy MPP — dopisek „mechanizm podzielonej płatności”. Od 2026 r. faktura
   VAT dla firm idzie przez KSeF (skill `ksef`) — dokument z Carbone jest wtedy wizualizacją
   (z kodem QR weryfikacji, gdy przekazywany poza KSeF).
5. **Archiwum**: PDF/A-2b, gdy dokument ma być przechowywany latami (sekcja 5, przepis 3).
6. **Żadnych pozostałości szablonu**: znaczników, „undefined”, pustych etykiet.

## 4. Kontrola wyniku (`references/kontrola_wyniku.py`)

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/carbone-render/references/kontrola_wyniku.py wynik.pdf dane.json; echo $?
```
Sprawdza: pozostałe znaczniki `{d.…`, `undefined/NaN/null/[object Object]`, liczby w formacie
anglosaskim, etykiety bez wartości („Termin:” i nic), czy każda wartość z JSON pojawiła się w
dokumencie (kwoty w formacie `4 000,00`, teksty bez względu na łamanie w komórce), czcionki
osadzone, liczbę stron. Działa też dla DOCX/ODT/XLSX. Kod 0 — OK, 1 — uwagi, 2 — błędy.

Sprawdzone wyniki:
- poprawna faktura → `OK`, kod 0;
- szablon z niedomkniętym `{d.nabywca.nazwa` i polem `termin_platnosci` spoza danych →
  `BLAD: pozostaly znacznik`, `UWAGA: etykieta bez wartosci: 'Termin:'`, `UWAGA: nie znaleziono:
  d.bank` (pole w danych, ale nie w szablonie), kod 2;
- tekst `1,234,567.89 zł` → `BLAD: liczby w formacie anglosaskim`.

Dodatkowo przy pierwszym renderze nowego szablonu obejrzyj stronę:
`pdftoppm -r 60 -png -f 1 -l 1 wynik.pdf podglad` (łamanie tabel, szerokości kolumn, stopka).

## 5. Przepisy

### Przepis 1 — szablon z Markdown (bez Worda)

```markdown
# Faktura {d.numer}
Data wystawienia: {d.data:formatD(LL)}
Nabywca: {d.nabywca.nazwa}, NIP {d.nabywca.nip}

| Lp. | Nazwa | Ilość | Cena netto | Wartość netto |
|---|---|---:|---:|---:|
| {d.pozycje[i].lp} | {d.pozycje[i].nazwa} | {d.pozycje[i].ilosc} | {d.pozycje[i].cena:formatC()} | {d.pozycje[i].netto:formatC()} |
| {d.pozycje[i+1].lp} | {d.pozycje[i+1].nazwa} | | | |

Razem netto: {d.netto:formatC()}, VAT 23%: {d.vat:formatC()}, brutto: **{d.brutto:formatC()}**
```
```bash
pandoc faktura.md -o faktura.docx          # lub --reference-doc=wzor-firmy.docx (kroje, marginesy, logo)
jq . dane.json >/dev/null                  # błędny JSON daje w carbone-render surowy SyntaxError Node
carbone-render faktura.docx dane.json faktura.pdf
```
Wynik (sprawdzony): trzy pozycje w tabeli, `4 000,00 zł`, `brutto: 6 642,00 zł`, `2 października 2026`.
Dla arkusza: szablon XLSX z CSV — `soffice --headless --convert-to xlsx szablon.csv`.

### Przepis 2 — seria dokumentów (wielu odbiorców)

Najpierw wszystkie DOCX (bez LibreOffice), potem jedna konwersja do PDF:
```bash
mkdir -p seria
jq -c '.[]' odbiorcy.json | while read -r rek; do
  n=$(jq -r .numer <<<"$rek" | tr '/' '-'); echo "$rek" > "seria/$n.json"
  carbone-render szablon.docx "seria/$n.json" "seria/$n.docx" >/dev/null
done
(cd seria && timeout -k 3 300 soffice --headless --convert-to pdf --outdir . *.docx)
```
Sprawdzone na 10 fakturach: 10 × DOCX 1,5 s + jedna konwersja 1,4 s = **2,9 s**; to samo prosto
do PDF — 1,75 s **na dokument** (każde wywołanie uruchamia LibreOffice). Potem kontrola każdego
pliku skryptem z sekcji 4 i ewentualnie `pdfcpu merge zbiorczy.pdf seria/*.pdf`.

### Przepis 3 — PDF/A do archiwum

```bash
carbone-render umowa.docx dane.json umowa-wynik.docx
timeout -k 3 120 soffice --headless \
  --convert-to 'pdf:writer_pdf_Export:{"SelectPdfVersion":{"type":"long","value":"2"}}' \
  --outdir pdfa umowa-wynik.docx
verapdf --format text pdfa/*.pdf          # PASS … 2b
```
Sprawdzone: PDF/A-2b z faktury testowej — veraPDF `PASS`. `carbone-render … .pdf` daje zwykły PDF.

### Przepis 4 — inne opcje renderowania (waluta, język)

Nakładki nie zmieniaj; własny skrypt w katalogu zadania:
```js
// render.mjs — node render.mjs szablon.docx dane.json wynik.pdf
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path';
const carbone = createRequire('/danaco-nexus/danaco-programs/dokumenty/carbone/srodowisko/node_modules/')('carbone');
const [s, d, w] = process.argv.slice(2);
carbone.render(path.resolve(s), JSON.parse(fs.readFileSync(d, 'utf8')),
  { convertTo: path.extname(w).slice(1), lang: 'en-gb', timezone: 'Europe/London', currencySource: 'EUR', currencyTarget: 'EUR' },
  (e, r) => { if (e) { console.error(e); process.exit(1); } fs.writeFileSync(w, r); process.exit(0); });
```
Uruchamiaj z `PATH=/usr/lib/libreoffice/program:$PATH` (inaczej `Cannot find LibreOffice`). Klucze
języków to nazwy z `formatters/_locale.js` (`pl`, `en-gb`, `de-de`, `fr-fr`, …) — nieznany klucz
cicho przełącza liczby na format angielski.

## 6. Obrazy

Carbone 3.8.2 (wersja społecznościowa) nie podmienia obrazów: test z obrazkiem zastępczym i
`descr="{d.zdjecie}"` wstawił base64 do atrybutu, a obraz został stary. Rozwiązania:
- obraz wspólny dla serii (logo) — na stałe w szablonie;
- obraz per rekord — wynik bez obrazu, potem `pdfcpu stamp add --mode image logo.png "pos:tr, scale:0.2 abs" we.pdf wy.pdf`
  (skill `pdfcpu`), albo dokument z HTML/CSS (`weasyprint`, `typst`), gdy obrazów jest dużo.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tylko pierwsza pozycja z tablicy | pętla z jednym wierszem | wiersze `[i]` i `[i+1]` |
| `2październik2026` | spacje w argumencie `formatD` | `formatD(LL)` lub `DD.MM.YYYY` |
| `1,234.56 zł` | język renderowania spoza tabeli locale | nakładka (naprawiona) albo `lang: 'pl'` we własnym skrypcie |
| pusta wartość po etykiecie | literówka w nazwie pola / brak w JSON | `kontrola_wyniku.py`, porównaj ścieżki z `jq paths` |
| `{d.…` widoczne w PDF | niedomknięty lub rozbity znacznik | przepisz znacznik jednym ciągiem w szablonie |
| surowy `SyntaxError` Node | błędny JSON | `jq .` przed renderem |
| `Format "docx" can't be converted to "x"` | nieobsługiwane rozszerzenie wyjścia | pdf, docx, odt, xlsx |
| seria trwa minutami | każdy PDF uruchamia LibreOffice | przepis 2 |
| zawieszony proces `soffice` po przerwaniu | przerwany render | zatrzymaj po PID (`ps … _carbone_c_`), usuń `$TMPDIR/_office_c_*` |

## 8. Łączenie z innymi programami

`pandoc` (szablon z Markdown, `--reference-doc` z marką klienta), `jq` (dane), `soffice` (konwersje,
PDF/A), `verapdf` (PDF/A), `pdfcpu` (scalanie, stemple, hasła), `api-pl`/`ksef` (dane kontrahenta,
e-faktura), `pdftotext`/`pdftoppm` (kontrola).

## 9. Licencja

Carbone 3.8.2 — Carbone Community License: wolno używać wewnętrznie i w produktach klienta; nie wolno
oferować Carbone jako usługi konkurencyjnej wobec Carbone Cloud (pełny tekst:
`/danaco-nexus/danaco-programs/dokumenty/carbone/srodowisko/node_modules/carbone/LICENSE.md`). Wygenerowane
dokumenty nie podlegają licencji narzędzia.
