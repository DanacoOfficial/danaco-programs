#!/bin/bash
set -x
cd "$(dirname "$0")/serwer"
PORT=47301

echo "### FAZA 1: serwer BEZ reflection ###"
PORT=$PORT WITH_REFLECTION=0 setsid ./serwer-echo > serwer1.log 2>&1 < /dev/null &
PID1=$!
sleep 1
echo "--- 1a. list przez lokalny .proto (bez reflection) ---"
grpcurl -plaintext -import-path .. -proto echo.proto 127.0.0.1:$PORT list
echo "--- 1b. wywolanie metody przez lokalny .proto ---"
grpcurl -plaintext -import-path .. -proto echo.proto -d "{\"tekst\":\"Nexus\"}" 127.0.0.1:$PORT echo.v1.Echo/Powtorz
echo "--- 1c. list BEZ -proto i BEZ reflection (oczekiwany blad) ---"
grpcurl -plaintext 127.0.0.1:$PORT list
echo "--- koniec fazy 1, zabijam serwer ---"
kill $PID1 2>/dev/null
wait $PID1 2>/dev/null
sleep 1

echo "### FAZA 2: serwer Z reflection ###"
PORT=$PORT WITH_REFLECTION=1 setsid ./serwer-echo > serwer2.log 2>&1 < /dev/null &
PID2=$!
sleep 1
echo "--- 2a. list przez reflection (bez -proto) ---"
grpcurl -plaintext 127.0.0.1:$PORT list
echo "--- 2b. describe przez reflection ---"
grpcurl -plaintext 127.0.0.1:$PORT describe echo.v1.Echo
echo "--- 2c. wywolanie metody przez reflection ---"
grpcurl -plaintext -d "{\"tekst\":\"Nexus przez reflection\"}" 127.0.0.1:$PORT echo.v1.Echo/Powtorz
echo "--- 2d. odzyskanie schematu .proto z dzialajacego serwera ---"
mkdir -p odzyskane
grpcurl -plaintext -proto-out-dir odzyskane 127.0.0.1:$PORT describe echo.v1.Echo > /dev/null
find odzyskane -type f
echo "--- koniec fazy 2, zabijam serwer ---"
kill $PID2 2>/dev/null
wait $PID2 2>/dev/null
echo "### KONIEC TESTU ###"
