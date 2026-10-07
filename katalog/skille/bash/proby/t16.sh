#!/usr/bin/env bash
set -euo pipefail
export PS4='+ ${BASH_SOURCE}:${LINENO}: '
set -x
a=1
b=2
echo $((a + b))
