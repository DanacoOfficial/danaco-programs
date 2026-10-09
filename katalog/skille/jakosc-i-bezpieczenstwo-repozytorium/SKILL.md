---
name: jakosc-i-bezpieczenstwo-repozytorium
description: "Siedem niezależnych narzędzi do statycznej i historycznej kontroli jakości oraz bezpieczeństwa repozytorium kodu, każde dla innego języka lub innej warstwy: `zizmor` (luki w workflow GitHub Actions — wstrzyknięcia przez szablon, nadmiarowe uprawnienia, niebezpieczne wyzwalacze jak `pull_request_target`), `checkstyle` (styl kodu Java wg reguł Google/Sun/własnych), `ktlint` (lint i automatyczne formatowanie Kotlina), `code-maat` (analiza historii git — gorące punkty, sprzężenia zmian między plikami, autorstwo, wiek modułów), `git-sizer` (czy repozytorium git jest za duże — wielkie pliki, głęboka historia, przed migracją/klonowaniem), `include-what-you-use`/`iwyu` (brakujące i zbędne `#include` w C/C++), `squawk` (migracje PostgreSQL pod kątem blokad tabel i niebezpiecznych zmian schematu). Sięgaj po ten skill, gdy zadanie klienta Nexusa to: „sprawdź nasze workflow CI pod kątem bezpieczeństwa”, „popraw styl tego kodu Java/Kotlin przed scaleniem”, „które pliki w tym repo zmieniają się razem/najczęściej”, „czy to repozytorium nie jest rozdęte przed przeniesieniem”, „uporządkuj nagłówki w tym pliku C++”, „sprawdź tę migrację SQL zanim pójdzie na produkcję”."
license: >
  Mieszane, sprawdzone bezpośrednio na serwerze (nie z pamięci) — szczegóły w sekcji 8. zizmor: MIT.
  ktlint: MIT. git-sizer: MIT (nie Apache — częsta pomyłka, zweryfikowano plikiem LICENSE.md).
  squawk: Apache-2.0. include-what-you-use: licencja University of Illinois/NCSA (BSD-podobna).
  checkstyle: LGPL-2.1 — copyleft słaby, dotyczy kodu SAMEGO checkstyle. code-maat: GPL-3.0 — copyleft
  silny, dotyczy kodu SAMEGO code-maat. Żadna z tych licencji nie ogranicza analizowania cudzych
  repozytoriów tymi narzędziami ani nie nakłada obowiązków na wynik analizy (raporty, CSV, JSON).
---

# Jakość i bezpieczeństwo repozytorium — siedem narzędzi statycznej i historycznej analizy

## 1. Do czego służy ta paczka i kiedy sięgać po każde z narzędzi

Te siedem programów nie ma ze sobą nic wspólnego pod względem języka ani technologii — jeden czyta
YAML, drugi parsuje kod źródłowy Javy przez własne drzewo składni (AST), trzeci parsuje historię
gita, czwarty jest frontendem Clanga dla C++, piąty parsuje SQL. Łączy je jedna funkcja: **wykrywają
problem, zanim urośnie**, patrząc na kod
albo repozytorium z zewnątrz, bez jego uruchamiania (poza `code-maat`/`git-sizer`, które patrzą na
historię, też bez uruchamiania kodu). To narzędzia do bramki jakości przed scaleniem albo do
jednorazowego audytu repozytorium klienta, nie do pisania kodu.

**`zizmor` — bezpieczeństwo workflow GitHub Actions.** Czyta pliki `.github/workflows/*.yml` i
`action.yml` i wykrywa wzorce, które w praktyce prowadzą do przejęcia CI/CD: `pull_request_target`
połączony z checkout kodu PR i jego uruchomieniem, interpolację `${{ github.event... }}` bezpośrednio
w `run:` (wstrzyknięcie kodu przez tytuł/opis PR), niezapiętą wersję akcji (`@v4` zamiast hasha),
nadmiarowe `permissions: write-all`, klucze API zapisane wprost w pliku. **Kiedy NIE**: to nie jest
ogólny skaner bezpieczeństwa kodu (do tego `semgrep`, `pysemgrep`), nie szuka sekretów w historii
(`gitleaks`, `trufflehog`), nie sprawdza podatności zależności (`osv-scanner`, `trivy`, `grype`), nie
sprawdza Dockerfile (`hadolint`) — działa wyłącznie na plikach workflow GitHub Actions.

**`checkstyle` — styl kodu Java.** Reguły Google, Sun, OpenJDK albo własny plik XML: nazewnictwo,
odstępy, obecność Javadoc, poziom zagnieżdżenia, widoczność pól. **Uwaga**: w rejestrze serwera
kolumna wzmianek sugeruje, że coś o checkstyle jest już w skillu `eslint` — to nieprawda w sensie
merytorycznym: ESLint jedynie **potrafi zapisać własny raport w formacie zgodnym z Checkstyle**
(`-f checkstyle`, nazwa formatu pliku XML, nie narzędzia), tak samo zresztą robi `ktlint`
(`--reporter=checkstyle`, patrz sekcja 4). Żaden z tych dwóch nie uruchamia ani nie zastępuje
prawdziwego narzędzia Checkstyle dla Javy opisanego tutaj. **Kiedy NIE**: to nie jest wykrywacz
błędów logicznych ani błędów kompilacji (`javac`, `basedpyright`-odpowiednika dla Javy tu nie ma) —
czysto stylistyczna, składniowa kontrola.

**`ktlint` — lint i formater Kotlina.** Odpowiednik `checkstyle`/`prettier` dla Kotlina, z bardzo
rygorystycznym stylem domyślnym (`standard`, następca `ktlint_official`) i solidnym auto-formatem
(`-F`). **Kiedy NIE**: dla Javy w tym samym projekcie Android/JVM wciąż potrzebny `checkstyle`
osobno — `ktlint` czyta tylko `.kt`/`.kts`.

**`code-maat` — archeologia repozytorium z historii git.** Nie patrzy na treść kodu, tylko na to,
**co się z nim działo**: które pliki zmieniają się najczęściej (gorące punkty, kandydaci do
refaktoryzacji), które pliki zawsze zmieniają się razem mimo braku jawnej zależności (sprzężenie
ukryte — architektura nie nadąża za rzeczywistością), kto naprawdę jest właścicielem modułu, jak
stary/świeży jest dany plik. **Kiedy NIE**: nie zastępuje statycznej analizy zależności modułów
(`depcruise`, `madge` patrzą na importy, nie na historię commitów) ani licznika linii (`scc`)
— to inna oś: czasowa, nie strukturalna.

**`git-sizer` — czy repozytorium jest zdrowe rozmiarowo.** Ocenia repo pod kątem rzeczy, które potem
bolą: pojedyncze wielkie bloby (zapomniany plik binarny w historii), za głębokie drzewa katalogów,
za długie ścieżki, za dużo referencji/tagów, za duży checkout. **Kiedy NIE**: sam **nic nie naprawia**
— to czysto diagnostyczne narzędzie; do faktycznego wyczyszczenia historii (usunięcie dużego pliku
z każdego commitu) służy `git-filter-repo`, który jest osobnym programem na tym serwerze.

