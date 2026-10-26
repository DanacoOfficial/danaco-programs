#!/bin/bash
# skill: jconsole
# danaco-id: danaco-id-0741
# program: jconsole
# plik: scripts/zrzut-okna.sh
# Otwiera jconsole na prywatnym wirtualnym ekranie, łączy z JVM (PID albo host:port), wybiera zakładkę,
# zapisuje zrzut ekranu i zamyka okno. Użycie: zrzut-okna.sh CEL PLIK.png [zakladka]
# Zakładki: przeglad (domyślna), pamiec, watki, klasy, podsumowanie, mbeany; zakleszczenia = watki
# z naciśniętym przyciskiem Detect Deadlock.
set -u
if [ "${ZRZUT_OKNA_XVFB:-}" != 1 ]; then
  export ZRZUT_OKNA_XVFB=1
  exec xvfb-run -a -s '-screen 0 1280x1024x24' "$0" "$@"
fi
cel=${1:?podaj PID albo host:port}
plik=${2:?podaj plik PNG}
zakladka=${3:-przeglad}
case "$zakladka" in
  przeglad) x=45 ;; pamiec) x=119 ;; watki|zakleszczenia) x=188 ;; klasy) x=255 ;; podsumowanie) x=337 ;; mbeany) x=423 ;;
  *) echo "nieznana zakładka: $zakladka" >&2; exit 2 ;;
esac
/danaco-nexus/danaco-programs/code/java/jdk-21/bin/jconsole -J-Xmx256m -interval=1 "$cel" >/dev/null 2>&1 &
j=$!
trap 'kill $j 2>/dev/null' EXIT
okno=
for _ in $(seq 60); do
  okno=$(xdotool search --name 'Java Monitoring & Management Console' 2>/dev/null | head -1)
  [ -n "$okno" ] && break
  sleep 0.5
done
[ -z "$okno" ] && { echo "okno jconsole nie pojawiło się" >&2; exit 1; }
echo "okno: $(xdotool getwindowname "$okno")"
# jconsole najpierw próbuje SSL i pokazuje pytanie o połączenie bez SSL; przycisk leży w stałym miejscu okna 900x750.
sleep 8
xdotool mousemove --window "$okno" 374 203 click 1
sleep 4
xdotool mousemove --window "$okno" "$x" 63 click 1
sleep 4
if [ "$zakladka" = zakleszczenia ]; then
  xdotool mousemove --window "$okno" 318 717 click 1
  sleep 3
fi
magick import -window root "$plik"
# Ikona połączenia w prawym górnym rogu: zielona po połączeniu, żółta przy rozłączeniu.
zielona=$(magick "$plik" -format '%[fx:p{1062,200}.g>p{1062,200}.r]' info:)
if [ "$zielona" = 1 ]; then
  echo "połączenie: nawiązane, zrzut $plik"
else
  echo "połączenie: brak, zrzut $plik"
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jconsole` · danaco-id-0741 · plik `scripts/zrzut-okna.sh`
