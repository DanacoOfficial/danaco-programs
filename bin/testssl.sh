#!/bin/sh
# testssl.sh: audyt TLS serwera - ta sama nakladka co `testssl` (program przenosny z pakietu Ubuntu 26.04
# w /danaco/programy/bezpieczenstwo/testssl/program). Wczesniej wskazywala usuniety /usr/bin/testssl. (2026-10-01)
exec /danaco/programy/bin/testssl "$@"
