#!/bin/bash
D=/danaco/nexus/skille-robocze/bielik-minitron/proby
LOCK=/danaco/nexus/skille-robocze/.ciezki.lock

run() {
  local name="$1"; shift
  local S E
  S=$(date +%s.%N)
  flock "$LOCK" nice -n 19 ionice -c3 timeout 900 "$@" > "$D/${name}_out.txt" 2> "$D/${name}_log.txt"
  E=$(date +%s.%N)
  echo "$E - $S" | bc > "$D/${name}_time.txt"
}

# 2. custom system prompt (tone)
run r2 env BIELIK_LOG=1 BIELIK_TOKENY=60 BIELIK_SYSTEM="Jesteś kreatywnym copywriterem. Piszesz krótko, z polotem, bez wykrzykników." \
  bielik-minitron "Zaproponuj nagłówek na stronę główną firmy consultingowej Danaco."

# 3. low temperature override
run r3 env BIELIK_LOG=1 BIELIK_TOKENY=40 bielik-minitron "Wymień trzy polskie miasta." --temp 0.1

# 4. longer text, warm cache
run r4 env BIELIK_LOG=1 BIELIK_TOKENY=150 bielik-minitron "Napisz krótki opis produktu: ekspres do kawy dla biura, 2-3 zdania."

# 5. exact N items
run r5 env BIELIK_LOG=1 BIELIK_TOKENY=150 bielik-minitron "Wypisz dokładnie 5 pomysłów na nazwę sklepu z roślinami, w formie listy numerowanej 1-5, bez dodatkowych wyjaśnień."

# 7. BIELIK_WATKI=4 vs default speed comparison
run r7a env BIELIK_LOG=1 BIELIK_TOKENY=30 BIELIK_WATKI=4 bielik-minitron "Podaj jedno słowo: przeciwieństwo dnia."
run r7b env BIELIK_LOG=1 BIELIK_TOKENY=30 BIELIK_WATKI=32 bielik-minitron "Podaj jedno słowo: przeciwieństwo nocy."

# 9. truncation pitfall - tight token budget on multi-point answer
run r9 env BIELIK_LOG=1 BIELIK_TOKENY=90 BIELIK_SYSTEM="Odpowiadasz wyłącznie w punktach, każdy w nowej linii z myślnikiem." \
  bielik-minitron "Wymień trzy zalety pracy zdalnej."

# 10a/10b. no memory across calls
run r10a env BIELIK_LOG=1 BIELIK_TOKENY=40 bielik-minitron "Zapamiętaj liczbę 77. Potwierdź jednym słowem, nic więcej."
run r10b env BIELIK_LOG=1 BIELIK_TOKENY=40 bielik-minitron "Jaką liczbę podałem przed chwilą?"

# 11. repeated identical query -> same output?
run r11a env BIELIK_LOG=1 BIELIK_TOKENY=40 bielik-minitron "Zaproponuj krótką nazwę nowej kawiarni w Poznaniu."
run r11b env BIELIK_LOG=1 BIELIK_TOKENY=40 bielik-minitron "Zaproponuj krótką nazwę nowej kawiarni w Poznaniu."

echo BATCH_DONE > "$D/batch_done.txt"
