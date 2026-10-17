---
name: checkstyle
description: "Sprawdza styl i układ kodu Java (Checkstyle 14.3) według wbudowanych zestawów Google, Sun, OpenJDK albo własnego pliku XML: nazewnictwo, odstępy, wcięcia, Javadoc, widoczność pól; raporty plain, XML i SARIF, generowanie pliku wyciszeń dla starego kodu. Używaj zawsze, gdy pada „styl kodu Java”, „checkstyle”, „google_checks”, „sun_checks”, „konwencje nazewnictwa w Javie”, „kontrola stylu w CI dla projektu Java”, „raport SARIF ze stylu”, „wycisz istniejące naruszenia”, także przy przeglądzie kodu Java przed scaleniem."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/checkstyle); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0663
  program: checkstyle
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "14.3.0"
---

# checkstyle — styl kodu Java

Checkstyle parsuje źródła Javy do drzewa składni i sprawdza reguły stylu: nazwy, odstępy, wcięcia,
Javadoc, kolejność modyfikatorów, widoczność pól. Nie kompiluje kodu i nie szuka błędów logicznych —
od tego są `pmd`, `spotbugs` i `infer`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `checkstyle` → nakładka `bin/checkstyle` → `java -jar kod/checkstyle/program/checkstyle-14.3.0-all.jar` (JDK 21) |
| wersja | Checkstyle 14.3.0 |
| zestawy w jarze | `/google_checks.xml`, `/sun_checks.xml`, `/openjdk_checks.xml`, `/doc_comments_checks.xml` |
| czas | ok. 3–5 s na mały projekt, głównie start JVM |

Ścieżka z wiodącym `/` w `-c` to zasób wewnątrz jara, bez `/` — plik na dysku.

## Kod wyjścia — przeczytaj przed użyciem w CI

Kod wyjścia to **liczba naruszeń o ważności `error`**. Zestaw Google raportuje domyślnie jako `warning`,
więc kończy się kodem 0 mimo dziesiątek uwag. Do kontroli użyj zestawu Sun, własnego pliku z
`severity=error` albo podnieś ważność Google plikiem właściwości (`-p`, przepis 2).

## Przepisy

### Reguły Google na kodzie z naruszeniami

```bash przepis
mkdir src
cat > src/Faktura.java <<'E'
public class Faktura{
    public int Numer_Faktury;
    public Faktura(int n){
        Numer_Faktury=n;
    }
}
E
checkstyle -c /google_checks.xml src > raport.txt && echo "kod=$?"
grep -c '^\[WARN\]' raport.txt
grep -o 'GoogleNonConstantFieldName\|WhitespaceAround' raport.txt | sort -u
# oczekiwane: kod=0
# oczekiwane: GoogleNonConstantFieldName
# oczekiwane: WhitespaceAround
```

### Kontrola: zestaw Google z ważnością error

```bash przepis
mkdir src
printf 'public class A{\n  int Zle_Pole;\n}\n' > src/A.java
echo 'org.checkstyle.google.severity=error' > google.properties
checkstyle -c /google_checks.xml -p google.properties src > raport.txt || echo "kod=$?"
tail -1 raport.txt
# oczekiwane: kod=
# oczekiwane: Checkstyle ends with
```

Kod wyjścia równa się liczbie błędów (tu kilka), więc `if checkstyle …; then` działa jako kontrola.

### Własny, minimalny zestaw reguł

```bash przepis
mkdir src
printf 'public class B {\n  int Zle_Pole;\n  void m(boolean x) { if (x) return; }\n}\n' > src/B.java
cat > reguly.xml <<'E'
<?xml version="1.0"?>
<!DOCTYPE module PUBLIC "-//Checkstyle//DTD Checkstyle Configuration 1.3//EN" "https://checkstyle.org/dtds/configuration_1_3.dtd">
<module name="Checker"><property name="severity" value="error"/>
  <module name="TreeWalker"><module name="MemberName"/><module name="NeedBraces"/></module>
</module>
E
checkstyle -c reguly.xml src || echo "kod=$?"
# oczekiwane: [MemberName]
# oczekiwane: [NeedBraces]
# oczekiwane: kod=2
```

`Checker` jest korzeniem, `TreeWalker` grupuje reguły działające na drzewie składni jednego pliku.
Nagłówek `DOCTYPE` jest obowiązkowy — bez niego Checkstyle kończy się wyjątkiem parsera i kodem 254;
DTD nie jest pobierane z sieci, Checkstyle ma je w jarze.

### Raport SARIF i wyciszenie istniejących naruszeń

```bash przepis
mkdir src
printf 'public class C{\n  int Zle_Pole;\n}\n' > src/C.java
checkstyle -c /google_checks.xml -f sarif -o wynik.sarif src > /dev/null 2>&1
python3 -c "import json; print('wyniki', len(json.load(open('wynik.sarif'))['runs'][0]['results']))"
checkstyle -c /google_checks.xml -g -o wyciszenia.xml src > /dev/null 2>&1
grep -o '<suppress-xpath' wyciszenia.xml | head -1
# oczekiwane: wyniki
# oczekiwane: <suppress-xpath
```

`-g` zapisuje plik `SuppressionXpathFilter` z jednym wpisem na każde obecne naruszenie — podłącz go
w konfiguracji modułem `SuppressionXpathFilter`, a kontrola zacznie łapać tylko nowy kod.

## Opcje warte znania

| Opcja | Działanie |
|---|---|
| `-c PLIK|/zasób` | konfiguracja reguł (wymagana) |
| `-f plain|xml|sarif`, `-o PLIK` | format i plik raportu |
| `-p PLIK` | właściwości podstawiane w konfiguracji (`${…}`) |
| `-e ŚCIEŻKA`, `-x WZORZEC` | wykluczenie katalogu albo wzorca (np. `-x '.*/generated/.*'`) |
| `-g`, `-G` | plik wyciszeń wszystkich obecnych naruszeń (XPath albo checks+files) |
| `-t`, `-T`, `-b XPATH` | drzewo składni pliku i węzły pasujące do XPath — do pisania wyciszeń i reguł |

## Pułapki

- **Kod 0 przy zestawie Google** to nie „czysto” — sprawdzaj liczbę `[WARN]` albo podnieś ważność.
- **Kod wyjścia w potoku** (`checkstyle … | tee`) to kod `tee`; zapisz raport do pliku i sprawdź `$?`.
- **Zestaw Google oczekuje wcięć 2 spacji**, Sun — 4 i `final` przy parametrach; nie mieszaj zestawów
  w jednym projekcie, wybierz ten, z którym zgadza się formatowanie zespołu.
- **`PackageDeclaration`** zgłasza plik bez pakietu albo w katalogu niezgodnym z pakietem — w próbach
  na płaskim katalogu to oczekiwane.
- **Pamięć JVM**: duże repozytorium — ustaw `JAVA_TOOL_OPTIONS=-Xmx1g`, żeby nie zająć pamięci serwera.

## Kiedy nie checkstyle

- błędy logiczne i podejrzane konstrukcje — `pmd`, `spotbugs`, analiza międzyproceduralna — `infer`;
- Kotlin — `ktlint` (styl i format) albo `detekt` (zapachy kodu);
- automatyczna poprawa kodu Javy — `openrewrite`; formatowanie — narzędzie formatujące projektu
  (Checkstyle niczego nie poprawia).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `checkstyle` · danaco-id-0663 · plik `SKILL.md`
