---
skill: mergiraf
danaco-id: danaco-id-0784
program: mergiraf
plik: references/configuration-and-diagnostics.md
temat: "Znaczniki sterownika git, zmienne środowiska, rozpoznawanie języka, diagnostyka i wydajność"
---

# mergiraf — pełna konfiguracja sterownika, diagnostyka, FAQ

Kiedy czytać ten plik: gdy konfigurujesz sterownik scalania i chcesz wiedzieć, co oznaczają znaczniki
`%O %A %B …`, gdy mergiraf trzeba wyłączyć albo ograniczyć, gdy rozpoznaje zły język, albo gdy
scalanie dużych plików jest wolne.

## Znaczenie placeholderów w konfiguracji sterownika git

```bash
git config merge.mergiraf.driver 'mergiraf merge --git %O %A %B -s %S -x %X -y %Y -p %P -l %L'
```

Git przy wywołaniu sterownika scalania podstawia własne wartości za znaczniki procentowe:

| Znacznik | Co podstawia git | Odpowiadająca flaga mergiraf |
|---|---|---|
| `%O` | ścieżka do pliku tymczasowego z wersją **bazową** (wspólny przodek) | pierwszy argument pozycyjny `<BASE>` |
| `%A` | ścieżka do pliku tymczasowego z wersją **bieżącej gałęzi** (ours/left) | drugi argument pozycyjny `<LEFT>` |
| `%B` | ścieżka do pliku tymczasowego z wersją **scalanej gałęzi** (theirs/right) | trzeci argument pozycyjny `<RIGHT>` |
| `%S` | skrócony hash rewizji bazowej | `-s`/`--base-name` (etykieta w znacznikach konfliktu) |
| `%X` | skrócony hash rewizji "ours" | `-x`/`--left-name` |
| `%Y` | skrócony hash rewizji "theirs" | `-y`/`--right-name` |
| `%P` | oryginalna ścieżka pliku w repozytorium | `-p`/`--path-name` (do wykrycia języka po rozszerzeniu) |
| `%L` | rozmiar znaczników konfliktu ustawiony w konfiguracji git (`core.conflictMarkerSize`) | `-l`/`--conflict-marker-size` |

Flaga `-g`/`--git` mówi mergiraf, żeby zachowywał się jak sterownik git: **nadpisuje plik `%A`**
wynikiem scalenia (git odczyta go stamtąd po zakończeniu), zamiast pisać do osobnego pliku
wskazanego przez `-o`. To jest jedyny sposób, żeby to samo polecenie `mergiraf merge` działało
poprawnie i jako sterownik git (nadpisuje `%A`), i jako samodzielne narzędzie (`-o wynik.txt`) — bez
`-g`/`--git` domyślnym zachowaniem jest zapis do `-o` albo stdout, nie nadpisywanie żadnego z trzech
wejściowych plików.

## Pełna zawartość wygenerowanego `.gitattributes` (fragment potwierdzony testem)

Pierwsze 15 z 104 linii zwróconych przez `mergiraf languages --gitattributes` na tym serwerze:

```
*.java merge=mergiraf
*.properties merge=mergiraf
*.kt merge=mergiraf
*.kts merge=mergiraf
*.rs merge=mergiraf
*.go merge=mergiraf
go.mod merge=mergiraf
go.sum merge=mergiraf
go.work.sum merge=mergiraf
*.ini merge=mergiraf
*.js merge=mergiraf
*.jsx merge=mergiraf
*.mjs merge=mergiraf
*.cjs merge=mergiraf
*.json merge=mergiraf
```

Praktyczny wzorzec dla agenta przygotowującego repozytorium klienta pod pracę zespołową z wieloma
językami: **dopisz cały wynik do `.gitattributes` zamiast filtrować go do "tylko języków, których
klient używa"** — wpis dla nieużywanego języka nie ma żadnego kosztu (mergiraf po prostu nigdy nie
zobaczy pliku tego typu), a przyszłe dodanie nowego języka do projektu automatycznie skorzysta z
już gotowej konfiguracji.

## Dlaczego warto WERYFIKOWAĆ automatyczne scalenia, a nie tylko im ufać

Scalenie strukturalne bez konfliktu **nie gwarantuje**, że wynik jest semantycznie sensowny — tylko
że jest **syntaktycznie poprawny i nie odrzuca żadnej ze zmian**. Klasyczny przykład poza zakresem
testów tego skilla: dwie gałęzie niezależnie zmieniają domyślną wartość tego samego parametru w
dwóch różnych miejscach kodu, które logicznie powinny być spójne — mergiraf scali to bez konfliktu
(bo składniowo to dwie różne, nienachodzące na siebie zmiany), ale wynik może być logicznie
niespójny. Stąd zalecenie z sekcji 8 głównego pliku: po automatycznym scaleniu bez konfliktu warto
i tak przejrzeć `git diff HEAD~1` albo uruchomić testy projektu, zamiast automatycznie ufać brakowi
konfliktu jako dowodowi poprawności.

## Typowe błędy i ich znaczenie

- `ERROR cannot merge binary files` — plik przypisany w `.gitattributes` do `merge=mergiraf` jest w
  praktyce binarny (albo git go tak klasyfikuje); mergiraf poprawnie odmawia parsowania i oddaje
  sprawę zwykłemu mechanizmowi konfliktu git — to nie jest błąd konfiguracji do naprawienia.
- `WARN Couldn't retrieve the original revisions from Git` — `solve` uruchomiony na pliku spoza
  kontekstu świeżego `git merge` (patrz przepis 6.8 głównego pliku) — użyj `solve` bezpośrednio po
  nieudanym `git merge`/`rebase`/`cherry-pick`, nie na ręcznie przygotowanym pliku.
  z znacznikami.
- `WARN Mergiraf: Could not generate any solution` — narzędzie uczciwie przyznaje, że nie potrafi
  rozstrzygnąć konfliktu (brak kontekstu historii, konflikt semantycznie nierozstrzygalny, albo błąd
  składni w jednej z wersji bez `--allow-parse-errors`) — plik zostaje w stanie konfliktu jak po
  zwykłym `git merge`, gotowy do ręcznej edycji.
- Brak jakiegokolwiek efektu mergiraf mimo skonfigurowanego sterownika — sprawdź, czy plik faktycznie
  pasuje do wzorca w `.gitattributes` (`git check-attr merge -- sciezka/do/pliku`) i czy
  `git config merge.mergiraf.driver` faktycznie zwraca ustawioną komendę (literówka w konfiguracji
  sterownika powoduje ciche pominięcie, git wraca do domyślnego algorytmu bez ostrzeżenia).

## Kiedy NIE warto włączać mergiraf jako sterownika globalnie

Dla repozytoriów z bardzo dużą liczbą plików wygenerowanych automatycznie (np. `go.sum` z tysiącami
wpisów, wielkie pliki `package-lock.json`) próba pełnego scalania strukturalnego może być wolniejsza
niż zwykły algorytm liniowy bez wyraźnej korzyści (te pliki rzadko mają sensowne "niezależne"
fragmenty do scalenia — zwykle jeden aktualny stan wygrywa całościowo). Dla takich plików rozważ
jawne wykluczenie z `.gitattributes` (`package-lock.json merge=ours` albo pozostawienie domyślnego
mechanizmu) zamiast automatycznego objęcia całej listy z `mergiraf languages --gitattributes`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mergiraf` · danaco-id-0784 · plik `references/configuration-and-diagnostics.md`
