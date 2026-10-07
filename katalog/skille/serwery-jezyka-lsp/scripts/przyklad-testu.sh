set -o pipefail
D=~/tmp/skille-proby/serwery-jezyka-lsp
mkdir -p "$D"
cd "$D"
exec > >(tee -a wyniki.txt) 2>&1
t(){ echo "=== $1 ==="; shift; ( /usr/bin/time -f 'CZAS=%es' "$@" ) < /dev/null; echo "RC=$?"; echo; }

echo "############ bash-language-server ############"
t bashls_wersja bash-language-server --version
t bashls_pomoc bash-language-server --help

cat > test.sh <<'EOF'
#!/bin/bash
FOO=hello
echo $FOO/$BAR
EOF

# LSP mowi przez JSON-RPC po stdin/stdout - zbudujmy minimalna sekwencje initialize+didOpen+shutdown
cat > lsp-request.py << 'PYEOF'
import json, subprocess, sys

def make_msg(obj):
    body = json.dumps(obj)
    return f"Content-Length: {len(body)}\r\n\r\n{body}".encode()

proc = subprocess.Popen(sys.argv[1:], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

init = {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":None,"rootUri":None,"capabilities":{}}}
proc.stdin.write(make_msg(init))
proc.stdin.flush()

# czytaj naglowek odpowiedzi
import re
header = b""
while b"\r\n\r\n" not in header:
    header += proc.stdout.read(1)
m = re.search(rb"Content-Length: (\d+)", header)
length = int(m.group(1))
body = proc.stdout.read(length)
print("INITIALIZE RESPONSE:", body[:300])

shutdown = {"jsonrpc":"2.0","id":2,"method":"shutdown","params":None}
proc.stdin.write(make_msg(shutdown))
proc.stdin.flush()
proc.terminate()
PYEOF
t bashls_initialize timeout 10 python3 lsp-request.py bash-language-server start

echo "############ yaml-language-server ############"
t yamlls_wersja yaml-language-server --version
t yamlls_pomoc yaml-language-server --help
t yamlls_initialize timeout 10 python3 lsp-request.py yaml-language-server --stdio

echo "############ jdtls ############"
t jdtls_wersja jdtls --version 2>&1 | head -10
t jdtls_pomoc jdtls --help 2>&1 | head -30
mkdir -p jdtls-workspace jdtls-data
timeout 30 python3 lsp-request.py jdtls -data "$PWD/jdtls-data" 2>&1 | head -c 2000
echo "RC_jdtls=$?"

du -sh "$D"
echo "DONE"
