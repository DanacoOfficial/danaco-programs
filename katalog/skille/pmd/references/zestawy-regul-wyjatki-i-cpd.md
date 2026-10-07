---
skill: pmd
danaco-id: danaco-id-0817
program: pmd
plik: references/zestawy-regul-wyjatki-i-cpd.md
temat: "Zestawy reguł PMD, wyjątki NOPMD, pamięć podręczna, kody wyjścia, wykrywanie duplikatów CPD"
---

# Zestawy reguł, wyjątki, cache i CPD

## Kiedy czytać ten plik

Czytaj go, gdy `pmd check` zgłasza więcej reguł, niż zespół chce egzekwować, gdy trzeba ustawić wyjątek,
gdy analiza ma działać w CI z pamięcią podręczną, gdy zależy Ci na kodach wyjścia albo gdy szukasz
skopiowanego kodu poleceniem `pmd cpd`.

## Zestaw reguł jest obowiązkowy

Polecenie `pmd check` wymaga opcji `-R` z zestawem reguł. Bez `-R` kończy się błędem.

```bash
pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache
```

| Opcja | Znaczenie |
|---|---|
| `check` | podpolecenie analizy |
| `-d ścieżka` | plik albo katalog ze źródłami |
| `-R zestaw` | zestaw reguł; przykład `rulesets/java/quickstart.xml` |
| `-f text` | format raportu tekstowy |
| `--no-cache` | wyłącza analizę przyrostową |
| `--cache plik` | pamięć podręczna analizy przyrostowej |
| `-r plik` | zapis raportu do pliku |

### Zestaw `quickstart`

`rulesets/java/quickstart.xml` jest zestawem szybkiego startu. Zawiera także reguły stylu, dlatego „czysty”
kod funkcjonalnie może mimo to dawać kod wyjścia 4. Jeżeli zespół nie stosuje wszystkich reguł, przygotuj
własny zestaw: kopię `quickstart.xml` bez reguł, których zespół nie stosuje.

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | brak naruszeń |
| 1 | błąd narzędzia |
| 4 | znaleziono naruszenia |

W CI kod 4 jest sygnałem, że bramka nie przeszła. Kod 1 oznacza problem z uruchomieniem, na przykład
zły zestaw reguł albo brak plików.

## Pamięć podręczna i pasek postępu

- Bez `--no-cache` i bez `--cache plik` PMD wypisuje ostrzeżenie o braku analizy przyrostowej.
- W CI podaj `--cache $TMPDIR/pmd.cache`, żeby kolejne uruchomienia analizowały tylko zmienione pliki.
- Raport na standardowe wyjście wyłącza pasek postępu z ostrzeżeniem. Do pliku zapisuj `-r raport.txt`.

## Przykład z rejestru

Polecenie `pmd check -d A.java -R rulesets/java/quickstart.xml --no-cache` zgłosiło `NoPackage` i
`UnusedLocalVariable` („Found 2 violations”).

## Wyjątki

| Sposób | Użycie |
|---|---|
| komentarz `// NOPMD - powód` w wierszu | pojedyncze, uzasadnione naruszenie |
| własny zestaw reguł XML | reguły, których zespół nie stosuje |

Zasady:

1. Zawsze podawaj powód w komentarzu `NOPMD`.
2. Wyjątek dotyczy jednego wiersza, nie całego pliku.
3. Reguły, których zespół nie stosuje wcale, usuń z własnego zestawu zamiast dodawać wiele `NOPMD`.

## Duplikaty: `pmd cpd`

```bash
pmd cpd --minimum-tokens 50 -d src --language java
```

| Opcja | Znaczenie |
|---|---|
| `--minimum-tokens n` | minimalna długość powielonego fragmentu w tokenach |
| `-d ścieżka` | katalog ze źródłami |
| `--language język` | język analizowanych źródeł |

Progi: 50 do 100 tokenów dla przeglądu, w CI raczej 100 (mniej szumu). Dla wielu języków naraz w jednym
przebiegu służy `jscpd`.

## Wdrożenie w istniejącym projekcie

1. Pierwszy przebieg zapisz jako stan wyjściowy.
2. Egzekwuj w CI tylko zgłoszenia nowe względem stanu wyjściowego.
3. Wyjątki przeglądaj razem z właścicielem kodu; wyjątek bez powodu usuń.
4. Kolejne reguły włączaj partiami, żeby zespół nie zasypał się zgłoszeniami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pmd` · danaco-id-0817 · plik `references/zestawy-regul-wyjatki-i-cpd.md`
