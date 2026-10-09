#!/bin/sh
# env_parallel.fish — GNU parallel + pv (pakiety Ubuntu 26.04) z /danaco-nexus/danaco-programs/narzedzia-systemowe/parallel-pv/program (2026-10-01).
P=/danaco-nexus/danaco-programs/narzedzia-systemowe/parallel-pv/program
export LD_LIBRARY_PATH="$P/usr/lib/x86_64-linux-gnu:$P/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$P/usr/bin/env_parallel.fish" "$@"
