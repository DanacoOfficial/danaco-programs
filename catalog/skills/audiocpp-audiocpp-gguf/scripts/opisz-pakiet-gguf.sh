#!/bin/sh
# skill: audiocpp-audiocpp-gguf
# danaco-id: danaco-id-0485
# program: audiocpp-audiocpp_gguf
# plik: scripts/opisz-pakiet-gguf.sh
#
# Wypisuje dla każdego pliku GGUF z katalogu wiersz: nazwa, rozmiar, liczba tensorów i rodzina
# specyfikacji odczytane przez audiocpp-audiocpp_gguf --inspect. Plik, którego nie da się opisać,
# dostaje wiersz z informacją o błędzie, a kod wyjścia to 1. Użycie: opisz-pakiet-gguf.sh KATALOG

if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
  echo "Użycie: opisz-pakiet-gguf.sh KATALOG_Z_PLIKAMI_GGUF" >&2
  exit 64
fi

bledy=0
znalezione=0
for plik in "$1"/*.gguf; do
  [ -e "$plik" ] || continue
  znalezione=$((znalezione + 1))
  opis=$(audiocpp-audiocpp_gguf --inspect "$plik" 2>&1)
  if [ "$?" -ne 0 ]; then
    echo "$(basename "$plik"): blad inspekcji"
    bledy=$((bledy + 1))
    continue
  fi
  tensory=$(printf '%s\n' "$opis" | grep -o 'tensors=[0-9]*' | head -n 1)
  rodzina=$(printf '%s\n' "$opis" | grep -o 'model_spec_family=[A-Za-z0-9_]*' | head -n 1)
  rozmiar=$(du -h "$plik" | cut -f 1)
  echo "$(basename "$plik"): rozmiar=$rozmiar ${tensory:-tensors=brak} ${rodzina:-model_spec_family=brak}"
done

if [ "$znalezione" -eq 0 ]; then
  echo "Brak plików GGUF w katalogu: $1" >&2
  exit 1
fi

[ "$bledy" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `audiocpp-audiocpp-gguf` · danaco-id-0485 · plik `scripts/opisz-pakiet-gguf.sh`
