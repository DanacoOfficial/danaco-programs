#!/bin/bash
# skill: csvw2datasette · danaco-id: danaco-id-0119 · program: csvw2datasette · plik: scripts/dane-wzorcowe.sh
# Tworzy w bieżącym katalogu dwa pliki CSV i ich metadane CSVW (jedna tabela oraz grupa z kluczem obcym).
set -euo pipefail
printf 'id,imie,wiek,miasto\n1,Anna,31,Łódź\n2,Jan,25,Kraków\n3,Ola,40,Gdańsk\n' > ludzie.csv
printf 'id,klient,kwota\n10,1,120.50\n11,2,99.90\n' > zamowienia.csv
cat > ludzie-metadata.json <<'JSON'
{
 "@context": "http://www.w3.org/ns/csvw",
 "tables": [
  {
   "url": "ludzie.csv",
   "dc:title": "Ludzie",
   "dialect": {
    "delimiter": ",",
    "header": true
   },
   "tableSchema": {
    "columns": [
     {
      "name": "id",
      "datatype": "integer"
     },
     {
      "name": "imie",
      "datatype": "string"
     },
     {
      "name": "wiek",
      "datatype": {
       "base": "integer",
       "minimum": 0
      }
     },
     {
      "name": "miasto",
      "datatype": "string"
     }
    ],
    "primaryKey": "id"
   }
  }
 ]
}
JSON
cat > sklep-metadata.json <<'JSON'
{
 "@context": "http://www.w3.org/ns/csvw",
 "tables": [
  {
   "url": "ludzie.csv",
   "dc:title": "Ludzie",
   "dialect": {
    "delimiter": ",",
    "header": true
   },
   "tableSchema": {
    "columns": [
     {
      "name": "id",
      "datatype": "integer"
     },
     {
      "name": "imie",
      "datatype": "string"
     },
     {
      "name": "wiek",
      "datatype": {
       "base": "integer",
       "minimum": 0
      }
     },
     {
      "name": "miasto",
      "datatype": "string"
     }
    ],
    "primaryKey": "id"
   }
  },
  {
   "url": "zamowienia.csv",
   "dc:title": "Zamówienia",
   "dialect": {
    "delimiter": ",",
    "header": true
   },
   "tableSchema": {
    "columns": [
     {
      "name": "id",
      "datatype": "integer"
     },
     {
      "name": "klient",
      "datatype": "integer"
     },
     {
      "name": "kwota",
      "datatype": "decimal"
     }
    ],
    "primaryKey": "id",
    "foreignKeys": [
     {
      "columnReference": "klient",
      "reference": {
       "resource": "ludzie.csv",
       "columnReference": "id"
      }
     }
    ]
   }
  }
 ]
}
JSON
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csvw2datasette` · danaco-id-0119 · plik `scripts/dane-wzorcowe.sh`
