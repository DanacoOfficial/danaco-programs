---
name: xmllint
description: "xmllint (libxml2 2.15.2) sprawdza dobrą formę XML, waliduje wobec XSD, RelaxNG, DTD i Schematron z błędem wskazującym wiersz, wyciąga wartości zapytaniem XPath 1.0, formatuje zbity XML, kanonizuje C14N do porównań, składa XInclude i zmienia kodowanie. Używaj zawsze, gdy trzeba sprawdzić XML przed wysyłką (e-faktura KSeF FA(3), JPK, eksport z ERP, feed), odczytać pole z XML bez pisania parsera, upiększyć XML albo porównać dwa pliki niezależnie od formatowania. Edycja pól XML to xmlstarlet, XSLT i XPath 3.1 to saxon i saxon-query."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0472
  program: xmllint
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "libxml2 2.15.2"
---

# xmllint

Najszybsza kontrola jakości dla XML: dobra forma, zgodność ze schematem i odczyt pól w jednym
programie bez Javy. Wynik czytaj z kodu wyjścia, nie z braku tekstu na wyjściu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `xmllint` → nakładka na `/danaco-nexus/danaco-programs/dokumenty/xmllint/program/usr/bin/xmllint` |
| wersja | libxml 21502 (2.15.2), moduły: C14N, Catalog, XPath, XInclude, RelaxNG, Schemas, Schematron |
| polecenie pakietu | `xmlcatalog` — tworzenie i odpytywanie katalogów XML (alias tej paczki) |
| kody wyjścia | 0 zgodny; 3 niezgodny ze schematem; 4 źle sformowany albo brak pliku; 5 schemat się nie kompiluje; 11 pusty wynik `--xpath` |

Kiedy co innego: zmiana wartości, dodanie lub usunięcie węzła — `xmlstarlet`; XSLT 3.0, XPath 3.1,
sumy z warunkami, grupowanie — `saxon`, `saxon-query`; JSON — `jq`; YAML — `yq`.

## Opcje używane najczęściej

| Opcja | Działanie |
|---|---|
| `--noout` | sama kontrola, bez wypisania drzewa |
| `--schema X.xsd`, `--relaxng X.rng`, `--valid`, `--dtdvalid X.dtd`, `--schematron X.sch` | walidacja |
| `--nonet` | zakaz pobierania DTD i schematów z sieci — dodawaj zawsze |
| `--xpath WYR`, `--xpath0 WYR` | zapytanie XPath 1.0 (wyniki rozdzielone `\n` albo NUL) |
| `--shell` | powłoka DOM sterowana ze stdin; `setns p=URI` rejestruje przestrzeń nazw |
| `--format`, `--c14n`, `--exc-c14n` | formatowanie, postać kanoniczna |
| `--xinclude`, `--encode UTF-8` | składanie fragmentów, zmiana kodowania |
| `--huge`, `--stream` | bardzo duże pliki |

## Przepisy

### Walidacja XSD: zgodny, niezgodny, źle sformowany

```bash przepis
cat > s.xsd <<'EOF'
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema" targetNamespace="urn:f" xmlns="urn:f" elementFormDefault="qualified"><xs:element name="Faktura"><xs:complexType><xs:sequence>
<xs:element name="NIP"><xs:simpleType><xs:restriction base="xs:string"><xs:pattern value="[0-9]{10}"/></xs:restriction></xs:simpleType></xs:element>
<xs:element name="Kwota" type="xs:decimal"/></xs:sequence></xs:complexType></xs:element></xs:schema>
EOF
printf '<Faktura xmlns="urn:f"><NIP>5261040828</NIP><Kwota>387.99</Kwota></Faktura>\n' > ok.xml
printf '<Faktura xmlns="urn:f"><NIP>ABC</NIP><Kwota>x</Kwota></Faktura>\n' > zla.xml
printf '<a><b></a>\n' > zepsuty.xml
xmllint --noout --nonet --schema s.xsd ok.xml && echo kod=0
xmllint --noout --nonet --schema s.xsd zla.xml 2> bledy.txt || echo kod=$?
head -1 bledy.txt
xmllint --noout zepsuty.xml 2>/dev/null || echo kod=$?
# oczekiwane: ok.xml validates
# oczekiwane: [facet 'pattern'] The value 'ABC' is not accepted
# oczekiwane: kod=3
# oczekiwane: kod=4
```

Komunikat podaje plik, wiersz, element w zapisie `{URI}nazwa` i regułę, która zawiodła — przekaż go
użytkownikowi bez przeróbek.

### XPath przy przestrzeni nazw

```bash przepis
printf '<Faktura xmlns="urn:f"><Poz>1</Poz><Poz>2</Poz><Nr>FV/1/2026</Nr></Faktura>\n' > f.xml
xmllint --xpath '//Nr' f.xml 2>&1 || echo kod=$?
xmllint --xpath 'string(//*[local-name()="Nr"])' f.xml; echo
xmllint --xpath 'count(//*[local-name()="Poz"])' f.xml; echo
printf 'setns f=urn:f\ncat //f:Nr/text()\nbye\n' | xmllint --shell f.xml | grep FV
# oczekiwane: XPath set is empty
# oczekiwane: kod=11
# oczekiwane: FV/1/2026
# oczekiwane: 2
```

