---
skill: refinemesh
danaco-id: danaco-id-0004
program: RefineMesh
plik: references/ocena-wyniku.md
temat: "Ocena siatki po RefineMesh: miary liczbowe, oględziny obrazu, objawy wad i decyzja o powtórce albo odrzuceniu etapu"
---

# Ocena wyniku RefineMesh

## Kiedy czytać ten plik

Sięgnij po ten plik po każdym przebiegu `RefineMesh`: dopasowanie bywa gorsze od siatki wejściowej,
a liczba wierzchołków tego nie pokazuje. Plik mówi, co zmierzyć, jak obejrzeć wynik i kiedy odrzucić etap.

## Miary (skrypt `porownaj-siatki.py`)

```
env -u DISPLAY python-3d $SKILL_DIR/scripts/porownaj-siatki.py przed.ply po.ply --obraz porownanie.png
```

| Miara | Jak czytać |
|---|---|
| szczelna | po dopasowaniu nadal `True`; zmiana na `False` to wada, powtórz z `--close-holes 30` |
| kąt między sąsiednimi ścianami (średnia, p95) | wzrost względem wejścia o więcej niż 2° oznacza szum; spadek oznacza wygładzenie |
| odległość p99 (% przekątnej) | do 1% zmiana kształtu jest korektą; powyżej 3% sylwetka się przesunęła, sprawdź wynik na obrazie |
| odległość maksymalna | pojedyncze skrajne punkty (krawędzie podstawy, odstające wyspy), nie podstawa do decyzji |
| pole powierzchni | wzrost o kilka procent przy tej samej sylwetce to szum; spadek to wygładzenie |

Odległość liczona jest od punktów jednej siatki do gęstej próbki powierzchni drugiej, w obie strony, więc
nie zależy od tego, że siatki mają różną liczbę wierzchołków.

## Oględziny

Obraz z `--obraz` ma wejście po lewej i wynik po prawej, ten sam kadr. Obejrzyj go (narzędzie odczytu obrazów)
i odpowiedz na trzy pytania:
1. Czy powierzchnie, które na zdjęciach są gładkie, są gładkie? Chropowata „skórka pomarańczy” oznacza,
   że dopasowanie goni szum zdjęć: podnieś `--regularity-weight`.
2. Czy zniknęły cienkie elementy (uszy, palce, krawędzie)? Zbyt wysoka waga wygładzania je ścina:
   cofnij o stopień.
3. Czy krawędzie są ostrzejsze niż w wejściu? Jeśli nie, a koszt czasu był duży, etap nie ma sensu.

Powtórz obraz z drugiego kąta (`--azymut 150 --elewacja 10`): szum i brakujące elementy bywają widoczne tylko z jednej strony.

## Objawy i poprawki

| Objaw | Przyczyna | Poprawka |
|---|---|---|
| szorstka powierzchnia, kąt rośnie | mała faktura na zdjęciach, waga 0,2 | `--regularity-weight 1`–`3` |
| siatka „pęcznieje”, pole rośnie powyżej 5% | rozbieżne pozy kamer z COLMAP | sprawdź błąd reprojekcji (poniżej 0,5 px), popraw sesję |
| zniknęły drobne elementy | zbyt wysoka waga albo decymacja automatyczna | `--decimate 1`, waga 0,5–1 |
| wynik nie różni się od wejścia | decymacja zjadła detal, za mało widoków | `--decimate 1`, `--max-views 10` |
| ostre „igły” na brzegach siatki | brzegi poza polem widzenia zdjęć | przytnij siatkę w `python-3d` albo użyj `--close-holes` |
| program wisi po komunikacie o błędzie ładowania zdjęcia | brak `images/` obok projektu | skrypt `dopasuj-siatke.sh` sprawdza to przed startem |

## Decyzja

1. Wynik mierzony i obejrzany jest lepszy od wejścia: użyj go do `TextureMesh`.
2. Wynik ma niższy kąt i mniejszy szum, a kształt zmienił się do 1%: użyj go.
3. Wynik jest bardziej szorstki albo zgubił elementy po dwóch próbach: pomiń etap, teksturuj siatkę
   z `ReconstructMesh`; zapisz powód w opisie zadania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `refinemesh` · danaco-id-0004 · plik `references/ocena-wyniku.md`
