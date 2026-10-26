#!/usr/bin/env bash
# skill: markdown-it
# danaco-id: danaco-id-0416
# program: markdown-it
# plik: scripts/strona-z-markdown.sh
# Zamienia plik Markdown na kompletną stronę HTML (UTF-8, meta viewport, tytuł): markdown-it daje sam fragment,
# więc skrypt dodaje szablon strony. Surowy HTML z Markdownu nie jest sanityzowany; nie używaj dla treści niezaufanych.
# Użycie: strona-z-markdown.sh PLIK.md WYJSCIE.html [TYTUŁ]
wejscie="${1:?podaj plik Markdown}"
wyjscie="${2:?podaj plik wynikowy HTML}"
tytul="${3:-Dokument}"
[ -r "$wejscie" ] || { echo "BŁĄD: nie można odczytać pliku $wejscie" >&2; exit 1; }
{
  printf '<!DOCTYPE html>\n<html lang="pl">\n<head>\n<meta charset="utf-8">\n'
  printf '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
  printf '<title>%s</title>\n</head>\n<body>\n' "$tytul"
  markdown-it "$wejscie"
  printf '</body>\n</html>\n'
} > "$wyjscie"
echo "zapisano ${wyjscie} ($(wc -c < "$wyjscie") bajtów)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `markdown-it` · danaco-id-0416 · plik `scripts/strona-z-markdown.sh`
