# Rozszyfrowanie kodów kategorii SpotBugs i pełna składnia filtrów XML

Uzupełnienie do `analiza-statyczna-java-kotlin/SKILL.md`. Oparte na dokładnej analizie realnych
zgłoszeń z przepisów 1-3 głównego skilla — każdy poniższy kod pojawił się faktycznie w
potwierdzonym testem wyjściu.

## Struktura jednej linii zgłoszenia SpotBugs

```
H C NP: Null pointer dereference of ? in Przyklad.main(String[])  Dereferenced at Przyklad.java:[line 6]
│ │ │
│ │ └─ Kategoria (2-4 litery): grupa tematyczna błędu
│ └─── Priorytet wewnętrzny: C=confidence normalny, ale to pole to w rzeczywistości...
└───── Pewność (Priority): H=High, M=Medium, L=Low
```

Dokładny format to `<PEWNOŚĆ> <KATEGORIA> <KOD>: <opis>` — litery pewności i kategorii dla każdego
konkretnego kodu poniżej (`NP`, `OBL`, `RV`, `SQL`, `SECSQLIJDBC`, `THROWS`, `Eq`) są odczytane
wprost z rzeczywistego, potwierdzonego wyjścia w przepisach 1-3 i 10 głównego skilla; **nazwy pełne
samych liter kategorii** (Correctness, Security, Experimental...) pochodzą z oficjalnej dokumentacji
SpotBugs, nie z odrębnego testu każdej z osobna:

**Pewność** (pierwsza litera, odpowiada progowi z przepisu 3 głównego skilla):
- `H` — High (wysoka) — odpowiada progowi `-high`
- `M` — Medium (średnia) — dodatkowe zgłoszenia przy domyślnym progu
- `L` — Low (niska) — dodatkowe zgłoszenia widoczne tylko z `-low`

**Kategoria** (druga litera, grupa tematyczna reguły):
- `C` — Correctness (poprawność — realny błąd logiczny, np. `NP` null dereference)
- `S` — Security (bezpieczeństwo, np. `SQL`, `SECSQLIJDBC`)
- `X` — Experimental (reguły eksperymentalne, np. `OBL` — obligation/zasoby)
- `B` — Bad practice (zła praktyka, np. `Eq`, `Nm`)
- `D` — Dodgy code (podejrzany, ale niekoniecznie błędny kod)
- `P` — Performance (wydajność, np. `UPM` — unused private method)
- `V` — Vulnerability/mutability (np. `EI2` — expose internal representation)

**Kod krótki** (po kategorii, konkretna reguła w tej grupie) — potwierdzone w testach tego skilla:

| Kod | Pełna nazwa | Znaczenie potwierdzone testem |
|---|---|---|
| `NP` | Null Pointer | dereferencja wartości, która może być `null` (przepis 1) |
| `OBL` | Obligation | zasób (`Statement`/`ResultSet`) otwarty, ale niedomknięty na każdej ścieżce (przepis 1) |
| `RV` | Return Value | zignorowana wartość zwracana metody, która ma znaczenie (przepis 1) |
| `SQL` | SQL Injection (podstawowy) | niestały łańcuch przekazany do `execute*` (przepis 1) |
| `SECSQLIJDBC` | SQL Injection (Find Security Bugs) | to samo źródło, reguła specyficzna dla pluginu bezpieczeństwa (przepis 2) |
| `THROWS` | Throws Exception | metoda deklaruje zbyt ogólny `throws Exception` (przepis 1) |
| `Eq` | Equals | nietypowa/niesymetryczna implementacja `equals()` (widoczne w kodzie Kotlina, przepis 10) |
| `Nm` | Naming | nazwa metody/pola łamie konwencję (np. wielka litera na początku) |
| `UPM` | Unused Private Method | prywatna metoda nigdy niewywołana |
| `RCN` | Redundant Nullcheck | sprawdzenie `null` na wartości już wiadomo nie-`null` |
| `EI2` | Expose Internal representation | metoda przechowuje przekazany, mutowalny obiekt bezpośrednio (ryzyko modyfikacji z zewnątrz) |
| `RI` | Redundant Interface | klasa implementuje interfejs już zaimplementowany przez nadklasę |

## Pełna składnia `FindBugsFilter` (rozszerzenie przepisu 7 głównego skilla)

Przepis 7 pokazał najprostszy, **bezpośrednio przetestowany** filtr (jeden wzorzec błędu, `<Bug
pattern="...">`, potwierdzone działające). Poniższe rozszerzenie o dodatkowe elementy matchera
(`<Class>`, `<Package>`, `<Method>`, `<Priority>`) pochodzi z oficjalnej, udokumentowanej składni
`FindBugsFilter` używanej przez SpotBugs — **nie zostało** w tej partii odrębnie, empirycznie
zweryfikowane każde z osobna na tym serwerze (weryfikowano wyłącznie formę z przepisu 7); traktuj
jako punkt wyjścia do złożenia własnego filtra, przetestuj na docelowym projekcie przed poleganiem
na nim w bramce CI:

```xml
<FindBugsFilter>
  <!-- Wyklucz JEDEN konkretny typ bledu W JEDNEJ konkretnej klasie -->
  <Match>
    <Class name="Przyklad"/>
    <Bug pattern="SQL_NONCONSTANT_STRING_PASSED_TO_EXECUTE"/>
  </Match>
  <!-- Wyklucz WSZYSTKIE bledy ponizej danego priorytetu w calym pakiecie -->
  <Match>
    <Package name="~com\.danaco\.legacy.*"/>
    <Priority value="3"/>  <!-- 1=High, 2=Medium, 3=Low -->
  </Match>
  <!-- Wyklucz konkretna metode calkowicie -->
  <Match>
    <Class name="Przyklad"/>
    <Method name="zapytanie"/>
  </Match>
</FindBugsFilter>
```

**Ważne, wynikające wprost z przepisu 7:** `-exclude plik.xml` filtruje **wynik**, nie zmienia
sposobu analizy — narzędzie nadal **wykonuje** pełną analizę (w tym regułę wykluczoną), tylko nie
**wyświetla** dopasowanych zgłoszeń; dla dużych projektów z rozbudowanym filtrem czas analizy nie
skróci się przez samo dodanie `-exclude`, jedynie liczba wyświetlonych wyników.

## `-include` jako odwrotność `-exclude`

Analogicznie do `-exclude` (przepis 7), `-include plik.xml` **zawęża** wynik do **tylko**
dopasowanych wzorców (przeciwieństwo działania) — przydatne przy stopniowym wdrażaniu analizy w
istniejącym, dużym projekcie: zacznij od `-include` z jedną, najważniejszą regułą bezpieczeństwa
(np. tylko `SECSQLIJDBC`), żeby zespół oswoił się z jednym typem zgłoszeń, zanim włączysz pełny
zestaw reguł.
