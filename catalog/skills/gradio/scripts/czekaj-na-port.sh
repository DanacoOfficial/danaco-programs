#!/usr/bin/env bash
# skill: gradio
# danaco-id: danaco-id-0036
# program: gradio
# plik: scripts/czekaj-na-port.sh
# Czeka, aż aplikacja HTTP na 127.0.0.1 odpowie kodem 2xx. Użycie: czekaj-na-port.sh PORT [LICZBA_PROB]
# Próby są co 0,1 s; domyślnie 150 prób, czyli do 15 s. Kod wyjścia 0 oznacza gotowość, 1 brak odpowiedzi.
port="${1:?podaj numer portu}"
proby="${2:-150}"
for _ in $(seq 1 "$proby"); do
  if curl -sf "http://127.0.0.1:${port}/" >/dev/null; then
    echo "gotowe na porcie ${port}"
    exit 0
  fi
  sleep 0.1
done
echo "brak odpowiedzi na porcie ${port}" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gradio` · danaco-id-0036 · plik `scripts/czekaj-na-port.sh`
