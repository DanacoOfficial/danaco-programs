#!/bin/sh
# skill: qgis-process
# danaco-id: danaco-id-0203
# program: qgis_process
# plik: scripts/qgis.sh
#
# Wywołuje qgis_process z ustawieniami wymaganymi na serwerze bez ekranu: QT_QPA_PLATFORM=offscreen.
# Bez opcji --gdal dodaje --no-python (tylko algorytmy natywne, krótszy start). Z opcją --gdal
# dodaje PYTHONPATH, dzięki czemu widoczne są algorytmy gdal: i grass:.
# Użycie: qgis.sh [--gdal] ARGUMENTY_QGIS_PROCESS...

export QT_QPA_PLATFORM=offscreen

if [ "$1" = "--gdal" ]; then
  shift
  PYTHONPATH=/usr/lib/python3/dist-packages${PYTHONPATH:+:$PYTHONPATH}
  export PYTHONPATH
  exec qgis_process "$@"
fi

exec qgis_process --no-python "$@"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qgis-process` · danaco-id-0203 · plik `scripts/qgis.sh`
