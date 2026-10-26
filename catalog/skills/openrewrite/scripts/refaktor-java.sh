#!/bin/bash
# skill: openrewrite · danaco-id: danaco-id-0809 · program: openrewrite · plik: scripts/refaktor-java.sh
# Bezpieczna refaktoryzacja projektu Maven przepisem OpenRewrite: czysty git, kompilacja przed, dryRun z podsumowaniem łatki, zapis, kompilacja po i sprawdzenie idempotencji.
# Użycie: refaktor-java.sh PRZEPIS [-n]; PRZEPIS to nazwa z `openrewrite discover` albo z rewrite.yml, -n kończy po podglądzie. Uruchamiaj w katalogu z pom.xml.
set -uo pipefail
przepis=${1:?użycie: refaktor-java.sh PRZEPIS [-n]}
tylko_podglad=${2:-}
[ -f pom.xml ] || { echo "BŁĄD: brak pom.xml (OpenRewrite przez nakładkę obsługuje tylko Maven)" >&2; exit 2; }
git rev-parse --git-dir > /dev/null 2>&1 || { echo "BŁĄD: katalog nie jest repozytorium git" >&2; exit 2; }
[ -z "$(git status --porcelain)" ] || { echo "BŁĄD: są niezatwierdzone zmiany; zatwierdź je, żeby zmiana automatyczna była osobnym commitem" >&2; exit 2; }
nice -n 10 mvn -q -B -ntp -o compile > /dev/null 2>&1 || { echo "BŁĄD: projekt nie kompiluje się przed zmianą" >&2; exit 3; }
echo "kompilacja przed: OK"
nice -n 10 openrewrite dryRun -Drewrite.activeRecipes="$przepis" > dry.log 2>&1
if grep -q "Recipe(s) not found" dry.log; then
  echo "BŁĄD: nie ma przepisu $przepis ($(grep -o 'Did you mean: .*' dry.log | head -1))" >&2
  rm -f dry.log
  exit 4
fi
if [ ! -s target/rewrite/rewrite.patch ]; then
  echo "bez zmian: przepis nic nie zmienia w tym projekcie"
  rm -f dry.log
  exit 0
fi
echo "łatka: $(grep -c '^diff --git' target/rewrite/rewrite.patch) plików, +$(grep -c '^+[^+]' target/rewrite/rewrite.patch) -$(grep -c '^-[^-]' target/rewrite/rewrite.patch) wierszy (target/rewrite/rewrite.patch)"
rm -f dry.log
[ "$tylko_podglad" = "-n" ] && { echo "podgląd zakończony, przejrzyj łatkę (null, final, kolejność wywołań)"; exit 0; }
nice -n 10 openrewrite run -Drewrite.activeRecipes="$przepis" > /dev/null 2>&1 || { echo "BŁĄD: run zakończył się błędem" >&2; exit 5; }
nice -n 10 mvn -q -B -ntp -o compile > /dev/null 2>&1 || { echo "BŁĄD: projekt nie kompiluje się po zmianie; cofnij: git checkout -- ." >&2; exit 6; }
echo "kompilacja po: OK"
nice -n 10 openrewrite dryRun -Drewrite.activeRecipes="$przepis" > dry2.log 2>&1
if grep -q "would make no changes" dry2.log; then echo "idempotencja: OK"; else echo "OSTRZEŻENIE: drugie uruchomienie nadal zmienia kod, przepis nie jest idempotentny" >&2; fi
rm -f dry2.log
git diff --stat | tail -1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
