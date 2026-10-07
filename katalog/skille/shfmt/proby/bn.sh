#!/bin/bash
x=$(( 1 + \
2 ))
if [ -f a ] && \
   [ -f b ]; then
  echo ok
fi
