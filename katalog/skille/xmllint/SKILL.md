---
name: xmllint
description: "xmllint (libxml2) — walidacja XML wobec schematów XSD/RelaxNG/DTD, zapytania XPath, kanonizacja C14N, formatowanie, XInclude i konwersja kodowania z wiersza poleceń, bez żadnego środowiska graficznego ani sieci. Sięgaj po ten skill, gdy trzeba sprawdzić, czy plik XML jest poprawny wobec schematu (np. przed wysyłką do systemu klienta, faktury ustrukturyzowanej w duchu KSeF/FA(3), pliku JPK, eksportu z ERP/CMS), wyciągnąć konkretne pole z dokumentu XML bez pisania parsera, upiększyć/przeformatować surowy XML, porównać dwa dokumenty niezależnie od formatowania (C14N) albo naprawić problem z kodowaniem znaków (w tym polskich diakrytyków) w pliku XML."
license: libxml2/xmllint — licencja MIT — bez ograniczeń użycia komercyjnego. Brak modeli AI, brak zależności sieciowych przy typowej pracy.
---

# xmllint — kontrola i przetwarzanie plików XML

## 1. Do czego służy i kiedy sięgać

`xmllint` to wiersz poleceń biblioteki **libxml2** — tej samej, z której korzysta większość
parserów XML w Linuksie (PHP, Python `lxml`, wiele bibliotek C/C++). Nie jest to samodzielny,
nowy silnik — to bezpośredni dostęp do sprawdzonej, szybkiej implementacji referencyjnej XML 1.0,
Namespaces in XML, XML Schema (XSD), RelaxNG, XPath 1.0, XInclude i C14N, bez pisania linii kodu.

**Mocne strony:**
- **Walidacja wobec trzech języków schematów** — XSD (`--schema`), RelaxNG (`--relaxng`), DTD
  (`--valid`/`--dtdvalid`) i dodatkowo Schematron (`--schematron`) — jeden program do wszystkich
  formatów walidacji spotykanych w praktyce (faktury ustrukturyzowane, JPK, konfiguracje, feedy).
- **Precyzyjne komunikaty błędów z numerem linii** — `element:LINIA: Schemas validity error: …` —
  agent może sparsować to bezpośrednio i wskazać użytkownikowi dokładne miejsce problemu.
- **XPath bez pisania parsera** (`--xpath`) — wyciąganie pojedynczych wartości z dokumentu jedną
  linią poleceń, szybsze niż uruchamianie Pythona do jednorazowego odczytu jednego pola.
- **C14N (kanonizacja)** — dwa dokumenty XML różniące się tylko formatowaniem/kolejnością atrybutów
  dają identyczny wynik `--c14n` — podstawa porównywania „czy treść się zmieniła” niezależnie od
  tego, który program XML wyeksportował plik.
- **Brak zależności sieciowych w typowej pracy** — cały plik i schemat lokalnie, żadnego wywołania
  poza system plików (o ile nie zadziała DTD/schemat z zewnętrznym URI — patrz pułapki w sekcji 5).
- **Natychmiastowe działanie** — pojedynczy plik binarny systemowy, bez modeli, bez uruchamiania
  środowiska — nawet duże pliki (dziesiątki MB) parsuje się w ułamkach sekund do sekund.

**Kiedy NIE używać i czym zastąpić:**
- **Ekstrakcja czystego tekstu z zachowaniem układu** (np. z dokumentu tekstowego zapisanego jako
  XML/DOCX) → to nie jest rola `xmllint` — użyj narzędzia właściwego dla formatu docelowego.
- **Transformacja XML→XML/HTML wg reguł XSLT** → `xmllint` XSLT nie wykonuje; do transformacji
  potrzebny osobny procesor XSLT (na tym serwerze nie ma dedykowanego CLI — transformację XSLT
  zrealizujesz w Pythonie przez `lxml.etree.XSLT`, jeśli środowisko je udostępnia).
- **Duże, wielokrotne zapytania XPath 2.0/3.1 z funkcjami tekstowymi** (regex w XPath, `for`/`let`)
  → `xmllint` obsługuje **XPath 1.0**, nie 2.0/3.1 — do zaawansowanych zapytań lepszy `lxml` w
  Pythonie (`etree.XPath`, ta sama silnik libxml2 pod spodem, ale z pełniejszym API).
