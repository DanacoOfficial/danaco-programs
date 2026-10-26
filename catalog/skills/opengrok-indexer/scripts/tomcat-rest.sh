#!/usr/bin/env bash
# skill: opengrok-indexer
# danaco-id: danaco-id-0808
# program: opengrok-indexer
# plik: scripts/tomcat-rest.sh
# Tymczasowo uruchamia Tomcat dołączony do OpenGrok na pętli zwrotnej, odpytuje REST API o definicję
# i pełny tekst, po czym zatrzymuje serwer. Instalacja Tomcata zostaje tylko do odczytu: zapisywalny
# CATALINA_BASE powstaje w katalogu roboczym i jest usuwany na końcu.
# Użycie: tomcat-rest.sh CONFIGURATION_XML SYMBOL [FRAZA]
# Kody wyjścia: 0 odpowiedzi pobrane, 1 serwer niegotowy, 2 błąd użycia.
set -euo pipefail

konfiguracja=${1:-}
symbol=${2:-}
fraza=${3:-$symbol}
if [ ! -f "$konfiguracja" ] || [ -z "$symbol" ]; then
  echo "BŁĄD: użycie: tomcat-rest.sh CONFIGURATION_XML SYMBOL [FRAZA]" >&2
  exit 2
fi
konfiguracja=$(readlink -f "$konfiguracja")

og=/danaco-nexus/danaco-programs/servers/opengrok/program/opengrok-1.14.19
dom=/danaco-nexus/danaco-programs/servers/opengrok/program/apache-tomcat-10.1.60
wolny_port() {
  python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'
}
port_http=$(wolny_port)
port_stop=$(wolny_port)

baza=$(mktemp -d)
export CATALINA_HOME=$dom CATALINA_BASE=$baza CATALINA_PID=$baza/catalina.pid
export JAVA_HOME=/danaco-nexus/danaco-programs/code/java/jdk-21
export JAVA_OPTS="-Xmx512m"
trap '"$dom/bin/catalina.sh" stop 10 -force > /dev/null 2>&1 || true; sleep 1; rm -r "$baza"' EXIT

mkdir -p "$baza"/{conf/Catalina/localhost,logs,temp,webapps,work}
cp "$dom"/conf/{web.xml,catalina.properties,catalina.policy,context.xml,tomcat-users.xml} "$baza/conf/"
cat > "$baza/conf/server.xml" <<KONIEC
<?xml version="1.0" encoding="UTF-8"?>
<Server port="$port_stop" shutdown="SHUTDOWN">
  <Service name="Catalina">
    <Connector port="$port_http" address="127.0.0.1" protocol="HTTP/1.1" connectionTimeout="20000"/>
    <Engine name="Catalina" defaultHost="localhost">
      <Host name="localhost" appBase="webapps" unpackWARs="true" autoDeploy="true"/>
    </Engine>
  </Service>
</Server>
KONIEC
cat > "$baza/conf/Catalina/localhost/source.xml" <<KONIEC
<?xml version="1.0" encoding="UTF-8"?>
<Context docBase="$og/lib/source.war">
  <Parameter name="CONFIGURATION" value="$konfiguracja" override="false"/>
</Context>
KONIEC

"$dom/bin/catalina.sh" start > "$baza/start.log" 2>&1

zapytanie() {
  python3 -I -c 'import sys, urllib.request; print(urllib.request.urlopen(sys.argv[1], timeout=5).read().decode())' "$1"
}
adres="http://127.0.0.1:$port_http/source/api/v1/search"
gotowy=0
for _ in $(seq 1 60); do
  if zapytanie "$adres?full=x" > /dev/null 2>&1; then gotowy=1; break; fi
  sleep 2
done
if [ "$gotowy" -ne 1 ]; then
  echo "BŁĄD: serwer niegotowy, koniec dziennika:" >&2
  tail -n 20 "$baza/logs/catalina."*.log >&2 || true
  exit 1
fi
echo "definicja $symbol:"
zapytanie "$adres?def=$symbol&maxresults=5"
echo "pełny tekst $fraza:"
zapytanie "$adres?full=$fraza&maxresults=5"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `opengrok-indexer` · danaco-id-0808 · plik `scripts/tomcat-rest.sh`
