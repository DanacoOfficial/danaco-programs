---
skill: openrewrite
danaco-id: danaco-id-0809
program: openrewrite
plik: references/semantyka-i-bledy.md
temat: "Przegląd semantyki łatki OpenRewrite i diagnoza błędów"
---

# Przegląd semantyki łatki OpenRewrite i diagnoza błędów

## Kiedy czytać ten plik

Czytaj go przed zastosowaniem `run` na kodzie, który ma testy integracyjne albo frameworki z refleksją, gdy po zmianie padają testy oraz gdy `dryRun` kończy się błędem lub nie daje łatki.
Przepisy zachowują składnię, nie zawsze zachowanie.

## Procedura

1. Czysty stan: `git status` pusty i osobna gałąź; zmiana automatyczna to osobny commit bez ręcznych poprawek (łatwy przegląd i `git revert`).
2. Punkt odniesienia: kompilacja i testy przechodzą przed zmianą. Gdy nie przechodzą, napraw to najpierw.
3. Podgląd: `openrewrite dryRun`; łatka w `target/rewrite/rewrite.patch`, policz pliki i przejrzyj.
4. Przegląd semantyki (niżej), potem `run`, kompilacja, testy, linter i formater projektu.
5. Idempotencja: drugie `dryRun` ma napisać `Applying recipes would make no changes`; jeśli nadal zmienia, przepis jest nieidempotentny.
6. Raport: przepis, liczba plików, wynik testów przed i po, lista zmian semantycznych dla recenzenta. `scripts/refaktor-java.sh` wykonuje kroki 1–5.

## Zmiany, które zmieniają zachowanie

Próba na klasie z `new ArrayList<String>()`, `if (…) return true; else return false;`, `new Integer(…)` i `s.equals("")` (zestaw `CommonStaticAnalysis`, łatka 1 plik, +5 −8 wierszy):

```diff
-    private List<String> wpisy = new ArrayList<String>();
+    private final List<String> wpisy = new ArrayList<>();
-        if (wpisy.size() == 0) { return true; } else { return false; }
+        return wpisy.isEmpty();
-        Integer w = new Integer(s.length());
-        if (s.equals("")) return 0;
+        Integer w = Integer.valueOf(s.length());
+        if ("".equals(s)) {
+            return 0;
+        }
```

- `s.equals("")` na `"".equals(s)`: dla `s == null` wcześniej był `NullPointerException`, teraz wynik `false` i kod idzie dalej.
- `final` na polu łamie kod, który pole przypisuje przez refleksję (frameworki wstrzykiwania zależności, serializacja): testy integracyjne obowiązkowe.
- `AutoFormat` i zmiany stylu dotykają setek plików: osobny commit.

## Objawy, przyczyny, naprawy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Could not find goal '--version' in plugin …rewrite-maven-plugin` | flagi GNU trafiają do Mavena jako cel | `openrewrite help` |
| `Recipe(s) not found: org.openrewrite.java.cleanup.…` | stara nazwa pakietu | `org.openrewrite.staticanalysis.…`, sprawdź `discover` |
| `dryRun` bez łatki, choć zmiany oczekiwane | przepis nie pasuje do wersji (np. już Java 21) albo zły moduł | `discover`, dokładna nazwa w `-Drewrite.activeRecipes`, `-pl moduł` |
| `illegal character` przy kompilacji po dopisaniu komentarzy | znaki spoza ASCII w nagłówku pliku `.java` w złym komentarzu | komentarz `//` albo `/* */` |
| łatka z setkami plików | przepis typu `AutoFormat` albo różny styl projektu | osobny commit formatowania |
| testy padają po `run` | zmiana semantyki (null, `final`, kolejność) | przejrzyj łatkę, popraw ręcznie w osobnym commicie |
| `openrewrite --help` kończy się BUILD FAILURE | Maven traktuje opcję jak cel | `openrewrite help` |
| pamięć POM trafia do `~/.rewrite-cache` | stara wersja nakładki | nakładka z `bin/` kieruje do `…/konta/<konto>/rewrite-cache` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openrewrite` · danaco-id-0809 · plik `references/semantyka-i-bledy.md`
