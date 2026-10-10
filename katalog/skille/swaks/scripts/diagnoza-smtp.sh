#!/bin/sh
# skill: swaks
# danaco-id: danaco-id-1276
# program: swaks
# plik: scripts/diagnoza-smtp.sh
# Uruchamia swaks z podanymi argumentami i wskazuje etap rozmowy SMTP, na którym wiadomość odpadła,
# odpowiedź serwera oraz jej rodzaj (4xx tymczasowa, 5xx trwała). Kod wyjścia jak swaksa.
# Użycie: diagnoza-smtp.sh --server HOST:PORT --to ADRES [pozostałe opcje swaksa]
WYJSCIE=$(mktemp "${TMPDIR:-/tmp}/diagnoza.XXXXXX")
trap 'rm -f "$WYJSCIE"' EXIT
swaks "$@" > "$WYJSCIE" 2>&1
KOD=$?
case "$KOD" in
0) ETAP="brak: wiadomość przyjęta" ;;
2) ETAP="połączenie: serwer nie odpowiada na tym adresie i porcie lub DNS nie zna nazwy" ;;
6) ETAP="połączenie zamknięte przez serwer bez wskazania etapu (sprawdź wyjście poniżej)" ;;
10) ETAP="brak modułu Perla wymaganego przez wybraną opcję" ;;
21) ETAP="powitanie: serwer odrzucił połączenie banerem" ;;
22) ETAP="EHLO/HELO: serwer odrzucił przedstawienie się" ;;
27) ETAP="QUIT: błąd po zakończeniu sesji" ;;
23) ETAP="MAIL FROM: nadawca odrzucony" ;;
24) ETAP="RCPT TO: adresat odrzucony" ;;
25) ETAP="DATA: serwer nie przyjął polecenia DATA" ;;
26) ETAP="treść: serwer odrzucił wiadomość po przesłaniu treści" ;;
28) ETAP="AUTH: logowanie odrzucone albo serwer nie ogłasza AUTH" ;;
29) ETAP="TLS: STARTTLS albo TLS od połączenia nie powiodło się" ;;
32) ETAP="EHLO po TLS: serwer odrzucił ponowne przedstawienie się" ;;
*) ETAP="inny etap (kod swaksa $KOD, sprawdź wyjście poniżej)" ;;
esac
ODPOWIEDZ=$(grep -E '^<\*\*|^\*\*\*' "$WYJSCIE" | head -3)
echo "kod-swaksa: $KOD"
echo "etap: $ETAP"
if [ -n "$ODPOWIEDZ" ]; then
  echo "odpowiedz-serwera:"
  echo "$ODPOWIEDZ" | sed 's/^/  /'
  case "$ODPOWIEDZ" in
  *"<** 4"*) echo "rodzaj: tymczasowy (4xx), nadawca powinien ponowić próbę" ;;
  *"<** 5"*) echo "rodzaj: trwały (5xx), ponawianie nie pomoże bez zmiany wiadomości lub konfiguracji" ;;
  esac
fi
exit "$KOD"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `swaks` · danaco-id-1276 · plik `scripts/diagnoza-smtp.sh`
