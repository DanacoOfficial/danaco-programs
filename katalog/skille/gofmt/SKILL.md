---
name: gofmt
description: "Formatuje kod Go do jednego kanonicznego stylu (gofmt z Go 1.26): -l wypisuje niesformatowane pliki, -d pokazuje różnice, -w zapisuje na miejscu, -s upraszcza literały i wyrażenia, -r przepisuje wyrażenia według reguły wzorca i zamiennika, -e zgłasza wszystkie błędy składni. Używaj zawsze, gdy trzeba sformatować pliki .go, sprawdzić formatowanie w CI albo haku przed commitem, zrobić mechaniczną zamianę wyrażeń w całym pakiecie albo szybko sprawdzić składnię pliku Go, także gdy użytkownik pisze tylko „popraw wcięcia w Go”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0721
  program: gofmt
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.26.0"
---

# gofmt — kanoniczny formater Go

gofmt pochodzi z dystrybucji Go 1.26.0 (`/danaco-nexus/danaco-programs/kod/go/go/bin/gofmt`, polecenie
`gofmt` w `bin/`). Nie ma opcji stylu: wynik jest jeden dla całej społeczności Go, więc różnice formatowania
w przeglądzie kodu oznaczają po prostu, że ktoś nie uruchomił gofmt.

## Kiedy gofmt, a kiedy inny program

| Zadanie | Program |
|---|---|
| formatowanie, kontrola w CI, zamiana wyrażeń | **gofmt** |
| formatowanie i dopisanie lub usunięcie importów | `goimports` (formatuje tak samo jak gofmt) |
| zmiana nazwy symbolu z uwzględnieniem typów | `gopls rename` |
| strukturalne wyszukiwanie i zamiana w wielu językach | `ast-grep` |
| formatery w ramach zestawu linterów | `golangci-lint fmt` |

## Opcje

| Opcja | Działanie |
|---|---|
| `-l` | wypisuje pliki, których formatowanie się różni; **kod wyjścia 0 także wtedy** |
| `-d` | różnice w formacie diff; kod wyjścia 1, gdy różnice są |
| `-w` | zapis na miejscu |
| `-s` | uproszczenia: `[]T{T{1}}` → `[]T{{1}}`, `s[a:len(s)]` → `s[a:]`, zbędne zmienne w `range` |
| `-r 'wzorzec -> zamiennik'` | przepisanie wyrażeń; pojedyncze małe litery to dowolne podwyrażenia |
| `-e` | wszystkie błędy składni zamiast pierwszych 10 |

Kod wyjścia 2 oznacza błąd składni (komunikat `plik:wiersz:kolumna: expected …`). Bez argumentu
gofmt czyta stdin — w potoku bez końca danych czeka bez końca, więc zawsze podawaj plik, katalog albo `-l`.

## Przepisy

### Lista niesformatowanych plików i kontrola w CI

```bash przepis
printf 'package main\nfunc  Zle( a int)int{\nreturn a}\n' > zly.go
printf 'package main\n\nfunc Dobry() int { return 1 }\n' > dobry.go
gofmt -l .
test -z "$(gofmt -l .)" || echo "niesformatowane: $(gofmt -l . | tr '\n' ' ')"
# oczekiwane: zly.go
# oczekiwane: niesformatowane: zly.go
```

`gofmt -l` nie zwraca błędu, gdy coś jest do poprawy — w CI i haku sprawdzaj, czy wyjście jest puste.

### Różnice, uproszczenie i zapis

```bash przepis
printf 'package main\nvar s = []struct{x int}{struct{x int}{1}}\n' > p.go
gofmt -d p.go > roznice.diff || echo "kod -d: $?"
grep '^+var' roznice.diff
gofmt -s -w p.go && cat p.go | tail -1
gofmt -l p.go | wc -l
# oczekiwane: kod -d: 1
# oczekiwane: +var s = []struct{ x int }{struct{ x int }{1}}
# oczekiwane: var s = []struct{ x int }{{1}}
# oczekiwane: 0
```

`-d` kończy się kodem 1, gdy są różnice (sprawdzone w Go 1.26.0), a `-l` w tej samej sytuacji daje 0. Bez `-s` gofmt tylko formatuje; `-s` usuwa powtórzony typ w literale złożonym.

### Mechaniczna zamiana wyrażeń

```bash przepis
printf 'package main\n\nfunc f(a []int) []int { return a[1:len(a)] }\n' > r.go
gofmt -r 'a[b:len(a)] -> a[b:]' r.go | tail -1
gofmt -r 'a[b:len(a)] -> a[b:]' -l .
# oczekiwane: func f(a []int) []int { return a[1:] }
# oczekiwane: r.go
```

Reguła działa na drzewie składni, nie na tekście, więc nie trafi w komentarze ani napisy. Najpierw podgląd
(`-d` albo bez `-w`), potem `-w`.

### Kontrola składni bez kompilacji

```bash przepis
printf 'package main\nfunc(' > zepsuty.go
gofmt -l zepsuty.go 2>&1 || echo "kod=$?"
# oczekiwane: expected ')', found 'EOF'
# oczekiwane: kod=2
```

Szybki test składni pliku wygenerowanego przez inne narzędzie: nie potrzebuje modułu ani zależności.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CI przepuszcza niesformatowany kod | `gofmt -l` zwraca 0 | `test -z "$(gofmt -l .)"` |
| gofmt „wisi” | brak argumentu, czeka na stdin | podaj plik, katalog albo `-l .` |
| `imported and not used` po formatowaniu | gofmt nie rusza importów | `goimports -w .` |
| zmienione pliki w `vendor/` | `gofmt -w .` obejmuje całe drzewo | podaj katalogi źródeł albo `go list -f '{{.Dir}}' ./...` |
| reguła `-r` zamienia za dużo | litera we wzorcu pasuje do dowolnego wyrażenia | zawęź wzorzec, sprawdź `-d` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gofmt` · danaco-id-0721 · plik `SKILL.md`