- **Walidacja JSON Schema** → to inny format; użyj `jsonschema` (`/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/jsonschema`,
  patrz rejestr programów Nexusa).
- **Podpis elektroniczny/weryfikacja XAdES dokumentu XML** → `xmllint` nie obsługuje podpisów
  cyfrowych; do podpisu PDF jest `pyhanko`, do XML-owych podpisów XAdES potrzebna osobna biblioteka
  (poza zakresem tego skilla).
- **Bardzo duże pliki (setki MB–GB), gdzie liczy się strumieniowe przetwarzanie bez wczytania
  całości do pamięci** → flaga `--stream` łagodzi to częściowo (patrz sekcja 3), ale do masowego
  przetwarzania strumieniowego z transformacją lepiej sprawdzi się dedykowany kod w Pythonie
  (`xml.sax`/`lxml.iterparse`).

**Zamienniki na serwerze:** `jq`/`yq` (dane JSON/YAML zamiast XML), `python-dokumenty-2`/`lxml`
(zaawansowane XPath 2.0-podobne zapytania i transformacje w kodzie), `tika-app` (ekstrakcja treści
z formatów biurowych, niekoniecznie surowego XML).

## 2. Uruchamianie na serwerze Nexusa

```
xmllint --version
```
Wynik potwierdzony testem: `xmllint: using libxml version 21502` (libxml2 2.15.2) — biblioteka
skompilowana z obsługą m.in. `DTDValid`, `C14N`, `XPath`, `XPointer`, `XInclude`, `RelaxNG`,
`Schemas` (XSD) i `Schematron`, więc wszystkie ścieżki walidacji opisane w tym skillu są dostępne.

`/danaco-nexus/danaco-programs/bin/xmllint` — pakiet systemowy (poza `/danaco-nexus/danaco-programs`), w PATH na obu układach katalogów
bez zmian. Program nie potrzebuje modeli ani danych z `/danaco-nexus/danaco-programs/modele` — działa wyłącznie
na plikach podanych na wejściu.

