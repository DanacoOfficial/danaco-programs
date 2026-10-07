Duże wygenerowane repozytoria testowe zostały usunięte po zakończeniu pracy nad skillem
(zgodnie z zasadą „zostaw najwyżej kilka KB przykładów”). Odtwórz je poleceniem:

    bash ../scripts/generuj-repo-probne.sh <katalog>

Generator tworzy repo robocze (~74 commity, 5 modułów, przeniesiony plik, zaplanowana regresja
do testu `bisect run`, dwie gałęzie, dwa tagi) oraz repo bare `zdalne.git` do testów klonowania.
Wyniki testów z tych fixtur są opisane w SKILL.md (rozdział 4).
