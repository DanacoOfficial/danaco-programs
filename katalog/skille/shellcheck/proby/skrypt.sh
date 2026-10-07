#!/bin/bash
for f in $(ls *.txt); do
  echo $f
done
if [ $1 == "x" ]; then
  echo "tak"
fi
cd /tmp
rm -rf $TEMP_DIR
