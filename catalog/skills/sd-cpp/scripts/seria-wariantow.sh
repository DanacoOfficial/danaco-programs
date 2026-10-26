#!/usr/bin/env bash
# skill: sd-cpp
# danaco-id: danaco-id-0047
# program: sd-cpp
# plik: scripts/seria-wariantow.sh
# Generuje serię szkiców: każdy kierunek z pliku TSV w kilku ziarnach, zapisuje recepturę każdego obrazu i składa planszę do wyboru.
# Użycie: seria-wariantow.sh KIERUNKI.tsv [--model z-image|flux2|qwen|sdxl|chroma] [--ziarna 1,2] [--szer 512] [--wys 288]
#         [--kroki N] [--watki 16] [--katalog DIR] [--sucho]
# KIERUNKI.tsv: wiersze "nazwa<TAB>prompt[<TAB>prompt negatywny]"; wiersze od # są pomijane; nazwa bez spacji.
# Wynik w katalogu: NAZWA_sZIARNO.png, receptury.tsv (nazwa, ziarno, model, kroki, rozmiar, sekundy, plik), plansza.png (wiersz na kierunek).
# Kod wyjścia: 0 sukces, 1 błąd generowania, 2 błąd użycia.
set -uo pipefail

SKILL_DIR=${SKILL_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}
. "$SKILL_DIR/scripts/zestawy.sh"

model=z-image; ziarna=1,2; szer=512; wys=288; kroki=""; watki=16; katalog=wariancje; sucho=0; plik=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --model) model=$2; shift 2 ;;
    --ziarna) ziarna=$2; shift 2 ;;
    --szer) szer=$2; shift 2 ;;
    --wys) wys=$2; shift 2 ;;
    --kroki) kroki=$2; shift 2 ;;
    --watki) watki=$2; shift 2 ;;
    --katalog) katalog=$2; shift 2 ;;
    --sucho) sucho=1; shift ;;
    -*) echo "BŁĄD: nieznana opcja $1" >&2; exit 2 ;;
    *) plik=$1; shift ;;
  esac
done
[ -f "$plik" ] || { echo "BŁĄD: podaj plik kierunków TSV" >&2; exit 2; }

case "$model" in
  z-image) zestaw=$Z_IMAGE; opcje="--cfg-scale 1"; domyslne_kroki=4 ;;
  flux2) zestaw=$FLUX2_KLEIN; opcje="--cfg-scale 1"; domyslne_kroki=4 ;;
  qwen) zestaw=$QWEN_IMAGE; opcje="--cfg-scale 1 --sampling-method euler --flow-shift 3"; domyslne_kroki=4
        dopisek=" <lora:Qwen-Image-2512-Lightning-4steps-V1.0-bf16:1>" ;;
  sdxl) zestaw=$SDXL_REALVIS; opcje="--cfg-scale 5 --sampling-method euler_a"; domyslne_kroki=25 ;;
  chroma) zestaw=$CHROMA; opcje="--cfg-scale 4"; domyslne_kroki=12 ;;
  *) echo "BŁĄD: model z-image, flux2, qwen, sdxl albo chroma" >&2; exit 2 ;;
esac
kroki=${kroki:-$domyslne_kroki}
dopisek=${dopisek:-}

mkdir -p "$katalog"
echo "plan: model $model, $szer x $wys, kroki $kroki, ziarna $ziarna, katalog $katalog"
[ -f "$katalog/receptury.tsv" ] || printf 'nazwa\tziarno\tmodel\tkroki\trozmiar\tsekundy\tplik\n' > "$katalog/receptury.tsv"

pliki=()
while IFS=$'\t' read -r nazwa prompt negatywny; do
  case "$nazwa" in ''|\#*) continue ;; esac
  for ziarno in ${ziarna//,/ }; do
    wyjscie="$katalog/${nazwa}_s${ziarno}.png"
    pliki+=("$wyjscie")
    if [ "$sucho" -eq 1 ]; then echo "  $nazwa ziarno $ziarno: ${prompt:0:90}"; continue; fi
    neg=()
    [ -n "${negatywny:-}" ] && neg=(-n "$negatywny")
    start=$(date +%s)
    # shellcheck disable=SC2086
    if ! nice -n 10 timeout 3600 sd-cpp $zestaw $opcje "${neg[@]}" -p "$prompt$dopisek" --steps "$kroki" \
        -W "$szer" -H "$wys" --seed "$ziarno" --diffusion-fa -t "$watki" -o "$wyjscie" > "$katalog/${nazwa}_s${ziarno}.log" 2>&1; then
      echo "BŁĄD: $nazwa ziarno $ziarno, log $katalog/${nazwa}_s${ziarno}.log" >&2
      exit 1
    fi
    sekundy=$(( $(date +%s) - start ))
    printf '%s\t%s\t%s\t%s\t%sx%s\t%s\t%s\n' "$nazwa" "$ziarno" "$model" "$kroki" "$szer" "$wys" "$sekundy" "$wyjscie" >> "$katalog/receptury.tsv"
    echo "$nazwa ziarno $ziarno: ${sekundy} s"
  done
done < "$plik"

[ "$sucho" -eq 1 ] && exit 0
n_ziaren=$(echo "$ziarna" | tr ',' '\n' | wc -l)
magick montage -label '%t' "${pliki[@]}" -tile "${n_ziaren}x" -geometry "${szer}x+6+6" -pointsize 14 \
  -background '#202020' -fill white "$katalog/plansza.png"
echo "plansza: $katalog/plansza.png"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sd-cpp` · danaco-id-0047 · plik `scripts/seria-wariantow.sh`