**Warunki piaskownicy agenta** (zgodnie z instrukcją Nexusa): `xmllint` uruchamiasz bezpośrednio w
katalogu roboczym zadania (widoczny, do zapisu, znika po zadaniu) — nie potrzebuje ekranu (`xvfb-run`
nie ma tu zastosowania), liczy tylko CPU i jest na tyle lekki, że limit czasu `run_program` (600 s
domyślnie) nigdy nie jest w praktyce problemem nawet dla plików wielomegabajtowych. **Sieć**: typowa
walidacja lokalnym schematem nie łączy się z niczym — ale jeśli dokument XML ma `DOCTYPE` z
zewnętrznym URI albo schemat XSD importuje inny schemat po adresie `http(s)://`, `xmllint` **spróbuje
go pobrać**, a w piaskownicy agenta sieć idzie wyłącznie przez pośrednika `127.0.0.1:3128` na porty
80/443 — połączenie bezpośrednie (nie przez pośrednika) zawiśnie do przekroczenia limitu czasu.
**Zawsze dodawaj `--nonet`**, gdy pracujesz z dokumentem/schematem nieznanego pochodzenia, żeby
wymusić błąd zamiast oczekiwania na sieć, i trzymaj wszystkie importowane schematy jako pliki lokalne
obok głównego pliku XSD (importy `<xs:import schemaLocation="lokalny-plik.xsd">` działają bez sieci).

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `--noout` | nie wypisuj przetworzonego drzewa — sama kontrola (poprawność składniowa/walidacja); praktycznie zawsze razem z `--schema`/`--relaxng`/`--valid`, żeby nie zaśmiecać wyjścia treścią dokumentu |
| `--schema PLIK.xsd` | walidacja wobec XML Schema (XSD) — najczęstszy format schematów w integracjach B2B/rządowych (KSeF, JPK, ERP) |
| `--relaxng PLIK.rng` | walidacja wobec RelaxNG — prostsza gramatyka, spotykana w niektórych formatach (np. TEI, DocBook, OASIS) |
| `--valid` / `--dtdvalid URL` | walidacja wobec DTD — `--valid` używa `DOCTYPE` wewnątrz dokumentu, `--dtdvalid` wymusza konkretny plik DTD niezależnie od nagłówka |
| `--schematron PLIK.sch` | walidacja regułami Schematron (asercje XPath) — dodatkowe reguły biznesowe niewyrażalne w samym XSD |
| `--xpath WYRAŻENIE` | zwraca wynik zapytania XPath 1.0, rozdzielony `\n`; **automatycznie włącza `--noout`**; zwraca kod wyjścia 11 i komunikat „XPath set is empty”, gdy nic nie pasuje (patrz pułapka namespace w sekcji 4) |
| `--xpath0 WYRAŻENIE` | jak `--xpath`, ale wyniki rozdzielone bajtem `NUL` zamiast `\n` — bezpieczne, gdy wartość może zawierać znak nowej linii |
| `--shell` | interaktywna (albo sterowana przez potok komend na stdin) powłoka nawigacji po drzewie DOM — komenda `setns prefiks=URI` rejestruje przestrzeń nazw na czas sesji, potem `xpath wyrażenie:prefiks` działa normalnie |
| `--format` | przeformatowuje (upiększa) wyjściowe drzewo z wcięciami — zamienia jednolinijkowy XML w czytelny |
| `--c14n` / `--c14n11` / `--exc-c14n` | zapis w formacie kanonicznym W3C (C14N 1.0 / 1.1 / Exclusive) — dwa dokumenty o tej samej treści logicznej, różniące się formatowaniem/kolejnością atrybutów, dają identyczny wynik |
| `--encode KODOWANIE` | zmienia deklarowane i faktyczne kodowanie wyjścia (np. `UTF-8`) — `xmllint` dekoduje wejście wg kodowania zadeklarowanego w nagłówku XML, potem zapisuje w nowym |
| `--xinclude` | przetwarza dyrektywy `<xi:include href="...">`, składając wiele plików w jeden dokument wynikowy |
| `--nsclean` | usuwa **zbędne (duplikujące)** deklaracje przestrzeni nazw — w testach na tym serwerze NIE usuwa deklaracji, która jest po prostu nieużywana w dokumencie (patrz pułapki, sekcja 5) |
| `--nonet` | zabrania pobierania DTD/schematów przez sieć — zawsze dodawaj w piaskownicy dla plików z zewnętrznym `DOCTYPE`/importami |
| `--nowarning` | wycisza ostrzeżenia parsera — przydatne w skryptach, które chcą tylko kodu wyjścia |
| `--recover` | próbuje sparsować i wypisać to, co się da, z uszkodzonego XML zamiast przerwać z błędem |
| `--huge` | usuwa wewnętrzne limity parsera na rozmiar/głębokość dokumentu — do bardzo dużych plików XML |
| `--stream` | tryb strumieniowy (mniejsze zużycie pamięci) do kontroli poprawności bardzo dużych plików |
| `--pretty N` | `0` bez formatowania, `1` jak `--format`, `2` dodaje białe znaki wewnątrz znaczników z zachowaniem treści |

Pełna lista opcji: `xmllint --help` (program nie ma podkomend — wszystko to flagi jednego wywołania).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/xmllint/` — schemat `faktura.xsd` to uproszczony, ilustracyjny szkielet
zbliżony kształtem do dokumentów typu KSeF/FA(3)/JPK (element z przestrzenią nazw, pole NIP z wzorcem,
kwota jako `xs:decimal`) — **nie jest to oficjalny schemat Ministerstwa Finansów**; do walidacji
prawdziwych faktur ustrukturyzowanych klienta użyj dokładnie tego pliku XSD, który dostarczy klient
albo pobierz oficjalny z jego publicznego adresu przez `curl --proxy http://127.0.0.1:3128 https://…`
(dozwolone — port 443, adres publiczny) i trzymaj lokalnie do walidacji offline.

**1. Wersja i możliwości biblioteki**
```
xmllint --version
```
Wynik potwierdzony testem: `using libxml version 21502`, lista wkompilowanych modułów
(`Schemas RelaxNG C14N XPath XInclude …`) — pierwszy krok, żeby potwierdzić, że dana ścieżka
walidacji jest w ogóle dostępna w tej instalacji.

