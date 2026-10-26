#!/bin/sh
# sitespeed.io: pomiar wydajnosci stron (Core Web Vitals, zasoby, raport HTML) w Chrome for Testing bez okna.
# Dopisuje sciezke Chrome i zgodnego chromedrivera, chyba ze podano wlasne.
CH="$(readlink -f /danaco-nexus/danaco-programs/bin/chrome)"; DR=/danaco-nexus/danaco-programs/web/axe-core/program/chromedriver
case " $* " in *chrome.binaryPath*) CH="";; esac
set -- ${CH:+--browsertime.chrome.binaryPath "$CH" --browsertime.chrome.chromedriverPath "$DR"} --browsertime.headless true "$@"
exec /danaco-nexus/danaco-programs/code/node/bin/node /danaco-nexus/danaco-programs/web/sitespeed/program/node_modules/sitespeed.io/bin/sitespeed.js "$@"
