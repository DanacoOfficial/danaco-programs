#!/bin/bash
# Test deploy/danaco-mcp-deploy na koncie próbnym (--account-config): zgodny wpis, brak wpisu, dawne opcje.
set -euo pipefail
REPO=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
TMP=$(mktemp -d "${TMPDIR:-/tmp}/test-mcp-deploy.XXXXXX")
trap 'rm -rf "$TMP"' EXIT
fail() { echo "BŁĄD: $*" >&2; exit 1; }

python3 -c 'import json,sys
print(json.dumps({"mcpServers": {"danaco-programs": {"type": "stdio", "command": "/usr/bin/python3", "args": [sys.argv[1] + "/danaco-programs.py"], "alwaysLoad": True}}}))' "$REPO" >"$TMP/.claude.json"
"$REPO/deploy/danaco-mcp-deploy" --server danaco-server --account-config "$TMP" --check >/dev/null || fail "zgodny wpis zgłoszony jako różnica"
"$REPO/deploy/danaco-mcp-deploy" --serwer danaco-server --konfiguracja-konta "$TMP" --sprawdz >/dev/null || fail "dawne opcje nie działają"
echo '{"mcpServers": {}}' >"$TMP/.claude.json"
if "$REPO/deploy/danaco-mcp-deploy" --server danaco-server --account-config "$TMP" --check >/dev/null; then
	fail "brak wpisu nie został zgłoszony"
fi
if "$REPO/deploy/danaco-mcp-deploy" --server nieznany --check >/dev/null 2>&1; then
	fail "nieznany serwer przyjęty"
fi
echo "OK"
