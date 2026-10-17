---
name: lizard
description: "Mierzy złożoność cyklomatyczną (CCN), liczbę wierszy kodu (NLOC), liczbę parametrów i długość każdej funkcji w kilkunastu językach jednym przebiegiem (lizard 1.24.0): Python, JavaScript i TypeScript, Go, Java, Kotlin, C i C++, C#, PHP, Rust, Swift i inne; progi -C, -L, -a, -T, tryb ostrzeżeń -w z kodem wyjścia do kontroli, -i dopuszczalna liczba ostrzeżeń, biała lista whitelizard.txt, wykluczenia -x, raporty CSV, HTML i XML. Używaj zawsze, gdy trzeba znaleźć najbardziej złożone funkcje w repozytorium, ustawić próg złożoności w przeglądzie albo CI, zmierzyć kod przed refaktoryzacją albo porównać złożoność w projekcie wielojęzycznym, także gdy użytkownik nie wymienia lizard. Indeks utrzymywalności tylko dla Pythona daje radon, powielony kod jscpd."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0774
  program: lizard
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.24.0"
---

# lizard

Analizator metryk funkcji, który nie kompiluje kodu: liczy rozgałęzienia (CCN), wiersze bez
komentarzy (NLOC), tokeny i parametry dla każdej funkcji. Ten sam próg działa na Pythonie, JS i Go
w jednym wywołaniu — dlatego nadaje się do audytu całego repozytorium wielojęzycznego.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/lizard` → `kod/python-jakosc/srodowisko/bin/lizard` |
| wersja | lizard 1.24.0 (środowisko `python-jakosc`) |
| progi domyślne | CCN > 15, długość > 1000, NLOC > 1 000 000, parametry > 100 |
| kody wyjścia | 0 bez ostrzeżeń (albo nie więcej niż `-i N`), 1 są ostrzeżenia z `-w` |

## Kiedy lizard, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| najbardziej złożone funkcje w repozytorium wielojęzycznym | `lizard` |
| indeks utrzymywalności, metryki Halsteada (tylko Python) | `radon` |
| powielony kod między plikami | `jscpd` |
| martwy kod Pythona | `vulture` |
| złożoność kognitywna w regułach lintera | `ruff` (C901), `eslint` (`complexity`) |

## Zasady pracy

1. Progi praktyczne CCN: do 10 dobrze, 11–15 do obserwacji, powyżej 15 do podziału, powyżej 30
   priorytet refaktoryzacji z testami przed zmianą.
2. Czytaj podsumowanie: `Fun Rt` (udział funkcji z ostrzeżeniem) i `nloc Rt` (udział kodu w tych
   funkcjach). Kilka funkcji o dużym CCN często zawiera znaczną część kodu — ich podział daje więcej
   niż poprawianie średniej.
3. Zawsze wykluczaj kod cudzy i generowany: `-x './node_modules/*' -x './vendor/*' -x './dist/*'`.
4. W istniejącym projekcie najpierw zmierz stan, potem ustaw kontrolę dla nowych i zmienionych plików
   albo dopuść obecną liczbę ostrzeżeń `-i N` i obniżaj ją z czasem.
5. Uzasadnione wyjątki (parser, automat stanów) wpisz do `whitelizard.txt` w katalogu uruchomienia.

## Przepisy

### Metryki funkcji w dwóch językach naraz

```bash przepis
printf 'def ocen(a, b, c):\n    if a > 0:\n        if b > 0:\n            return 1\n        elif b < -5:\n            return 2\n    for i in range(c):\n        if i %% 2 and a:\n            return 3\n    while c > 10:\n        c -= 1\n    return 0\n\n\ndef prosta(x):\n    return x + 1\n' > z.py
printf 'function f(a) {\n  if (a > 1) { return 1; } else if (a < 0) { return 2; }\n  return a && 3;\n}\n' > s.js
lizard z.py s.js
# oczekiwane: 12      8     56      3      12 ocen@1-12@z.py
# oczekiwane: 4      4     33      1       4 f@1-4@s.js
# oczekiwane: No thresholds exceeded
```

Kolumny: NLOC, CCN, tokeny, parametry, długość w wierszach, położenie `funkcja@od-do@plik`.

### Kontrola z progiem i kodem wyjścia

```bash przepis
printf 'def ocen(a):\n    if a > 1:\n        return 1\n    elif a > 2:\n        return 2\n    elif a > 3:\n        return 3\n    elif a > 4:\n        return 4\n    elif a > 5:\n        return 5\n    return 0\n' > z.py
lizard -C 5 -w z.py || echo "kod=$?"
lizard -C 5 -w -i 1 z.py && echo "dopuszczone 1 ostrzeżenie"
# oczekiwane: z.py:1: warning: ocen has 12 NLOC, 6 CCN
# oczekiwane: kod=1
# oczekiwane: dopuszczone 1 ostrzeżenie
```

`-w` wypisuje ostrzeżenia w formacie kompilatora (`plik:wiersz: warning:`), który czytają edytory
i adnotacje CI. Inne progi: `-L` długość, `-a` liczba parametrów, `-T nloc=50` dowolna metryka.

### Wykluczenia i biała lista

```bash przepis
mkdir -p node_modules/pakiet
printf 'function g(a) { if (a) { return 1; } return 2; }\n' > node_modules/pakiet/g.js
printf 'def parser(t):\n    if t == 1:\n        return 1\n    if t == 2:\n        return 2\n    if t == 3:\n        return 3\n    return 0\n' > p.py
lizard . | grep -q 'node_modules' && echo "analizuje node_modules"
lizard -x './node_modules/*' . | grep -q 'node_modules' || echo "node_modules pominięte"
printf 'parser\n' > whitelizard.txt
lizard -C 3 -w p.py && echo "parser na białej liście"
# oczekiwane: analizuje node_modules
# oczekiwane: node_modules pominięte
# oczekiwane: parser na białej liście
```

### Ranking i raporty do dalszej obróbki

```bash przepis
printf 'def a(x):\n    return x\n\n\ndef b(x):\n    if x:\n        return 1\n    if x > 2:\n        return 2\n    return 3\n' > m.py
lizard --csv m.py | sort -t, -k2 -nr | head -1 | cut -d, -f8
lizard -H m.py -o raport.html && test -s raport.html && echo "raport HTML"
# oczekiwane: "b"
# oczekiwane: raport HTML
```

CSV nie ma nagłówka; kolumny: NLOC, CCN, tokeny, parametry, długość, położenie, plik, funkcja,
sygnatura, wiersz początku, wiersz końca. `-X` daje XML w stylu cppncss (wtyczki Jenkins),
`-m` zmodyfikowany CCN (cały `switch` liczony jako 1), `-E duplicate` szuka powielonych fragmentów.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt z `set -e` przerywa się po lizard | kod 1 przy ostrzeżeniach z `-w` | świadomie: `|| echo` albo `-i N` |
| w raporcie kod z `node_modules`, `vendor` | brak wykluczeń | `-x './node_modules/*'` |
| `switch` z wieloma `case` ma ogromny CCN | każdy `case` to gałąź | `-m` albo tabela dyspozycji w kodzie |
| biała lista nie działa | `whitelizard.txt` w innym katalogu niż uruchomienie | uruchamiaj z katalogu z plikiem albo `-W ścieżka` |
| za wolno na dużym repozytorium | jeden wątek | `-t 4` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lizard` · danaco-id-0774 · plik `SKILL.md`
