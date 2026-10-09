#!/bin/bash
set -x
cd ~/tmp/skille-proby/narzedzia-go-dodatkowe/fyne-projekt || exit 1
export GOCACHE=/danaco-nexus/danaco-cache/go-build
export GOMODCACHE=$PWD/.modcache
date
time fyne package -os linux --icon Icon.png --name KasaDemo --app-id pl.danaco.kasademo
echo "EXIT: $?"
ls -la *.tar.xz 2>&1
date
