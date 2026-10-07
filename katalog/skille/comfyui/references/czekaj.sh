#!/bin/sh
# czekaj.sh PROMPT_ID [PORT] – czeka na zakończenie zadania ComfyUI, wypisuje status i pliki wynikowe
P=$1; PORT=${2:-8188}; t0=$(date +%s)
while :; do
  s=$(curl -s 127.0.0.1:$PORT/history/$P | jq -r ".\"$P\".status.status_str // empty")
  [ -n "$s" ] && break; sleep 5
done
echo "status: $s po $(( $(date +%s) - t0 )) s"
curl -s 127.0.0.1:$PORT/history/$P | jq -r ".\"$P\".outputs[]?.images[]? | .filename"
