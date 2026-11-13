#!/bin/bash
# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
# Test deploy/danaco-mcp-deploy na katalogu próbnym (--account-config): zgodne wpisy launch.json, brak wpisu, dawna rejestracja
# zakresu user zgłoszona i usuwana, dawne opcje odrzucone (kod 2), nieznany serwer odrzucony.
set -euo pipefail
REPO=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
TMP=$(mktemp -d "${TMPDIR:-/tmp}/test-mcp-deploy.XXXXXX")
trap 'rm -rf "$TMP"' EXIT
fail() { echo "BŁĄD: $*" >&2; exit 1; }
launch() { python3 -c 'import json,sys
servers={n: {"type": "stdio", "command": "/danaco-kvm-gra2/danaco-services/danaco-code-cli/bin/" + f, "alwaysLoad": True}
         for n, f in (("danaco-programs-mcp", "danaco-programs-mcp.py"), ("danaco-agents-mcp", "danaco-agents-mcp.py"),
                      ("danaco-files-mcp", "danaco-files-mcp.py"), ("danaco-shell-mcp", "danaco-shell-mcp.py"),
                      ("danaco-web-mcp", "danaco-web-mcp.py"), ("danaco-tasks-mcp", "danaco-tasks-mcp.py"))}
print(json.dumps({"mcp_servers": {"mcpServers": servers, "assignments": {}}}))' "$REPO"; }

launch >"$TMP/launch.json"; echo '{"mcpServers": {}}' >"$TMP/.claude.json"
"$REPO/deploy/danaco-mcp-deploy" --server danaco-kvm-gra2 --account-config "$TMP" --check >/dev/null || fail "zgodne wpisy zgłoszone jako różnica"
for old in --serwer --sprawdz --konta --konfiguracja-konta; do
	code=0; "$REPO/deploy/danaco-mcp-deploy" "$old" x >/dev/null 2>&1 || code=$?
	[ "$code" = 2 ] || fail "dawna opcja $old przyjęta (kod $code)"
done
if grep -q 'engine\|mcp add-json' "$REPO/deploy/danaco-mcp-deploy"; then fail "dawna nazwa programu albo zapis zakresu user w skrypcie"; fi
echo '{"mcp_servers": {"mcpServers": {}}}' >"$TMP/launch.json"
if "$REPO/deploy/danaco-mcp-deploy" --server danaco-kvm-gra2 --account-config "$TMP" --check >/dev/null; then fail "brak wpisu nie został zgłoszony"; fi
launch >"$TMP/launch.json"; echo '{"mcpServers": {"danaco-programs-mcp": {}}, "other": 1}' >"$TMP/.claude.json"
if "$REPO/deploy/danaco-mcp-deploy" --server danaco-kvm-gra2 --account-config "$TMP" --check >/dev/null; then fail "dawna rejestracja zakresu user nie została zgłoszona"; fi
"$REPO/deploy/danaco-mcp-deploy" --server danaco-kvm-gra2 --account-config "$TMP" >/dev/null || fail "usunięcie dawnej rejestracji nie powiodło się"
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d["mcpServers"]=={} and d["other"]==1 else 1)' "$TMP/.claude.json" || fail "plik .claude.json po usunięciu niezgodny"
if "$REPO/deploy/danaco-mcp-deploy" --server nieznany --check >/dev/null 2>&1; then fail "nieznany serwer przyjęty"; fi
echo "OK"
