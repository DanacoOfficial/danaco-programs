# Wzorce XSLT i XQuery do typowych zadań Danaco

## XSLT: transformacja XML do HTML (raport czytelny w przeglądarce)

```xml
<?xml version="1.0"?>
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" indent="yes" encoding="UTF-8"/>
  <xsl:template match="/klienci">
    <html>
      <head><meta charset="UTF-8"/><title>Raport klientów</title></head>
      <body>
        <table border="1">
          <tr><th>ID</th><th>Imię</th><th>Miasto</th></tr>
          <xsl:for-each select="klient">
            <tr>
              <td><xsl:value-of select="@id"/></td>
              <td><xsl:value-of select="imie"/></td>
              <td><xsl:value-of select="miasto"/></td>
            </tr>
          </xsl:for-each>
        </table>
      </body>
    </html>
  </xsl:template>
</xsl:stylesheet>
```

Uruchomienie: `saxon -s:dane.xml -xsl:raport.xsl -o:raport.html`. `xsl:output method="html"`
(zamiast `"text"` jak w głównym przykładzie tego skilla) daje poprawnie sformatowany dokument HTML
z automatycznym escapowaniem znaków specjalnych — bezpieczne nawet dla danych zawierających `<`/`>`
w treści.

## XSLT: identity transform + jedna modyfikacja (wzorzec „kopiuj wszystko, zmień tylko to")

```xml
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <!-- kopiuje kazdy element/atrybut bez zmian -->
  <xsl:template match="@*|node()">
    <xsl:copy>
      <xsl:apply-templates select="@*|node()"/>
    </xsl:copy>
  </xsl:template>
  <!-- nadpisuje TYLKO element miasto dla klienta o id=1 -->
  <xsl:template match="klient[@id='1']/miasto">
    <miasto>Poznan</miasto>
  </xsl:template>
</xsl:stylesheet>
```

Klasyczny wzorzec XSLT „identity transform" — kopiuje **cały** dokument bez zmian, poza jawnie
nadpisanymi regułami. Bezpieczniejszy niż budowanie całego dokumentu wyjściowego od zera, gdy
zmiana dotyczy tylko małego fragmentu dużego, złożonego dokumentu — reszta struktury (przestrzenie
nazw, komentarze, instrukcje przetwarzania) przechodzi bez ryzyka przypadkowego pominięcia.

## XQuery: agregacja z grupowaniem (odpowiednik SQL GROUP BY)

```xquery
for $miasto in distinct-values(//klient/miasto)
let $klienci_w_miescie := //klient[miasto = $miasto]
return
  <grupa miasto="{$miasto}" liczba="{count($klienci_w_miescie)}">
    {for $k in $klienci_w_miescie return <imie>{$k/imie/text()}</imie>}
  </grupa>
```

Uruchomienie: `saxon-query -s:dane.xml -q:grupowanie.xq`. Wzorzec `distinct-values` +
`let`-wiązanie odfiltrowanych węzłów to standardowy sposób grupowania w XQuery — brak wprost
słowa kluczowego `GROUP BY` jak w SQL, ale ten sam efekt przez kombinację `for`/`distinct-values`/
predykatu filtrującego.

## xmlstarlet: wsadowa zmiana tego samego pola w wielu plikach

```bash
for plik in katalog_klienta/*.xml; do
  xmlstarlet ed -L -u "//status" -v "przetworzone" "$plik"
done
```

`-L` to skrót `--inplace` w niektórych wersjach `xmlstarlet` (sprawdź `xmlstarlet ed --help` na
konkretnej instalacji — nazwa flagi bywa `-L` albo `--inplace` zależnie od wersji) — modyfikuje
każdy plik w miejscu w pętli powłoki, typowy wzorzec masowej aktualizacji wielu podobnych plików
XML od klienta (np. seria plików eksportu, gdzie trzeba zmienić jedno pole statusu we wszystkich).

## Diagnostyka: dlaczego XPath nie znajduje elementu (przestrzenie nazw)

Najczęstsza przyczyna „pustego wyniku" przy селekcji XPath na realnych plikach XML (w
przeciwieństwie do prostych przykładów w tym skillu, bez przestrzeni nazw) to **domyślna
przestrzeń nazw** w dokumencie źródłowym:

```xml
<klienci xmlns="http://przyklad.danaco.pl/klienci">
  <klient><imie>Jan</imie></klient>
</klienci>
```

Zwykłe `//imie` **nie znajdzie** niczego w takim dokumencie — trzeba albo zarejestrować przestrzeń
nazw (`xmlstarlet sel -N x="http://przyklad.danaco.pl/klienci" -t -v "//x:imie" plik.xml`), albo w
XSLT/XQuery użyć `xmlns:x="..."` w deklaracji arkusza/zapytania i odwoływać się przez prefiks
`x:imie`. **Zawsze sprawdź `xmlstarlet sel -t -c "/*" plik.xml`** (wypisuje główny element wraz z
jego deklaracjami `xmlns`) jako pierwszy krok diagnostyczny, gdy XPath niespodziewanie nie
znajduje elementów, które wizualnie widać w pliku.

## Zestawienie decyzyjne: które narzędzie do którego zadania

| Zadanie | Narzędzie |
|---|---|
| Jedna, punktowa zmiana wartości/atrybutu | `xmlstarlet ed` |
| Wyciągnięcie kilku wartości po XPath | `xmlstarlet sel` |
| Sprawdzenie, czy XML jest poprawny | `xmlstarlet val` |
| Walidacja względem schematu XSD | `xmlstarlet val -s` |
| Pełna transformacja struktury (XML→HTML/CSV/inny XML) | `saxon` (XSLT) |
| Zapytanie z agregacją/sortowaniem/grupowaniem | `saxon-query` (XQuery) |
| Bardzo duży dokument, przetwarzanie strumieniowe | `saxon` (XSLT 3.0 streaming) |
| Masowa, prosta zmiana w wielu plikach jedną pętlą powłoki | `xmlstarlet ed` w pętli `for` |

## Uwaga o kolejności flag saxon-query (potwierdzone przez testy w głównym pliku)

We wszystkich przetestowanych wywołaniach w tym skillu `-s:PLIK` (źródło) poprzedzało
`-qs:`/`-q:` (zapytanie) — kolejność ta odpowiada konwencji Saxon i jest bezpiecznym, sprawdzonym
wzorcem do naśladowania w nowych poleceniach, choć parser Saxon w praktyce akceptuje też inną
kolejność większości flag tego samego wywołania.

## Kody wyjścia jako bramka w skrypcie agenta

Wszystkie trzy narzędzia zwracają kod wyjścia `0` przy sukcesie i niezerowy przy błędzie
(niepoprawny XML, błąd składni XSLT/XQuery, nieznaleziony plik) — wystarczające do prostej bramki
`polecenie && echo OK || echo BLAD` w skrypcie agenta, bez potrzeby parsowania treści komunikatu
błędu dla samej decyzji „czy się udało”.