**`include-what-you-use` (`iwyu`) — higiena nagłówków C++.** Dla każdego pliku `.cpp`/`.h` mówi, które
`#include` są zbędne (nic z nich nie jest używane wprost) i których brakuje (kod korzysta z symbolu,
którego nagłówek nie jest dołączony wprost, tylko przez przypadkowe, kruche dołączenie przechodnie).
**Kiedy NIE**: to nie ogólny linter C++ (nie ma tu odpowiednika `clang-tidy` w rejestrze) — skupia się
wyłącznie na wykazie `#include`, nie na stylu ani błędach logicznych.

**`squawk` — bezpieczeństwo migracji PostgreSQL.** Statyczna analiza pliku `.sql` z migracją: czy
`ALTER TABLE` zablokuje tabelę na czas trwania operacji, czy `ADD COLUMN ... NOT NULL` bez wartości
domyślnej wymusi jednorazowy long lock, czy `CREATE INDEX` powinien być `CONCURRENTLY`, czy brakuje
`SET lock_timeout`/`statement_timeout` przed operacją. **Kiedy NIE**: nie sprawdza, czy migracja
faktycznie wykona się poprawnie na realnych danych klienta (to wymaga próby na kopii bazy przez
`psql`/`pg_dump`) — czysto statyczna kontrola wzorców tekstu SQL, nie wykonanie.

## 2. Uruchamianie na serwerze Nexusa

Wszystkie siedem poleceń są w `PATH` (`/danaco-nexus/danaco-programs/bin`), każde to cienka nakładka `#!/bin/sh`
na właściwą instalację — wywołuj krótką nazwą, nie ma potrzeby pełnej ścieżki:

| Polecenie | Wersja (zweryfikowana) | Rzeczywista instalacja pod nakładką |
|---|---|---|
| `zizmor` | 1.30.1 | `/danaco-nexus/danaco-programs/bezpieczenstwo/zizmor/srodowisko/bin/zizmor` (środowisko Pythona/uv — sposób dystrybucji narzędzia; sam plik jest jednak natywną binarką ELF skompilowaną, zweryfikowane `file`, nie skryptem Pythona do czytania) |
| `checkstyle` | 14.3.0 | `java -jar /danaco-nexus/danaco-programs/kod/checkstyle/program/checkstyle-14.3.0-all.jar` z JDK 21 (`/danaco-nexus/danaco-programs/kod/java/jdk-21/bin/java`) |
| `ktlint` | 1.8.0 | `/danaco-nexus/danaco-programs/kod/ktlint/program/ktlint-1.8.0/bin/ktlint`, nakładka sama ustawia `JAVA_HOME`/`PATH` na JDK 21 |
| `code-maat` | 1.0.4 wg nazwy pliku jar (brak flagi `--version` w narzędziu; banner wypisywany przy błędnym argumencie/`-h` podaje wewnętrznie `Version: 1.0-SNAPSHOT`, niezgodnie z numerem wydania — nieistotne praktycznie) | `java -jar /danaco-nexus/danaco-programs/kod/code-maat/program/code-maat-1.0.4-standalone.jar` z JDK 21 |
| `git-sizer` | release 1.5.0 | `/danaco-nexus/danaco-programs/kod/git-sizer/program/git-sizer` — natywna binarka Go, brak zależności |
| `include-what-you-use` (alias `iwyu`) | 0.23, oparte na Ubuntu clang 19.1.7 | pakiet systemowy `/danaco-nexus/danaco-programs/bin/include-what-you-use` (poza `/danaco-nexus/danaco-programs`, jak `magick`/`grep`); towarzyszy mu `/danaco-nexus/danaco-programs/bin/iwyu_tool` — **uwaga**: w rejestrze serwera przykład wywołania podaje `iwyu_tool.py`, ale na tym serwerze zainstalowana nazwa polecenia to `iwyu_tool` bez rozszerzenia `.py` (zweryfikowano: plik istnieje jako `/danaco-nexus/danaco-programs/bin/iwyu_tool`, `.py` widać tylko w komentarzu nagłówkowym wewnątrz skryptu) |
| `squawk` | 2.66.0 | `/danaco-nexus/danaco-programs/kod/squawk/program/squawk` — natywna binarka, brak zależności |

Trzy narzędzia (`checkstyle`, `ktlint`, `code-maat`) wymagają JDK — nakładki same je podpinają, więc
zwykłe wywołanie krótką nazwą wystarcza; nie trzeba ręcznie ustawiać `JAVA_HOME`. Cztery pozostałe
(`zizmor`, `git-sizer`, `include-what-you-use`, `squawk`) to natywne binarki bez zależności
uruchomieniowej. Żadne z siedmiu nie pobiera modeli ani danych z `/danaco-nexus/danaco-programs/modele` — to
narzędzia czysto analityczne na tekście źródłowym, jaki dostarczy zadanie.

## 3. Warunki pracy na danaco-nexus (stan 02.10.2026)

- Wszystkie siedem narzędzi jest tekstowych, bez GUI i bez GPU. Czasy z sekcji 5: od milisekund
  (`squawk`, `git-sizer`) do ok. 2 s (`checkstyle`, `ktlint`, `code-maat` — głównie start JVM).
- **Sieć** jest bezpośrednia. Sześć narzędzi w ogóle jej nie używa; `zizmor` bez `--offline` próbuje
  części audytów przez `api.github.com`. Do analizy plików lokalnych używaj `--offline` (albo
  `--no-online-audits`) — wynik jest powtarzalny i nie wymaga tokenu. Tokenów GitHub nie szukaj
  i nie wyświetlaj; audyty online tylko na wyraźne zlecenie, z tokenem podanym przez właściciela.
- `squawk` nigdy nie łączy się z bazą — analizuje tekst migracji.
- `code-maat` i `git-sizer` uruchamiaj na kopii/klonie repozytorium w `$TMPDIR`, nie na
  repozytoriach usług Danaco w `/danaco/uslugi` czy `/danaco/nexus`.
- Tryby naprawcze (`ktlint -F`, `zizmor --fix`) nadpisują pliki w miejscu — pracuj w repozytorium
  git (`git diff` przed commitem) albo na kopii. `rm` przenosi do kosza `/danaco-nexus/danaco-trash`.

## 4. Przegląd opcji istotnych w praktyce

**`zizmor`** (pełne `--help` na serwerze, tu tylko esencja):
`-o`/`--offline` (wyłącza audyty sieciowe — używaj przy analizie plików lokalnych), `--persona
regular|pedantic|auditor` (domyślnie `regular` — najmniej fałszywych alarmów; `pedantic` dorzuca
uwagi stylistyczne, `auditor` maksymalizuje wykrywalność kosztem fałszywych trafień), `--min-severity`
i `--min-confidence` (`informational|low|medium|high`), `--format
plain|json|json-v1|sarif|github` (`github` drukuje komendy `::warning file=...::` gotowe do adnotacji
w logu CI), `--fix[=safe|unsafe-only|all]` (eksperymentalne automatyczne poprawki — tylko część
ustaleń je ma), `--strict-collection` (błąd zamiast ostrzeżenia przy złym YAML). Wejście to plik,
katalog albo `user/repo[@ref]` (to ostatnie wymaga sieci i zwykle tokenu GitHub — tylko na zlecenie).

