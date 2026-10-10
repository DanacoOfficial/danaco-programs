---
name: saxon
description: "saxon (Saxon-HE 12.10, JDK 21) wykonuje przekształcenia XSLT 3.0 z XPath 3.1: XML na HTML, tekst, CSV, JSON albo inny XML, grupowanie for-each-group, polski zapis kwot przez xsl:decimal-format, wiele plików wynikowych z xsl:result-document, kopiowanie z jedną zmianą przez xsl:mode shallow-copy, cały katalog plików jednym uruchomieniem JVM. Używaj zawsze, gdy pada: przekształć XML arkuszem XSLT, raport HTML z danych XML, eksport XML do CSV lub JSON, popraw jedno pole w wielu dokumentach zachowując resztę. Zapytania XQuery to saxon-query, punktowa edycja i odczyt pola xmlstarlet, walidacja XSD xmllint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0449
  program: saxon
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "SaxonJ-HE 12.10"
---

# saxon

XSLT 3.0 w pełnym standardzie W3C. Każde uruchomienie to start JVM (od 0,3 s do kilku sekund przy
obciążonym serwerze), więc wiele plików przetwarzaj jednym wywołaniem z katalogami w `-s:` i `-o:`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `saxon` → `java -jar …/dokumenty/saxon-he/program/saxon-he-12.10.jar` (JDK 21, `DANACO_JAVA_HOME` zmienia JDK) |
| wersja | SaxonJ-HE 12.10 (`saxon` bez argumentów wypisuje wersję) |
| kody wyjścia | 0 sukces; 2 błąd (zły XML, błąd arkusza, brak pliku, zła składnia opcji) |
| ograniczenie HE | brak walidacji schematem: `-val:strict` → `requires Saxon-EE` |

Kiedy co innego: XQuery i pojedyncze wyrażenie XPath 3.1 — `saxon-query`; odczyt lub zmiana jednego
pola, wstawienie atrybutu — `xmlstarlet`; walidacja XSD, e-faktura FA(3) — `xmllint`.

## Składnia opcji

Opcje mają postać `-nazwa:wartość` (dwukropek, bez spacji); parametry arkusza to `nazwa=wartość`
na końcu wiersza.

| Opcja | Działanie |
|---|---|
| `-s:PLIK` albo `-s:KATALOG` | dane wejściowe (katalog wymaga katalogu w `-o:`) |
| `-xsl:PLIK.xsl` | arkusz stylów |
| `-o:PLIK` albo `-o:KATALOG` | wynik; bez `-o:` na stdout; katalog wyjściowy musi istnieć |
| `-it[:szablon]` | start od nazwanego szablonu zamiast dokumentu |
| `-t` | wersja, czasy kompilacji i wykonania na stderr |
| `nazwa=wartość` | parametr dla `<xsl:param name="nazwa"/>` |

## Przepisy

### Raport HTML z grupowaniem, parametrem i plikami JSON

```bash przepis
cat > zam.xml <<'EOF'
<zamowienia>
 <zamowienie nr="ZAM/1/2026"><poz ilosc="3" cena="39.99" kat="dom"/><poz ilosc="2" cena="1250.00" kat="biuro"/></zamowienie>
 <zamowienie nr="ZAM/2/2026"><poz ilosc="1" cena="1248.50" kat="biuro"/><poz ilosc="5" cena="0.10" kat="biuro"/></zamowienie>
</zamowienia>
EOF
saxon -s:zam.xml -xsl:$SKILL_DIR/assets/raport-kategorie.xsl -o:raport.html tytul='Raport Q3'
grep -E '<h1>|zł' raport.html | tr -d ' ' ; ls zamowienia; cat zamowienia/ZAM-2-2026.json
# oczekiwane: <h1>RaportQ3</h1>
# oczekiwane: <td>3749,00zł</td>
# oczekiwane: <td>119,97zł</td>
# oczekiwane: ZAM-1-2026.json
# oczekiwane: "razem":1249
```

`for-each-group … group-by` z `current-group()` zastępuje klucze Muencha z XSLT 1.0.
`xs:decimal` zamiast `number()` liczy kwoty bez błędów binarnych (3 × 39.99 = 119.97 dokładnie).
`xsl:decimal-format` z przecinkiem i spacją daje polski zapis; wzorzec `format-number` piszesz już
w tym formacie (`'# ##0,00'`). Ścieżki `xsl:result-document` liczą się względem pliku z `-o:`.
Arkusz jest w `assets/raport-kategorie.xsl`; skopiuj go do projektu i dostosuj nazwy elementów.

### Cały katalog: kopiowanie z jedną zmianą

