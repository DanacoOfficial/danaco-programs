#!/bin/sh
# Copyright (c) 2026 Danaco Official | Danaco Holding Group Sp. z o.o. All rights reserved.
# Use is subject to license terms: see the LICENSE file or https://www.danaco-group.pl
# https://github.com/DanacoOfficial | support@danaco-group.pl
# testssl.sh: audyt TLS serwera - ta sama nakladka co `testssl` (program przenosny z pakietu Ubuntu 26.04
# w /danaco-nexus/danaco-programs/security/testssl/program). Wczesniej wskazywala usuniety /usr/bin/testssl. (2026-10-01)
exec /danaco-nexus/danaco-programs/bin/testssl "$@"
