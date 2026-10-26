#!/bin/sh
# env_parallel.bash — GNU parallel + pv (pakiety Ubuntu 26.04) z /danaco-nexus/danaco-programs/system-tools/parallel-pv/program (2026-10-01).
P=/danaco-nexus/danaco-programs/system-tools/parallel-pv/program
export LD_LIBRARY_PATH="$P/usr/lib/x86_64-linux-gnu:$P/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$P/usr/bin/env_parallel.bash" "$@"