**`checkstyle`**: `-c ŚCIEŻKA_LUB_/ZASÓB` — z wiodącym `/` ładuje gotowy zestaw **wbudowany w sam
plik jar** (`/google_checks.xml`, `/sun_checks.xml`, `/openjdk_checks.xml`,
`/doc_comments_checks.xml` — zweryfikowano obecność wszystkich czterech w archiwum), bez `/` traktuje
argument jako ścieżkę do własnego pliku XML na dysku. `-f xml|plain|sarif` i `-o PLIK` (raport do
pliku zamiast na stdout). Kod wyjścia **odpowiada liczbie naruszeń o ważności `error`** — patrz
pułapka w sekcji 6, bo dwa gotowe zestawy zachowują się tu inaczej.

**`ktlint`**: wzorce plików jako argumenty pozycyjne w składni podobnej do `.gitignore` (bez
argumentu = `**/*.kt`/`**/*.kts` od bieżącego katalogu), `-F`/`--format` (autokorekta), `--reporter=
plain|json|sarif|checkstyle|html` (reporter `checkstyle` to tylko **nazwa formatu pliku XML**
zgodnego z narzędziem Checkstyle, nie wywołanie prawdziwego Checkstyle — dokładnie ten sam wzorzec
mylącej nazwy co `eslint -f checkstyle`, opisany w sekcji 1), `--baseline=PLIK` (ignoruj istniejące
naruszenia, łapiej tylko nowe — przydatne przy pierwszym wdrożeniu w starym projekcie klienta),
`--editorconfig=PLIK` (domyślne wartości stylu, nadpisywalne przez prawdziwy `.editorconfig` bliżej
pliku źródłowego), `--limit=N` (przytnij liczbę zgłoszeń w wyjściu).

**`code-maat`**: wymaga wcześniej wyeksportowanego logu gita w konkretnym formacie —
`git log --all --numstat --date=short --pretty=format:'--%h--%ad--%aN' --no-renames > log.txt` — i
wskazania parsera `-c git2` (nowszy, lepiej radzi sobie z mergami niż `-c git`). Potem `-a ANALIZA`
wybiera jedną z kilkunastu: `summary`, `revisions` (gorące punkty — liczba rewizji na plik),
`coupling` (sprzężenie zmian), `authors`/`author-churn`/`entity-ownership` (kto i ile), `age`
(świeżość), `abs-churn`/`entity-churn` (linie dodane/usunięte w czasie), `communication`,
`main-dev`, `fragmentation`, `soc` i inne (`code-maat -h` wypisuje pełną listę). Progi **kluczowe
dla małych repozytoriów testowych**: `-n`/`--min-revs` (domyślnie 5), `-m`/`--min-shared-revs`
(domyślnie 5), `-i`/`--min-coupling` (domyślnie 30%) — patrz pułapka w sekcji 6, z domyślnymi progami
małe repo (mniej niż 5 rewizji na plik) **nie zwróci żadnego wiersza**. Wyjście to zawsze CSV na
stdout — `-o PLIK` przekierowuje do pliku, `-r N` ogranicza liczbę wierszy.

**`git-sizer`**: bez argumentów analizuje repozytorium gita w bieżącym katalogu. `--json
--json-version=2` (nowszy schemat, czytelniejszy do parsowania niż domyślny `--json-version=1`),
`--threshold N` (próg „poziomu obawy” do pokazania — domyślnie 1; `-v`/`--verbose` = `--threshold=0`
pokazuje też metryki w normie, `--critical` = `--threshold=30` pokazuje tylko naprawdę poważne),
`--names=full|hash|none` (czy pokazywać pełne nazwy obiektów przy dużych wartościach). Selekcja
referencji (`--branches`/`--tags`/`--no-remotes` itd.) przydatna w repo z wieloma zdalnymi gałęziami,
żeby nie liczyć śmieci z `refs/remotes`.

**`include-what-you-use`/`iwyu`**: wywołanie **jak kompilator**, nie jak linter — `include-what-you-
use <opcje-clanga> plik.cpp`, wszystkie normalne flagi Clanga (`-std=`, `-I`, `-D`) działają wprost.
Opcje specyficzne dla iwyu przez `-Xiwyu`: `-Xiwyu --verbose=N` (0–19, więcej wyjaśnień), `-Xiwyu
--mapping_file=PLIK` (mapowanie nagłówków prywatny→publiczny dla własnych bibliotek), `-Xiwyu
--max_line_length=N`. Do całego projektu z `compile_commands.json` (wygenerowanego przez `cmake
-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` albo `bear`) używaj **`iwyu_tool -p KATALOG_BUILD`** zamiast
wywoływać `include-what-you-use` ręcznie na każdym pliku — automatycznie odczytuje właściwe flagi
kompilacji dla każdego pliku z bazy danych kompilacji.

**`squawk`**: argumenty pozycyjne to ścieżki/wzorce plików `.sql`. `--reporter tty|gcc|json|gitlab`
(`gcc` do integracji z narzędziami czytającymi format komunikatów kompilatora), `-e`/`--exclude
REGUŁA[,REGUŁA...]` i `-i`/`--include REGUŁA` (reguły opt-in wyłączone domyślnie, np.
`require-table-schema`), `--pg-version WERSJA` (dostosowuje, które reguły zależne od wersji
PostgreSQL mają sens — **nie łączy się z żadną bazą**, to tylko przełącznik logiki reguł),
`--assume-in-transaction` (załóż, że narzędzie migracji i tak owinie plik w transakcję — zmienia
ocenę bezpieczeństwa niektórych operacji), `-c`/`--config PLIK` (`.squawk.toml` z tymi samymi
ustawieniami na stałe, żeby nie powtarzać flag). Brak dopasowanych plików domyślnie kończy się
błędem — `--no-error-on-unmatched-pattern` zmienia to w cichą kontynuację (przydatne w skrypcie
przechodzącym po wielu katalogach, gdzie część może nie mieć migracji).

## 5. Przepisy krok po kroku (przetestowane 28.09.2026)

Wszystkie próby w `jakosc-i-bezpieczenstwo-repozytorium/proby/` (pliki wejściowe i wycinki wyników).
Próby odtwarzaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/<konto>/tmp`), nie w `~`.

### 5.1 zizmor — wykrycie niebezpiecznego workflow (`pull_request_target` + wstrzyknięcie)

Plik `.github/workflows/test.yml` z typowym błędem: wyzwalacz `pull_request_target` (ma uprawnienia
sekretów repo bazowego), checkout SHA z PR, i tytuł PR interpolowany wprost w `run:`:

```yaml
on:
  pull_request_target:
    types: [opened, synchronize]
permissions: write-all
jobs:
  komentarz:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}
      - run: |
          echo "Nowy PR: ${{ github.event.pull_request.title }}"
