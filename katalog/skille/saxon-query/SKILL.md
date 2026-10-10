---
name: saxon-query
description: "saxon-query (Saxon-HE 12.10, XQuery 3.1 i XPath 3.1) wykonuje zapytania na plikach XML i JSON z wiersza poleceń: sumy i liczniki z warunkami, group by, order by z polskim porządkiem, budowa nowego XML albo JSON, wiele plików przez collection(), parametry zapytania. Używaj zawsze, gdy pada: policz sumę kwot z e-faktury lub JPK, zestawienie z pliku XML, zapytanie XQuery, wyrażenie XPath 3.1, raport z kilku plików XML, połącz XML z JSON. Proste odczyty XPath 1.0 to xmllint --xpath albo xmlstarlet sel, przekształcenie całego dokumentu arkuszem saxon, walidacja XSD xmllint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0450
  program: saxon-query
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "SaxonJ-HE 12.10"
---

# saxon-query

Klasa `net.sf.saxon.Query` z tego samego pliku JAR co `saxon`. Zapytanie zwraca sekwencję wartości
albo nowy dokument; w skryptach zawsze ustaw metodę wyjścia, bo domyślnie każdy wynik dostaje
deklarację `<?xml …?>`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `saxon-query` → `java -cp …/saxon-he-12.10.jar net.sf.saxon.Query` (JDK 21) |
| wersja | SaxonJ-HE 12.10, XQuery 3.1, XPath 3.1 |
| kody wyjścia | 0 sukces; 2 błąd statyczny, dynamiczny (np. `FOAR0001` dzielenie przez zero) albo brak parametru |
| bez danych | `-s:` jest opcjonalne; pliki czytasz w zapytaniu: `doc()`, `json-doc()`, `collection()` |

Kiedy co innego: transformacja całego dokumentu, wiele plików wynikowych — `saxon`; odczyt jednego
pola XPath 1.0 bez startu JVM — `xmllint --xpath`, `xmlstarlet sel`; JSON bez XML — `jq`.

## Opcje i parametry

| Zapis | Działanie |
|---|---|
| `-s:PLIK.xml` | dokument kontekstowy (`/`, `//` w zapytaniu) |
| `-qs:'ZAPYTANIE'` | zapytanie w wierszu (zawsze w apostrofach — `$` nie trafi do powłoki) |
| `-q:PLIK.xq` | zapytanie z pliku; względne `doc()` liczone od katalogu pliku `.xq` |
| `-o:PLIK` | wynik do pliku |
| `nazwa=wartość`, `?nazwa=wyrażenie`, `+nazwa=plik.xml` | zmienna `declare variable $nazwa external;` |
| `'!method=text'`, `'!method=json'`, `'!indent=yes'`, `'!omit-xml-declaration=yes'` | serializacja wyniku |

## Przepisy

### Sumy kwot z warunkiem i metoda text

```bash przepis
cat > zam.xml <<'EOF'
<zamowienia>
 <zamowienie nr="ZAM/1/2026"><poz ilosc="3" cena="39.99" kat="dom"/><poz ilosc="2" cena="1250.00" kat="biuro"/></zamowienie>
 <zamowienie nr="ZAM/2/2026"><poz ilosc="1" cena="1248.50" kat="biuro"/><poz ilosc="5" cena="0.10" kat="biuro"/></zamowienie>
</zamowienia>
EOF
saxon-query -s:zam.xml -qs:'sum(//poz/(xs:decimal(@ilosc) * xs:decimal(@cena)))'; echo
saxon-query '!method=text' -s:zam.xml -qs:'string-join(for $z in //zamowienie return $z/@nr || ";" || sum($z/poz/(xs:decimal(@ilosc) * xs:decimal(@cena))), "&#10;")'
# oczekiwane: <?xml version="1.0" encoding="UTF-8"?>3868.97
# oczekiwane: ZAM/1/2026;2619.97
# oczekiwane: ZAM/2/2026;1249
```

Bez `'!method=text'` liczba dostaje nagłówek XML — w skrypcie to zepsuta wartość. `xs:decimal`
liczy kwoty dokładnie; `number()` daje wynik binarny.

### Grupowanie, nowy XML i polski format liczb

```bash przepis
printf '<z><poz kat="dom" w="119.97"/><poz kat="biuro" w="2500"/><poz kat="biuro" w="1249"/></z>\n' > p.xml
saxon-query '!indent=yes' '!omit-xml-declaration=yes' -s:p.xml -qs:'<kat>{for $p in //poz group by $k := $p/@kat order by $k return <k nazwa="{$k}" n="{count($p)}"/>}</kat>'
saxon-query '!method=text' -qs:'declare decimal-format pl decimal-separator="," grouping-separator=" "; format-number(1234567.891, "# ##0,00", "pl")'; echo
# oczekiwane: <k nazwa="biuro" n="2"/>
# oczekiwane: <k nazwa="dom" n="1"/>
# oczekiwane: 1 234 567,89
```

