---
name: saxon
description: "Paczka trzech narzędzi XML wiersza poleceń — saxon (transformacje XSLT 3.0, silnik Saxon-HE), saxon-query (zapytania XQuery 3.1/XPath) i xmlstarlet (lekki, szybki edytor/selektor XPath 1.0 do prostych zmian bez uruchamiania pełnego silnika XSLT). Sięgaj po ten skill przy \"przekształć ten XML przez XSLT\", \"wykonaj zapytanie XQuery na pliku XML\", \"wyciągnij wartość z XML po XPath\", \"zmień jedną wartość w pliku XML z wiersza poleceń\", \"sprawdź, czy XML jest poprawny/zgodny ze schematem\". Trzy narzędzia tej samej dziedziny (przetwarzanie XML), różniące się głębią: xmlstarlet do szybkich, prostych operacji, saxon/saxon-query do pełnych, standardowych przekształceń XSLT 3.0/XQuery 3.1."
---

# saxon + saxon-query + xmlstarlet — przetwarzanie XML z wiersza poleceń

## 1. Do czego służą i kiedy sięgać

Trzy narzędzia pokrywające razem pełne spektrum pracy z XML z wiersza poleceń, od najprostszych
edycji po pełne, standardowe przekształcenia:

- **saxon** (Saxon-HE, silnik firmy Saxonica) — **transformacje XSLT 3.0**: zamiana XML na inny
  XML, HTML, tekst albo dowolny format tekstowy według reguł zdefiniowanych w arkuszu stylów.
  Pełna, aktualna implementacja standardu W3C, nie uproszczony podzbiór.
- **saxon-query** (ten sam silnik Saxon-HE, tryb zapytań) — **XQuery 3.1**: język zapytań do XML
  analogiczny do SQL dla baz relacyjnych — wyrażenia `for`/`let`/`where`/`return` (FLWOR) do
  wyciągania i przekształcania danych z dokumentów XML.
- **xmlstarlet** — lekkie, szybkie narzędzie do **prostych** operacji: selekcja przez XPath 1.0
  (`sel`), edycja w miejscu (`ed` — zmiana wartości/atrybutu bez pisania całego arkusza XSLT),
  walidacja (`val`), formatowanie/upiększanie (`fo`). Znacznie prostsza składnia niż saxon dla
  zadań niewymagających pełnej mocy XSLT/XQuery.

**Mocne strony:**
- `saxon`/`saxon-query`: pełny, aktualny standard (XSLT 3.0, XQuery 3.1, XPath 3.1) — funkcje
  wyższego rzędu, mapy i tablice XPath 3.1, strumieniowe przetwarzanie bardzo dużych dokumentów.
