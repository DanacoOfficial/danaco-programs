---
skill: goda
danaco-id: danaco-id-0720
program: goda
plik: references/skladnia-wyrazen-i-polecenia.md
temat: "goda v0.10.1: polecenia graph tree cut weight, składnia wyrażeń pakietów ./...:all i reach, kiedy graf pakietów, a kiedy graf wywołań, rysowanie grafu przez Graphviz"
---

# Składnia wyrażeń i polecenia goda

**Kiedy czytać ten plik.** Sięgnij po niego, gdy dobierasz polecenie `goda` do pytania o zależności, zapisujesz wyrażenie wybierające pakiety albo rysujesz graf do dokumentacji. Fakty z rejestru (goda v0.10.1, zweryfikowano 2026-10-02).

## Do czego służy goda

- `goda` analizuje graf zależności między pakietami dużego modułu Go.
- Jest to graf pakietów, a nie wywołań funkcji; graf wywołań robi `go-callvis`, a analizę typów `gopls`.
- Przydaje się przy porządkowaniu zależności, szukaniu, co ciągnie ciężki pakiet, i planowaniu rozbicia modułu.

## Polecenia

| Polecenie | Efekt |
|---|---|
| `goda graph WYRAŻENIE` | wypisuje graf w formacie dot |
| `goda tree WYRAŻENIE` | wypisuje drzewo zależności |
| `goda cut WYRAŻENIE` | liczy, które pakiety przestaną być potrzebne po usunięciu wskazanej zależności |
| `goda weight WYRAŻENIE` | liczy wagę zależności |
| `goda help` | pomoc programu; kończy się kodem 0 |

## Składnia wyrażeń pakietów

- Składnia wyrażeń jest własna dla `goda`, nie jest składnią `go list`.
- Przykładowe wyrażenia z rejestru: `./...` (pakiety modułu) i `./...:all` (pakiety modułu razem ze wszystkimi ich zależnościami).
- Wyrażenie `reach(...)` wybiera pakiety osiągalne z podanych pakietów; szczegóły składni sprawdź w `goda help`.
- Wyrażenie podajesz jako argument polecenia, np. `goda graph ./...:all`.

## Rysowanie grafu

```
goda graph ./...:all | dot -Tsvg -o graf.svg
```

- Polecenie `goda graph` wypisuje opis grafu w formacie dot.
- Obraz SVG tworzy `dot` z pakietu Graphviz; `goda` sam nie rysuje.
- Graf całego modułu z zależnościami bywa duży; zacznij od `./...` bez `:all`.

## Który program do jakiego pytania

| Pytanie | Narzędzie |
|---|---|
| jakie pakiety zależą od jakich | `goda graph`, `goda tree` |
| co odpadnie po usunięciu importu | `goda cut` |
| jak ciężka jest zależność | `goda weight` |
| kto wywołuje funkcję | `go-callvis`, `gopls` |
| zakazane kierunki importów | `depcruise` (dla JS i TS), reguły `go vet` lub osobne testy architektury dla Go |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd składni wyrażenia | składnia własna goda | sprawdź `goda help` i przykłady `./...`, `./...:all` |
| brak obrazu | `goda` nie rysuje | potok do `dot -Tsvg` |
| nieczytelny graf | za dużo pakietów | węższe wyrażenie, bez `:all` |
| puste wyniki | polecenie uruchomione poza modułem | uruchom w korzeniu modułu z `go.mod` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `goda` · danaco-id-0720 · plik `references/skladnia-wyrazen-i-polecenia.md`
