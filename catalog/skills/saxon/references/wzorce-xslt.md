---
skill: saxon
danaco-id: danaco-id-0449
program: saxon
plik: references/wzorce-xslt.md
temat: "Wzorce arkuszy XSLT 3.0: przestrzenie nazw, raport HTML, szablony nazwane, parametry typowane"
---

# Wzorce arkuszy XSLT 3.0

Kiedy czytać ten plik: piszesz własny arkusz dla saxon i potrzebujesz sprawdzonego wzorca dla danych
z przestrzenią nazw (KSeF, JPK), raportu HTML, startu bez dokumentu albo parametru liczbowego.
Wszystkie wzorce uruchomiono na SaxonJ-HE 12.10 (10.10.2026).

## Dane z domyślną przestrzenią nazw

```xml
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xpath-default-namespace="http://crd.gov.pl/wzor/2025/06/25/13775/">
  <xsl:output method="text"/>
  <xsl:param name="prog" select="0"/>
  <xsl:template match="/">Suma: <xsl:value-of select="sum(//FaWiersz/P_11[. &gt; $prog])"/></xsl:template>
</xsl:stylesheet>
```

`xpath-default-namespace` sprawia, że `//FaWiersz` trafia w elementy e-faktury FA(3) bez prefiksów.
Bez niego wyrażenie nie znajduje niczego i arkusz po cichu zwraca 0. Gdy dokument miesza kilka
przestrzeni, zadeklaruj prefiksy (`xmlns:f="…"`) i pisz `f:FaWiersz`.

## Parametry: tekstowe i typowane

| Zapis w wierszu poleceń | Wartość w arkuszu |
|---|---|
| `prog=150` | `xs:untypedAtomic` „150” — porównanie z liczbą zadziała, ale sortowanie i arytmetyka mogą być tekstowe |
| `?prog=xs:decimal(150)` | wyrażenie XPath, wartość typowana `xs:decimal` |
| `+dane=plik.xml` | dokument jako parametr (drugie źródło danych) |

Parametr zadeklaruj z wartością domyślną (`select="0"`), żeby arkusz działał także bez niego.

## Start bez dokumentu wejściowego

```xml
<xsl:template name="xsl:initial-template">…</xsl:template>
<xsl:template name="naglowek">…</xsl:template>
```

`saxon -xsl:a.xsl -it` uruchamia `xsl:initial-template`, `saxon -xsl:a.xsl -it:naglowek` szablon
o podanej nazwie. Tak budujesz raport z kilku plików czytanych funkcją `doc()` albo z JSON
(`json-doc('dane.json')`), gdy nie ma jednego dokumentu głównego.

## Raport HTML z tabelą

```xml
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" html-version="5" encoding="UTF-8" indent="yes"/>
  <xsl:template match="/klienci">
    <html lang="pl"><head><meta charset="UTF-8"/><title>Klienci</title></head><body>
      <table><tr><th>ID</th><th>Imię</th><th>Miasto</th></tr>
        <xsl:for-each select="klient">
          <xsl:sort select="miasto" lang="pl"/>
          <tr><td>{@id}</td><td>{imie}</td><td>{miasto}</td></tr>
        </xsl:for-each>
      </table></body></html>
  </xsl:template>
</xsl:stylesheet>
```

Wartości w nawiasach klamrowych działają tylko z `expand-text="yes"` na `xsl:stylesheet`; bez tego
pisz `<xsl:value-of select="imie"/>`. `method="html"` sam zamienia `<` i `&` z danych na encje.
`xsl:sort … lang="pl"` sortuje według polskiego alfabetu (Ł po L), a nie według kodów znaków.

## Funkcje XSLT 3.0 dostępne w edycji HE

| Funkcja | Przykład |
|---|---|
| mapy i tablice XPath 3.1 | `map{'a': 1}`, `array{1, 2}`, `?klucz` |
| JSON na wejściu i wyjściu | `json-doc()`, `parse-json()`, `xsl:output method="json"` |
| grupowanie | `xsl:for-each-group group-by / group-adjacent / group-starting-with` |
| wiele plików wynikowych | `xsl:result-document href="…"` |
| wyrażenia regularne | `matches()`, `replace()`, `tokenize()`, `xsl:analyze-string` |
| kopiowanie domyślne | `xsl:mode on-no-match="shallow-copy"` |

Niedostępne w HE: walidacja schematem (`-val`, `xsl:import-schema`), strumieniowanie
(`xsl:mode streamable="yes"` daje ostrzeżenie `SXST0068 Request for streaming ignored` i całe drzewo w pamięci), rozszerzenia `saxon:` spoza opcji
wyjścia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `saxon` · danaco-id-0449 · plik `references/wzorce-xslt.md`
