#!/bin/sh
# skill: python-glos-konwersja
# danaco-id: danaco-id-0521
# program: python-glos-konwersja
# plik: scripts/konwertuj.sh
# Konwersja barwy głosu Seed-VC: przygotowuje katalog roboczy z dowiązaniami ./checkpoints i ./configs
# (inference.py szuka ich względem katalogu bieżącego), uruchamia model offline i kopiuje wynik pod
# podaną nazwą. Wypisuje wiersze wynik=, czestotliwosc=, dlugosc=.
# Użycie: konwertuj.sh ZRODLO.wav PROBKA_GLOSU.wav WYNIK.wav [szybki|f0] [KROKI_DYFUZJI]
#   szybki — model bez F0, 22 050 Hz (domyślny); f0 — model z F0 i automatycznym dopasowaniem wysokości, 44 100 Hz.

if [ "$#" -lt 3 ]; then
  echo "Użycie: konwertuj.sh ZRODLO.wav PROBKA_GLOSU.wav WYNIK.wav [szybki|f0] [KROKI_DYFUZJI]" >&2
  exit 64
fi

for plik in "$1" "$2"; do
  if [ ! -f "$plik" ]; then
    echo "Brak pliku: $plik" >&2
    exit 1
  fi
done

P=/danaco-nexus/danaco-programs
M=$P/modele/lektor/seed-vc
zrodlo=$(realpath "$1") || exit 1
probka=$(realpath "$2") || exit 1
wynik=$(realpath -m "$3")
wariant=${4:-szybki}
kroki=${5:-10}

case "$wariant" in
  szybki) opcje="--checkpoint $M/DiT_uvit_tat_xlsr_ema.pth --config $M/config_dit_mel_seed_uvit_xlsr_tiny.yml" ;;
  f0) opcje="--checkpoint $M/DiT_seed_v2_uvit_whisper_base_f0_44k_bigvgan_pruned_ft_ema_v2.pth --config $M/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml --f0-condition True --auto-f0-adjust True" ;;
  *) echo "Nieznany wariant: $wariant (szybki albo f0)" >&2; exit 64 ;;
esac

robocze=$(mktemp -d "${TMPDIR:-/tmp}/seed-vc.XXXXXX")
trap 'rm -rf "$robocze"' EXIT
ln -s "$M/checkpoints" "$robocze/checkpoints"
ln -s "$P/dzwiek/konwersja-glosu/seed-vc/program/configs" "$robocze/configs"
cd "$robocze" || exit 1

# shellcheck disable=SC2086
if ! HF_HUB_OFFLINE=1 python-glos-konwersja "$P/dzwiek/konwersja-glosu/seed-vc/program/inference.py" \
    --source "$zrodlo" --target "$probka" --output wyj $opcje --diffusion-steps "$kroki" --fp16 False > log.txt 2>&1; then
  tail -n 5 log.txt >&2
  exit 1
fi

plik=$(find wyj -name '*.wav' | head -n 1)
if [ -z "$plik" ]; then
  echo "Brak pliku wynikowego" >&2
  tail -n 5 log.txt >&2
  exit 1
fi
cp "$plik" "$wynik"
echo "wynik=$wynik"
echo "czestotliwosc=$(soxi -r "$wynik")"
echo "dlugosc=$(soxi -D "$wynik")"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-glos-konwersja` · danaco-id-0521 · plik `scripts/konwertuj.sh`
