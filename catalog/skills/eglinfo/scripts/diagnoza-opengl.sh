#!/bin/bash
# skill: eglinfo · danaco-id: danaco-id-0548 · program: eglinfo · plik: scripts/diagnoza-opengl.sh
# Diagnoza programowego OpenGL i EGL bez ekranu: renderer, wersje OpenGL i OpenGL ES, limit tekstury; kod 0 = działa llvmpipe, 1 = brak renderera programowego.
# Użycie: diagnoza-opengl.sh. Używa platformy surfaceless (-p), bo zmienna EGL_PLATFORM nie zawęża wydruku tej wersji eglinfo.
set -uo pipefail
wyjscie=$(nice -n 10 timeout 30 eglinfo -B -p surfaceless 2>&1)
renderer=$(echo "$wyjscie" | grep -m1 "core profile renderer" | sed 's/.*renderer: //')
echo "renderer: ${renderer:-brak}"
echo "OpenGL: $(echo "$wyjscie" | grep -m1 "core profile version" | sed 's/.*version: //')"
echo "OpenGL ES: $(echo "$wyjscie" | grep -m1 "ES profile version" | sed 's/.*version: //')"
limit=$(nice -n 10 timeout 30 eglinfo -l -p surfaceless -a glcore 2>&1 | grep -m1 GL_MAX_TEXTURE_SIZE | sed 's/.*= //')
echo "największa tekstura: ${limit:-brak}"
if echo "$renderer" | grep -qi llvmpipe; then
  echo "WYNIK: programowy OpenGL działa (llvmpipe)"
  exit 0
fi
echo "WYNIK: brak llvmpipe, środowisko graficzne wymaga naprawy" >&2
exit 1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
