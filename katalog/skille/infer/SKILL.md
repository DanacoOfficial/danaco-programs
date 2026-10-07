---
name: infer
description: "Infer 1.3 (Meta): międzyproceduralna analiza statyczna C, C++, Objective-C i Javy — dereferencje null, wycieki pamięci i zasobów, przepełnienia buforów (--bufferoverrun), wyścigi danych (RacerD), z przechwyceniem kompilacji (infer run -- clang/javac/make/mvn), raportem JSON i reportdiff do pokazywania tylko NOWYCH błędów. Sięgaj przy „znajdź null i wycieki w kodzie C/Java”, „analiza statyczna przed wydaniem”, „czy ta zmiana wprowadza nowe błędy”, „wyścigi w klasie Javy”."
---

# Infer — błędy wykonania znajdowane statycznie

## 1. Kiedy Infer

| Pytanie | Infer | Inne narzędzia |
|---|---|---|
| Null, wycieki (pamięć, pliki, połączenia) przez granice funkcji | **tak** — analiza międzyproceduralna | clang-analyzer (C/C++), SpotBugs (Java) |
| Przepełnienie tablicy z wartościami przekazywanymi z wywołania | `--bufferoverrun` | ASan (dynamicznie, skill `clang`) |
| Wyścig danych w klasie Javy | RacerD (domyślnie) | TSan (C/C++), testy obciążeniowe |
| Styl, konwencje | nie | clang-tidy, PMD, checkstyle, detekt |
| Kotlin, Go, Rust, Python | nie | detekt, nilaway, clippy, mypy |

Infer nie zastępuje testów ani sanitizerów: znajduje błędy na ścieżkach, których testy nie
przechodzą, ale zgłasza tylko to, co umie udowodnić — brak zgłoszeń nie dowodzi poprawności.

Wersja (02.10.2026): `Infer v1.3.0`, w PATH.

## 2. Przepis: C — null i wyciek przez dwie funkcje (sprawdzone 02.10.2026)

```c
struct wpis *nowy(const char *s) {
  struct wpis *w = malloc(sizeof *w);
  w->nazwa = strdup(s);          /* brak sprawdzenia malloc */
  w->n = 0;
  return w;
}
int policz(const char *s) {
  struct wpis *w = nowy(s);
  int d = dlugosc(w->nazwa);
  return d;                      /* wyciek */
}
```

```bash
infer run --no-progress-bar -- clang -c k.c        # 0,38 s
```

```
Found 2 issues
  Null Dereference(NULLPTR_DEREFERENCE): 1   — `w` could be null (null value originating from line 5) and is dereferenced (linia 6)
  Memory Leak(MEMORY_LEAK_C): 1              — malloc … indirectly via call to `nowy()` on line 12 is not freed (linia 13)
```

Zwróć uwagę: zgłoszono **jeden** wyciek (struktury), choć wyciekał też `w->nazwa` z `strdup` —
Infer raportuje pierwszy dowiedziony problem na ścieżce. Po naprawie przeanalizuj ponownie: kolejne
błędy mogą się ujawnić.

### Raport do dalszej obróbki

```bash
python3 -c "
import json
for i in json.load(open('infer-out/report.json')):
    print(i['bug_type'], i['file'], i['line'], i['severity'], i['qualifier'])"
```

Pola: `bug_type`, `severity` (`ERROR`/`WARNING`), `file`, `line`, `qualifier` (opis), `bug_trace`
(kroki ścieżki — do zrozumienia, skąd przyszła wartość). `infer explore` przegląda zgłoszenia ze
śladem w terminalu.

## 3. Tylko nowe błędy: reportdiff (sprawdzone)

```bash
infer run -- clang -c k.c && cp -r infer-out przed        # stan przed zmianą (np. gałąź main)
# … zmiana kodu (tu: sprawdzenie malloc, free) …
infer run -- clang -c k.c                                  # „No issues found”
infer reportdiff --report-current infer-out/report.json --report-previous przed/report.json
# infer-out/differential/{fixed,introduced,preexisting}.json → fixed 2, introduced 0, preexisting 0
```