**2. Walidacja poprawnego dokumentu wobec XSD**
```
xmllint --noout --schema faktura.xsd faktura-ok.xml
```
Wynik potwierdzony testem: `faktura-ok.xml validates`, czas wykonania 6 ms, kod wyjścia **0**.
To podstawowa bramka jakości przed dalszym przetwarzaniem albo wysyłką pliku dalej.

**3. Walidacja błędnego dokumentu — czytelny błąd z numerem linii**
```
xmllint --noout --schema faktura.xsd faktura-zla.xml
```
Wynik potwierdzony testem — dwa błędy z dokładną lokalizacją:
```
faktura-zla.xml:5: Schemas validity error : Element '{urn:danaco:test:faktura}NIPSprzedawcy':
  [facet 'pattern'] The value 'ABC1234563' is not accepted by the pattern '[0-9]{10}'.
faktura-zla.xml:6: Schemas validity error : Element '{urn:danaco:test:faktura}KwotaBrutto':
  'niepoprawna-kwota' is not a valid value of the atomic type 'xs:decimal'.
```
Kod wyjścia: **3**. Komunikat wskazuje numer linii, pełną nazwę elementu z przestrzenią nazw w
zapisie `{URI}nazwa` i konkretną regułę schematu, która zawiodła (`facet 'pattern'`,
`atomic type 'xs:decimal'`) — agent może to sparsować wprost bez dodatkowego przetwarzania.

**4. Formatowanie (upiększanie) surowego, jednolinijkowego XML**
```
xmllint --format brzydki.xml
```
Wynik potwierdzony testem: jednolinijkowy wejściowy dokument (bez wcięć, bez łamania linii) trafił
na wyjście z poprawnymi wcięciami i podziałem na linie na każdy element — użyteczne przy diagnozowaniu
eksportu z systemu, który zapisuje XML „zbitym” w jedną linię (typowe dla API zwracających XML jako
odpowiedź HTTP).

**5. Pułapka: `--xpath` bez rejestracji przestrzeni nazw zwraca pusty wynik**
```
xmllint --xpath '//NrFaktury' faktura-ok.xml
```
Wynik potwierdzony testem: `XPath set is empty`, kod wyjścia **11** — mimo że element `NrFaktury`
fizycznie istnieje w dokumencie. Przyczyna: dokument deklaruje przestrzeń nazw
`xmlns:fa="urn:danaco:test:faktura"`, więc każdy element **należy do tej przestrzeni nazw**, a wzorzec
`//NrFaktury` (bez prefiksu) w XPath dopasowuje wyłącznie elementy **bez** przestrzeni nazw. To
najczęstsza pułapka przy pracy z dokumentami typu JPK/KSeF — te formaty niemal zawsze używają
przestrzeni nazw.

**6. Obejście pułapki namespace: `local-name()`**
```
xmllint --xpath "//*[local-name()='NrFaktury']/text()" faktura-ok.xml
```
Wynik potwierdzony testem: `FV/2026/09/0012`. `local-name()` dopasowuje po samej nazwie lokalnej
elementu, ignorując przestrzeń nazw — najszybsze obejście, gdy nie chce się jawnie rejestrować
prefiksów, ale mniej precyzyjne, jeśli dokument miesza kilka przestrzeni nazw z elementami o tej
samej nazwie lokalnej.

**7. Poprawne rozwiązanie: rejestracja przestrzeni nazw przez `--shell`**
```
printf 'setns fa=urn:danaco:test:faktura\nxpath //fa:NrFaktury/text()\nbye\n' | xmllint --shell faktura-ok.xml
```
Wynik potwierdzony testem: węzeł tekstowy `content=FV/2026/09/0012` zwrócony poprawnie z prefiksem
`fa:` rozpoznanym po `setns`. To właściwe rozwiązanie do skryptów wsadowych działających na wielu
polach jednego dokumentu z przestrzenią nazw — jedna sesja `--shell` ze zdefiniowanym `setns` i
kolejnymi liniami `xpath ...` na stdin wyciąga wiele pól bez powtarzania rejestracji.

