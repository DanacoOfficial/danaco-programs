---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/opisy-i-polecenia.md
temat: "Pełna tabela podkomend pdfcpu 0.15 i składnia opisów nakładek, układów i ramek"
---

# pdfcpu — pełna tabela podkomend i składnia opisów

Kiedy czytać ten plik: gdy potrzebujesz podkomendy spoza przepisów w `SKILL.md` albo dokładnej składni ciągu opisu używanego przez `watermark`, `stamp`, `nup`, `booklet`, `boxes` i `poster`.

## Pełna lista podkomend (`pdfcpu help`, wersja 0.15.0)

| Podkomenda | Do czego | Uwaga praktyczna |
|---|---|---|
| `annotations` | listowanie/usuwanie adnotacji stron | przydatne do czyszczenia komentarzy recenzenckich przed publikacją |
| `attachments` | listowanie/dodawanie/usuwanie/eksport załączników embedowanych | np. dołączenie pliku źródłowego CSV do raportu PDF |
| `booklet` | układ stron do złożenia w broszurę/zin | ta sama składnia opisu co `nup`, ale kolejność stron pod składanie |
| `boxes` | listowanie/dodawanie/usuwanie boxów strony | patrz sekcja „Składnia boxów” niżej |
| `bookmarks` | listowanie/import/eksport/usuwanie zakładek | eksport do JSON, edycja, import z powrotem |
| `certificates` | listowanie/inspekcja/import/reset certyfikatów | podpisy cyfrowe — rzadko potrzebne w materiałach marketingowych |
| `changeopw` / `changeupw` | zmiana hasła właściciela/użytkownika | wymaga znajomości starego hasła |
| `collect` | złożenie niestandardowej sekwencji stron | `pdfcpu collect -p "3,1,2,1" we.pdf wy.pdf` — dowolna kolejność i powtórzenia |
| `completion` | skrypt uzupełniania powłoki | nieistotne w pracy automatycznej |
| `config` | listowanie/reset konfiguracji | `-c disable` częściej wystarcza |
| `create` | tworzenie PDF z JSON (formularze, prosta treść) | do prostych formularzy programowych, nie do składu wizualnego |
| `crop` | ustawienie CropBox | `pdfcpu crop -u mm "10" we.pdf wy.pdf` — CropBox 10 mm do środka |
| `cut` | cięcie stron poziomo/pionowo na części | przeciwieństwo `nup` |
| `decrypt` | usunięcie hasła | `druk-i-zabezpieczenia.md` |
| `encrypt` | ustawienie hasła i szyfrowania | `druk-i-zabezpieczenia.md` |
| `extract` | wyciąganie obrazów/fontów/treści/stron/metadanych | `-mode image\|font\|content\|page\|meta` |
| `fonts` | instalacja/lista/karty wzorcowe fontów | `pdfcpu fonts install ścieżka.ttf` — dorzuca font TTF do zasobów pdfcpu (np. gdy trzeba osadzić font z polskimi znakami do watermarku) |
| `form` | listowanie/usuwanie pól/blokowanie/eksport/wypełnianie formularza z JSON lub CSV | `pdfcpu form fill formularz.pdf dane.json wynik.pdf` |
| `grid` | siatka miniatur stron lub obrazów do przeglądu | dobry szybki podgląd wielostronicowego dokumentu bez renderowania każdej strony osobno |
| `images` | listowanie/ekstrakcja/aktualizacja obrazów w PDF | `images update` podmienia konkretny obraz bez przebudowy całej strony |
| `import` | konwersja obrazów do PDF | `pdfcpu import "form:A4" out.pdf zdjecie1.jpg zdjecie2.jpg` — szybkie „obrazy → PDF” bez ImageMagick |
| `info` | informacje o pliku | `pdfcpu info plik.pdf` |
| `keywords` | listowanie/dodawanie/usuwanie słów kluczowych | metadane SEO/katalogowe dokumentu |
| `merge` | łączenie PDF-ów | `strony-laczenie-dzielenie.md` |
| `ndown` | podział jednej strony symetrycznie na N stron | odwrotność `nup` z zachowaniem proporcji |
| `nup` | układ N stron na arkusz | `druk-i-zabezpieczenia.md`, zawsze z `form:` |
| `optimize` | usuwanie zbędnych zasobów | `walidacja-i-optymalizacja.md` |
| `pagelayout` / `pagemode` | ustawienia widoku dokumentu (jednostronicowy/dwustronicowy, zakładki otwarte) | kosmetyka Acrobata/Preview, nie wpływa na treść |
| `pages` | wstawianie/usuwanie wybranych stron | `pdfcpu pages remove -p 2,4 we.pdf wy.pdf` |
| `paper` | lista obsługiwanych rozmiarów papieru | `pdfcpu paper` — pełna lista A0–A10, Letter, Legal, Tabloid itd. |
| `permissions` | listowanie/ustawianie uprawnień dostępu | `druk-i-zabezpieczenia.md` |
| `portfolio` | listowanie/dodawanie/usuwanie/ekstrakcja wpisów portfolio PDF | rzadka funkcja, kolekcje plików w jednym PDF |
| `poster` | podział strony na siatkę arkuszy do druku i sklejenia | duże plakaty z drukarki biurowej A4 |
| `properties` | listowanie/dodawanie/usuwanie właściwości dokumentu | Title/Author/Subject — metadane widoczne w eksploratorze plików |
| `resize` | skalowanie wybranych stron | `pdfcpu resize "scale:0.5" in.pdf out.pdf` |
| `rotate` | obrót wybranych stron | `pdfcpu rotate -p 2 we.pdf 90 wy.pdf`, kąt = wielokrotność 90 |
| `selectedpages` | wydruk definicji składni `-pages` | pomoc referencyjna, nie operacja |
| `signatures` | usuwanie sygnatur/walidacja integralności | kontrola podpisów cyfrowych |
| `split` | podział pliku | `strony-laczenie-dzielenie.md` |
| `stamp` | pieczęć nad treścią strony | `stemple-i-znaki-wodne.md` |
| `trim` | wersja przycięta wg wybranych stron | tworzy nowy plik tylko z wybranymi stronami w zadanym boxie |
| `validate` | kontrola zgodności ze specyfikacją | `walidacja-i-optymalizacja.md` |
| `version` | wypisanie wersji | `pdfcpu version` |
| `viewerpref` | preferencje przeglądarki PDF (pełny ekran, tryb strony) | kosmetyka czytnika |
| `watermark` | znak wodny pod treścią strony | `stemple-i-znaki-wodne.md` |
| `zoom` | przybliżenie/oddalenie wybranych stron | zmiana efektywnego kadru bez zmiany rozmiaru strony |