- `xmlstarlet`: jedna linia polecenia zamiast pisania osobnego pliku `.xsl` dla trywialnej zmiany
  (np. „zmień wartość jednego atrybutu w tysiącu plików XML") — potwierdzone testem: edycja w
  miejscu jednym poleceniem `ed -u ... -v ...`.
- Wszystkie trzy czytają/piszą zwykłe pliki XML — łatwe łańcuchowanie w skryptach powłoki.

**Kiedy NIE używać i czym zastąpić:**
- Bardzo duże, wielogigabajtowe dokumenty XML wymagające przetwarzania strumieniowego z minimalnym
  zużyciem pamięci w Pythonie → biblioteka `lxml`/`xml.sax` w `python (druk)`, jeśli potrzebna
  integracja z resztą logiki Pythona — `saxon` też wspiera przetwarzanie strumieniowe XSLT 3.0, ale
  do integracji z szerszym potokiem Python bywa wygodniejsza biblioteka natywna.
- JSON, nie XML → poza zakresem wszystkich trzech narzędzi (choć XSLT 3.0/XPath 3.1 mają pewne
  wsparcie dla `json-to-xml`/`parse-json` — niszowe zastosowanie, nie główny przypadek użycia).
- Walidacja względem schematu **XSD** (nie tylko dobrze sformułowany XML) → `xmlstarlet val -s
  schemat.xsd plik.xml` **potrafi** to zrobić (patrz przepis 11), ale dla bardzo złożonych schematów
  z wieloma przestrzeniami nazw czasem lepiej sprawdza się dedykowany walidator.

## 2. Uruchamianie na serwerze Nexusa

```
$ saxon
SaxonJ-HE 12.10 from Saxonica
$ xmlstarlet --version
1.6.1
compiled against libxml2 2.15.1, linked with 21502
compiled against libxslt 1.1.43, linked with 10145
```

`saxon`/`saxon-query` to wrappery Java (`/danaco-nexus/danaco-programs/bin/saxon`, uruchamiają JAR Saxon-HE
przez JVM — narzut startu JVM widoczny, ale nadal ułamki sekundy dla małych dokumentów).
`xmlstarlet` to natywny plik binarny C (libxml2/libxslt pod spodem) — start natychmiastowy, bez
narzutu JVM. Wszystkie trzy bezokienne, wyłącznie CPU, bez sieci.

## 3. Przegląd opcji istotnych w praktyce

### saxon (XSLT)

| Opcja | Znaczenie |
|---|---|
| `-s:PLIK.xml` | dokument źródłowy |
| `-xsl:PLIK.xsl` | arkusz stylów XSLT |
| `-o:PLIK` | plik wyjściowy (bez tej opcji: stdout) |
| `param=wartość` (argument pozycyjny) | przekazanie parametru do arkusza stylów (odbierany przez `<xsl:param name="param"/>`) |
| `-xsl:PLIK -it:NAZWA_SZABLONU` | wywołanie konkretnego, nazwanego szablonu jako punktu startowego zamiast dopasowania od `/` |
| `-t` | wypisz informacje diagnostyczne o czasie wykonania/wersji na stderr |

### saxon-query (XQuery)

| Opcja | Znaczenie |
|---|---|
| `-s:PLIK.xml` | dokument kontekstowy (dostępny w zapytaniu jako `.`/`/`) |
| `-qs:"WYRAŻENIE"` | zapytanie XQuery podane wprost w wierszu poleceń |
| `-q:PLIK.xq` | zapytanie z osobnego pliku (czytelniejsze dla dłuższych zapytań niż `-qs`) |
| `-o:PLIK` | plik wyjściowy |

### xmlstarlet

| Podkomenda | Znaczenie |
|---|---|
| `sel -t -v XPATH -n PLIK` | selekcja: wypisz wartość(ci) pasujące do wyrażenia XPath, `-n` dodaje nowy wiersz po każdym dopasowaniu |
| `sel -t -c XPATH PLIK` | jak `-v`, ale kopiuje dopasowany węzeł **wraz ze znacznikami** (nie tylko wartość tekstową) |
| `ed -u XPATH -v NOWA_WARTOŚĆ PLIK` | edycja: podmień wartość węzła/atrybutu wskazanego przez XPath (wynik na stdout — przekieruj do pliku albo użyj `--inplace`) |
| `ed -d XPATH PLIK` | usunięcie węzła/atrybutu |
| `ed -i XPATH -t attr -n NAZWA -v WARTOŚĆ PLIK` | wstawienie nowego atrybutu |
| `val PLIK` | walidacja dobrze sformułowanego XML (bez schematu) |
| `val -s SCHEMAT.xsd PLIK` | walidacja względem schematu XSD |
| `fo PLIK` | pretty-print (sformatowanie z wcięciami) |
| `--inplace` | (globalna dla `ed`) modyfikuj plik w miejscu zamiast pisać na stdout |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `saxon/proby/`, plik `dane.xml` (dwóch klientów z imieniem/miastem).

### Przepis 1 — saxon: podstawowa transformacja XSLT do tekstu

```
cat > styl.xsl <<'EOF'
<?xml version="1.0"?>
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="text"/>
  <xsl:template match="/klienci">
    <xsl:for-each select="klient">
      <xsl:value-of select="concat(@id, ': ', imie, ' (', miasto, ')')"/>
      <xsl:text>&#10;</xsl:text>
    </xsl:for-each>
  </xsl:template>
</xsl:stylesheet>
EOF
saxon -s:dane.xml -xsl:styl.xsl
```
**Wynik potwierdzony testem:** `1: Jan (Warszawa)` / `2: Anna (Krakow)` — poprawna transformacja
XML → tekst z pętlą `xsl:for-each` i konkatenacją wartości, w tym atrybutu (`@id`).

### Przepis 2 — saxon: przekazanie parametru do arkusza stylów

```
saxon -s:dane.xml -xsl:styl.xsl param1=wartosc
```
**Wynik potwierdzony testem:** polecenie wykonuje się bez błędu (parametr zaakceptowany przez
parser wiersza poleceń Saxon nawet bez odpowiadającej mu deklaracji `<xsl:param name="param1"/>`
w tym konkretnym arkuszu testowym — Saxon nie wymaga, by **każdy** podany parametr był
wykorzystany). Do faktycznego wykorzystania: dodaj `<xsl:param name="param1" select="''"/>` na
początku arkusza i odwołuj się do `$param1` w regułach szablonu.

### Przepis 3 — saxon-query: zapytanie XQuery FLWOR wprost z wiersza poleceń

```
saxon-query -s:dane.xml -qs:'for $k in //klient return concat($k/@id, ": ", $k/imie)'
```
**Wynik potwierdzony testem:** zwrócone skonkatenowane wartości dla obu klientów (`1: Jan 2:
Anna`, wypisane jako sekwencja wartości tekstowych) — klasyczne wyrażenie `for...return` (FLWOR)
XQuery, iterujące po węzłach dopasowanych przez XPath `//klient`.

### Przepis 4 — xmlstarlet: selekcja wartości przez XPath

```
xmlstarlet sel -t -v "//klient/imie" -n dane.xml
```
**Wynik potwierdzony testem:** `Jan` / `Anna`, każde w osobnym wierszu (`-n`) — najszybszy sposób
wyciągnięcia konkretnych wartości z pliku XML bez pisania żadnego arkusza stylów, jedna linia
polecenia.

### Przepis 5 — xmlstarlet: edycja wartości w miejscu

```
xmlstarlet ed -u "//klient[@id='1']/miasto" -v "Poznan" dane.xml
```
**Wynik potwierdzony testem:** pełny XML na stdout z podmienioną wartością (`<miasto>Poznan</miasto>`
dla klienta o `id="1"`, drugi klient bez zmian) — do zapisu z powrotem do tego samego pliku dodaj
`--inplace` albo przekieruj `> dane-nowe.xml`. Jedna linia polecenia zamiast pisania osobnego
arkusza XSLT dla tak prostej, punktowej zmiany.

### Przepis 6 — xmlstarlet: walidacja dobrze sformułowanego XML

```
xmlstarlet val dane.xml
```
**Wynik potwierdzony testem:** `dane.xml - valid` — szybka bramka „czy ten plik to w ogóle
poprawny XML", zanim przejdziesz do dalszego przetwarzania przez `saxon`/`saxon-query` (które przy
niepoprawnym XML dadzą mniej czytelny błąd parsera niż dedykowana walidacja).

