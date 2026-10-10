#!/bin/sh
# skill: oasdiff
# danaco-id: danaco-id-0806
# program: oasdiff
# plik: scripts/specyfikacje-przykladowe.sh
# Dwie wersje specyfikacji API faktur w bieżącym katalogu: w nowej parametr rok stał się wymagany,
# zniknęła ścieżka /faktury/{id} i opcjonalne pole kwota w odpowiedzi.
set -eu
cat > stara.yaml <<'YAML'
openapi: 3.1.0
info: {title: Faktury, version: 1.0.0}
paths:
  /faktury:
    get:
      parameters:
        - {name: rok, in: query, required: false, schema: {type: integer}}
      responses:
        '200':
          description: Lista
          content:
            application/json:
              schema: {type: array, items: {type: object, properties: {numer: {type: string}, kwota: {type: number}}, required: [numer]}}
  /faktury/{id}:
    get:
      parameters: [{name: id, in: path, required: true, schema: {type: string}}]
      responses: {'200': {description: Faktura}}
YAML
cat > nowa.yaml <<'YAML'
openapi: 3.1.0
info: {title: Faktury, version: 2.0.0}
paths:
  /faktury:
    get:
      parameters:
        - {name: rok, in: query, required: true, schema: {type: integer}}
        - {name: strona, in: query, required: false, schema: {type: integer}}
      responses:
        '200':
          description: Lista
          content:
            application/json:
              schema: {type: array, items: {type: object, properties: {numer: {type: string}}, required: [numer]}}
YAML
echo "utworzono stara.yaml i nowa.yaml"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `oasdiff` · danaco-id-0806 · plik `scripts/specyfikacje-przykladowe.sh`
