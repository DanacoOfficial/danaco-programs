#!/usr/bin/env bash
# skill: needrestart
# danaco-id: danaco-id-1206
# program: needrestart
# plik: scripts/podsumuj-wynik.sh
# Zamienia wynik trybu wsadowego (needrestart -b) na podsumowanie po polsku i kod wyjścia dla skryptów.
# Kody: 0 nic do zrobienia, 1 restart usług, kontenerów, sesji lub procesów, 2 potrzebny ponowny rozruch
# (jądro albo mikrokod), 3 brak danych o jądrze i usługach (zwykle uruchomienie bez roota).
# Użycie: sudo needrestart -b -r l | podsumuj-wynik.sh
set -euo pipefail
awk -F': ' '
  BEGIN {
    ksta["0"] = "nieznany"; ksta["1"] = "aktualne"; ksta["2"] = "czeka aktualizacja zgodna z ABI (potrzebny rozruch)"
    ksta["3"] = "czeka nowa wersja jądra (potrzebny rozruch)"
    ucsta["0"] = "nieznany"; ucsta["1"] = "aktualny"; ucsta["2"] = "przestarzały (potrzebny rozruch)"
  }
  $1 == "NEEDRESTART-VER"   { wersja = $2 }
  $1 == "NEEDRESTART-KCUR"  { kcur = $2 }
  $1 == "NEEDRESTART-KEXP"  { kexp = $2 }
  $1 == "NEEDRESTART-KSTA"  { ks = $2 }
  $1 == "NEEDRESTART-UCSTA" { us = $2 }
  $1 == "NEEDRESTART-UCCUR" { ucur = $2 }
  $1 == "NEEDRESTART-UCEXP" { uexp = $2 }
  $1 == "NEEDRESTART-SVC"   { svc[++nsvc] = $2 }
  $1 == "NEEDRESTART-CONT"  { cont[++ncont] = $2 }
  $1 == "NEEDRESTART-SESS"  { sess[++nsess] = $2 }
  $1 == "NEEDRESTART-PID"   { pid[++npid] = $2 }
  END {
    if (wersja == "") { print "brak wyniku needrestart -b na wejściu"; exit 3 }
    if (ks != "") printf "jądro: działa %s, najnowsze zainstalowane %s, stan %s (%s)\n", kcur, kexp, ks, ksta[ks]
    if (us != "") printf "mikrokod: działa %s, dostępny %s, stan %s (%s)\n", ucur, uexp, us, ucsta[us]
    printf "usługi do restartu: %d\n", nsvc
    for (i = 1; i <= nsvc; i++) print "  " svc[i]
    printf "kontenery do restartu: %d\n", ncont
    for (i = 1; i <= ncont; i++) print "  " cont[i]
    printf "sesje do ponownego logowania: %d\n", nsess
    for (i = 1; i <= nsess; i++) print "  " sess[i]
    if (npid) {
      printf "własne procesy ze starymi bibliotekami: %d\n", npid
      for (i = 1; i <= npid; i++) print "  " pid[i]
    }
    if (ks == "2" || ks == "3" || us == "2") { print "wynik: potrzebny ponowny rozruch serwera"; exit 2 }
    if (nsvc || ncont || nsess || npid) { print "wynik: potrzebny restart wymienionych usług lub sesji"; exit 1 }
    if (ks == "" && us == "") { print "wynik: brak danych o jądrze i usługach (uruchom needrestart -b przez sudo)"; exit 3 }
    print "wynik: nic nie wymaga restartu"
  }'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `needrestart` · danaco-id-1206 · plik `scripts/podsumuj-wynik.sh`
