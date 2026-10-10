---
name: xmlstarlet
description: "xmlstarlet 1.6.1 (libxml2, XPath 1.0) odczytuje i zmienia XML jednym poleceniem bez startu JVM: sel wyciąga wartości i składa wiersze CSV, ed podmienia, usuwa, wstawia i zmienia nazwy węzłów oraz atrybutów (-L w miejscu, wiele plików naraz), val sprawdza dobrą formę i XSD z wierszem błędu, fo formatuje, el pokazuje strukturę. Używaj zawsze, gdy pada: wyciągnij pole z XML, zmień wartość w pliku XML, dodaj atrybut w wielu plikach, usuń węzeł, pokaż strukturę nieznanego XML, XML na CSV prostą pętlą. Walidacja z --nonet i FA(3) to xmllint, XSLT 3.0 i XQuery 3.1 saxon i saxon-query."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0473
  program: xmlstarlet
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.6.1"
---

# xmlstarlet

Narzędzie do punktowej pracy na XML w skryptach powłoki: start w milisekundach (saxon potrzebuje
JVM), jedno polecenie zamiast arkusza XSLT. Zna tylko XPath 1.0 i XSLT 1.0.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `xmlstarlet` → nakładka na `/danaco-nexus/danaco-programs/dokumenty/xmlstarlet/program/usr/bin/xmlstarlet` |
| wersja | 1.6.1, libxml2 2.15 (linked 21502), libxslt 1.1.43 |
| kody wyjścia | `sel`: 0 coś znaleziono, 1 pusty wynik; `val`: 0 poprawny, 1 niepoprawny, 2 brak schematu |
| podpolecenia | `sel`, `ed`, `val`, `fo`, `el`, `tr`, `c14n`, `esc`, `unesc`, `ls`, `pyx`, `p2x` (`xmlstarlet <pp> --help`) |

Kiedy co innego: walidacja z `--nonet`, katalogiem XML i e-fakturą FA(3), XPath przy kodzie 11 —
`xmllint`; sumy z warunkami, group by, XPath 3.1 — `saxon-query`; przebudowa dokumentu — `saxon`.

## Najważniejsze opcje

| Polecenie | Działanie |
|---|---|
| `sel -t -v XP -n` | wartość tekstowa, `-n` nowy wiersz; `-c XP` kopia węzła ze znacznikami |
| `sel -t -m XP -v A -o ';' -v B -n` | pętla po węzłach i składanie wierszy; `-T` wynik tekstowy |
| `-N p=URI` (przed `-t`) | prefiks przestrzeni nazw; domyślna przestrzeń dokumentu ma prefiks `_` |
| `ed -u XP -v W` | podmiana wartości; `-d XP` usunięcie; `-r XP -v nowa` zmiana nazwy |
| `ed -i/-a/-s XP -t elem/attr/text -n NAZWA -v W` | wstawienie przed, po, jako dziecko |
| `ed -L` | zapis w miejscu (bez `-L` wynik idzie na stdout) |
| `val -e -s X.xsd` / `-r X.rng` / `-d X.dtd` / `-w` | walidacja ze szczegółami błędu / dobra forma |
| `fo`, `el -u`, `esc` | formatowanie, unikalne ścieżki elementów, encje znaków |

## Przepisy

### Odczyt pól i wiersze CSV

```bash przepis
cat > zam.xml <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<zamowienia><zamowienie nr="ZAM/1/2026"><poz sku="A" cena="39.99"/><poz sku="B" cena="1250.00"/></zamowienie>
<zamowienie nr="ZAM/2/2026"><poz sku="C" cena="1248.50"/></zamowienie></zamowienia>
EOF
xmlstarlet sel -t -m '//zamowienie' -v '@nr' -o ';' -v 'count(poz)' -n zam.xml
xmlstarlet sel -T -t -m '//poz' -v 'concat(@sku, ",", @cena)' -n zam.xml | head -1
xmlstarlet el -u zam.xml | tail -1
xmlstarlet sel -t -v '//brak' zam.xml || echo kod=$?
# oczekiwane: ZAM/1/2026;2
# oczekiwane: ZAM/2/2026;1
# oczekiwane: A,39.99
# oczekiwane: zamowienia/zamowienie/poz
# oczekiwane: kod=1
```

`el -u` to pierwszy krok przy nieznanym pliku: pokazuje wszystkie ścieżki elementów. Pusty wynik
`sel` daje kod 1 — w skrypcie z `set -e` dopisz `|| true`, gdy brak pola jest dopuszczalny.

### Przestrzeń nazw e-faktury

