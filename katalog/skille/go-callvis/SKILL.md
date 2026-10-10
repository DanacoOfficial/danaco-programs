---
name: go-callvis
description: "Rysuje graf wywołań funkcji programu Go (go-callvis 0.7.1) do SVG, PNG albo pliku DOT przez Graphviz: fokus na jednym pakiecie (-focus), bez biblioteki standardowej (-nostd), grupowanie po pakietach i typach (-group pkg,type), ograniczenie prefiksów (-limit, -include, -ignore), algorytmy static, cha i rta. Używaj zawsze, gdy trzeba zrozumieć przepływ wywołań w nieznanym kodzie Go, pokazać, kto woła funkcje pakietu, albo dołączyć graf wywołań do dokumentacji. Listę wywołujących jedną funkcję daje gopls call_hierarchy, graf importów pakietów goda."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0719
  program: go-callvis
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.7.1"
---

# go-callvis — graf wywołań Go

go-callvis buduje graf wywołań od pakietu `main` i rysuje go dla jednego pakietu w fokusie: jego funkcje
oraz krawędzie do i z innych pakietów. Jeden graf = jeden pakiet w fokusie; całość dużego programu jest
nieczytelna.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `go-callvis` → `/danaco-nexus/danaco-programs/bin/go-callvis`; `go-callvis -version` → `v0.7.1` |
| Graphviz | `dot` w PATH — SVG i PNG działają |
| tryb domyślny | **bez `-file` startuje serwer HTTP na :7878 i nie kończy się** — zawsze `-file nazwa -skipbrowser` |
| wynik | `nazwa.gv` (DOT) i `nazwa.<format>`; mały moduł w 1,5 s |

## Kiedy go-callvis, a kiedy inny program

| Zadanie | Program |
|---|---|
| obraz przepływu wywołań pakietu | **go-callvis** |
| lista wywołujących jedną funkcję (tekst) | `gopls call_hierarchy` |
| graf importów między pakietami | `goda` |
| martwe funkcje | `deadcode` |
| profil czasu wykonania z grafem | `pprof -svg` |

## Opcje

| Opcja | Działanie |
|---|---|
| `-file NAZWA -format svg\|png\|jpg` | zapis do pliku (bez tego serwer HTTP) |
| `-skipbrowser` | nie otwiera przeglądarki |
| `-focus pakiet` | pakiet w fokusie (domyślnie `main`) |
| `-nostd` | pomija bibliotekę standardową — zawsze do dokumentacji |
| `-group pkg,type` | klastry pakietów i typów (domyślnie `pkg`) |
| `-limit`, `-include`, `-ignore` | prefiksy ścieżek pakietów (po przecinku) |
| `-algo static\|cha\|rta` | konstrukcja grafu; `cha`/`rta` lepiej widzą wywołania przez interfejsy |
| `-nointer` | pomija nieeksportowane funkcje |
| `-tests`, `-tags` | dołącza testy; tagi budowania |
| `-rankdir LR\|TB` | kierunek układu |

## Przepisy

Skrypt `scripts/modul-probny.sh` zakłada moduł z łańcuchem `main → raport.Wypisz → liczenie.Brutto → liczenie.Netto`.

### Graf pakietu main

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
go-callvis -file graf -format svg -skipbrowser . 2> log.txt
ls graf.gv graf.svg
grep -- '->' graf.gv | sed 's/ \[.*//; s/^ *//'
# oczekiwane: graf.svg
# oczekiwane: "przyklad.pl/cv.main" -> "przyklad.pl/cv/raport.Wypisz"
# oczekiwane: "przyklad.pl/cv.main" -> "fmt.Println"
```

W fokusie `main` widać krawędzie wychodzące z `main`, ale nie wywołania wewnątrz innych pakietów
(`Brutto → Netto` tu nie ma).

### Fokus na innym pakiecie, bez biblioteki standardowej

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
go-callvis -file liczenie -format svg -skipbrowser -nostd -focus przyklad.pl/cv/liczenie . 2> log.txt
grep -- '->' liczenie.gv | sed 's/ \[.*//; s/^ *//'
grep -c 'fmt' liczenie.gv || true
# oczekiwane: "przyklad.pl/cv/liczenie.Brutto" -> "przyklad.pl/cv/liczenie.Netto"
# oczekiwane: "przyklad.pl/cv/raport.Wypisz" -> "przyklad.pl/cv/liczenie.Brutto"
# oczekiwane: 0
```

Fokus pokazuje wywołania w pakiecie i kto go woła z zewnątrz.

### Kontrola, czy graf nie jest pusty

```bash przepis
bash "$SKILL_DIR/scripts/modul-probny.sh"
go-callvis -file g -format svg -skipbrowser -nostd -group pkg,type -focus przyklad.pl/cv/liczenie . 2> /dev/null
grep -c '<g id="node' g.svg
go-callvis -file pusty -format svg -skipbrowser -nostd -focus przyklad.pl/cv/nie-ma . > pusty.log 2>&1 || grep -o 'focus failed' pusty.log
go-callvis -file biblioteka -skipbrowser ./liczenie > bib.log 2>&1 || echo "kod=$?"
grep -o 'could not find package: main' bib.log
# oczekiwane: 3
# oczekiwane: focus failed
# oczekiwane: kod=1
# oczekiwane: could not find package: main
```

Liczba węzłów w SVG to szybka kontrola: 0–2 oznacza zły fokus albo wzorzec pakietów. Nieznany pakiet w
`-focus` kończy się komunikatem `focus failed: <nil>` (bez nazwy pakietu), a wskazanie biblioteki zamiast
programu — `could not find package: main`; oba z kodem 1.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie „wisi” | brak `-file`, działa serwer HTTP :7878 | `-file nazwa -skipbrowser` |
| prawie pusty graf | fokus na niewłaściwym pakiecie | `-focus pełna/ścieżka/pakietu`, liczba węzłów |
| brak wywołań przez interfejsy | algorytm `static` | `-algo cha` albo `-algo rta` |
| graf nieczytelny | za dużo pakietów | `-nostd`, `-limit prefiks`, `-ignore`, jeden pakiet w fokusie |
| `focus failed, could not find package: main` | wskazano bibliotekę | wskaż program, który jej używa, i ustaw `-focus` |

## Pliki paczki

- `scripts/modul-probny.sh` — zakłada moduł z łańcuchem wywołań przez trzy pakiety.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `go-callvis` · danaco-id-0719 · plik `SKILL.md`