## Składnia opisu (`description`) dla watermark/stamp

Ciąg `klucz:wartość` rozdzielony przecinkami, przekazywany jako **drugi** argument pozycyjny (może być pustym stringiem `''` dla wartości domyślnych):

- `pos` — pozycja kotwicy: `tl tc tr l c r bl bc br` (top/bottom × left/center/right).
- `off` — przesunięcie od kotwicy w punktach, np. `off: 10 -20`.
- `scale` — rozmiar: liczba + `abs` (bezwzględny, względem szerokości strony) lub `rel` (względny do naturalnego rozmiaru treści). Np. `scale:0.6 rel`.
- `rot` — obrót w stopniach (0–360) LUB `diag:1` (po przekątnej lewy-dół→prawy-góra) / `diag:2` (odwrotna przekątna) — `rot` i `diag` się wykluczają.
- `op` — nieprzezroczystość 0.0–1.0.
- `fontname`, `points` — tylko tekst: nazwa fontu zainstalowanego przez `pdfcpu fonts install` (domyślne fonty bazowe PDF obsługują tylko ASCII — **do polskich znaków w watermarku zainstaluj font TTF z polskimi diakrytykami**, inaczej ą/ę/ł znikną lub zamienią się w inny znak).
- `aligntext` — `l c r` wyrównanie wielowierszowego tekstu.
- `fillcolor`, `strokecolor`, `bgcolor` — kolor w formacie `r g b` (0–1 każdy kanał) lub nazwa.
- `rendermode` — `fill stroke fillstroke` dla tekstu konturowego.
- `margins`, `border` — dodatkowa ramka wokół znaku.
- `mode:ul` (underlay) domyślne dla `watermark`, `mode:ov` (overlay) domyślne dla `stamp` — rzadko trzeba nadpisywać, bo różnica jest już zaszyta w nazwie podkomendy.