**8. Kontrola samej poprawności składniowej (bez schematu)**
```
xmllint --noout plik.xml
```
Wynik potwierdzony testem: plik dobrze sformowany kończy się kodem **0** bez żadnego komunikatu;
celowo uszkodzony dokument (`<a><b></a>` — niedomknięty/źle zagnieżdżony znacznik) daje:
```
zle-sformowany.xml:1: parser error : Opening and ending tag mismatch: b line 1 and a
```
kod wyjścia **4**. To najszybsza bramka „czy ten XML da się w ogóle dalej przetwarzać”, zanim
w ogóle sięgniesz po schemat.

**9. Kanonizacja C14N do porównań niezależnych od formatowania**
```
xmllint --c14n faktura-ok.xml > kanoniczny.xml
md5sum kanoniczny.xml
```
Wynik potwierdzony testem: `6bf07b23bcec23bc8648d2581b086828 kanoniczny.xml`. Dwa dokumenty XML
o identycznej treści logicznej, ale innym formatowaniu (spacje, kolejność deklaracji `xmlns`,
złamania linii), po `--c14n` dają **bajtowo identyczny** wynik, więc porównanie `md5sum` dwóch
kanonicznych wersji jest wiarygodną metodą „czy treść dokumentu faktycznie się zmieniła” — przydatne
przy kontroli wersji plików eksportowanych cyklicznie z systemu klienta.

**10. Walidacja wobec DTD**
```
xmllint --noout --valid notatka.xml
```
Wynik potwierdzony testem: dokument z wbudowanym `<!DOCTYPE notatka [...]>` (elementy `tytul`,
`tresc`) przeszedł walidację bez błędu, w tym z polskimi znakami w treści zapisanymi w UTF-8. DTD
jest starszym formatem niż XSD (bez typów danych, bez przestrzeni nazw w pełnym zakresie), ale wciąż
spotykanym w starszych integracjach i formatach opartych na SGML/DocBook.

**11. Walidacja wobec RelaxNG**
```
xmllint --noout --relaxng prosty.rng pozycja.xml
```
Wynik potwierdzony testem: `pozycja.xml validates`. RelaxNG bywa czytelniejszy do ręcznego pisania
niż XSD (mniej rozwlekła składnia), używany m.in. w formatach dokumentacyjnych i niektórych API.

**12. Wsadowa walidacja katalogu wielu plików z raportem zbiorczym**
```
BLEDY=0
for f in partia/*.xml; do
  if xmllint --noout --schema faktura.xsd "$f" 2>>bledy.log; then
    echo "OK: $f"
  else
    echo "BLAD: $f"; BLEDY=$((BLEDY+1))
  fi
done
echo "Plikow z bledem: $BLEDY"
```
Wynik potwierdzony testem: z trzech plików (`f1.xml`, `f2.xml` poprawne, `f3-bledna.xml` z celowym
błędem) skrypt poprawnie rozróżnił `OK`/`BLAD`, zliczył `Plikow z bledem: 1`, a `bledy.log` zebrał
pełne komunikaty walidacji ze wszystkich plików (także tych poprawnych — `validates`) do jednego
raportu zbiorczego — gotowy wzorzec bramki jakości przed masową wysyłką partii dokumentów.

**13. XInclude — składanie dokumentu z fragmentów**
```
xmllint --xinclude glowny.xml
```
Wynik potwierdzony testem: znacznik `<xi:include href="czesc.xml"/>` w pliku wejściowym został
zastąpiony faktyczną treścią pliku `czesc.xml` (`<fragment>tresc dolaczana</fragment>`) w dokumencie
wynikowym — przydatne przy składaniu dużego dokumentu z modularnych części (np. wspólne bloki
adresowe/klauzule prawne powtarzane w wielu dokumentach XML tego samego typu).

