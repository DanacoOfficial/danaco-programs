---
name: pmd
description: "Analizuje statycznie źródła Javy, Apex, Kotlina i kilkunastu innych języków regułami dobrych praktyk (PMD 7.28: pmd check z zestawem reguł, np. rulesets/java/quickstart.xml albo category/java/errorprone.xml) i wykrywa skopiowany kod w wielu językach (pmd cpd). Raporty text, xml, sarif, csv; kod 4 przy naruszeniach, wyjątki NOPMD, pamięć podręczna dla CI. Używaj zawsze, gdy pada „pmd”, „przegląd jakości kodu Java”, „niezamknięte zasoby”, „znajdź skopiowany kod”, „duplikaty kodu”, „reguły Apex Salesforce”, „PMD w CI”, „wyłącz zgłoszenie NOPMD”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/pmd); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0817
  program: pmd
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "7.28.0"
---

# pmd — reguły jakości kodu i wykrywanie duplikatów

PMD czyta źródła (bez kompilacji) i stosuje zestawy reguł: dobre praktyki, podatne na błędy
konstrukcje, projekt klas, wydajność. `pmd cpd` szuka powielonych fragmentów kodu. Bajtkodu nie
analizuje — to robi `spotbugs`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pmd` → nakładka `bin/pmd` (JDK 21) → `kod/pmd/program/pmd-bin-7.28.0/bin/pmd` |
| wersja | PMD 7.28.0 |
| języki | moduły m.in. java, apex, kotlin, javascript, xml, plsql, swift, scala; CPD także cpp, cs, go, python, ruby, rust, php, lua, dart |
| czas | ok. 1,5–3 s na małym katalogu (start JVM) |

Kody wyjścia: **0** brak naruszeń, **1** wyjątek, **2** błędne wywołanie, **4** naruszenia,
**5** błędy przetwarzania plików (np. nieparsowalny plik).

## Przepisy

### Zestaw quickstart na klasie z wadami

```bash przepis
mkdir src
cp "$SKILL_DIR/assets/Faktury.java" src/
# opcja-spoza-pomocy: --no-progress — pomoc pmd check podaje ją jako --[no-]progress
pmd check -d src -R rulesets/java/quickstart.xml --no-cache --no-progress -r raport.txt || echo "kod=$?"
cut -f2 raport.txt | sort | uniq -c
# oczekiwane: kod=4
# oczekiwane: CloseResource
# oczekiwane: UseEqualsToCompareStrings
# oczekiwane: NoPackage
```

`-R` jest obowiązkowe. Zestawy: gotowy `rulesets/java/quickstart.xml` albo kategorie
`category/<język>/<kategoria>.xml` (`bestpractices`, `codestyle`, `design`, `documentation`,
`errorprone`, `multithreading`, `performance`, `security`), kilka po przecinku.

### Kategorie, SARIF i kontrola bez przerywania

```bash przepis
mkdir src
cp "$SKILL_DIR/assets/Faktury.java" src/
# opcja-spoza-pomocy: --no-progress — pomoc pmd check podaje ją jako --[no-]progress
pmd check -d src -R category/java/errorprone.xml,category/java/bestpractices.xml \
  -f sarif -r pmd.sarif --no-cache --no-progress --no-fail-on-violation && echo "kod=0"
python3 -c "import json; r=json.load(open('pmd.sarif'))['runs'][0]['results']; print('wyniki', len(r))"
# oczekiwane: kod=0
# oczekiwane: wyniki
```

`--no-fail-on-violation` daje kod 0 mimo naruszeń — gdy krok CI ma tylko zapisać raport, a decyzję
podejmuje inne narzędzie (np. code scanning czytający SARIF). `--minimum-priority 1..5` odcina
reguły niższej wagi.

### Duplikaty kodu (CPD)

```bash przepis
mkdir src
for n in A B; do
  printf 'public class %s {\n  int policz(int[] t) {\n    int s = 0;\n    for (int i = 0; i < t.length; i++) {\n      if (t[i] > 10) { s += t[i] * 2; } else { s -= t[i]; }\n      if (s > 1000) { s = s / 2; }\n    }\n    return s;\n  }\n}\n' "$n" > "src/$n.java"