```bash przepis
mkdir -p we wy
printf '<c><poz cena="39.99"/><poz cena="1250.00"/></c>\n' > we/a.xml; cp we/a.xml we/b.xml
cat > brutto.xsl <<'EOF'
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:mode on-no-match="shallow-copy"/>
  <xsl:template match="poz/@cena"><xsl:attribute name="cena" select="format-number(xs:decimal(.) * 1.23, '0.00')" xmlns:xs="http://www.w3.org/2001/XMLSchema"/></xsl:template>
</xsl:stylesheet>
EOF
saxon -s:we -xsl:brutto.xsl -o:wy
ls wy; grep -o 'cena="[^"]*"' wy/b.xml
# oczekiwane: a.xml
# oczekiwane: cena="49.19"
# oczekiwane: cena="1537.50"
```

`xsl:mode on-no-match="shallow-copy"` kopiuje wszystko bez zmian poza dopasowanymi regułami —
bezpieczniejsze niż budowa dokumentu od zera. Jedno uruchomienie JVM obsługuje cały katalog.
Bez `mkdir wy` Saxon kończy się błędem `Input is a directory, but output is not`.

### Błędy i ograniczenia edycji HE

```bash przepis
printf '<a><b></a>\n' > zly.xml
printf '<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform"/>\n' > pusty.xsl
saxon -s:zly.xml -xsl:pusty.xsl 2> b1.txt || echo kod=$?
grep -o 'SXXP0003' b1.txt
saxon -s:pusty.xsl -xsl:pusty.xsl -val:strict 2> b2.txt || grep -o 'requires Saxon-EE' b2.txt
saxon -s:pusty.xsl -xsl:pusty.xsl -o wynik.html 2> b3.txt || grep -o 'option -o requires a value' b3.txt
# oczekiwane: kod=2
# oczekiwane: SXXP0003
# oczekiwane: requires Saxon-EE
# oczekiwane: option -o requires a value
```

Źle sformowany XML daje kod 2 i błąd parsera `SXXP0003` z wierszem i kolumną. Walidację schematem
rób przed transformacją w `xmllint` albo `xmlstarlet val` — z błędnych danych arkusz po cichu
wygeneruje puste albo zerowe wartości.

### Eksport do CSV metodą text

```bash przepis
printf '<k><klient id="1"><imie>Łukasz</imie><miasto>Łódź</miasto></klient><klient id="2"><imie>Ewa</imie><miasto>Gdańsk, Oliwa</miasto></klient></k>\n' > k.xml
cat > csv.xsl <<'EOF'
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="text" encoding="UTF-8"/>
  <xsl:template match="/">
    <xsl:text>id,imie,miasto&#10;</xsl:text>
    <xsl:for-each select="//klient">
      <xsl:value-of select="@id, imie, '&quot;' || replace(miasto, '&quot;', '&quot;&quot;') || '&quot;'" separator=","/>
      <xsl:text>&#10;</xsl:text>
    </xsl:for-each>
  </xsl:template>
</xsl:stylesheet>
EOF
saxon -s:k.xml -xsl:csv.xsl -o:k.csv; cat k.csv
# oczekiwane: 1,Łukasz,"Łódź"
# oczekiwane: 2,Ewa,"Gdańsk, Oliwa"
```

Pola tekstowe z przecinkiem zawsze w cudzysłowie z podwojonym `"` w środku; `separator=","`
w `xsl:value-of` łączy sekwencję bez pętli.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Command line option -o requires a value` | spacja zamiast dwukropka | `-o:plik` |
| pusty wynik dopasowania | domyślna przestrzeń nazw w danych | `xpath-default-namespace="URI"` w `xsl:stylesheet` albo prefiks |
| literówka w parametrze nie daje błędu | nieużyty parametr jest ignorowany | sprawdzaj efekt w wyniku |
| `requires Saxon-EE` | walidacja schematem, strumieniowanie, rozszerzenia EE | xmllint, xmlstarlet, podział danych |
| wolno przy wielu plikach | start JVM na każdy plik | katalog w `-s:` i `-o:` |
| brak pamięci przy setkach MB | HE wczytuje całe drzewo | `xmlstarlet sel` albo podział pliku |

## Pliki paczki

- `assets/raport-kategorie.xsl` — arkusz raportu HTML z grupowaniem, polskim formatem kwot i plikami JSON; użyj jako punktu wyjścia raportu z danych XML.
- `references/wzorce-xslt.md` — sięgnij przy pisaniu własnego arkusza: przestrzenie nazw, raport HTML z tabelą, nazwane szablony i parametry, funkcje XSLT 3.0 dostępne w HE.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `saxon` · danaco-id-0449 · plik `SKILL.md`
