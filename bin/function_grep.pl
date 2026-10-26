#!/bin/sh
# function_grep.pl — Wine 11.0 (WineHQ, wine-stable dla Ubuntu 26.04) z /danaco-nexus/danaco-programs/code/wine/program (2026-10-01).
P=/danaco-nexus/danaco-programs/code/wine/program
export LD_LIBRARY_PATH="$P/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export WINEDEBUG="${WINEDEBUG:-fixme-all}"
exec "$P/bin/function_grep.pl" "$@"
