#!/bin/bash
suma() {
  local a=$1 b=$2
  if [ "$a" -lt 0 ]; then
    a=$((-a))
  fi
  echo $((a + b))
}
tryb=${1:-dodaj}
if [ "$tryb" = "dodaj" ]; then
  suma 2 3
elif [ "$tryb" = "odejmij" ]; then
  echo $(( $2 - $3 ))
else
  echo "nieznany tryb"
  exit 2
fi