```bash przepis
printf '<Faktura xmlns="http://crd.gov.pl/wzor/2025/06/25/13775/"><Fa><P_15>387.99</P_15><FaWiersz><P_11>100.00</P_11></FaWiersz><FaWiersz><P_11>215.44</P_11></FaWiersz></Fa></Faktura>\n' > fa.xml
xmlstarlet sel -t -v '//P_15' fa.xml || echo "kod=$? bez prefiksu"
xmlstarlet sel -t -v '//_:P_15' -n fa.xml
xmlstarlet sel -N f=http://crd.gov.pl/wzor/2025/06/25/13775/ -t -v 'sum(//f:P_11)' -n fa.xml
# oczekiwane: kod=1 bez prefiksu
# oczekiwane: 387.99
# oczekiwane: 315.44
```

Domyślna przestrzeń dokumentu jest dostępna pod prefiksem `_`; w skryptach czytelniej zadeklarować
własny prefiks `-N f=URI` (opcja stoi przed `-t`).

### Edycja: podmiana, usunięcie, wstawienie, wiele plików w miejscu

```bash przepis
printf '<?xml version="1.0" encoding="UTF-8"?>\n<z><poz sku="A">Łódź</poz><poz sku="D">x</poz></z>\n' > z.xml
xmlstarlet ed -u '//poz[@sku="A"]' -v 'Kraków' -d '//poz[@sku="D"]' -i '/z' -t attr -n status -v nowe -s '/z' -t elem -n uwagi -v pilne z.xml > z2.xml
xmlstarlet sel -t -v '/z/@status' -n -v 'count(//poz)' -n -v '//poz' -n -v '//uwagi' -n z2.xml
cp z.xml k1.xml; cp z.xml k2.xml
xmlstarlet ed -L -u '//poz[@sku="D"]' -v 'y' k1.xml k2.xml
xmlstarlet sel -t -v '//poz[@sku="D"]' -n k2.xml
# oczekiwane: nowe
# oczekiwane: 1
# oczekiwane: Kraków
# oczekiwane: pilne
# oczekiwane: y
```

Operacje `ed` w jednym wywołaniu wykonują się po kolei. `-L` zapisuje każdy podany plik w miejscu
i formatuje go od nowa (deklaracja XML, wcięcia) — porównuj zmiany `xmllint --c14n`, nie `diff`.

### Walidacja XSD ze szczegółami i polskie znaki

```bash przepis
printf '<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"><xs:element name="poz"><xs:complexType><xs:attribute name="ilosc" type="xs:positiveInteger"/></xs:complexType></xs:element></xs:schema>\n' > s.xsd
echo '<poz ilosc="3"/>' > ok.xml; echo '<poz ilosc="-1"/>' > zle.xml
xmlstarlet val -e -s s.xsd ok.xml
xmlstarlet val -e -s s.xsd zle.xml 2>&1 || echo kod=$?
echo '<a><b>Łódź</b></a>' | xmlstarlet fo | grep '<b>'
printf '<?xml version="1.0" encoding="UTF-8"?><a><b>Łódź</b></a>' | xmlstarlet fo | grep '<b>'
# oczekiwane: ok.xml - valid
# oczekiwane: zle.xml:1.16: Element 'poz', attribute 'ilosc': '-1' is not a valid value
# oczekiwane: kod=1
# oczekiwane: <b>&#x141;&#xF3;d&#x17A;</b>
# oczekiwane: <b>Łódź</b>
```

Dokument bez deklaracji `encoding="UTF-8"` wychodzi z `fo` i `ed` z polskimi literami jako encjami
`&#x…;` — dopisz deklarację do wejścia albo sformatuj `xmllint --format --encode UTF-8`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty wynik, kod 1 | element w przestrzeni nazw | `-N f=URI` albo prefiks `_` |
| plik bez zmian po `ed` | wynik poszedł na stdout | `-L` albo przekierowanie do nowego pliku |
| `Ł` zamienione na `&#x141;` | brak deklaracji kodowania w wejściu | `<?xml version="1.0" encoding="UTF-8"?>` |
| `Unregistered function: string-join`, kod 4 | tylko XPath 1.0 | `saxon-query` |
| `Bad namespace option`, kod 2 | `-N` po `-t` | `sel -N p=URI -t …` |
| podmiana wartości ze znakami `<` `&` | `-v` traktuje wartość jako tekst, encje dodaje sam | nie wstawiaj znaczników przez `-v`; użyj `-s … -t elem` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xmlstarlet` · danaco-id-0473 · plik `SKILL.md`
