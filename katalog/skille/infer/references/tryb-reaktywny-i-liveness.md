# `--reactive` (analiza przyrostowa) i `--liveness` (martwe zapisy) — dodatkowe testy

Uzupełnienie do `infer/SKILL.md`. Testy w `infer/proby/`.

## `--reactive`: powtarzalne uruchomienia na tym samym katalogu wyników

```
$ infer run -o infer-out-reactive --reactive -- javac Przyklad.java
Found 1 issue
  Null Dereference(NULLPTR_DEREFERENCE): 1
$ infer run -o infer-out-reactive --reactive -- javac Przyklad.java
Found 1 issue
  Null Dereference(NULLPTR_DEREFERENCE): 1
```
**Wynik potwierdzony testem:** `--reactive` pozwala uruchomić `infer run` **wielokrotnie na tym
samym katalogu wyników** (`-o infer-out-reactive`) bez błędu i bez konieczności ręcznego czyszczenia
`capture.db`/`results.db` między przebiegami — drugi przebieg (bez żadnej zmiany w kodzie źródłowym
między wywołaniami) zakończył się identycznym wynikiem. To, co ta partia testów **potwierdza**, to
że tryb reaktywny nie psuje się przy powtórnym użyciu tego samego katalogu; **nie potwierdza**
(brak dostępnych w tym teście metryk czasu/logów wewnętrznych) rzeczywistego przyspieszenia dzięki
analizie tylko zmienionych plików — do zweryfikowania osobno przy realnym, większym projekcie z
mierzonym czasem między przebiegami przy zmianie pojedynczego pliku.

## `--liveness`: nie jest prostym „ostrzeżeniem o nieużywanej zmiennej"

```java
public static void main(String[] args) {
    int niewykorzystana = 42;
    System.out.println("Danaco");
}
```
```
$ infer run --liveness -- javac Martwa.java
  No issues found
```
**Potwierdzona testem, przeciwna do intuicji nazwy obserwacja:** zmienna lokalna przypisana i
**nigdy więcej nieużyta** (klasyczny przypadek „unused variable" w innych linterach, np. `javac
-Xlint`/IDE) **nie** została zgłoszona przez checker `--liveness` w tym prostym przykładzie. Nazwa
`--liveness` (analiza żywotności zmiennych, „dead store" — przypisanie wartości, która zostaje
nadpisana lub wychodzi poza zasięg zanim ktokolwiek ją odczyta) **nie jest tożsama** z popularnym
pojęciem „unused variable warning" ze zwykłych linterów — potwierdzone empirycznie, że na tym
konkretnym, minimalnym przykładzie różnica (jeśli occuruje w tej wersji Infer dla tego wzorca kodu)
skutkuje ciszą, nie ostrzeżeniem. **Praktyczny wniosek:** nie polegaj na `infer --liveness` jako
zamienniku standardowych ostrzeżeń kompilatora/IDE o nieużywanych zmiennych — testuj bezpośrednio
na docelowym wzorcu kodu przed założeniem, że dany checker Infer pokrywa dokładnie to, co sugeruje
jego nazwa; nazwy checkerów Infer opisują wewnętrzny mechanizm analizy (żywotność w grafie przepływu
danych), nie zawsze wprost odpowiadają powszechnym nazwom ostrzeżeń z innych narzędzi.

## Potwierdzona testem, poprawnie zweryfikowana pułapka: kod wyjścia `infer run` zawsze `0`

```
$ infer run -- gcc -c przyklad.c > wyjscie.txt 2>&1
$ echo $?
0
$ cd czysty && infer run -- gcc -c czysty.c > wyjscie2.txt 2>&1
$ echo $?
0
```
**Wynik potwierdzony testem (przekierowanie do pliku, bez potoku pośredniczącego — patrz
metodologiczna uwaga w skillach `dotnet-sdk`/`ace` o pułapce `$?` po `| tail`):** `infer run`
kończy się kodem wyjścia **`0` niezależnie od tego, czy znaleziono problemy**, zarówno na kodzie z
dwoma realnymi błędami (SKILL.md przepis 2), jak i na kodzie w pełni czystym (SKILL.md przepis 3).
Ten sam wzorzec co w `ace check`/`ace` bez `-E` i `marimo check` (odpowiednie skille tego rejestru)
— **kod wyjścia procesu nie niesie informacji o wyniku analizy**, jedyny wiarygodny sposób
zbudowania bramki CI to parsowanie `report.json`/`report.txt` (SKILL.md przepis 5) i jawne
ustawienie kodu wyjścia skryptu opakowującego (`exit 1` gdy `len(problemy) > 0`), nie poleganie na
`$?` samego `infer run`.
