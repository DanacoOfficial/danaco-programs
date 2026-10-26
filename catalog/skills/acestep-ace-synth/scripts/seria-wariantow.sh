#!/usr/bin/env bash
# skill: acestep-ace-synth
# danaco-id: danaco-id-0477
# program: acestep-ace-synth
# plik: scripts/seria-wariantow.sh
# Użycie: seria-wariantow.sh warianty.tsv [KATALOG_WYNIKOW] [MODEL_DiT]
# Wiersz TSV (tabulatory): nazwa, caption, lyrics, sekundy, bpm, tonacja, ziarno, język
# W polu lyrics zapis \n oznacza koniec wiersza. Dla podkładu wpisz [Instrumental].
# Dla każdego wiersza: etap 1 (kody), etap 2 (dźwięk) i plik NAZWA.wav; czasy etapów trafiają do czasy.tsv.
set -euo pipefail
tsv=${1:?Użycie: seria-wariantow.sh warianty.tsv [katalog] [model_dit]}
wyniki=${2:-warianty}
dit=${3:-acestep-v15-turbo-Q8_0.gguf}
modele=${ACESTEP_MODELE:-/danaco-nexus/danaco-programs/models/muzyka/ace-step-1.5-gguf}
lm=${ACESTEP_LM:-acestep-5Hz-lm-1.7B-Q8_0.gguf}
# turbo: 8 kroków; pozostałe modele DiT zwykle 50 (można zmienić zmienną ACESTEP_KROKI)
kroki=${ACESTEP_KROKI:-8}
[[ -z ${ACESTEP_KROKI:-} && $dit != *turbo* ]] && kroki=50
mkdir -p "$wyniki"
printf 'nazwa\tlm_s\tsynteza_s\tdlugosc_s\n' > "$wyniki/czasy.tsv"
while IFS=$'\t' read -r nazwa caption lyrics sek bpm tonacja ziarno jezyk; do
  [[ -z ${nazwa:-} || $nazwa == \#* ]] && continue
  lyrics=${lyrics//\\n/$'\n'}
  jq -n --arg c "$caption" --arg l "$lyrics" --argjson d "$sek" --argjson b "$bpm" --arg k "$tonacja" \
        --argjson s "$ziarno" --arg j "${jezyk:-en}" --arg lm "$lm" --arg dit "$dit" --argjson n "$kroki" \
    '{caption:$c, lyrics:$l, duration:$d, bpm:$b, keyscale:$k, seed:$s, lm_seed:$s, vocal_language:$j,
      use_cot_caption:false, inference_steps:$n, shift:3.0, lm_model:$lm, synth_model:$dit, output_format:"wav16"}' \
    > "$wyniki/$nazwa.json"
  t0=$(date +%s)
  timeout 1800 acestep-ace-lm --models "$modele" --request "$wyniki/$nazwa.json" > "$wyniki/$nazwa.lm.log" 2>&1
  t1=$(date +%s)
  timeout 1800 acestep-ace-synth --models "$modele" --request "$wyniki/${nazwa}0.json" > "$wyniki/$nazwa.syn.log" 2>&1
  t2=$(date +%s)
  wav=$(grep -o 'Wrote [^ ]*\.wav' "$wyniki/$nazwa.syn.log" | tail -1 | cut -d' ' -f2)
  [[ -n $wav && -s $wav ]] || { echo "BŁĄD: brak wyniku dla $nazwa (patrz $wyniki/$nazwa.syn.log)" >&2; continue; }
  mv "$wav" "$wyniki/$nazwa.wav"
  printf '%s\t%d\t%d\t%s\n' "$nazwa" $((t1 - t0)) $((t2 - t1)) "$sek" >> "$wyniki/czasy.tsv"
  echo "$nazwa: $wyniki/$nazwa.wav (LM $((t1 - t0)) s, synteza $((t2 - t1)) s)"
done < "$tsv"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-ace-synth` · danaco-id-0477 · plik `scripts/seria-wariantow.sh`
