#!/usr/bin/env bash
# skill: bats
# danaco-id: danaco-id-1005
# program: bats
# plik: scripts/projekt-probny.sh
# Zakłada w KATALOG projekt do prób bats:
#   bin/brutto.sh      kwota brutto w groszach (NETTO [STAWKA=23]); bez argumentu kod 2 i komunikat
#                      „użycie” na stderr; nie-liczba kod 3; celowy błąd: zera wiodące (010 = ósemkowo)
#   bin/kurs.sh        kurs waluty z API NBP przez curl (w testach zaślepiony)
#   test/brutto.bats   6 testów: poprawne, kody błędów, tag „stawki”, pominięty, celowo błędny
#   test/kurs.bats     zaślepka curl w PATH testu
#   test/pomocnicze.bash  własne asercje zamiast bats-assert
# Użycie: projekt-probny.sh KATALOG
set -euo pipefail
K="${1:?podaj katalog}"
mkdir -p "$K/bin" "$K/test"
cat > "$K/bin/brutto.sh" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
[ $# -ge 1 ] || { echo "użycie: brutto.sh NETTO [STAWKA]" >&2; exit 2; }
netto=$1; stawka=${2:-23}
[[ $netto =~ ^[0-9]+$ && $stawka =~ ^[0-9]+$ ]] || { echo "kwota musi być liczbą" >&2; exit 3; }
echo $(( netto + netto * stawka / 100 ))
SH
cat > "$K/bin/kurs.sh" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
waluta=${1:?podaj kod waluty}
odp=$(curl -sf "https://api.nbp.pl/api/exchangerates/rates/a/${waluta}/?format=json")
kurs=$(printf '%s' "$odp" | python3 -c 'import json,sys; print(json.load(sys.stdin)["rates"][0]["mid"])')
echo "1 ${waluta^^} = $kurs PLN"
SH
chmod +x "$K/bin/brutto.sh" "$K/bin/kurs.sh"
cat > "$K/test/pomocnicze.bash" <<'SH'
SKRYPT="$BATS_TEST_DIRNAME/../bin/brutto.sh"
oczekuj_rownosci() {
  if [ "$1" != "$2" ]; then printf '# oczekiwano: %s\n# otrzymano:  %s\n' "$1" "$2" >&2; return 1; fi
}
SH
cat > "$K/test/brutto.bats" <<'SH'
#!/usr/bin/env bats
bats_require_minimum_version 1.5.0
setup() { load pomocnicze; }

@test "23% od 10000 groszy" {
  run "$SKRYPT" 10000
  [ "$status" -eq 0 ]
  oczekuj_rownosci 12300 "$output"
}
# bats test_tags=stawki
@test "stawka 8%" {
  run "$SKRYPT" 10000 8
  [ "$output" = "10800" ]
}
@test "brak argumentu daje kod 2 i komunikat na stderr" {
  run --separate-stderr "$SKRYPT"
  [ "$status" -eq 2 ]
  [[ "$stderr" == *"użycie"* ]]
  [ -z "$output" ]
}
@test "litery zamiast liczby daja kod 3" {
  run -3 "$SKRYPT" abc
}
@test "zero wiodace: 010 groszy to 12 brutto" {
  run "$SKRYPT" 010
  oczekuj_rownosci 12 "$output"
}
@test "pominiety" {
  skip "czeka na stawkę 5%"
}
SH
cat > "$K/test/kurs.bats" <<'SH'
#!/usr/bin/env bats
setup() {
  ZASLEPKI="$BATS_TEST_TMPDIR/zaslepki"; mkdir -p "$ZASLEPKI"
  printf '#!/usr/bin/env bash\necho "$*" >> "$BATS_TEST_TMPDIR/curl.log"\necho %s\n' \
    "'{\"rates\":[{\"mid\":4.2615}]}'" > "$ZASLEPKI/curl"
  chmod +x "$ZASLEPKI/curl"
  PATH="$ZASLEPKI:$PATH"
}
@test "kurs EUR z zaslepionego API" {
  run "$BATS_TEST_DIRNAME/../bin/kurs.sh" eur
  [ "$status" -eq 0 ]
  [ "$output" = "1 EUR = 4.2615 PLN" ]
  grep -q '/rates/a/eur/' "$BATS_TEST_TMPDIR/curl.log"
}
SH
echo "$K"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bats` · danaco-id-1005 · plik `scripts/projekt-probny.sh`