**14. Konwersja kodowania z zachowaniem polskich znaków**
```
xmllint --encode UTF-8 polski-iso.xml
```
Wynik potwierdzony testem: dokument wejściowy zadeklarowany jako `encoding="ISO-8859-2"` z bajtami
polskich znaków diakrytycznych został poprawnie zdekodowany zgodnie z zadeklarowanym kodowaniem i
zapisany na wyjściu z nagłówkiem `encoding="UTF-8"` oraz czytelnymi polskimi literami w treści —
mechanizm użyteczny przy imporcie starszych plików XML z systemów zapisujących w ISO-8859-2 zamiast
UTF-8 (częste w starszych eksportach księgowo-kadrowych).

**15. `--xpath0` do bezpiecznego rozdzielania wyników zawierających znak nowej linii**
```
xmllint --xpath0 "//*[local-name()='NrFaktury']/text()" faktura-ok.xml | xxd | head -1
```
Wynik potwierdzony testem: wynik zakończony bajtem `00` (NUL) zamiast `0a` (`\n`) — jeśli wartość pola
XML mogłaby zawierać literalny znak nowej linii (np. wieloliniowy opis pozycji faktury), rozdzielanie
po `\n` (zwykłe `--xpath`) zafałszowałoby liczbę „wyników”; `--xpath0` + `read -d ''` w powłoce albo
`split(b'\0')` w Pythonie daje bezpieczny, jednoznaczny podział.

## 4a. Prawdziwy przypadek: e-faktura KSeF FA(3) offline (sprawdzone 01.10.2026)

Oficjalny schemat FA(3) leży w środowisku `api-pl`:
`/danaco-nexus/danaco-programs/dokumenty/api-pl/srodowisko/lib/python3.13/site-packages/ksef_client/documents/fa3/schemas/`
(`schemat_FA(3)_v1-0E.xsd`, `StrukturyDanych_v10-0E.xsd`, `ElementarneTypyDanych_v10-0E.xsd`,
`KodyKrajow_v10-0E.xsd`). Schematy importują się nawzajem **adresami internetowymi**
(`http://crd.gov.pl/xml/schematy/dziedzinowe/mf/2022/01/05/eD/DefinicjeTypy/…`). Z `--nonet` (jak
należy) walidacja bez przygotowania kończy się:
`Schemas parser error : … The QName value '{…DefinicjeTypy/}TNrKRS' does not resolve to a(n) type
definition` i `WXS schema … failed to compile`. Naprawa – **katalog XML** kierujący adresy na pliki
lokalne (wzór: `references/katalog-ksef-fa3.xml`, podmień `/SCIEZKA/DO/SCHEMATOW/` na katalog z
kopiami schematów; nawiasy w nazwie pliku głównego najwygodniej usunąć przy kopiowaniu):

```bash
KATALOG_FA3=/danaco-nexus/danaco-programs/dokumenty/api-pl/srodowisko/lib/python3.13/site-packages/ksef_client/documents/fa3/schemas
mkdir -p schematy && cp "$KATALOG_FA3"/*.xsd schematy/ && mv 'schematy/schemat_FA(3)_v1-0E.xsd' schematy/schemat_FA3.xsd
sed "s#/SCIEZKA/DO/SCHEMATOW/#$PWD/schematy/#" references/katalog-ksef-fa3.xml > katalog.xml
XML_CATALOG_FILES=$PWD/katalog.xml xmllint --noout --nonet --schema schematy/schemat_FA3.xsd faktura.xml; echo $?
```
Wyniki: poprawna faktura testowa – `faktura.xml validates`, kod **0**, 18 ms; data z błędem
(`X2026-09-28` w `P_1`) – `'X2026-09-28' is not a valid value of the atomic type '{…}TDataT'`,
`fails to validate`, kod **3**. Plik z błędem składni lub nieistniejący – kod **4**. W skryptach
rozróżniaj: 0 = zgodny, 3 = niezgodny ze schematem (popraw dane), 4 = nie da się przeczytać.

