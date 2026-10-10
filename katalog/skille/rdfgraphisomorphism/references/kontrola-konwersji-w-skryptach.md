---
skill: rdfgraphisomorphism
danaco-id: danaco-id-0206
program: rdfgraphisomorphism
plik: references/kontrola-konwersji-w-skryptach.md
temat: "Kontrola konwersji RDF bez straty i bramki w skryptach: wzorce, pętle po parach plików, raport z porównania"
---

# Kontrola konwersji i bramki w skryptach

## Kiedy czytać ten plik

Czytaj go, gdy po konwersji formatu RDF (`rdfpipe`) trzeba udowodnić, że graf się nie zmienił, gdy wpinasz
porównanie w skrypt albo CI, gdy porównujesz kilka plików naraz albo gdy raportujesz wynik porównania.

## Wzorzec: konwersja i dowód braku straty

```bash
rdfpipe -o nt g.ttl 2>/dev/null > a.nt
rdfpipe -o json-ld g.ttl 2>/dev/null > g.jsonld
rdfpipe -o nt g.jsonld 2>/dev/null > b.nt
rdfgraphisomorphism --format=nt a.nt b.nt && echo "ten sam graf"
```

Obie strony przechodzą przez `nt`, bo `rdfgraphisomorphism` nie zna Turtle i JSON-LD. Dowód wykonuj po każdej
konwersji, nie raz na początku pracy.

## Wzorzec: bramka w skrypcie

```bash
if rdfgraphisomorphism --format=nt oryginal.nt wynik.nt 2>porownanie.log; then
  echo "konwersja bez straty"
else
  echo "grafy różne, szczegóły w porownanie.log" >&2
  exit 1
fi
```

Różne pary wypisywane są na stderr, więc przekierowanie do pliku zachowuje dowód. Kod wyjścia 0 oznacza takie
same grafy, 1 różne.

## Wzorzec: Turtle bez konwersji

```bash
rdfgraphisomorphism --format=n3 a.ttl b.ttl && echo "ten sam graf"
```

N3 jest nadzbiorem Turtle, więc pliki Turtle wczytuje się z `--format=n3`. Bez jawnego formatu obowiązuje
domyślny `xml` i wynik jest błędny (kod 1).

## Wzorzec: wiele plików

Przy kilku plikach porównywana jest każda para:

```bash
rdfgraphisomorphism --format=nt v1.nt v2.nt v3.nt && echo "wszystkie takie same"
```

Kod 0 oznacza, że wszystkie pary są izomorficzne. Przy niezerowym kodzie stderr wskazuje, które pary się
różnią.

## Wzorzec: pętla po parach katalogów

```bash
for plik in oryginal/*.nt; do
  nazwa=$(basename "$plik")
  rdfgraphisomorphism --format=nt "$plik" "wynik/$nazwa" 2>/dev/null || echo "różnica: $nazwa"
done
```

Pętla wypisuje tylko pliki, których wyniki różnią się od oryginałów.

## Test działania programu

Rejestr sprawdza program takim testem: dwa pliki N-Triples z węzłami pustymi o różnych nazwach (`_:a`, `_:b`)
mają dać kod 0, a plik z innym literałem kod 1. Wynik testu z 2026-10-01: działa. Nakładka `rdfgraphisomorphism`
wykorzystuje `rdflib.compare.isomorphic`; samo polecenie z rdflib 7.6 kończyło się `TypeError`.

## Raport z porównania

W raporcie zapisz: nazwy porównywanych plików, format (`--format`), kod wyjścia, liczbę trójek każdego pliku
(`rdfpipe -o nt plik | wc -l`) i, przy różnicach, listę różnic z `graph_diff`. Nie opisuj grafów jako „takich
samych” bez kodu wyjścia 0.

## Kiedy porównanie nie wystarcza

| Sytuacja | Działanie |
|---|---|
| grafy są różne, trzeba wskazać różnice | `graph_diff` w Pythonie (`references/izomorfizm-i-roznice.md`) |
| graf bez węzłów pustych | posortowane N-Triples i `comm` |
| bardzo duże pliki | podział na podzbiory po predykacie |
| grafy nazwane | porównanie osobno dla każdego grafu przez `Dataset` w Pythonie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfgraphisomorphism` · danaco-id-0206 · plik `references/kontrola-konwersji-w-skryptach.md`