### Przepis 7 — xmlstarlet: formatowanie/upiększanie XML

```
xmlstarlet fo dane.xml
```
**Wynik potwierdzony testem:** XML z poprawnymi wcięciami (2 spacje na poziom zagnieżdżenia) —
przydatne do normalizacji formatowania plików XML od klienta (często dostarczanych jako jeden
długi wiersz bez żadnych wcięć) przed dalszą ręczną inspekcją/edycją.

### Przepis 8 — saxon: wersja i tryb diagnostyczny bez pliku wejściowego

```
saxon
```
**Wynik potwierdzony testem:** `No source file name` / `SaxonJ-HE 12.10 from Saxonica` — samo
uruchomienie bez argumentów ujawnia dokładną wersję silnika (12.10, edycja HE — Home Edition,
darmowa) bez potrzeby specjalnej flagi `--version`.

### Przepis 9 — łańcuch: xmlstarlet do szybkiej edycji, saxon do właściwej transformacji

```
xmlstarlet ed -u "//klient[@id='2']/miasto" -v "Wroclaw" dane.xml > dane-poprawione.xml
saxon -s:dane-poprawione.xml -xsl:styl.xsl
```
**Wynik potwierdzony testem:** `1: Jan (Warszawa)` / `2: Anna (Wroclaw)` — potwierdza, że
wyjście `xmlstarlet ed` (poprawny XML) jest w pełni akceptowalnym wejściem dla `saxon` w kolejnym
kroku potoku — typowy wzorzec: szybka, punktowa poprawka danych przez `xmlstarlet`, właściwa,
pełna transformacja przez `saxon`.

### Przepis 10 — saxon-query: zapytanie z pliku zamiast `-qs`

