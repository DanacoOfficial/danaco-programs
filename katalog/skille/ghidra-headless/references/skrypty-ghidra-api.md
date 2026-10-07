# ghidra-headless — pełna tabela flag i ściągawka API skryptów

Materiał uzupełniający do `SKILL.md`. Sekcja 4 głównego pliku opisuje flagi używane w
przepisach; tu jest pełna synopsis z `ghidra-headless -help` (wersja 12.1.4) razem z flagami
nieużywanymi w przepisach (bo dotyczą scenariuszy poza zasięgiem piaskownicy — repozytorium
współdzielone Ghidra Server) oraz krótka ściągawka klas/metod API `GhidraScript` faktycznie
użytych w skryptach `scripts/EksportDekompilacji.java` i `scripts/ListaFunkcji.java`.

## Pełna synopsis (`ghidra-headless -help`)

```
analyzeHeadless <project_location> <project_name>[/<folder_path>]
    | ghidra://<server>[:<port>]/<repository_name>[/<folder_path>]
  [[-import [<directory>|<file>]+] | [-process [<project_file>]]]
  [-preScript <ScriptName>] [-postScript <ScriptName>]
  [-scriptPath "<path1>[;<path2>...]"] [-propertiesPath "<path1>[;<path2>...]"]
  [-scriptlog <path>] [-log <path>]
  [-overwrite] [-mirror] [-recursive] [-readOnly] [-deleteProject] [-noanalysis]
  [-processor <languageID>] [-cspec <compilerSpecID>]
  [-analysisTimeoutPerFile <sekundy>]
  [-keystore <KeystorePath>] [-connect [<userID>]] [-p] [-commit ["<komentarz>"]] [-okToDelete]
  [-max-cpu <liczba>] [-librarySearchPaths <path1>[;<path2>...]]
  [-loader <nazwa>] [-loader-<argument> <wartość>]
```

### Flagi opisane i przetestowane w SKILL.md (sekcja 4 i przepisy 1–15)

`-import`, `-process`, `-postScript`, `-preScript`, `-scriptPath`, `-deleteProject`, `-overwrite`,
`-readOnly`, `-noanalysis`, `-max-cpu`, `-analysisTimeoutPerFile`, `-processor`, `-loader`, `-log`.

### Flagi dotyczące repozytorium Ghidra Server (`ghidra://...`) — poza zasięgiem piaskownicy

Piaskownica agenta Nexusa nie ma dostępu do prywatnych portów/usług poza pośrednikiem HTTP(S) na
80/443 (patrz sekcja 3 `SKILL.md`), więc protokół `ghidra://` (własny port TCP serwera Ghidra,
zwykle 13100) **nie jest osiągalny** — te flagi mają sens tylko przy współpracy wielu analityków
nad wspólnym repozytorium Ghidra Server, poza zakresem tego skilla:

| Flaga | Znaczenie |
|---|---|
| `-mirror` | Tworzy „lustrzaną" kopię repozytorium serwerowego lokalnie — wymaga `ghidra://`. |
| `-recursive` | Przetwarza podkatalogi repozytorium rekurencyjnie. |
| `-keystore <ścieżka>` | Magazyn kluczy PKI do uwierzytelnienia wobec serwera Ghidra. |
| `-connect [<użytkownik>]` | Łączy się z serwerem Ghidra jako podany użytkownik. |
| `-p` | Wymusza monit o hasło przy `-connect` (nieistotne headless bez terminala interaktywnego). |
| `-commit ["<komentarz>"]` | Zatwierdza zmiany z powrotem do repozytorium serwerowego. |
| `-okToDelete` | Zezwala na usunięcie plików podczas operacji na repozytorium serwerowym. |
| `-propertiesPath` | Dodatkowe ścieżki do plików właściwości skryptów (rzadko potrzebne lokalnie). |
| `-scriptlog <plik>` | Osobny plik dziennika samych komunikatów skryptów (`println`), niezależny od `-log`. |
| `-cspec <ID>` | Wymusza konkretną specyfikację kompilatora (razem z `-processor`, dla niestandardowych ABI). |
| `-librarySearchPaths` | Dodatkowe katalogi wyszukiwania bibliotek przy rozwiązywaniu importów zewnętrznych. |
| `-loader-<argument>` | Parametry specyficzne dla wybranego loadera (np. adres bazowy dla surowego firmware). |

## Ściągawka API `GhidraScript` (użyte i sprawdzone działaniem)

Każdy skrypt `-postScript`/`-preScript` dziedziczy po `ghidra.app.script.GhidraScript` i
implementuje `run()`. Poniższe elementy są dostępne bez dodatkowego importu (pola/metody klasy
bazowej) albo przez standardowe importy Ghidry pokazane obok.

### Pola/metody klasy bazowej `GhidraScript`

