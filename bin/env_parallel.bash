#!/bin/sh
# Copyright (c) 2026 Danaco Official | Danaco Holding Group Sp. z o.o. All rights reserved.
# Use is subject to license terms: see the LICENSE file or https://www.danaco-group.pl
# https://github.com/DanacoOfficial | support@danaco-group.pl
# env_parallel.bash — GNU parallel + pv (pakiety Ubuntu 26.04) z /danaco-nexus/danaco-programs/system-tools/parallel-pv/program (2026-10-01).
P=/danaco-nexus/danaco-programs/system-tools/parallel-pv/program
export LD_LIBRARY_PATH="$P/usr/lib/x86_64-linux-gnu:$P/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$P/usr/bin/env_parallel.bash" "$@"
