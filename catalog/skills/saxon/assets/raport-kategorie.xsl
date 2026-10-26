<?xml version="1.0" encoding="UTF-8"?>
<!-- skill: saxon · danaco-id: danaco-id-0449 · program: saxon · plik: assets/raport-kategorie.xsl -->
<!-- Raport HTML sum pozycji według @kat (polski zapis kwot) i osobny plik JSON na każde zamówienie. -->
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:xs="http://www.w3.org/2001/XMLSchema" exclude-result-prefixes="xs">
  <xsl:output method="html" html-version="5" encoding="UTF-8" indent="yes"/>
  <xsl:param name="tytul" select="'Sprzedaż według kategorii'"/>
  <xsl:decimal-format name="pl" decimal-separator="," grouping-separator=" "/>
  <xsl:template match="/">
    <html lang="pl"><body><h1><xsl:value-of select="$tytul"/></h1><table>
      <xsl:for-each-group select="//poz" group-by="@kat">
        <xsl:sort select="current-grouping-key()"/>
        <xsl:variable name="suma" select="sum(current-group()/(xs:decimal(@ilosc) * xs:decimal(@cena)))"/>
        <tr><td><xsl:value-of select="current-grouping-key()"/></td><td><xsl:value-of select="format-number($suma, '# ##0,00', 'pl')"/> zł</td></tr>
      </xsl:for-each-group>
    </table></body></html>
    <xsl:for-each select="//zamowienie">
      <xsl:result-document href="zamowienia/{translate(@nr, '/', '-')}.json" method="json" indent="yes">
        <xsl:sequence select="map{ 'numer': string(@nr), 'razem': sum(poz/(xs:decimal(@ilosc) * xs:decimal(@cena))) }"/>
      </xsl:result-document>
    </xsl:for-each>
  </xsl:template>
</xsl:stylesheet>
<!-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. -->
<!-- Skill `saxon` · danaco-id-0449 · plik `assets/raport-kategorie.xsl` -->