| Element | Do czego |
|---|---|
| `currentProgram` | Referencja do aktualnie otwartego/importowanego programu (`Program`). |
| `monitor` | `TaskMonitor` — przekazuj do długich operacji (np. `decompileFunction(f, timeout, monitor)`), sprawdzaj `monitor.isCancelled()` w pętlach. |
| `println(String)` | Log widoczny w wyjściu `ghidra-headless` (prefiks `NazwaSkryptu.java>`). |
| `getScriptArgs()` | `String[]` — argumenty podane po nazwie skryptu w `-postScript`/`-preScript`. |
| `askFile(String tytuł, String etykietaPrzycisku)` | W GUI: okno wyboru pliku. **W headless: zwraca kolejny argument z `getScriptArgs()`** (przetestowane, `SKILL.md` przepis 9). |
| `askString`, `askInt`, `askDirectory`, `askChoice`, `askYesNo` | Analogicznie jak `askFile` — w headless konsumują kolejne argumenty pozycyjnie. |
| `state` | Dostęp do `PluginTool`/env skryptu w trybie GUI — w headless zwykle nieużywane bezpośrednio. |

### `ghidra.program.model.listing.*` — iteracja po funkcjach

```java
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;

FunctionIterator iter = currentProgram.getListing().getFunctions(true); // true = od adresu najniższego
while (iter.hasNext() && !monitor.isCancelled()) {
    Function f = iter.next();
    f.getName();                       // nazwa (oryginalna z DWARF albo FUN_XXXXXXXX)
    f.getEntryPoint();                 // adres wejścia (Address)
    f.getBody().getNumAddresses();     // przybliżony rozmiar funkcji w bajtach
    f.getParameterCount();             // liczba parametrów wg aktualnego sygnatury
}
```
Użyte w `scripts/ListaFunkcji.java` i `scripts/EksportDekompilacji.java`.

### `ghidra.app.decompiler.*` — dekompilacja programowa

```java
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;

DecompInterface decompiler = new DecompInterface();
decompiler.openProgram(currentProgram);
DecompileResults wynik = decompiler.decompileFunction(funkcja, 30, monitor); // limit 30 s/funkcję
if (wynik != null && wynik.decompileCompleted()) {
    String pseudoC = wynik.getDecompiledFunction().getC();
}
decompiler.dispose(); // zwolnij zasoby dekompilatora po zakończeniu
```
Użyte w `scripts/EksportDekompilacji.java`. `decompileFunction` może zwrócić wynik z
`decompileCompleted() == false` dla trudnych/uszkodzonych funkcji (np. thunki PLT, patrz
ostrzeżenia `EXTERNAL block location` w logu) — zawsze sprawdzaj ten warunek przed odczytaniem
`getDecompiledFunction()`, inaczej `NullPointerException`.

### `ghidra.program.model.symbol.*` — symbole (użyte pośrednio przez wbudowany `CountSymbolsScript`)

```java
import ghidra.program.model.symbol.SymbolTable;
import ghidra.program.model.symbol.SymbolIterator;

SymbolTable st = currentProgram.getSymbolTable();
SymbolIterator iter = st.getSymbolIterator(true);
while (iter.hasNext()) {
    println(iter.next().getName());
}
```

### Zapis do pliku — wzorzec użyty w obu własnych skryptach

```java
import java.io.PrintWriter;

String sciezkaWyjscia = getScriptArgs().length > 0 ? getScriptArgs()[0] : "domyslna.txt";
try (PrintWriter zapis = new PrintWriter(sciezkaWyjscia)) {
    zapis.println("...");
}
```
Ścieżka względna jest liczona od katalogu, z którego uruchomiono `ghidra-headless` (bieżący
katalog roboczy procesu), nie od katalogu projektu ani katalogu skryptu — w praktyce najbezpieczniej
podawać ścieżki bezwzględne (tak jak robi `scripts/analizuj.sh`).

## Gdzie szukać dalej

Pełna lista wbudowanych skryptów: `find $GHIDRA_HOME/Ghidra -path "*/ghidra_scripts/*.java"` (setki
pozycji pogrupowanych wg `Features`/`Processors`/`Debug`) — każdy ma nagłówek `//@category` i
komentarz opisujący działanie na początku pliku, czytelny bez uruchamiania GUI. Dokumentacja
formalna API: `analyzeHeadlessREADME.html` w katalogu `support/` instalacji (przykłady wywołań,
uwagi o `$GHIDRA_HOME`/`$USER_HOME` w ścieżkach skryptów) oraz javadoc API spakowany w dystrybucji:
`docs/GhidraAPI_javadoc.zip` w katalogu instalacji (potwierdzone: plik obecny w
`ghidra_12.1.4_PUBLIC/docs/`) — rozpakuj do katalogu roboczego zadania, jeśli potrzebny pełny
przegląd klas poza tymi użytymi w tej ściągawce.