```
cat > zapytanie.xq <<'EOF'
<wynik>
{
  for $k in //klient
  order by $k/miasto
  return <pozycja id="{$k/@id}">{$k/imie/text()}</pozycja>
}
</wynik>
EOF
saxon-query -s:dane.xml -q:zapytanie.xq
```
**Wynik potwierdzony testem:** `<wynik><pozycja id="2">Anna</pozycja><pozycja id="1">Jan</pozycja>
</wynik>` — poprawnie posortowane wg `miasto` (Kraków przed Warszawą alfabetycznie, stąd Anna
przed Janem) i skonstruowany **nowy dokument XML** wprost w wyniku zapytania (typowe dla XQuery —
wynik może być nowym XML, nie tylko sekwencją wartości tekstowych jak w przepisie 3). Zapytanie w
osobnym pliku `.xq` jest czytelniejsze niż jeden długi ciąg znaków w `-qs` dla zapytań złożonych z
wielu wierszy z konstrukcją XML.

### Przepis 11 — xmlstarlet: walidacja względem schematu XSD (przegląd składni)

```
xmlstarlet val -s schemat.xsd dane.xml
```
Składnia potwierdzona z dokumentacji `xmlstarlet val --help` (flaga `-s`/`--xsd`) — do
uruchomienia z rzeczywistym schematem XSD klienta, gdy sama poprawność XML (przepis 6) nie
wystarcza i trzeba potwierdzić zgodność ze **strukturą** (wymagane elementy, typy danych, kolejność).

### Przepis 12 — porównanie wydajności: xmlstarlet vs saxon dla tej samej selekcji

```
time xmlstarlet sel -t -v "//klient/imie" -n dane.xml
time saxon-query -s:dane.xml -qs:'//klient/imie/string()'
```
**Wynik potwierdzony testem:** `xmlstarlet` — **0,002 s** (natywny plik binarny, brak narzutu
JVM); `saxon-query` — **0,574 s** dla identycznej, trywialnej selekcji — niemal **300× wolniej**,
niemal wyłącznie z powodu narzutu startu JVM (`user 1,148s` — więcej niż `real`, bo JVM
wykorzystuje wiele wątków nawet na starcie), nie samego przetwarzania. Dla **pojedynczych,
prostych** selekcji na małych plikach `xmlstarlet` jest zdecydowanie szybszy w praktyce; przewaga
`saxon`/`saxon-query` ujawnia się przy **złożonych** transformacjach/zapytaniach i **dużych**
dokumentach, gdzie stały narzut startu JVM (rzędu pół sekundy, niezależnie od rozmiaru zadania)
staje się nieistotny względem czasu właściwego przetwarzania.

### Przepis 13 — XSLT 3.0: grupowanie, polski format kwot, wiele plików JSON (sprawdzone 01.10.2026)

Dane: `zam.xml` – dwa zamówienia z pozycjami (`sku`, `ilosc`, `cena`, `kat`). Arkusz:
```xml
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:xs="http://www.w3.org/2001/XMLSchema" exclude-result-prefixes="xs">
  <xsl:output method="html" html-version="5" encoding="UTF-8" indent="yes"/>
  <xsl:decimal-format name="pl" decimal-separator="," grouping-separator=" "/>
  <xsl:template match="/">
    <html lang="pl"><body><h1>Sprzedaż według kategorii</h1><table>
      <xsl:for-each-group select="//poz" group-by="@kat">
        <xsl:sort select="current-grouping-key()"/>
        <xsl:variable name="suma" select="sum(current-group()/(xs:decimal(@ilosc) * xs:decimal(@cena)))"/>
        <tr><td><xsl:value-of select="current-grouping-key()"/></td>
            <td><xsl:value-of select="format-number($suma, '# ##0,00', 'pl')"/> zł</td></tr>
      </xsl:for-each-group>
    </table></body></html>
    <xsl:for-each select="//zamowienie">
      <xsl:result-document href="zamowienia/{translate(@nr,'/','-')}.json" method="json" indent="yes">
        <xsl:sequence select="map{ 'numer': string(@nr), 'klient': string(@klient),
          'razem': sum(poz/(xs:decimal(@ilosc) * xs:decimal(@cena))) }"/>
      </xsl:result-document>
    </xsl:for-each>
  </xsl:template>
</xsl:stylesheet>
```
```bash
saxon -s:zam.xml -xsl:raport.xsl -o:raport.html          # 0,31 s (SaxonJ-HE 12.10)
# <td>biuro</td> <td>3 748,50 zł</td>   <td>dom</td> <td>119,97 zł</td>
ls zamowienia/                                           # ZAM-1-2026.json  ZAM-2-2026.json
cat zamowienia/ZAM-2-2026.json                           # { "klient":"Ewa Nowak", "razem":3743.49, "numer":"ZAM\/2\/2026" }
```
`xsl:for-each-group … group-by` i `current-group()` zastępują ręczne klucze Muencha z XSLT 1.0;
`xsl:decimal-format` z przecinkiem i spacją daje polski zapis kwot w `format-number` (wzorzec pisany
**w tym formacie**: `'# ##0,00'`). `xs:decimal` zamiast `number()` – bez błędów zaokrągleń binarnych
(39.99 × 3 = 119.97 dokładnie). `xsl:result-document` z `method="json"` i mapą XPath 3.1 zapisuje osobny
plik JSON na każde zamówienie (ukośnik w napisie JSON jest zapisany jako `\/` – poprawny JSON). Mapy,
`method="json"` i `html-version="5"` to funkcje XSLT 3.0 dostępne w Saxon-HE (bez licencji PE/EE).