Wyrażenie bez prefiksu nie trafia w element z przestrzenią nazw (KSeF, JPK, SOAP mają ją zawsze).
Obejście: `local-name()`; przy wielu polach jedna sesja `--shell` z `setns`.

### E-faktura KSeF FA(3) oficjalnym schematem offline

```bash przepis
printf '<Faktura xmlns="http://crd.gov.pl/wzor/2025/06/25/13775/"><Naglowek/></Faktura>\n' > fa.xml
sh $SKILL_DIR/scripts/waliduj-fa3.sh fa.xml 2>&1 || echo kod=$?
# oczekiwane: Expected is ( {http://crd.gov.pl/wzor/2025/06/25/13775/}KodFormularza )
# oczekiwane: fails to validate
# oczekiwane: kod=3
```

Schematy MF leżą w środowisku `api-pl` i importują się adresami `http://crd.gov.pl/…`. Bez katalogu
XML walidacja z `--nonet` kończy się `WXS schema … failed to compile` (kod 5). Skrypt kopiuje schematy
do katalogu tymczasowego i ustawia `XML_CATALOG_FILES` na `assets/katalog-ksef-fa3.xml`. Zgodność ze
schematem nie obejmuje reguł biznesowych KSeF (sumy, stawki) — pełną kontrolę daje `ksef-narzedzia`.

### Formatowanie, C14N i kodowanie

```bash przepis
printf '<a  y="2" x="1"><b>Łódź</b></a>' > a.xml
printf '<?xml version="1.0"?>\n<a x="1" y="2">\n<b>Łódź</b></a>' > b.xml
xmllint --format a.xml | sed -n 3p
xmllint --format --encode UTF-8 a.xml | sed -n 3p
[ "$(xmllint --c14n a.xml | tr -d '\n')" = "$(xmllint --c14n b.xml | tr -d '\n')" ] && echo ta-sama-tresc
printf '<?xml version="1.0" encoding="ISO-8859-2"?>\n<t>\xa3\xf3d\xbc</t>\n' > iso.xml
xmllint --encode UTF-8 iso.xml | tail -1
# oczekiwane: <b>&#x141;&#xF3;d&#x17A;</b>
# oczekiwane: <b>Łódź</b>
# oczekiwane: ta-sama-tresc
# oczekiwane: <t>Łódź</t>
```

Plik bez deklaracji kodowania wychodzi z `--format` z polskimi literami jako encjami `&#x…;` —
dodaj `--encode UTF-8`. C14N ujednolica kolejność atrybutów i zapis znaczników, ale zachowuje białe znaki między elementami —
dlatego porównanie usuwa znaki nowego wiersza. Do pytania „czy treść się zmieniła” porównuj postać
kanoniczną, nigdy surowe bajty.

### Bezpieczeństwo: encje zewnętrzne (XXE)

```bash przepis
printf 'tajne\n' > sekret.txt
printf '<!DOCTYPE a [<!ENTITY x SYSTEM "sekret.txt">]><a>&x;</a>\n' > xxe.xml
xmllint xxe.xml | tail -1
xmllint --noent xxe.xml | grep -c tajne
# oczekiwane: <a>&x;</a>
# oczekiwane: 1
```

Domyślnie encja zostaje nierozwinięta. `--noent` wczytuje plik wskazany przez dokument — nigdy nie
używaj go dla XML z zewnątrz.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `XPath set is empty`, kod 11 | element w przestrzeni nazw | `local-name()` albo `--shell` + `setns` |
| polecenie wisi | DOCTYPE lub import schematu z adresem sieciowym | `--nonet`, schematy lokalnie, katalog XML |
| `failed to compile`, kod 5 | import schematu nie rozwiązany offline | katalog XML (`XML_CATALOG_FILES`) |
| wypisana cała pomoc | literówka w nazwie opcji (`--nscleanup`) | sprawdź `xmllint --help` |
| `--nsclean` nie usuwa nieużywanej deklaracji | usuwa tylko zdublowane deklaracje | `xmlstarlet` albo XSLT |
| potrzebne `matches()`, `for`, `let` | xmllint ma tylko XPath 1.0 | `saxon-query` |

## Pliki paczki

- `scripts/waliduj-fa3.sh` — walidacja e-faktury FA(3) oficjalnym schematem offline; użyj przy każdej kontroli faktury KSeF przed wysyłką.
- `assets/katalog-ksef-fa3.xml` — wzór katalogu XML kierującego adresy `crd.gov.pl` na pliki lokalne; użyj, gdy schematy MF są w innym katalogu niż w skrypcie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xmllint` · danaco-id-0472 · plik `SKILL.md`