Przykład tekstu z numeracją stron w stopce: `pdfcpu stamp add -- "Strona %p z %P" "fontname:Roboto-Regular, points:9, pos:bc, scale:1 abs, op:0.6" we.pdf wy.pdf`.

## Składnia boxów (`boxes add`)

`{typ}:{wartość}` rozdzielone przecinkami, typ to jedna litera lub słowo: `m`/`media`, `c`/`crop`, `t`/`trim`, `b`/`bleed`, `a`/`art`.

- Liczba pojedyncza, np. `trim:5` — margines 5pt do środka od boxu-rodzica (domyślny rodzic CropBox, a jeśli go nie ma — MediaBox).
- `[x0 y0 x1 y1]` — współrzędne bezwzględne w punktach PDF (72pt = 1 cal), licząc od lewego-dolnego rogu strony.
- Odniesienie do innego boxu jako wartość: `bleed:trim` — BleedBox równy TrimBox (bez dodatkowego marginesu).
- Kombinacja w jednym wywołaniu: `'crop:[10 10 200 200], trim:5, bleed:trim'`.

Standardowy zestaw pod drukarnię offsetową (spad 3 mm ≈ 8,5pt): `'trim:0, bleed:8.5'` gdy CropBox = docelowy rozmiar po obcięciu, albo `'crop:8.5, trim:0'` gdy MediaBox już zawiera spad i CropBox trzeba cofnąć do środka.

## Rozmiary papieru (`pdfcpu paper`)

Pełna lista przez `pdfcpu paper` (dziesiątki pozycji); najczęściej używane w materiałach Nexusa: `A4` (595×842pt), `A3` (842×1191pt), `A5` (420×595pt), `Letter` (612×792pt). Dopisanie `L` wymusza poziom (`A4L`), `P` wymusza pion (`LetterP`).

## Format JSON dla `form fill`

`pdfcpu form list formularz.pdf` wypisuje nazwy pól; `pdfcpu form export formularz.pdf pola.json` tworzy szablon JSON zgodny z tymi polami — najbezpieczniej wypełniać formularz na bazie własnego eksportu, nie pisać JSON ręcznie od zera, bo typy pól (tekst/checkbox/radio) mają różną reprezentację wartości.

## Kody wyjścia i parsowanie w skryptach agenta

pdfcpu zwraca kod 0 przy sukcesie, niezerowy przy błędzie — ale (patrz pułapka w SKILL.md) komunikat `writing wynik.pdf...` pojawia się **przed** operacją (także gdy kończy się błędem i pliku nie ma), więc sama obecność tej linii w logu nie jest dowodem sukcesu; dowodem jest kod 0 i plik, który przechodzi `kontrola-pdf.py`. Wzorzec bezpiecznego wywołania w skrypcie:

```bash
if pdfcpu validate --mode strict --force -q wynik.pdf; then
  echo "OK: plik przeszedł walidację"
else
  echo "BŁĄD: plik nie przeszedł walidacji" >&2
  exit 1
fi
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/opisy-i-polecenia.md`
