#!/usr/bin/env bash
# Generuje repozytorium probne do testow skilla `git`: ~70 commitow w 5 katalogach modulow,
# jeden plik przenoszony i zmieniany (test blame -C/-M), jeden string dodany a potem usuniety
# (test log -S vs -G), zaplanowany bug wprowadzony w polowie historii i naprawiony pozniej
# (test bisect run), tagi, dwie galezie. Na koncu tworzy "zdalne" repo bare (do testow clone,
# partial clone, sparse-checkout po file://) i wypycha tam cala historie.
#
# Uzycie: generuj-repo-probne.sh <katalog-docelowy>
set -euo pipefail

CEL="${1:?podaj katalog docelowy}"
rm -rf "$CEL"
mkdir -p "$CEL"
cd "$CEL"

export GIT_AUTHOR_NAME="Kucharz Testowy" GIT_AUTHOR_EMAIL="test@danaco.local"
export GIT_COMMITTER_NAME="Kucharz Testowy" GIT_COMMITTER_EMAIL="test@danaco.local"

git init -q -b main repo
cd repo
git config user.name "Kucharz Testowy"
git config user.email "test@danaco.local"

mkdir -p modul-a modul-b modul-c modul-d modul-e
for m in a b c d e; do
  echo "moduł $m — wersja poczatkowa" > "modul-$m/plik.txt"
done
git add -A
git commit -q -m "poczatek: 5 modulow" --date="2026-06-01T09:00:00"

# ~60 commitow zwyklych zmian rozlozonych po modulach, deterministyczne daty
i=1
for n in $(seq 1 60); do
  m=$(( (n % 5) + 97 ))  # a..e wg litery ascii
  ch=$(printf \\$(printf '%03o' "$m"))
  echo "zmiana $n w module $ch $(date -u -d "2026-06-01 + $n hours" +%s)" >> "modul-$ch/plik.txt"
  git add -A
  data=$(date -u -d "2026-06-01 + $n hours" +%Y-%m-%dT%H:%M:%S)
  git commit -q -m "modul-$ch: commit roboczy $n" --date="$data"
  i=$((i+1))
done

# String dodany a pozniej usuniety - test log -S (pickaxe po WYSTAPIENIACH) vs -G (regex w diffie)
echo 'KLUCZ_TYMCZASOWY_DO_TESTU = "abc123"' >> modul-b/plik.txt
git add -A
git commit -q -m "modul-b: dodanie tymczasowego klucza (do usuniecia)" --date="2026-06-04T10:00:00"
sed -i '/KLUCZ_TYMCZASOWY_DO_TESTU/d' modul-b/plik.txt
git add -A
git commit -q -m "modul-b: usuniecie tymczasowego klucza" --date="2026-06-04T11:00:00"

# Plik przenoszony i modyfikowany w miejscu docelowym - test blame -C/-M
mkdir -p modul-c/podkatalog
git mv modul-c/plik.txt modul-c/podkatalog/przeniesiony.txt
echo "linia dodana po przeniesieniu" >> modul-c/podkatalog/przeniesiony.txt
git add -A
git commit -q -m "modul-c: przeniesienie pliku do podkatalogu i doprecyzowanie" --date="2026-06-05T09:00:00"

git tag -a v0.1 -m "pierwsze wydanie testowe" --no-sign 2>/dev/null || git tag v0.1

# Regresja do testu 'git bisect run': funkcja licz() w modul-d/plik.txt ma miec poprawna wartosc,
# w polowie historii ktos ja psuje, kilka commitow pozniej ktos naprawia inna rzecz (bug zostaje).
cat > modul-d/licz.sh <<'EOF'
#!/usr/bin/env bash
# Zwraca 0, gdy wynik jest poprawny (suma 2+2=4), 1 gdy zepsuty.
suma=$((2 + 2))
[ "$suma" -eq 4 ]
EOF
chmod +x modul-d/licz.sh
git add -A
git commit -q -m "modul-d: skrypt licz.sh do testu bisect (poprawny)" --date="2026-06-06T09:00:00"

for n in 61 62 63; do
  echo "kolejna zmiana $n" >> modul-a/plik.txt
  git add -A
  git commit -q -m "modul-a: drobna zmiana $n" --date="2026-06-06T1$((n-60)):00:00"
done

# Commit psujacy (REGRESJA) - to jest "zly" commit dla bisect
sed -i 's/suma=\$((2 + 2))/suma=$((2 + 3))/' modul-d/licz.sh
git add -A
git commit -q -m "modul-d: refaktoryzacja liczenia (WPROWADZA BLAD, niezamierzone)" --date="2026-06-07T09:00:00"

for n in 64 65 66 67 68; do
  echo "zmiana niepowiazana $n" >> modul-e/plik.txt
  git add -A
  git commit -q -m "modul-e: zmiana niepowiazana $n" --date="2026-06-07T1$((n-63)):00:00"
done

git branch galaz-funkcji HEAD~3
git tag v0.2

echo "HEAD: $(git rev-parse --short HEAD), commitow: $(git rev-list --count HEAD)"

cd ..
# Repozytorium "zdalne" bare, z ustawieniami pod partial clone/uploadpack
git clone -q --bare repo zdalne.git
cd zdalne.git
git config uploadpack.allowFilter true
git config uploadpack.allowAnySHA1InWant true
cd ..

echo "Gotowe: $CEL/repo (robocze), $CEL/zdalne.git (bare, file:// zdalne)"
