#!/bin/sh
# skill: audiocpp-audiocpp-cli
# danaco-id: danaco-id-0484
# program: audiocpp-audiocpp_cli
# plik: scripts/generuj-muzyke-w-tle.sh
#
# Uruchamia w tle generowanie muzyki modelem minimax_music3 z niskim priorytetem, limitem czasu i
# dziennikiem. Tekst piosenki to [Instrumental]. Wynik: PLIK_WYNIKOWY oraz PLIK_WYNIKOWY.log.
# Użycie: generuj-muzyke-w-tle.sh "OPIS" SEKUNDY ZIARNO PLIK_WYNIKOWY [WATKI]

if [ "$#" -lt 4 ]; then
  echo "Użycie: generuj-muzyke-w-tle.sh \"OPIS\" SEKUNDY ZIARNO PLIK_WYNIKOWY [WATKI]" >&2
  exit 64
fi

opis="$1"
sekundy="$2"
ziarno="$3"
wynik="$4"
watki="${5:-12}"
pakiet=/danaco-nexus/danaco-programs/models/muzyka/minimax-music3-gguf
limit_sekund=3600

if [ ! -d "$pakiet" ]; then
  echo "Brak pakietu wag: $pakiet" >&2
  exit 1
fi

nohup nice -n 10 timeout "$limit_sekund" audiocpp-audiocpp_cli \
  --task gen --family minimax_music3 --model "$pakiet" \
  --backend cpu --threads "$watki" \
  --text "$opis" --lyrics '[Instrumental]' \
  --request-option "duration_sec=$sekundy" --seed "$ziarno" \
  --session-option minimax_music3.language_model_gguf=language_model_q4_k.gguf \
  --session-option minimax_music3.rvq_depth_decoder_gguf=rvq_depth_decoder_q4_k.gguf \
  --session-option minimax_music3.flow_transformer_gguf=transformer_q4_k.gguf \
  --metrics --out "$wynik" > "$wynik.log" 2>&1 &

echo "pid=$! dziennik=$wynik.log"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `audiocpp-audiocpp-cli` · danaco-id-0484 · plik `scripts/generuj-muzyke-w-tle.sh`
