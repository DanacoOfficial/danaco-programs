---
skill: carbone-render
danaco-id: danaco-id-0377
program: carbone-render
plik: references/jezyk-szablonu.md
temat: "Język znaczników Carbone 3.8.2: pola, pętle, formatery, warunki, seria dokumentów, PDF/A, własne opcje renderowania"
---

# Język szablonu Carbone i scenariusze produkcyjne

## Kiedy czytać ten plik

Sięgnij tu, gdy piszesz albo poprawiasz szablon (pętle, warunki, formatery dat i kwot), generujesz
serię dokumentów dla wielu odbiorców, potrzebujesz PDF/A do archiwum albo innego języka i waluty niż
ustawione w nakładce.

## Znaczniki

Znacznik `{d.ścieżka:formater(arg):formater(arg)}`; `d.` to korzeń JSON.

| Konstrukcja | Przykład | Wynik (sprawdzony) |
|---|---|---|
| pole, pole zagnieżdżone | `{d.numer}`, `{d.nabywca.adres.miasto}` | wartość z JSON |
| pętla | dwa kolejne wiersze: `{d.poz[i].nazwa}` i `{d.poz[i+1].nazwa}` | drugi wiersz jest wzorcem powtórzenia i znika |
| kwota | `{d.cena:formatC()}` | `1 234 567,89 zł` |
| liczba | `{d.ilosc:formatN(2)}` | `1 234 567,89` |
| data słowna | `{d.data:formatD(LL)}` | `2 października 2026` |
| data liczbowa | `{d.data:formatD(DD.MM.YYYY)}` | `02.10.2026` |
| dzień tygodnia | `{d.data:formatD(dddd)}` | `piątek` |
| blok warunkowy | `{d.rabat:ifGT(0):showBegin}Rabat {d.rabat} proc.{d.rabat:showEnd}` | blok tylko przy rabacie |
| warunek w tekście | `{d.zaplacono:ifEQ(true):show(Zapłacono):elseShow(Niezapłacono)}` | jedno słowo |
| tekst | `:upperCase`, `:ucFirst`, `:substr(0,40)`, `:padl(6,0)` | `42` → `000042` |
| arytmetyka | `{d.netto:mul(1.23):round(2):formatN(2)}` | `1 230,00` |
| lista w polu | `{d.tagi:arrayJoin()}` | `a, b, c` |

Formatery wersji 3.8.2: `add addD and arrayJoin arrayMap convCRLF convCurr convDate convEnum count div
elseShow endOfD formatC formatD formatN hideBegin hideEnd ifContain ifEM ifEQ ifGT ifGTE ifIN ifLT
ifLTE ifNE ifNEM ifNIN len lowerCase md5 mul or padl padr parse prepend print round show showBegin
showEnd startOfD sub subD substr ucFirst ucWords unaccent upperCase`. Nieznany formater kończy się
`Formatter "x" does not exist. Do you mean "formatD"?`. Agregacji (suma pozycji) nie ma — sumy licz
w danych.

## Pułapki składni

- Pętla z jednym wierszem `[i]` daje tylko pierwszy element, bez błędu i z kodem 0.
- Spacje wewnątrz znacznika znikają, także w argumentach: `formatD(D MMMM YYYY)` daje
  `2październik2026`, `show(Do zapłaty)` daje `Dozapłaty`. Datę słowną pisz `formatD(LL)` (dopełniacz
  „października”), tekst ze spacjami — blokiem `showBegin`/`showEnd`.
- Brakujące pole daje pusty tekst z kodem 0 — literówka zostawia „Termin: ” bez wartości.
- Znacznik w Wordzie musi mieć jednolite formatowanie. Zmiana kroju w środku `{d.po|le}` dzieli go na
  kilka fragmentów XML; niedomknięty `}` zostaje w wyniku jako tekst.
- `convCurr` liczy po wbudowanych, nieaktualnych kursach — kurs NBP przelicz w danych.
- Obrazów Carbone 3.8.2 nie podmienia: obraz zastępczy z `descr="{d.zdjecie}"` zostaje stary. Logo
  wspólne dla serii trzymaj w szablonie; obraz per rekord dokładaj do PDF (`pdfcpu stamp add --mode
  image`) albo składaj dokument w `typst` lub `weasyprint`.

## Zasady dobrego dokumentu

1. Logika w danych, nie w szablonie: sumy, VAT, kwoty słownie i odmianę licz w skrypcie budującym
   `dane.json`. Jeden JSON da się sprawdzić, zanim powstanie 500 PDF.
2. Polskie formaty: `1 234,56 zł`, `2 października 2026` albo `02.10.2026`, numery dokumentów 1:1.
3. Tabele: stałe szerokości kolumn i powtarzany wiersz nagłówka ustaw w szablonie (Word, LibreOffice).
4. Faktura VAT dla firm od 2026 r. idzie przez KSeF — dokument z Carbone jest wtedy wizualizacją.
5. Żadnych pozostałości: znaczników, `undefined`, pustych etykiet (`scripts/kontrola_wyniku.py`).

## Seria dokumentów

Każde wywołanie z wyjściem PDF uruchamia LibreOffice (około 1,5–3 s). Przy serii najpierw zrób
wszystkie DOCX (0,4 s każdy), potem jedną konwersję:

```bash
mkdir -p seria
jq -c '.[]' odbiorcy.json | while read -r rek; do
  n=$(jq -r .numer <<<"$rek" | tr '/' '-'); echo "$rek" > "seria/$n.json"
  carbone-render szablon.docx "seria/$n.json" "seria/$n.docx" >/dev/null
done
(cd seria && timeout -k 3 300 libreoffice --headless --convert-to pdf --outdir . *.docx)
```

Potem kontrola każdego pliku `kontrola_wyniku.py` i ewentualnie `pdfcpu merge zbiorczy.pdf seria/*.pdf`.

## PDF/A do archiwum

`carbone-render … wynik.pdf` daje zwykły PDF. Do archiwum:

```bash
carbone-render umowa.docx dane.json umowa-wynik.docx
timeout -k 3 120 libreoffice --headless \
  --convert-to 'pdf:writer_pdf_Export:{"SelectPdfVersion":{"type":"long","value":"2"}}' \
  --outdir pdfa umowa-wynik.docx
verapdf --format text pdfa/*.pdf
```

## Inny język, strefa albo waluta

Nakładka ma na stałe `lang: 'pl'`, `Europe/Warsaw`, PLN. Inne ustawienia — własny skrypt w katalogu
zadania, uruchamiany `node` z `PATH=/usr/lib/libreoffice/program:$PATH`:

```js
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path';
const carbone = createRequire('/danaco-nexus/danaco-programs/documents/carbone/srodowisko/node_modules/')('carbone');
const [s, d, w] = process.argv.slice(2);
carbone.render(path.resolve(s), JSON.parse(fs.readFileSync(d, 'utf8')),
  { convertTo: path.extname(w).slice(1), lang: 'en-gb', timezone: 'Europe/London', currencySource: 'EUR', currencyTarget: 'EUR' },
  (e, r) => { if (e) { console.error(e); process.exit(1); } fs.writeFileSync(w, r); });
```

Klucze języków pochodzą z `formatters/_locale.js` (`pl`, `en-gb`, `de-de`, `fr-fr`). Nieznany klucz
(np. `pl-pl`) po cichu przełącza liczby na zapis angielski `1,234.56`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `carbone-render` · danaco-id-0377 · plik `references/jezyk-szablonu.md`