`group by` w XQuery 3.1 wiąże `$p` z całą grupą. Format `pl` deklarujesz w prologu zapytania —
bez deklaracji `format-number(…, "pl")` kończy się błędem `decimal-format 'pl' is not defined`.

### Przestrzeń nazw e-faktury

```bash przepis
printf '<Faktura xmlns="http://crd.gov.pl/wzor/2025/06/25/13775/"><Fa><P_15>387.99</P_15><FaWiersz><P_11>100.00</P_11></FaWiersz><FaWiersz><P_11>215.44</P_11></FaWiersz></Fa></Faktura>\n' > fa.xml
saxon-query '!method=text' -s:fa.xml -qs:'sum(//P_11)'; echo " bez przestrzeni"
saxon-query '!method=text' -s:fa.xml -qs:'sum(//*:P_11)'; echo
saxon-query '!method=text' -s:fa.xml -qs:'declare default element namespace "http://crd.gov.pl/wzor/2025/06/25/13775/"; count(//FaWiersz)'; echo
# oczekiwane: 0 bez przestrzeni
# oczekiwane: 315.44
# oczekiwane: 2
```

Wyrażenie bez przestrzeni nazw zwraca 0 bez błędu. Pisz `//*:nazwa` albo deklaruj przestrzeń
w prologu (`declare default element namespace` lub `declare namespace f="…";`).

### JSON, zmienna zewnętrzna i plik zapytania

```bash przepis
echo '{"produkty":[{"sku":"K-1","nazwa":"Kubek","cena":39.99},{"sku":"D-2","nazwa":"Długopis","cena":4.5}]}' > p.json
cat > drogie.xq <<'EOF'
declare variable $prog external;
<drogie>{ for $p in json-doc('p.json')?produkty?*[?cena > xs:decimal($prog)] order by $p?cena descending return <p sku="{$p?sku}">{$p?nazwa}</p> }</drogie>
EOF
saxon-query -q:drogie.xq prog=10 '!omit-xml-declaration=yes'; echo
saxon-query '!method=json' -qs:'map{"suma": sum(json-doc("p.json")?produkty?*?cena)}'; echo
saxon-query -q:drogie.xq 2> b.txt || grep -o 'No value supplied for required parameter' b.txt
# oczekiwane: <drogie><p sku="K-1">Kubek</p></drogie>
# oczekiwane: {"suma":44.49}
# oczekiwane: No value supplied for required parameter
```

`?*` rozwija tablicę JSON, `?klucz` czyta pole mapy. Wynik `'!method=json'` jest gotowy dla `jq`.

### Wiele plików i polskie sortowanie

```bash przepis
mkdir -p we; printf '<z><poz/><poz/></z>' > we/a.xml; printf '<z><poz/></z>' > we/b.xml
saxon-query '!method=text' -qs:'count(collection("we?select=*.xml")//poz)'; echo
saxon-query '!method=text' -qs:'sort(("Łódź","Lublin","Zabrze"))'; echo
saxon-query '!method=text' -qs:'sort(("Łódź","Lublin","Zabrze"), "http://www.w3.org/2013/collation/UCA?lang=pl")'; echo
# oczekiwane: 3
# oczekiwane: Lublin Zabrze Łódź
# oczekiwane: Lublin Łódź Zabrze
```

Domyślne sortowanie idzie po kodach znaków (Ł na końcu). Polski porządek daje kolacja UCA
z `lang=pl` — także w `order by $x collation "http://www.w3.org/2013/collation/UCA?lang=pl"`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `<?xml …?>` przed liczbą | domyślna serializacja XML | `'!method=text'` |
| wynik 0 albo pusty | przestrzeń nazw w danych | `//*:nazwa`, `declare namespace` |
| `$x` znika z zapytania | zapytanie w cudzysłowie, powłoka rozwinęła zmienną | apostrofy wokół `-qs:` |
| `No value supplied for required parameter` | zmienna `external` bez wartości | `nazwa=wartość` albo `:= domyślna` w deklaracji |
| Ł po Z w sortowaniu | sortowanie po kodach znaków | kolacja UCA `lang=pl` |
| wolno w pętli powłoki | start JVM na każde wywołanie | `collection()` i jedno zapytanie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `saxon-query` · danaco-id-0450 · plik `SKILL.md`