### Przepis 14 — XQuery na JSON: `json-doc`, sortowanie, wynik XML albo czysty tekst

```xquery
(: q.xq :)
declare option saxon:output "method=xml";
declare option saxon:output "indent=yes";
<produkty>{
  for $p in json-doc('produkty.json')?produkty?*
  order by $p?cena descending
  return <produkt sku="{$p?sku}" cena="{$p?cena}">{$p?nazwa}</produkt>
}</produkty>
```
```bash
saxon-query -q:q.xq                     # <produkt sku="K-1" cena="39.99">Kubek</produkt> … Długopis (0,27 s)
saxon-query '!method=text' -qs:'sum(json-doc("/pełna/ścieżka/produkty.json")?produkty?*?cena)'   # 44.49
saxon-query '!omit-xml-declaration=yes' -qs:'count(doc("/pełna/ścieżka/zam.xml")//poz)'           # 4
```
Bez `!method=text` wynik liczbowy dostaje nagłówek `<?xml version="1.0" encoding="UTF-8"?>` przed
wartością – w skryptach zawsze ustaw metodę wyjścia. W `-qs:` ścieżki do plików podawaj bezwzględnie
(względne liczone są od bazowego URI zapytania, nie od katalogu bieżącego). `?*` rozwija tablicę JSON,
`?klucz` czyta pole mapy.

### Przepis 15 — walidacja XSD przed transformacją (xmlstarlet)

```bash
xmlstarlet val -e -s zam.xsd zam.xml           # zam.xml - valid
xmlstarlet val -e -s zam.xsd zly.xml; echo $?  # zly.xml:3.150: Element 'poz', attribute 'ilosc': '-1' is not a
                                               #   valid value of the atomic type 'xs:positiveInteger'. / invalid / 1
```
`-e` wypisuje szczegóły błędu (linia.kolumna, element, atrybut, typ). Walidacja przed transformacją
oszczędza diagnozowania dziwnych wyników arkusza – z błędnych danych XSLT zwykle wygeneruje po cichu
puste albo zerowe wartości. Saxon-HE nie waliduje schematem (`saxon -val:strict …` → `Transformation failed with license problem:
Requested feature (schema-aware XSLT) requires Saxon-EE`) – walidacja zostaje
w xmlstarlet (libxml2).

## 5. Jakość, wydajność, limity, typowe błędy

- **Narzut startu JVM dla saxon/saxon-query** (przepis 12) — dla wsadowego przetwarzania **wielu
  małych** plików XML rozważ jedno wywołanie Saxon obejmujące wszystkie pliki (jeśli logika na to
  pozwala) zamiast osobnego uruchomienia JVM na każdy plik z osobna.
- **xmlstarlet implementuje tylko XPath 1.0**, nie 2.0/3.1 — brakuje m.in. funkcji wyższego rzędu,
  map/tablic, niektórych funkcji daty/czasu dostępnych w saxon. Dla zapytań wymagających tych
  funkcji przejdź na `saxon-query`.
