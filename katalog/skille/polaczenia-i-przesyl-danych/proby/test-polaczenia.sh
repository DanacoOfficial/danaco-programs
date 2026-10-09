#!/bin/bash
# Przebieg testowy croc + autossh, uruchamiany na ns341156 przez:
#   ssh admin@10.10.0.2 'bash -s' < test-polaczenia.sh
# Katalog roboczy $D jest tworzony i sprzatany recznie (proby/ w skillu NIE jest
# synchronizowany 1:1 z tym katalogiem - to jest wersja odniesienia do lektury).
set -x
D=/danaco-nexus/danaco-user/admin/tmp/skille-proby/polaczenia-i-przesyl-danych
mkdir -p "$D"
cd "$D"

echo "########## CROC (przekaznik wlasny, w pelni lokalny) ##########"
mkdir -p wysylka odbior
echo "Tajny raport Nexus - wersja robocza 2026-09-28" > wysylka/raport.txt
dd if=/dev/urandom of=wysylka/dane.bin bs=1024 count=50 2>/dev/null
sha256sum wysylka/raport.txt wysylka/dane.bin > /tmp/sumy-przed.txt

echo "-- 1. wersja --"
croc --version < /dev/null 2>&1

echo "-- 2. wlasny przekaznik (relay) w tle, NIE domyslny croc.schollz.com --"
nohup croc relay --port 9109 > relay.log 2>&1 < /dev/null &
RELAY_PID=$!
sleep 2
cat relay.log

echo "-- 3. wysylka: kod PRZEZ ZMIENNA SRODOWISKOWA CROC_SECRET (jedyny scriptowalny sposob w 11.x) --"
cd wysylka
CROC_SECRET=nexus-test-42 nohup croc --relay 127.0.0.1:9109 send raport.txt dane.bin \
  > ../wyslano.log 2>&1 < /dev/null &
SEND_PID=$!
cd ..
sleep 2
cat wyslano.log

echo "-- 4. odbior w osobnym katalogu, ten sam CROC_SECRET --"
cd odbior
CROC_SECRET=nexus-test-42 timeout 20 croc --relay 127.0.0.1:9109 --yes < /dev/null > ../odebrano.log 2>&1
echo "exit odbioru: $?"
cd ..
cat odebrano.log
ls -la odbior/

echo "-- 5. weryfikacja integralnosci (sumy kontrolne SHA-256 przed/po) --"
sha256sum odbior/raport.txt odbior/dane.bin > /tmp/sumy-po.txt
diff <(cut -d' ' -f1 /tmp/sumy-przed.txt) <(cut -d' ' -f1 /tmp/sumy-po.txt) && echo "SUMY IDENTYCZNE - transfer bez uszkodzen"

echo "-- 6. PUŁAPKA: --classic (kod wprost w wierszu polecen) wymaga interaktywnego y/N przy PIERWSZYM uzyciu --"
cd odbior
timeout 5 croc --relay 127.0.0.1:9109 --classic --yes nexus-test-nigdy-nie-wyslany < /dev/null > ../klasyczny.log 2>&1
echo "exit trybu --classic bez wczesniejszej zgody: $?"
cd ..
cat klasyczny.log

kill $RELAY_PID 2>/dev/null
wait $SEND_PID 2>/dev/null

echo "-- 7. zatrzymanie przekaznika potwierdzone --"
ps -p $RELAY_PID 2>&1

echo "########## AUTOSSH ##########"
echo "-- 8. wersja --"
autossh -V < /dev/null 2>&1

echo "-- 9. tunel portu przez autossh (localhost, wlasny klucz testowy jednorazowy) --"
python3 -c "
import http.server
http.server.HTTPServer(('127.0.0.1', 9201), http.server.SimpleHTTPRequestHandler).serve_forever()
" < /dev/null > /dev/null 2>&1 &
WEB_PID=$!
sleep 1

AUTOSSH_GATETIME=0 nohup autossh -M 0 -N \
  -o "StrictHostKeyChecking=no" -o "ExitOnForwardFailure=yes" \
  -o "ServerAliveInterval=5" -o "ServerAliveCountMax=2" \
  -i klucz-testowy \
  -L 9202:127.0.0.1:9201 \
  admin@localhost > autossh.log 2>&1 < /dev/null &
AUTOSSH_PID=$!
sleep 2

echo "-- 10. proces potomny ssh znaleziony przez pgrep -P (NIE pkill -f, patrz pulapki) --"
ps -o pid,ppid,cmd -p $AUTOSSH_PID 2>/dev/null
SSH_CHILD_PID=$(pgrep -P $AUTOSSH_PID)
echo "PID autossh: $AUTOSSH_PID, PID potomnego ssh: $SSH_CHILD_PID"

echo "-- 11. test polaczenia przez tunel --"
curl -s -o /dev/null -w "kod HTTP przez tunel: %{http_code}\n" http://127.0.0.1:9202/
cat autossh.log

echo "-- 12. zamkniecie tunelu PO PID (nie pkill -f) i weryfikacja skutku --"
kill $SSH_CHILD_PID 2>/dev/null
kill $AUTOSSH_PID 2>/dev/null
kill $WEB_PID 2>/dev/null
sleep 1
curl -s -o /dev/null -w "kod HTTP PO zamknieciu (oczekiwany blad polaczenia): %{http_code}\n" --max-time 2 http://127.0.0.1:9202/ 2>&1

echo "########## IMAPSYNC ##########"
echo "-- 13. wersja --"
imapsync --version < /dev/null 2>&1

echo "-- 14. proba polaczenia z nieistniejacym serwerem (czytelnosc bledu, kod wyjscia) --"
timeout 10 imapsync --host1 nieistniejacy-serwer.invalid --user1 a --password1 x \
  --host2 nieistniejacy-serwer.invalid --user2 b --password2 y \
  --dry < /dev/null > /tmp/imapsync.log 2>&1
echo "exit: $?"
tail -20 /tmp/imapsync.log

echo "-- 15. proba wobec fikcyjnego serwera IMAP lokalnego (patrz fikcyjny-serwer-imap.py) --"
python3 proby-fikcyjny-serwer-imap.py < /dev/null > fakeimap.log 2>&1 &
FAKE_PID=$!
sleep 1
timeout 10 imapsync --host1 127.0.0.1 --port1 9301 --user1 test1 --password1 x \
  --host2 127.0.0.1 --port2 9301 --user2 test2 --password2 y \
  --dry < /dev/null > /tmp/imapsync2.log 2>&1
echo "exit: $?"
tail -15 /tmp/imapsync2.log
kill $FAKE_PID 2>/dev/null

echo "-- posprzatanie klucza testowego z authorized_keys --"
grep -v -F "$(cat klucz-testowy.pub)" ~/.ssh/authorized_keys > /tmp/ak-nowy.txt
mv /tmp/ak-nowy.txt ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys

echo "########## ROZMIARY ##########"
du -sh "$D"
