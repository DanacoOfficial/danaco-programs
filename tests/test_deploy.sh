#!/bin/bash
# Test deploy/danaco-mcp-deploy na koncie próbnym (--account-config): zgodne wpisy, brak wpisu, dawne opcje odrzucone (kod 2),
# ścieżka programu Danaco Code CLI bez dawnej nazwy.
set -euo pipefail
REPO=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
TMP=$(mktemp -d "${TMPDIR:-/tmp}/test-mcp-deploy.XXXXXX")
trap 'rm -rf "$TMP"' EXIT
fail() { echo "BŁĄD: $*" >&2; exit 1; }

python3 -c 'import json,sys
print(json.dumps({"mcpServers": {n: {"type": "stdio", "command": "/usr/bin/python3", "args": [sys.argv[1] + "/" + f], "alwaysLoad": True}
                                 for n, f in (("danaco-programs", "danaco-programs.py"), ("danaco-agents", "danaco-agents.py"))}}))' "$REPO" >"$TMP/.claude.json"
"$REPO/deploy/danaco-mcp-deploy" --server danaco-server --account-config "$TMP" --check >/dev/null || fail "zgodne wpisy zgłoszone jako różnica"
for old in --serwer --sprawdz --konta --konfiguracja-konta; do
	code=0; "$REPO/deploy/danaco-mcp-deploy" "$old" x >/dev/null 2>&1 || code=$?
	[ "$code" = 2 ] || fail "dawna opcja $old przyjęta (kod $code)"
done
grep -q 'bin/danaco-code-cli-production$' "$REPO/deploy/danaco-mcp-deploy" || fail "brak ścieżki bin/danaco-code-cli-production"
if grep -q 'engine' "$REPO/deploy/danaco-mcp-deploy"; then fail "dawna nazwa programu w skrypcie"; fi
echo '{"mcpServers": {}}' >"$TMP/.claude.json"
if "$REPO/deploy/danaco-mcp-deploy" --server danaco-server --account-config "$TMP" --check >/dev/null; then
	fail "brak wpisu nie został zgłoszony"
fi
if "$REPO/deploy/danaco-mcp-deploy" --server nieznany --check >/dev/null 2>&1; then
	fail "nieznany serwer przyjęty"
fi
echo "OK"
