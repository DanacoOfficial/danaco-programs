import json, subprocess, sys

def send(proc, obj):
    data = json.dumps(obj) + "\n"
    proc.stdin.write(data.encode())
    proc.stdin.flush()

def recv(proc):
    line = proc.stdout.readline()
    return json.loads(line) if line else None

proc = subprocess.Popen(
    ["darktable-mcp"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
)
send(proc, {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}})
resp = recv(proc)
print("INIT:", json.dumps(resp)[:500])
send(proc, {"jsonrpc":"2.0","method":"notifications/initialized"})
send(proc, {"jsonrpc":"2.0","id":2,"method":"tools/list"})
resp2 = recv(proc)
tools = resp2.get("result",{}).get("tools",[])
print("LICZBA NARZEDZI:", len(tools))
for t in tools:
    print("-", t["name"], ":", t.get("description","")[:80])
proc.terminate()