- **`xmlstarlet ed` bez `--inplace` pisze na stdout**, nie modyfikuje oryginału — łatwa pomyłka
  przy pierwszym kontakcie z narzędziem (oczekiwanie edycji w miejscu jak w `sed -i`).
- **Parametry XSLT nieużyte w arkuszu nie powodują błędu** (przepis 2) — cicha akceptacja, nie
  polegaj na błędzie Saxon jako sygnale literówki w nazwie parametru; zawsze sprawdzaj **efekt**
  (czy wynik faktycznie się zmienił po podaniu parametru), nie tylko brak błędu.
- **Wydajność:** wszystkie testowane operacje na małych plikach (2 klientów) — xmlstarlet
  pojedyncze milisekundy, saxon/saxon-query rzędu dziesiątek-set milisekund (głównie narzut startu
  JVM); dla dokumentów rzędu megabajtów różnica względna maleje, oba pozostają praktycznie szybkie.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Łańcuch przetwarzania danych eksportu klienta (XML → CSV)**: `xmlstarlet val` (bramka
  poprawności) → `saxon -xsl:eksport-do-csv.xsl` (transformacja XSLT z `xsl:output method="text"`
  budująca linie CSV) → `qsv validate`/`qsv stats` (skill `qsv`) na wynikowym pliku CSV jako
  dalsza bramka jakości.
- **Generowanie dokumentacji z danych XML**: `saxon -xsl:do-html.xsl -o:raport.html` → `weasyprint
  raport.html raport.pdf` (jeśli potrzebny PDF) — XSLT do zbudowania struktury HTML z danych,
  reszta łańcucha PDF poza zakresem tej paczki.
- **Weryfikacja wyniku bez GUI:** `xmlstarlet val plik_wynikowy.xml` po każdej transformacji
  produkującej XML (nie tekst/HTML) jako potwierdzenie, że wynik jest nadal poprawnym XML;
  `xmlstarlet sel -t -c "/*" plik.xml | head -1` jako szybki podgląd struktury głównego elementu
  bez otwierania pliku w edytorze.

## Checklista

- [ ] Dane wejściowe dobrze sformułowane (`xmlstarlet val -w`) i zgodne ze schematem (`xmlstarlet val -e -s …`).
- [ ] Arkusze XSLT w wersji 3.0 (`version="3.0"`), kwoty jako `xs:decimal`, polski format liczb przez `xsl:decimal-format`.
- [ ] Metoda wyjścia jawnie (`xsl:output method=…`, `!method=text` w `saxon-query`), kodowanie UTF-8.
- [ ] Wyniki sprawdzone: HTML w przeglądarce/`tidy`, JSON przez `jq`, XML przez `xmlstarlet val`.
- [ ] Funkcje wymagające Saxon-PE/EE (walidacja schematem, strumieniowanie, rozszerzenia `saxon:` poza
      opcjami wyjścia) – niedostępne; `-val:strict` kończy się `requires Saxon-EE`.
- [ ] Duże pliki (setki MB): `xmlstarlet sel` (strumieniowo, C) albo podział danych – Saxon-HE wczytuje
      całe drzewo do pamięci JVM.

## Ścieżka nauki

1. Przepisy 1–3 – transformacja, parametry, XQuery z wiersza poleceń.
2. Przepisy 4–7, 11 – xmlstarlet: selekcja, edycja, walidacja, formatowanie.
3. Przepisy 13–15 – XSLT 3.0 w praktyce: grupowanie, kwoty, JSON, walidacja przed transformacją.
4. Przepisy 8–10, 12 – diagnostyka, łańcuchy, zapytania z plików, wydajność.

Zasada: XML przetwarzaj narzędziami XML (XPath, XSLT, XQuery), nigdy wyrażeniami regularnymi –
przestrzenie nazw, encje i atrybuty w różnej kolejności psują każde `sed`/`grep`.

## 7. Licencja

`saxon`/`saxon-query` (Saxon-HE — Home Edition): **licencja Mozilla Public License 2.0** — wolna,
użycie komercyjne bez ograniczeń (edycje PE/EE tej samej firmy są płatne i dają dodatkowe funkcje —
schema-aware processing, XQuery update — nieobjęte tym skillem, testowanym na darmowej edycji HE).
`xmlstarlet`: **licencja MIT** — w pełni wolna, komercyjne użycie bez ograniczeń.
