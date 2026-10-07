#!/usr/bin/env bash
# skill: touch
# danaco-id: danaco-id-0353
# program: touch
# plik: scripts/pokaz-czasy.sh
# Pokazuje w katalogu tymczasowym, które czasy zmieniają opcje touch: -a (dostęp), -m (modyfikacja), bez opcji (oba).
# Każdy wiersz ma postać "opis: data dostępu / data modyfikacji", daty w UTC z dokładnością do dnia.
katalog="$(mktemp -d)"
trap 'rm -r "$katalog"' EXIT
pokaz() {
  echo "$1: dostęp $(TZ=UTC stat -c %x "$katalog/p" | cut -c1-10) / modyfikacja $(TZ=UTC stat -c %y "$katalog/p" | cut -c1-10)"
}
export TZ=UTC
touch -d '2026-01-01 00:00' "$katalog/p"
pokaz "po touch -d 2026-01-01"
touch -m -d '2026-02-02 00:00' "$katalog/p"
pokaz "po touch -m -d 2026-02-02"
touch -a -d '2026-03-03 00:00' "$katalog/p"
pokaz "po touch -a -d 2026-03-03"
touch -d '2026-04-04 00:00' "$katalog/p"
pokaz "po touch -d 2026-04-04"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `touch` · danaco-id-0353 · plik `scripts/pokaz-czasy.sh`
