---
skill: goda
danaco-id: danaco-id-0720
program: goda
plik: references/porzadkowanie-zaleznosci-i-powiazania.md
temat: "goda: porządkowanie zależności dużego modułu Go, planowanie rozbicia modułu, analiza skutków usunięcia importu, moduł próbny paczki, powiązania z go-callvis, gopls, benchstat i mockery"
---

# Porządkowanie zależności i powiązania goda

**Kiedy czytać ten plik.** Sięgnij po niego, gdy planujesz usunięcie zależności, szukasz powodu, dla którego pakiet jest ciężki, albo chcesz przećwiczyć polecenia na małym module. Fakty z rejestru (zweryfikowano 2026-10-02); moduł próbny paczki jest sztucznym przykładem utworzonym do przepisów.

## Moduł próbny paczki

| Plik | Rola |
|---|---|
| `assets/modul-probny/go.mod` | deklaracja modułu `przyklad` |
| `assets/modul-probny/main.go` | pakiet `main` importujący `przyklad/domena` |
| `assets/modul-probny/domena/suma.go` | pakiet `domena` importujący `przyklad/dane` |
| `assets/modul-probny/dane/dodaj.go` | pakiet `dane` bez własnych importów modułu |

Łańcuch zależności: `main` zależy od `domena`, a `domena` od `dane`. Moduł jest tylko do ćwiczeń; do przepisów kopiuj go do katalogu roboczego.

## Porządkowanie zależności w dużym module

1. Uruchom `goda tree ./...` i przejrzyj, które pakiety ciągną najwięcej zależności.
2. Dla podejrzanej zależności uruchom `goda cut` i odczytaj, które pakiety odpadną po jej usunięciu.
3. Uruchom `goda weight`, żeby porównać wagę zależności.
4. Wybierz zależności, których usunięcie daje największy zysk przy najmniejszej zmianie kodu.
5. Po zmianie powtórz `goda tree` i porównaj wynik.

## Planowanie rozbicia modułu

1. Narysuj graf pakietów: `goda graph ./... | dot -Tsvg -o graf.svg`.
2. Znajdź grupy pakietów powiązane silnie wewnątrz i słabo na zewnątrz.
3. Sprawdź `goda cut` dla pakietów łączących grupy.
4. Zaplanuj wydzielenie grupy do osobnego modułu.
5. Po wydzieleniu sprawdź kierunek zależności: nowy moduł nie powinien importować starego.

## Powiązane programy

| Program | Zastosowanie |
|---|---|
| `go-callvis` | graf wywołań funkcji (inny poziom niż pakiety) |
| `gopls` | analiza typów, referencje symboli |
| `dot` (Graphviz) | rysowanie grafów z wyniku `goda graph` |
| `benchstat` | porównanie wydajności po zmianie zależności |
| `mockery` | atrapy interfejsów w testach |
| `go` | polecenia toolchainu, `go list`, `go mod` |

## Miejsce zapisu

Obrazy grafów i wyniki zapisuj w katalogu projektu lub w `$TMPDIR`, nie w katalogu domowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `goda` · danaco-id-0720 · plik `references/porzadkowanie-zaleznosci-i-powiazania.md`