Odczyt pól faktury (domyślna przestrzeń nazw `http://crd.gov.pl/wzor/2025/06/25/13775/`):
```bash
xmllint --xpath 'string(//*[local-name()="Podmiot1"]//*[local-name()="NIP"])' faktura.xml   # 5261040828
xmllint --xpath 'string(//*[local-name()="P_15"])' faktura.xml                               # 387.99 (brutto)
xmllint --xpath 'count(//*[local-name()="FaWiersz"])' faktura.xml                           # 4 pozycje
printf 'setns f=http://crd.gov.pl/wzor/2025/06/25/13775/\ncat //f:Fa/f:P_2/text()\n' | xmllint --shell faktura.xml
```
Zgodność ze schematem to warunek konieczny, nie wystarczający: KSeF sprawdza też reguły
biznesowe (sumy, stawki, NIP). Pełniejsza kontrola i wysyłka – skill `ksef` (`ksef-narzedzia waliduj`).

**Bezpieczeństwo (XXE):** dokument z `<!ENTITY x SYSTEM "file:///etc/hostname">` przy zwykłym
`xmllint plik.xml` zostaje z nierozwiniętym `&x;`; z `--noent` treść pliku systemowego trafia do
wyniku (sprawdzone). Nigdy nie używaj `--noent` na XML z zewnątrz.

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny/rzetelności:** do bramki jakości przed wysyłką dokumentu do zewnętrznego systemu
  (klienta, urzędu, integracji B2B) zawsze łącz **dwa kroki**: (1) `--noout` kontrola dobrej
  formy, (2) `--noout --schema plik.xsd` z **dokładnie tym schematem**, którego wymaga odbiorca —
  nie z własnym przybliżeniem. Ilustracyjny schemat z sekcji 4 pokazuje mechanikę, ale realna
  walidacja faktury/JPK wymaga oficjalnego pliku XSD dostarczonego przez klienta/urząd.
- **Wydajność:** wszystkie testowane operacje na plikach rzędu setek bajtów–pojedynczych KB trwały
  pojedyncze milisekundy (przepis 2: 6 ms). Dla plików rzędu dziesiątek–setek MB spodziewaj się
  sekund, nie minut — libxml2 należy do najszybszych parserów XML dostępnych z linii poleceń;
  dla bardzo dużych plików dodaj `--huge` (usuwa wewnętrzne limity głębokości/rozmiaru) i rozważ
  `--stream` do samej kontroli poprawności bez budowania pełnego drzewa w pamięci.
- **Pułapka namespace w `--xpath`** (przepisy 5–7) — najczęstszy błąd przy pierwszym kontakcie z
  dokumentami typu JPK/KSeF/SOAP: wyrażenie bez prefiksu **nigdy** nie dopasuje elementu należącego
  do jakiejkolwiek przestrzeni nazw. Zawsze `local-name()` (szybkie obejście) albo `--shell` +
  `setns` (poprawne rozwiązanie, lepsze przy wielu polach z tego samego dokumentu).
- **Pułapka `--nsclean`** — w teście na tym serwerze `--nsclean` **nie usunął** deklaracji
  `xmlns:y="urn:y"`, mimo że żaden element w dokumencie jej nie używał; deklaracja `xmlns:x`
  (faktycznie użyta przez `<x:b>`) pozostała, jak oczekiwano. Traktuj `--nsclean` jako narzędzie do
  usuwania **zdublowanych** deklaracji tej samej przestrzeni nazw w zagnieżdżonych elementach, nie
  jako ogólne „wyczyść wszystkie nieużywane `xmlns`” — nie polegaj na nim do tego drugiego celu.
  „Zły zapis nazwy flagi” też jest realną pułapką: literówka `--nscleanup` (liczba mnoga, nieistniejący
  przełącznik) kończy się pełnym wypisaniem strony pomocy zamiast czytelnego błędu — zawsze sprawdzaj
  dokładną pisownię flagi w `xmllint --help`, jeśli program „nic nie robi”, tylko drukuje usage.
- **Pułapka sieci w piaskownicy** — dokument z `DOCTYPE` odwołującym się do zewnętrznego URI albo
  schemat XSD z importem po adresie sieciowym bez `--nonet` może próbować połączyć się bezpośrednio
  (nie przez pośrednika `127.0.0.1:3128`) i zawiesić się do limitu czasu `run_program`. Zawsze
  `--nonet`, gdy pochodzenie dokumentu nie jest w pełni zaufane, i trzymaj importowane schematy jako
  pliki lokalne.
