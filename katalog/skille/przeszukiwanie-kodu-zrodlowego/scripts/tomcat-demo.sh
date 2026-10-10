#!/bin/bash
# Tymczasowo stawia Tomcat dolaczony do instalacji OpenGrok, zeby zapytac indeks przez REST API,
# po czym zatrzymuje serwer i nie zostawia sladu poza katalogiem roboczym. Nie dotyka
# /danaco-nexus/danaco-programs (CATALINA_HOME z instalacji OpenGrok zostaje tylko do odczytu) - cala
# zapisywalna baza Tomcata (CATALINA_BASE) powstaje we wskazanym katalogu roboczym.
#
# Wymaga wczesniej zbudowanego indeksu OpenGrok (opengrok-indexer -W .../configuration.xml,
# patrz SKILL.md przepis 8).
#
# Uzycie: tomcat-demo.sh <configuration.xml> <katalog_roboczy> [port_http] [port_shutdown]
# Przyklad: tomcat-demo.sh ./dane-opengrok/configuration.xml ./robocze-tomcat 18080 18005
set -uo pipefail

CONF_XML="${1:?podaj sciezke do configuration.xml zbudowanego opengrok-indexer -W}"
ROBOCZY="${2:?podaj katalog roboczy (do zapisu)}"
HTTP_PORT="${3:-18080}"
SHUTDOWN_PORT="${4:-18005}"

OG_HOME=/danaco-nexus/danaco-programs/serwery/opengrok/program/opengrok-1.14.19
CH=/danaco-nexus/danaco-programs/serwery/opengrok/program/apache-tomcat-10.1.60
WAR="$OG_HOME/lib/source.war"

if [ ! -f "$CONF_XML" ]; then
  echo "BLAD: nie znaleziono configuration.xml: $CONF_XML" >&2
  exit 2
fi
CONF_XML_ABS="$(readlink -f "$CONF_XML")"
mkdir -p "$ROBOCZY"
ROBOCZY_ABS="$(readlink -f "$ROBOCZY")"
BASE="$ROBOCZY_ABS/tomcat-baza"

echo "== przygotowanie CATALINA_BASE ($BASE) =="
rm -rf "$BASE"
mkdir -p "$BASE"/{conf/Catalina/localhost,logs,temp,webapps,work}
cp "$CH/conf/web.xml" "$CH/conf/catalina.properties" "$CH/conf/catalina.policy" \
   "$CH/conf/context.xml" "$CH/conf/tomcat-users.xml" "$BASE/conf/"

cat > "$BASE/conf/server.xml" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<Server port="$SHUTDOWN_PORT" shutdown="SHUTDOWN">
  <Listener className="org.apache.catalina.startup.VersionLoggerListener" />
  <Listener className="org.apache.catalina.core.AprLifecycleListener" />
  <Listener className="org.apache.catalina.core.JreMemoryLeakPreventionListener" />
  <Listener className="org.apache.catalina.mbeans.GlobalResourcesLifecycleListener" />
  <Listener className="org.apache.catalina.core.ThreadLocalLeakPreventionListener" />
  <GlobalNamingResources>
    <Resource name="UserDatabase" auth="Container"
              type="org.apache.catalina.UserDatabase"
              factory="org.apache.catalina.users.MemoryUserDatabaseFactory"
              pathname="conf/tomcat-users.xml" />
  </GlobalNamingResources>
  <Service name="Catalina">
    <!-- address="127.0.0.1": nasluch WYLACZNIE lokalny, nigdy na zewnetrznym interfejsie -->
    <Connector port="$HTTP_PORT" address="127.0.0.1" protocol="HTTP/1.1"
               connectionTimeout="20000" maxParameterCount="1000" />
    <Engine name="Catalina" defaultHost="localhost">
      <Realm className="org.apache.catalina.realm.LockOutRealm">
        <Realm className="org.apache.catalina.realm.UserDatabaseRealm" resourceName="UserDatabase"/>
      </Realm>
      <Host name="localhost" appBase="webapps" unpackWARs="true" autoDeploy="true" />
    </Engine>
  </Service>
</Server>
EOF

# override="false" jest KLUCZOWE: domyslnie (override="true" albo brak atrybutu) wygrywa
# wartosc CONFIGURATION zaszyta w web.xml aplikacji (/var/opengrok/etc/configuration.xml,
# nieistniejaca na tym serwerze) i webapp pada przy starcie z FileNotFoundException.
cat > "$BASE/conf/Catalina/localhost/source.xml" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<Context docBase="$WAR">
    <Parameter name="CONFIGURATION" value="$CONF_XML_ABS" override="false"/>
</Context>
EOF

echo "== start Tomcata (port $HTTP_PORT, shutdown $SHUTDOWN_PORT) =="
export CATALINA_HOME="$CH"
export CATALINA_BASE="$BASE"
export CATALINA_PID="$BASE/catalina.pid"   # wymagane, zeby "stop -force" mial czym dobic proces
export JAVA_HOME=/danaco-nexus/danaco-programs/kod/java/jdk-21
"$CH/bin/catalina.sh" start
sleep 1

echo "== oczekiwanie na gotowosc (do 120 s) =="
GOTOWY=0
KOD=""
for i in $(seq 1 60); do
  KOD=$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 \
    "http://127.0.0.1:$HTTP_PORT/source/api/v1/search?full=x" 2>/dev/null)
  if [ -n "$KOD" ] && [ "$KOD" != "000" ]; then
    GOTOWY=1
    break
  fi
  sleep 2
done
echo "gotowy: $GOTOWY (po probie $i, ostatni kod HTTP: $KOD)"

if [ "$GOTOWY" = "1" ]; then
  echo "== przykladowe zapytania (podmien parametry pod wlasny indeks) =="
  echo "-- definicje (def=<symbol>) --"
  curl -s "http://127.0.0.1:$HTTP_PORT/source/api/v1/search?def=main&maxresults=5"; echo
  echo "-- pelny tekst (full=<fraza>) --"
  curl -s "http://127.0.0.1:$HTTP_PORT/source/api/v1/search?full=main&maxresults=5"; echo
else
  echo "== NIEGOTOWY - ostatnie linie logu =="
  tail -60 "$BASE/logs/catalina.out" 2>&1
fi

echo "== zatrzymanie Tomcata =="
"$CH/bin/catalina.sh" stop 10 -force
sleep 2
RESZTKI=$(pgrep -f -- "-Dcatalina.base=$BASE" 2>/dev/null)
if [ -n "$RESZTKI" ]; then
  echo "== proces nie zamknal sie grzecznie - wymuszone domkniecie PID: $RESZTKI =="
  kill -9 $RESZTKI 2>&1
fi
echo "== koniec (CATALINA_BASE $BASE mozna teraz bezpiecznie usunac: rm -rf) =="