```

```
zizmor --offline .github/workflows/test.yml
```

**Wynik próby** (0,065 s): 7 ustaleń (3 stłumione domyślną personą, 4 pokazane) — `error[dangerous-
triggers]` na `pull_request_target`, `error[template-injection]` dokładnie na interpolacji tytułu PR
w `run:` (pewność High — to najgroźniejsze, realny wektor wstrzyknięcia kodu powłoki), `error
[unpinned-uses]` na `actions/checkout@v4` (nie przypięte do hasha), `warning[artipacked]` (checkout
bez `persist-credentials: false`, poświadczenia zostają w workspace/artefaktach). Do bramki
automatycznej: `zizmor --offline --format json plik.yml`, parsuj JSON (nasz test: 9891 B), licz
wpisy — kod wyjścia jest niezerowy przy jakichkolwiek ustaleniach (w tym teście `14`, wartość nie jest
prostym licznikiem 0/1/N — do dokładnej liczby i ważności parsuj JSON, do bramki „czy w ogóle coś
znaleziono” wystarczy `!= 0`).

### 5.2 zizmor — format SARIF i adnotacje w stylu GitHub Actions

```
zizmor --offline --format sarif plik.yml > wynik.sarif
zizmor --offline --format github plik.yml
```

**Wynik próby**: SARIF poprawny JSON (25 521 B, jeden `run` w `runs[]` — zweryfikowano wczytaniem
przez `json.load`), format `github` drukuje gotowe komendy `::warning file=...,line=12,title=
artipacked::...` — wklej wprost do logu kroku CI klienta, jeśli używa GitHub Actions, żeby ustalenia
pojawiły się jako adnotacje na diffie PR bez dodatkowej wtyczki.

### 5.3 checkstyle — reguły Google na kodzie z typowymi naruszeniami

Plik `Faktura.java` z celowymi błędami: brak spacji przed `{`, pole `public` zamiast prywatnego,
nazwa `Numer_Faktury` (Pascal+podkreślnik zamiast `numerFaktury`), brak Javadoc:

```java
public class Faktura{
    public int Numer_Faktury;
    private String klient;
    public Faktura(int n,String k){
        Numer_Faktury=n;
        klient = k;
    }
    public String opisz()
    {
        return "Faktura " + Numer_Faktury + " dla " + klient;
    }
}
```

```
checkstyle -c /google_checks.xml src
```

**Wynik próby** (1,1 s, w tym start JVM): 18 ostrzeżeń `[WARN]` — `PackageDeclaration` (nazwa pakietu
nie zgadza się z katalogiem — u nas celowo, bo to płaski katalog próby), `MissingJavadocType`/
`MissingJavadocMethod`, `WhitespaceAround` na `{`, `GoogleNonConstantFieldName` dokładnie na
`Numer_Faktury`, kilka `Indentation`. **Kod wyjścia: 0** mimo 18 ustaleń — `google_checks.xml`
domyślnie raportuje na poziomie `warning`, który nie wpływa na kod wyjścia (patrz pułapka 6.1).

### 5.4 checkstyle — reguły Sun (surowsze, poziom error) i raport XML

```
checkstyle -c /sun_checks.xml src
checkstyle -c /google_checks.xml -f xml -o raport.xml src
```

**Wynik próby**: `-c /sun_checks.xml` na tym samym pliku dał 16 `[ERROR]` (m.in. `VisibilityModifier`
na polu publicznym, `FinalParameters`, `MemberName` z wprost podanym wzorcem
`^[a-z][a-zA-Z0-9]*$`, `DesignForExtension`) i **kod wyjścia 16** — Sun domyślnie raportuje na
poziomie `error`, więc kod wyjścia równa się liczbie naruszeń (potwierdzone też osobnym testem:
własny minimalny config z 2 naruszeniami `error` dał kod wyjścia dokładnie `2`). Raport `-f xml`:
plik 4401 B, poprawny XML `<checkstyle version="14.3.0">` z atrybutami `line`/`column`/`severity`/
`message`/`source` na wiersz — gotowe do sparsowania skryptem albo pokazania jako lista w interfejsie
klienta.

### 5.5 checkstyle — własny minimalny zestaw reguł

Gdy klient nie chce pełnego Google/Sun, tylko kilku konkretnych reguł, podaj zwykłą ścieżkę do pliku
(bez wiodącego `/`):

```xml
<?xml version="1.0"?>
<!DOCTYPE module PUBLIC "-//Checkstyle//DTD Checkstyle Configuration 1.3//EN"
    "https://checkstyle.org/dtds/configuration_1_3.dtd">
<module name="Checker">
  <module name="TreeWalker">
    <module name="MethodName"><property name="format" value="^[a-z][a-zA-Z0-9]*$"/></module>
    <module name="MemberName"><property name="format" value="^[a-z][a-zA-Z0-9]*$"/></module>
    <module name="EmptyLineSeparator"/>
    <module name="NeedBraces"/>
  </module>
</module>
```

```
checkstyle -c wlasne_reguly.xml src
```

**Wynik próby** (0,24 s): dokładnie 2 błędy — `MemberName` na `Numer_Faktury` i `EmptyLineSeparator`
między polami — reszta domyślnych reguł Google/Sun (Javadoc, wcięcia) milczy, bo ich nie ma w tym
pliku. Wzorzec do zapamiętania: `Checker` na górze, `TreeWalker` jako kontener większości reguł
sprawdzających pojedyncze pliki (parę modułów, jak `RegexpHeader`, działa bezpośrednio pod
`Checker`).

### 5.6 ktlint — lint domyślnego, rygorystycznego stylu

Plik `Faktura.kt` bez spacji wokół operatorów i dwukropków:

```kotlin
data class Faktura(val numer:Int,val klient:String) {
    fun opisz():String{
        return "Faktura "+numer+" dla "+klient
    }
}
```

```
ktlint "src/**/*.kt"
```

**Wynik próby** (ok. 1,1 s): 21 naruszeń — nie tylko oczywiste braki spacji (`standard:op-spacing`
×4, `standard:colon-spacing` ×3), ale też reguły zaskakujące dla kogoś przyzwyczajonego do innych
języków: `standard:class-signature` (sygnatura z więcej niż jednym parametrem MUSI się rozbić na
wiele linii), `standard:function-expression-body` (funkcja z pojedynczym `return` powinna być
zapisem wyrażeniowym `fun x(): T = ...`, nie blokiem). Kod wyjścia **1** (zweryfikowane osobno, bez
zakłócenia przez potok — patrz pułapka 6.3).

### 5.7 ktlint — autoformat i weryfikacja idempotencji

```
ktlint -F "src/**/*.kt"
```

**Wynik próby** (1,08 s): plik przepisany na:
```kotlin
data class Faktura(
    val numer: Int,
    val klient: String,
) {
    fun opisz(): String = "Faktura " + numer + " dla " + klient
}
```
Sygnatura rozbita na wiele linii z przecinkiem końcowym, funkcja zamieniona na zapis wyrażeniowy,
wszystkie odstępy poprawione. Ponowne uruchomienie zwykłego `ktlint` (bez `-F`) na już poprawionym
pliku dało **kod wyjścia 0** — dobry test końcowy w skrypcie agenta: uruchom `-F`, potem zwykły lint
bez flagi jako bramkę potwierdzającą, że nic nie zostało nienaprawialnego.

### 5.8 ktlint — raport JSON do dalszego przetwarzania

```
ktlint --reporter=json "src/**/*.kt" > raport.json
```

**Wynik próby**: tablica JSON z `file`, `errors[]` (`line`, `column`, `message`, `rule`) — ten sam
kształt co `eslint -f json`, wygodny do zliczenia naruszeń per plik/per reguła skryptem Pythona bez
parsowania tekstu.

### 5.9 code-maat + git-sizer — przygotowanie małego repozytorium testowego

Sześć commitów w świeżym `git init`, dwóch autorów, trzy pliki (`a.py`, `b.py`, `c.md`), przy czym
`a.py` i `b.py` są modyfikowane **razem** w dwóch commitach (żeby wytworzyć realne sprzężenie), `b.py`
raz osobno, `c.md` dwa razy osobno:

```
git init -q && git config user.email "..." && git config user.name "..."
# 6 commitów, na przemian --author="Ala Nowak <...>" i --author="Bartek Kowal <...>"
git log --all --numstat --date=short --pretty=format:'--%h--%ad--%aN' --no-renames > log.txt
```

**Wynik próby**: repozytorium 6 commitów / 3 pliki / 2 autorów, `log.txt` 21 wierszy — dokładnie
format, jakiego oczekuje `code-maat -c git2`.

### 5.10 git-sizer — ocena zdrowia repozytorium (czyste i JSON)

```
git-sizer
git-sizer --json --json-version=2
```

**Wynik próby**: tryb zwykły — `Processing blobs: 10 / trees: 6 / commits: 6 / references: 1`, `No
problems above the current threshold were found` (repo małe i czyste, zgodnie z oczekiwaniem). Tryb
JSON (6577 B): każda metryka ma `value`, `referenceValue` (próg, przy którym GitHub sam zaczyna
ostrzegać) i `levelOfConcern` — w naszym teście `maxBlobSize.value=99` B wobec
`referenceValue=10000000` B (10 MB) dało `levelOfConcern=9.9e-06`, czyli w przybliżeniu
`value/referenceValue`: **im bliżej 1.0 (albo powyżej), tym poważniejszy sygnał** — użyteczne do
bramki automatycznej bez ręcznego czytania liczb (`python3 -c "import json;d=json.load(open('w.json'));
alarm=[k for k,v in d.items() if isinstance(v,dict) and v.get('levelOfConcern',0)>=1]"`).

### 5.10b git-sizer — pełny raport `--verbose` (wszystkie metryki, nie tylko przekraczające próg)

Tryb domyślny (5.10) pokazuje tylko metryki z `levelOfConcern` powyżej progu 1 — na czystym,
małym repozytorium to praktycznie nic. Żeby zobaczyć **wszystkie** metryki niezależnie od progu
(potrzebne np. do zapisania punktu odniesienia przed pierwszym wydaniem projektu klienta i
porównywania trendu w czasie):

```
git-sizer --verbose
```

**Wynik próby**: pełna tabela tekstowa ze wszystkimi kategoriami — rozmiar commitów/drzew/blobów,
największe pojedyncze obiekty (z odsyłaczami `[1]`…`[4]` do konkretnych skrótów SHA na dole
raportu), głębokość historii (`Maximum history depth: 6`, `Maximum tag depth: 0`) i wymiary
największego możliwego checkout (liczba katalogów, głębokość ścieżki, liczba i rozmiar plików,
dowiązania, submoduły) — wszystko z wartością `0`/małą nawet dla pól, których tryb domyślny w ogóle
by nie pokazał. Przy okazji tego przebiegu wydobyto też **kompletną, prawdziwą listę kluczy**
`--json --json-version=2` (23 pozycje, nie tylko osiem widocznych we wcześniejszym skróconym
wydruku) — pełna tabela z opisem i progiem `referenceValue` każdego klucza w
`references/porownanie-i-konfiguracje.md` sekcja 5, zweryfikowana wprost (`python3 -c "import
json;d=json.load(open('w.json'));[print(k, v['referenceValue']) for k,v in sorted(d.items())]"`), nie
przepisana z pamięci. Ciekawostka potwierdzona przy okazji: klucz odpowiadający liczbie referencji
nazywa się `referenceCount` (nie `maxNumReferences`, jak można by się intuicyjnie spodziewać po
wzorcu `max*` reszty kluczy) — nazwy kluczy JSON warto zawsze potwierdzać wprost na danych, nie
zgadywać po wzorcu nazewnictwa sąsiednich pól.

### 5.11 code-maat — przegląd ogólny i gorące punkty (`summary`, `revisions`)

```
code-maat -l log.txt -c git2 -a summary
code-maat -l log.txt -c git2 -a revisions -n 1
```

**Wynik próby**: `summary` → `number-of-commits,6` / `number-of-entities,3` /
`number-of-entities-changed,10` / `number-of-authors,2`. `revisions` (z `-n 1`, bo domyślny próg 5
jest za wysoki dla 6-commitowego repo testowego) → `a.py,4` / `b.py,4` / `c.md,2` — pliki
posortowane po liczbie rewizji, czyli gotowa lista kandydatów do refaktoryzacji/code review na
realnym repozytorium (tam próg domyślny 5 ma sens, bo odsiewa szum jednorazowych zmian).

### 5.12 code-maat — sprzężenia zmian z pułapką progów domyślnych

```
code-maat -l log.txt -c git2 -a coupling -n 1 -m 1 -i 1
```

**Wynik próby**: `a.py,b.py,75,4` i `a.py,c.md,33,3` — `a.py` i `b.py` zmieniają się razem w 75%
wspólnych rewizji, mimo że nic w kodzie tego formalnie nie wymusza (żaden import między nimi w tym
teście) — to właśnie sygnał „ukrytego sprzężenia”, którego szuka się tym poleceniem na prawdziwym
repozytorium klienta. **Ta sama komenda z progami domyślnymi** (bez `-n 1 -m 1 -i 1`, czyli `-n 5 -m
5`) na tym samym `log.txt` zwróciła **sam nagłówek CSV, zero wierszy** — na małym repozytorium
testowym progi domyślne (min. 5 rewizji na plik, min. 5 wspólnych rewizji) odcinają wszystko.
Zawsze obniżaj `-n`/`-m`/`-i` przy pracy na małym repozytorium próbnym; na prawdziwym repozytorium
klienta z setkami commitów zostaw wartości domyślne, bo właśnie one odsiewają przypadkowy szum.

### 5.13 code-maat — autorstwo i wiek modułów

```
code-maat -l log.txt -c git2 -a authors -n 1
code-maat -l log.txt -c git2 -a author-churn -n 1
```

**Wynik próby**: `authors` → wszystkie trzy pliki mają `n-authors,2` (obaj testowi autorzy dotykali
każdego pliku — brak wyraźnego „właściciela” w tym małym teście). `author-churn` →
`Ala Nowak,11,2,3` / `Bartek Kowal,6,2,3` (kolumny: dodane, usunięte, liczba commitów) — na
prawdziwym repozytorium to szybki sposób odpowiedzi „kto naprawdę zna ten moduł, komu przydzielić
code review”, bez ręcznego przeglądania `git log` po każdym pliku.

### 5.14 include-what-you-use — brakujący nagłówek (błąd kompilacji, nie sugestia)

```cpp
#include <vector>
#include <map>
std::vector<int> liczby = {1, 2, 3};
int main() {
    std::string napis = "test";
    return static_cast<int>(napis.size() + liczby.size());
}
```
```
include-what-you-use -std=c++17 plik.cpp
```

**Wynik próby** (0,21 s): `error: no type named 'string' in namespace 'std'` — na tej instalacji
libstdc++ `<map>`/`<vector>` **nie** dociągają przechodnio `<string>`. To ważna różnica względem
lintów tolerancyjnych na błędy składni: **iwyu jest frontendem Clanga** — jeśli kod się nie
kompiluje, iwyu zatrzymuje się na błędzie kompilatora i nie dochodzi do właściwej analizy nagłówków.
Zawsze upewnij się, że plik faktycznie się kompiluje (ewentualnie z potrzebnymi `-I`) **zanim**
potraktujesz brak sugestii iwyu jako „wszystko w porządku”.

### 5.15 include-what-you-use — poprawne sugestie dodaj/usuń

Po poprawce (użycie `std::pair` zamiast `std::string`, żeby kod się skompilował):
```cpp
#include <vector>
#include <map>
std::map<int, int> licznik;
int main() {
    std::pair<int, int> p = {1, 2};
    licznik[p.first] = p.second;
    return static_cast<int>(licznik.size());
}
```
```
include-what-you-use -std=c++17 plik.cpp
```

**Wynik próby**: 
```
plik.cpp should add these lines:
#include <utility>  // for pair
plik.cpp should remove these lines:
- #include <vector>  // lines 1-1
The full include-list for plik.cpp:
#include <map>      // for map
#include <utility>  // for pair
```
Dokładnie zamierzony przypadek: `<vector>` niepotrzebny (nic z niego nie używane), `<utility>`
brakujący wprost (`std::pair` widoczny tylko przechodnio przez `<map>`, co jest kruche i może się
zepsuć przy innej wersji biblioteki standardowej). Kod wyjścia 0 — iwyu bez flagi `--error` nie
sygnalizuje sugestii jako błędu procesu, tylko tekstem na stdout; do bramki automatycznej sprawdzaj
obecność linii „should add”/„should remove” w wyjściu, nie kod wyjścia.

### 5.16 include-what-you-use — cały projekt przez `iwyu_tool` i `compile_commands.json`

```
iwyu_tool -p .
```
(z `compile_commands.json` w bieżącym katalogu wskazującym plik i polecenie kompilacji)

**Wynik próby**: identyczny raport jak w 5.15, ale odczytany automatycznie z bazy kompilacji zamiast
ręcznie podanych flag — to właściwy sposób uruchomienia na prawdziwym projekcie klienta z wieloma
plikami: wygeneruj `compile_commands.json` (`cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` w katalogu
budowy), potem jedno wywołanie `iwyu_tool -p KATALOG_BUILD` przeanalizuje wszystkie pliki z bazy z
poprawnymi dla każdego includes/defines, zamiast zgadywać flagi ręcznie plik po pliku.

### 5.17 squawk — typowa niebezpieczna migracja (tryb czytelny)

```sql
ALTER TABLE users ADD COLUMN wiek INT NOT NULL;
ALTER TABLE users DROP COLUMN stare_pole;
CREATE INDEX idx_users_email ON users (email);
```
```
squawk plik.sql
```

**Wynik próby** (0,005 s — czysto statyczny parser, natychmiastowy): **9 ustaleń** —
`require-lock-timeout` i `require-statement-timeout` (brak `SET` przed operacją blokującą),
`adding-required-field` (kolumna `NOT NULL` bez `DEFAULT` — przy istniejących wierszach to `ALTER
TABLE` wymagający przepisania całej tabeli pod pełną blokadą `ACCESS EXCLUSIVE`),
`prefer-bigint-over-int` (na wszelki wypadek, integer 32-bit), `ban-drop-column` (klienci wciąż
mogący odpytywać tę kolumnę), `prefer-robust-stmts` ×3 (brak `IF EXISTS`/`IF NOT EXISTS` — migracja
nie jest bezpieczna do ponownego uruchomienia po częściowej awarii), `require-concurrent-index-
creation` (`CREATE INDEX` bez `CONCURRENTLY` blokuje zapisy na czas budowy indeksu). Każde ustalenie
ma sugerowaną poprawkę w formie diff — czytelne wprost dla klienta bez doświadczenia w Postgresie.
**Kod wyjścia: 1** przy jakichkolwiek ustaleniach (zweryfikowane bez zakłócenia przez potok).

### 5.18 squawk — raport JSON i wykluczenie reguły

```
squawk --reporter json plik.sql
squawk --exclude=require-concurrent-index-creation plik.sql
```

**Wynik próby**: JSON (2548 B) — tablica obiektów z `file`/`line`/`column`/`level`/`message`/`help`/
`rule_name`, gotowa do pokazania w liście ustaleń klientowi albo zliczenia po `rule_name`.
Wykluczenie zmniejszyło liczbę ustaleń z 9 do 8 (dokładnie reguła podana w `--exclude` zniknęła,
reszta bez zmian) — przydatne, gdy zespół klienta świadomie akceptuje jedno konkretne ryzyko (np.
tabela i tak jest pusta, więc `ADD COLUMN NOT NULL` bez `DEFAULT` faktycznie nie zablokuje niczego) i
nie chce powtarzającego się szumu w każdej przyszłej migracji.

## 6. Jakość, wydajność, limity, pułapki

**6.1 Kod wyjścia znaczy różne rzeczy w różnych narzędziach — nie zakładaj wzorca 0/1.**
`checkstyle` zwraca **liczbę naruszeń o ważności `error`** (0, gdy config raportuje tylko na poziomie
`warning`, jak domyślny `google_checks.xml` — sekcja 5.3 dała 18 ostrzeżeń i kod wyjścia 0; `sun_
checks.xml` dał 16 błędów i kod wyjścia 16). `ktlint` i `squawk` zwracają zwykłe `0`/`1` (dowolna
liczba naruszeń → `1`). `zizmor` zwraca kod zależny od mieszanki ważności ustaleń (w naszym teście
`14`, nie prosty licznik) — do automatycznej bramki traktuj `!= 0` jako „są ustalenia”, a dokładną
liczbę/ważność czerp z `--format json`, nie z kodu wyjścia. `include-what-you-use` bez `--error`
zwraca kod samego kompilatora (zwykle `0`, nawet z sugestiami) — sprawdzaj tekst wyjścia, nie kod.
`git-sizer` i `code-maat` to narzędzia czysto raportujące, nie bramki — nie polegaj na ich kodzie
wyjścia jako sygnale pass/fail.

**6.2 Pliki LICENSE wewnątrz uber-jarów bywają mylące — zweryfikowano na tym serwerze.** Wewnątrz
`checkstyle-14.3.0-all.jar` plik `META-INF/LICENSE.txt` to w rzeczywistości **Apache License 2.0**
(bo to jar-parasol zawierający dziesiątki zależności, każda z własną licencją zebraną przez wtyczkę
budującą) — to NIE jest licencja samego Checkstyle, która jest LGPL-2.1 (potwierdzone niezależnie
notatką instalacyjną serwera). Ten sam efekt w `code-maat-1.0.4-standalone.jar`: plik `LICENSE.txt`
w korzeniu archiwum to licencja BSD biblioteki testowej Hamcrest (przypadkowo dołączonej przez
narzędzie budujące na sam wierzch archiwum), nie licencja GPL-3.0 samego code-maat. **Wniosek
praktyczny**: przy uber-jarach nie ufaj pierwszemu znalezionemu `LICENSE*` w archiwum — sprawdzaj
źródło projektu (README instalacyjne, stronę projektu) dla licencji WŁAŚCIWEGO programu, jar-pliki z
zależnościami pokazują tylko przypadkową licencję jednej z wielu wbudowanych bibliotek.

**6.3 Kody wyjścia sprawdzaj bez pośrednictwa potoku.** `polecenie | tee plik.txt; echo $?` sprawdza
kod wyjścia **`tee`** (prawie zawsze `0`), nie polecenia właściwego — łatwa do przeoczenia pułapka
przy pierwszym kontakcie z tymi narzędziami w skrypcie. Do sprawdzenia prawdziwego kodu wyjścia: uruchom bez
potoku (`polecenie > plik 2>&1; echo $?`) albo czytaj `${PIPESTATUS[0]}` w bashu.

**6.4 `ktlint` w wersji 1.x jest z domyślnym stylem bardzo rygorystyczny.** Styl `standard`
(następca `ktlint_official`) wymaga rozbicia sygnatury funkcji/konstruktora na wiele linii, gdy ma
więcej niż jeden parametr (niezależnie od długości linii w naszym teście — sekcja 5.6/5.7), i
preferuje zapis wyrażeniowy zamiast bloku z pojedynczym `return`. Zespół przyzwyczajony do
łagodniejszego stylu Javy/Kotlin starszej daty odbierze to jako nadgorliwe — jeśli klient chce
złagodzić, jedyna droga to `.editorconfig` z jawnym wyłączeniem konkretnych reguł (np.
`ktlint_standard_function-signature = disabled`) albo opisany jako przestarzały `--code-style=
intellij_idea`; nie zakładaj, że `ktlint` bez konfiguracji da wynik zgodny z „przeciętnym” stylem
Kotlina sprzed kilku lat.

**6.5 `code-maat` — progi domyślne odcinają małe repozytoria, i to jest zamierzone.** Sekcja 5.12
pokazuje pustą odpowiedź `coupling` z progami domyślnymi na 6-commitowym repo. To nie błąd — na
prawdziwym repozytorium klienta (setki/tysiące commitów) próg domyślny 5 wspólnych rewizji właśnie
odsiewa przypadkowe, jednorazowe zbiegi okoliczności i zostawia tylko powtarzalne wzorce. Obniżaj
progi wyłącznie do testów/małych repozytoriów, nie kopiuj obniżonych wartości wprost do analizy
repozytorium produkcyjnego klienta.

**6.6 `code-maat` — ostatnie wydanie z 2023, ale format logu jest stabilny.** Brak rozwoju od kilku
lat (potwierdzone notatką instalacyjną: „Ostatnie wydanie 2023 — stabilne, bez rozwoju”) oznacza, że
nowsze opcje `git log` (np. zmiany w obsłudze `--follow` dla przenoszonych plików) mogą nie być
uwzględnione — trzymaj się dokładnie udokumentowanego formatu eksportu z sekcji 4/5.9, nie
eksperymentuj z własnym formatem `--pretty`.

**6.7 `include-what-you-use` wymaga kodu, który się kompiluje — sekcja 5.14 to nie ciekawostka,
tylko codzienna pułapka.** Prawdziwy projekt klienta ma zwykle własne katalogi nagłówków (`-I`),
makra warunkowe (`-D`) i standard języka inny niż domyślny Clanga — bez podania tych samych flag,
jakich używa prawdziwy kompilator projektu, `iwyu` zgłosi błędy kompilacji zamiast sensownych
sugestii. Stąd zalecenie z 5.16: dla realnego projektu zawsze przez `iwyu_tool -p KATALOG_BUILD` z
prawdziwym `compile_commands.json`, nie ręcznie zgadywane flagi.

**6.8 `git-sizer` sam niczego nie naprawia.** Po zdiagnozowaniu problemu (np. `levelOfConcern` > 1
na `maxBlobSize`) naprawa to osobny krok innym narzędziem — patrz sekcja 7.

**6.9 Wydajność.** Cztery natywne binarki (`zizmor`, `git-sizer`, `include-what-you-use`, `squawk`)
odpowiadają w pojedynczych milisekundach do ok. 0,2 s nawet z narzutem uruchomienia procesu. Trzy
narzędzia na JVM (`checkstyle`, `ktlint`, `code-maat`) mają narzut startu maszyny wirtualnej rzędu
0,8–2 s **niezależny od rozmiaru wejścia** przy małych plikach testowych — na realnym repozytorium
klienta z tysiącami plików spodziewaj się, że ten narzut stanie się pomijalny względem czasu samej
analizy.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Bramka jakości repozytorium wieloetapowa, dopasowana do języka projektu klienta:**
- Projekt z workflow CI → `zizmor --offline --format json .github/workflows` jako pierwszy krok
  przed jakimkolwiek innym audytem — błąd w CI podważa zaufanie do wszystkich innych wyników.
- Projekt Java → `checkstyle -c /google_checks.xml src` obok istniejących narzędzi jakości Javy z
  rejestru serwera (kompilacja/testy przez `javac`/JDK, `jdeps` do analizy zależności modułów).
- Projekt Kotlin/Android → `ktlint` obok `checkstyle` dla ewentualnych plików `.java` w tym samym
  repozytorium mieszanym.
- Projekt C/C++ → `include-what-you-use`/`iwyu_tool` po stronie nagłówków, `cmake`/`ninja` do
  faktycznej budowy i potwierdzenia, że poprawki nie zepsuły kompilacji.
- Migracje bazy → `squawk` przed wdrożeniem, potem faktyczny test na kopii bazy przez `psql`
  (`createdb`/`pg_ctl` do tymczasowej instancji lokalnej na czas testu, zgodnie z zasadą „program,
  który sam jest serwerem, wolno uruchomić tymczasowo we własnym katalogu prób”).
- Repozytorium przed migracją/przekazaniem klientowi → `git-sizer --json --json-version=2` jako
  pierwszy krok; jeśli znajdzie duże obiekty w historii, **`git-filter-repo`** (osobny program tego
  samego serwera) usuwa je z całej historii, `git-lfs` przenosi przyszłe duże pliki poza historię —
  `git-sizer` po takim zabiegu uruchomiony ponownie potwierdza spadek `levelOfConcern`.
- Zrozumienie, gdzie faktycznie szukać błędów w dużym, nieznanym repozytorium klienta →
  `code-maat -a revisions`/`-a coupling` wskaże gorące punkty i ukryte sprzężenia szybciej niż
  ręczne przeglądanie historii; naturalne uzupełnienie to `scc` (rozmiar/złożoność pliku) i
  `depcruise`/`madge` (rzeczywiste zależności importów) — trzy różne osie tego samego pytania „gdzie
  jest ryzyko”.

**Weryfikacja wyniku bez otwierania edytora:**
- `checkstyle`/`ktlint`: kod wyjścia (uważając na pułapkę 6.1/6.3) plus `-f xml`/`--reporter=json` do
  zliczenia naruszeń skryptem (`python3 -c "import json;print(len(json.load(open('r.json'))))"`).
- `zizmor`: `--format json` + `jq 'length'` albo analogiczny skrypt Pythona; SARIF (5.2) dla
  narzędzi, które umieją go wyświetlić.
- `code-maat`: wyjście CSV wprost do `sqlite3`/`duckdb`/arkusza (`csvw2sqlite`,
  `python (dane)`/pandas) do dalszego przekrojenia bez pisania własnego parsera.
- `git-sizer`: `--json-version=2` i sprawdzenie `levelOfConcern` progowo (5.10).
- `include-what-you-use`: obecność linii „should add”/„should remove” w wyjściu; po zastosowaniu
  poprawek — realna rekompilacja projektu (`cmake --build .`) jako ostateczny dowód, że nic się nie
  zepsuło.
- `squawk`: `--reporter json` + `rule_name` per ustalenie; ostateczna weryfikacja migracji to zawsze
  próba na kopii bazy, nie sam wynik lintu.

## 8. Licencja

Każda z poniższych zweryfikowana bezpośrednio na serwerze (plik LICENSE obok instalacji,
plik README instalacyjny dołączony przez instalator paczki, `--version`/`--help`) — nie z pamięci.

- **zizmor** — **MIT**. Plik `LICENSE` wewnątrz `zizmor-1.30.1.dist-info/licenses/LICENSE` zawiera
  wprost tekst „The MIT License (MIT), Copyright (c) 2024 William Woodruff”. Bez ograniczeń użycia
  komercyjnego.
- **checkstyle** — **LGPL-2.1**. Potwierdzone notatką instalacyjną serwera. **To copyleft słaby** —
  dotyczy rozpowszechniania zmodyfikowanej wersji SAMEGO Checkstyle (biblioteki), nie nakłada żadnych
  wymagań na kod, który Checkstyle jedynie analizuje, ani na raporty, które produkuje. Uwaga
  praktyczna: plik `META-INF/LICENSE.txt` wewnątrz dystrybuowanego jara `-all` pokazuje Apache-2.0 —
  to licencja jednej z wielu bibliotek wbudowanych w uber-jar, nie licencja samego Checkstyle (patrz
  pułapka 6.2).
- **ktlint** — **MIT**. Potwierdzone notatką instalacyjną serwera (dystrybucja binarna nie zawiera
  osobnego pliku LICENSE obok instalacji — źródłem jest oficjalne repozytorium projektu pinterest/
  ktlint). Bez ograniczeń komercyjnych.
- **code-maat** — **GPL-3.0**. Potwierdzone notatką instalacyjną serwera. **To copyleft silny** —
  dotyczy dystrybucji zmodyfikowanej wersji SAMEGO code-maat; używanie go do analizy cudzego
  repozytorium i publikowanie wyników tej analizy (CSV, raporty) nie jest objęte GPL. Ostrożność
  potrzebna wyłącznie, gdyby ktoś chciał wziąć i redystrybuować sam zmodyfikowany kod code-maat.
- **git-sizer** — **MIT**, nie Apache-2.0 (częste błędne skojarzenie z uwagi na autora GitHub).
  Zweryfikowane wprost plikiem `LICENSE.md` obok binarki: „MIT License, Copyright (c) 2018 GitHub”.
  Osobno dołączona biblioteka `spf13/pflag` (`LICENSE-spf13-pflag`) ma licencję BSD — dotyczy tylko
  tej wewnętrznej zależności, nie zmienia licencji samego `git-sizer`.
- **include-what-you-use** — licencja **University of Illinois/NCSA** (BSD-podobna, ten sam typ
  licencji co LLVM/Clang, na których iwyu jest zbudowane). Zweryfikowane plikiem
  `/danaco-nexus/danaco-programs/kod/iwyu/program/usr/share/doc/iwyu/copyright` (pakiet Ubuntu `iwyu` 8.23-1build1): „Copyright: Google and others
  2010–2013, License: U-OF-I-BSD-LIKE”. Bez ograniczeń komercyjnych, wymaga zachowania informacji o
  prawach autorskich.
- **squawk** — **Apache-2.0**. Potwierdzone notatką instalacyjną serwera; dystrybucja binarna nie
  niesie osobnego pliku LICENSE obok instalacji (pojedyncza binarka Rust bez metadanych
  licencyjnych wbudowanych w czytelnej formie tekstowej — sprawdzono `strings`/`--help`, bez wyniku),
  źródłem faktycznym jest oficjalne repozytorium `sbdchd/squawk`. Bez ograniczeń komercyjnych.

**Wniosek dla pracy z klientem**: żadna z siedmiu licencji nie ogranicza używania tych narzędzi do
analizy repozytorium klienta ani nie nakłada warunków na wynik tej analizy (raport, CSV, JSON, plik
poprawiony przez `-F`/`--fix`) — copyleft LGPL-2.1/GPL-3.0 dotyczy wyłącznie ewentualnej dystrybucji
zmodyfikowanego kodu SAMYCH `checkstyle`/`code-maat`, co jest poza zakresem typowego zadania Nexusa.

## 9. Materiały uzupełniające

`references/porownanie-i-konfiguracje.md` — tabela „który problem repozytorium → które narzędzie”
(rozszerzona o sąsiednie narzędzia serwera dla kontrastu: `eslint`, `ruff`, `golangci-lint`, `clippy`
dla innych języków), pełny przykład pliku `.editorconfig` łagodzącego domyślny styl `ktlint`,
prawdziwa gramatyka pliku grupującego `code-maat -g` (wydobyta ze źródła `grouper.clj` wewnątrz jara,
przetestowana) do agregacji sprzężeń wg modułu zamiast pojedynczego pliku, potwierdzony testem
mechanizm wyciszania pojedynczego ustalenia `zizmor` komentarzem `# zizmor: ignore[reguła]` wprost w
pliku workflow, oraz pełna tabela progów `git-sizer` z opisem każdej metryki z `--help`.