W CI na PR: bramką jest **`introduced.json` pusty**. Stary dług (`preexisting`) nie blokuje
pracy, a naprawy widać w `fixed`. To jedyny realny sposób wprowadzenia Infera do dużego, starego
projektu.

## 4. Java (sprawdzone)

```java
static Map<String, String> m = new HashMap<>();
static String opis(String k) { return m.get(k); }
public static int dl(String k) { return opis(k).length(); }
```

```bash
infer run --no-progress-bar -o out-j -- javac -d klasy Konto.java     # 1,6 s
# Konto.java:6: error: Null Dereference(NULLPTR_DEREFERENCE)  — Map.get może zwrócić null
```

Projekty: `infer run -- mvn clean compile` / `infer run -- ./gradlew clean build` — **zawsze z
`clean`**, bo Infer analizuje tylko pliki faktycznie kompilowane w przechwyconej budowie (jak
scan-build). Dla C/C++ z `compile_commands.json`: `infer run --compilation-database compile_commands.json`.

Wyścigi (RacerD, z poprzedniej wersji skilla, 28.09.2026): metoda `synchronized` i druga bez
synchronizacji piszące to samo pole → `THREAD_SAFETY_VIOLATION … Unprotected write`; pole nigdzie
niesynchronizowane — brak zgłoszenia (RacerD ocenia klasy, które deklarują wielowątkowość przez
`synchronized`/`@ThreadSafe`). Adnotuj klasy współdzielone `@ThreadSafe`, by analiza je objęła.

Przepełnienie (`--bufferoverrun`, 28.09.2026): pętla `i <= rozmiar` po tablicy 10 elementów →
`BUFFER_OVERRUN_L2 … Offset: [0, 10] Size: 10 by call to suma_tablicy` — z wartością przeniesioną
z wywołania.

## 5. Jak pracować ze zgłoszeniami

1. Najpierw `ERROR` (null, wyciek, przepełnienie), potem `WARNING`.
2. Dla każdego: czytaj `bug_trace` od źródła wartości do użycia; poprawka u źródła (np. funkcja nie
   zwraca `NULL` bez sygnału błędu) zwykle usuwa kilka zgłoszeń naraz.
3. Fałszywy alarm (niezmiennik niewidoczny dla analizy): jawne sprawdzenie albo adnotacja
   `@Nullable`/`@NonNull` (Java) — nie globalne wyłączanie typu błędu.
4. Po poprawkach — ponowna analiza i `reportdiff` (czy nic nie doszło), potem testy/sanitizery.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „No issues found” na projekcie, który ma błędy | budowa nic nie skompilowała (sprawdzone: `infer run -- make` po zbudowaniu — „No issues found”, po usunięciu `k.o` — „Found 1 issue”) | `clean` przed `infer run` |
| analiza nie widzi plików | polecenie budowy nieprzechwytywalne (np. skrypt wołający kompilator pośrednio) | `--compilation-database` albo bezpośrednie wywołanie kompilatora |
| za mało zgłoszeń przepełnień | `bufferoverrun` nie jest domyślnie włączony | `--bufferoverrun` |
| brak zgłoszeń wyścigów | klasa nie wygląda na wielowątkową | `@ThreadSafe`, `synchronized` w klasie |
| setki starych zgłoszeń blokują CI | brak bazy odniesienia | `reportdiff`, bramka na `introduced` |
| katalog `infer-out` nadpisany | domyślny `-o infer-out` | `-o out-przed`, `-o out-po` |

## 7. Łączenie z innymi programami

- `clang`, `clang-narzedzia` — sanitizery, clang-tidy, scan-build dla C/C++.
- `analiza-statyczna-java-kotlin` — SpotBugs/PMD dla Javy (styl i wzorce błędów); Infer — ścieżki null/wycieki.
- `debugery-natywne` — potwierdzenie błędu na żywym programie.
- Tryb reaktywny i analiza liveness: `references/tryb-reaktywny-i-liveness.md`.

Licencja: Infer — MIT.