- **Pułapka „writing zanim się nie powiodło” nie dotyczy `xmllint`** (w przeciwieństwie do niektórych
  innych narzędzi PDF na serwerze) — `xmllint` z `--noout` nic nie zapisuje, więc jedynym źródłem
  prawdy o wyniku jest **kod wyjścia** i treść komunikatu na `stderr`; zawsze sprawdzaj `$?`
  w skryptach, nie tylko obecność/brak tekstu na wyjściu.
- **Kody wyjścia zaobserwowane w testach:** `0` — sukces (dobra forma i/lub walidacja); `3` — błąd
  walidacji schematu (XSD); `4` — dokument niepoprawnie sformowany (błąd parsera); `11` — wynik
  zapytania `--xpath` pusty. Pełna, formalna lista kodów jest w dokumentacji libxml2 — powyższe to
  wartości faktycznie zaobserwowane w tej sesji testowej i wystarczające do rozróżnienia typowych
  scenariuszy w skrypcie agenta.
- **XPath 1.0, nie nowszy** — brak wsparcia dla `for`/`let`, regex (`matches()`, `replace()` z
  XPath 2.0) czy sekwencji typowanych. Do takich zapytań przejdź na `lxml` w Pythonie zamiast
  próbować wymusić to składnią `xmllint --xpath`.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Pobranie oficjalnego schematu przed walidacją realnego dokumentu**: `curl --proxy
  http://127.0.0.1:3128 -o schemat.xsd https://adres-publiczny/schemat.xsd` (dozwolone — port 443,
  adres publiczny), potem `xmllint --noout --schema schemat.xsd dokument.xml` offline przy każdym
  kolejnym uruchomieniu bez ponownego pobierania.
- **Łańcuch przygotowania dokumentu do wysyłki**: wygenerowanie XML (np. przez szablon w
  `python-dokumenty-2`/`docxtpl`-podobny mechanizm albo eksport z ERP) → `xmllint --noout
  dokument.xml` (dobra forma) → `xmllint --noout --schema schemat.xsd dokument.xml` (zgodność ze
  schematem, bramka przed wysyłką) → `xmllint --format dokument.xml > czytelny.xml` (wersja do
  ręcznego przeglądu przez człowieka, jeśli oryginał jest „zbity” w jedną linię).
- **Weryfikacja po transformacji/edycji**: `xmllint --c14n przed.xml > a.c14n && xmllint --c14n
  po.xml > b.c14n && diff a.c14n b.c14n` — jeśli `diff` nic nie zwraca, zmiana dotyczyła wyłącznie
  formatowania, nie treści; jeśli zwraca różnicę, to rzeczywista zmiana danych.
- **`jq`** — gdy ten sam proces obsługuje zarówno XML (`xmllint`), jak i JSON (`jq`) w jednym
  potoku (np. konwersja pól wyciągniętych z XML do struktury JSON dla dalszego API) — wyciągnij pole
  przez `xmllint --xpath`, złóż JSON przez `jq -n --arg`.
- **`exiftool`** — dla dokumentów, które są jednocześnie kontenerem XML z metadanymi (np. niektóre
  pliki SVG/XMP), `exiftool` czyta metadane na wyższym poziomie, `xmllint` weryfikuje samą strukturę
  XML pod spodem.
- **Weryfikacja wyniku bez GUI:** kod wyjścia (`echo $?`) jako pierwsza, najszybsza bramka; przy
  błędzie walidacji treść `stderr` zawiera dokładną linię i regułę, która zawiodła — wystarczające
  do automatycznego zgłoszenia błędu użytkownikowi bez dodatkowego przetwarzania. Do kontroli
  „czy dwa pliki znaczą to samo” zawsze C14N + `md5sum`/`diff` (przepis 9), nigdy porównanie
  bajt-po-bajcie surowych plików (różne formatowanie da fałszywą różnicę).

## 7. Licencja

libxml2 (a więc i `xmllint`) jest udostępniony na **licencji MIT** — wolna licencja open source,
użycie komercyjne bez ograniczeń, bez obowiązku publikacji zmian. Program nie korzysta z żadnych
modeli AI ani danych objętych osobną licencją — samodzielny plik binarny systemowy operujący
wyłącznie na plikach podanych jawnie na wejściu.