done
pmd cpd --minimum-tokens 30 -d src --language java > cpd.txt || echo "kod=$?"
head -1 cpd.txt
# oczekiwane: kod=4
# oczekiwane: duplication in the following files
```

Próg 50–100 tokenów do przeglądu, w CI raczej 100 (mniej szumu). `--format csv` albo `xml` daje
raport do skryptu. Duplikaty w wielu językach naraz z raportem HTML — `jscpd`.

### Wyjątek NOPMD i pamięć podręczna

```bash przepis
printf 'public class P {\n  void m() { int x = 1; } // NOPMD - zmienna dla debugera\n  void n() { int y = 2; }\n}\n' > P.java
# opcja-spoza-pomocy: --no-progress — pomoc pmd check podaje ją jako --[no-]progress
pmd check -d P.java -R category/java/bestpractices.xml --cache pmd.cache --no-progress -r r.txt || true
grep -c UnusedLocalVariable r.txt
test -s pmd.cache && echo "cache zapisany"
# oczekiwane: 1
# oczekiwane: cache zapisany
```

`// NOPMD - powód` wycisza zgłoszenia w jednym wierszu; reguły, których zespół nie stosuje, usuń we
własnym zestawie XML zamiast mnożyć komentarze. `--cache PLIK` przyspiesza kolejne przebiegi w CI;
bez `--cache` ani `--no-cache` PMD ostrzega o braku analizy przyrostowej.

## Własny zestaw reguł

```xml
<?xml version="1.0"?>
<ruleset name="zespol" xmlns="http://pmd.sourceforge.net/ruleset/2.0.0">
  <description>Reguły zespołu</description>
  <rule ref="rulesets/java/quickstart.xml">
    <exclude name="NoPackage"/>
  </rule>
  <rule ref="category/java/design.xml/CyclomaticComplexity">
    <properties><property name="methodReportLevel" value="15"/></properties>
  </rule>
</ruleset>
```

Trzymaj go w repozytorium projektu i podawaj `-R zespol.xml`.

## Pułapki

- **Raport na stdout** wyłącza pasek postępu z ostrzeżeniem — zapisuj `-r PLIK` albo dodaj `--no-progress`.
- **`quickstart` zawiera reguły stylu**, więc poprawny funkcjonalnie kod też daje kod 4.
- **Kotlin bez `--aux-classpath`** — reguły wymagające typów nie działają (ostrzeżenie w logu);
  styl i zapachy Kotlina lepiej sprawdza `detekt`.
- **Kod 5** oznacza pliki, których PMD nie sparsował — sprawdź `--use-version` języka albo kodowanie `-e`.
- **Nie wykrywa przepływu między metodami** (np. `null` zwrócony z jednej metody i użyty w drugiej) —
  do tego `infer` albo `spotbugs`.

## Kiedy nie pmd

- błędy w skompilowanych klasach i JAR bez źródeł — `spotbugs`; podatności — `findsecbugs`;
- styl i formatowanie Javy — `checkstyle`; Kotlin — `detekt`, `ktlint`;
- automatyczne poprawki — `openrewrite`; duplikaty wielojęzyczne z raportem HTML — `jscpd`.

## Pliki paczki

- `assets/Faktury.java` — klasa z niezamkniętymi zasobami, `String ==`, SQL z parametru i nieużywanym
  polem; użyj jej do próby reguł albo porównania narzędzi.
- `references/porownanie-narzedzi-jvm.md` — który problem wykryje PMD, SpotBugs, findsecbugs, infer
  (pomiar na `Faktury.java`); czytaj przy wyborze narzędzia do przeglądu kodu JVM.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pmd` · danaco-id-0817 · plik `SKILL.md`
