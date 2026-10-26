#!/bin/sh
# afl-cmin.bash — AFL++ 4.33c (pakiet Ubuntu 26.04) z /danaco-nexus/danaco-programs/code/aflplusplus/program (2026-10-01).
P=/danaco-nexus/danaco-programs/code/aflplusplus/program
export LD_LIBRARY_PATH="$P/usr/lib/x86_64-linux-gnu:$P/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export AFL_PATH="${AFL_PATH:-$P/usr/lib/afl}"
export AFL_CC="${AFL_CC:-/danaco-nexus/danaco-programs/code/clang-llvm/program/usr/lib/llvm-21/bin/clang}" AFL_CXX="${AFL_CXX:-/danaco-nexus/danaco-programs/code/clang-llvm/program/usr/lib/llvm-21/bin/clang++}"
exec "$P/usr/bin/afl-cmin.bash" "$@"
