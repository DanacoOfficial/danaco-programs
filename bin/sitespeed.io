#!/bin/sh
# sitespeed.io: pomiar wydajnosci stron (Core Web Vitals, zasoby, raport HTML) w Chrome for Testing bez okna.
# Dopisuje sciezke Chrome i zgodnego chromedrivera, chyba ze podano wlasne.
CH="$(readlink -f /danaco/programy/bin/chrome)"; DR=/danaco/programy/web/axe-core/program/chromedriver
case " $* " in *chrome.binaryPath*) CH="";; esac
set -- ${CH:+--browsertime.chrome.binaryPath "$CH" --browsertime.chrome.chromedriverPath "$DR"} --browsertime.headless true "$@"
exec /danaco/programy/kod/node/bin/node /danaco/programy/web/sitespeed/program/node_modules/sitespeed.io/bin/sitespeed.js "$@"
