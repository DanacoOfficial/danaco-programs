#!/usr/bin/env bash
# skill: rabbitmq-plugins
# danaco-id: danaco-id-0324
# program: rabbitmq-plugins
# plik: scripts/lista-wlaczonych.sh
# Wypisuje nazwy wtyczek zapisanych w pliku enabled_plugins, po jednej w wierszu, bez uruchamiania węzła.
# Zastępuje "list --offline", które nie jest obsługiwane. Plik ma postać listy Erlanga: [wtyczka1,wtyczka2].
# Użycie: lista-wlaczonych.sh PLIK_ENABLED_PLUGINS
plik="${1:?podaj plik enabled_plugins}"
[ -r "$plik" ] || { echo "BŁĄD: nie można odczytać pliku $plik" >&2; exit 1; }
tr -d '[]. \n' < "$plik" | tr ',' '\n' | sed '/^$/d'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rabbitmq-plugins` · danaco-id-0324 · plik `scripts/lista-wlaczonych.sh`
