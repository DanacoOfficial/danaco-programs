#!/usr/bin/env python3
"""Jedno zapytanie LSP o pozycję w pliku.
Użycie: lsp_zapytanie.py [--init JSON] [--czekaj S] METODA PLIK LINIA KOLUMNA [NOWA_NAZWA] -- SERWER...
METODA: definition | references | hover | rename | documentSymbol. LINIA/KOLUMNA liczone od 1."""
import json, os, pathlib, queue, subprocess, sys, threading, time
a = sys.argv[1:]; i = a.index('--'); opc, serwer = a[:i], a[i+1:]
init, czekaj = {}, 3.0
while opc and opc[0].startswith('--'):
    k = opc.pop(0); v = opc.pop(0)
    if k == '--init': init = json.loads(v)
    elif k == '--czekaj': czekaj = float(v)
metoda, plik, linia, kol = opc[0], pathlib.Path(opc[1]).resolve(), int(opc[2]) - 1, int(opc[3]) - 1
nowa = opc[4] if len(opc) > 4 else None
p = subprocess.Popen(serwer, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
q = queue.Queue()
def czytaj():
    while True:
        h = b''
        while b'\r\n\r\n' not in h:
            c = p.stdout.read(1)
            if not c: return
            h += c
        n = int([l for l in h.split(b'\r\n') if l.lower().startswith(b'content-length')][0].split(b':')[1])
        q.put(json.loads(p.stdout.read(n)))
threading.Thread(target=czytaj, daemon=True).start()
def wyslij(o):
    b = json.dumps(o).encode(); p.stdin.write(b'Content-Length: %d\r\n\r\n' % len(b) + b); p.stdin.flush()
def czekaj_na(id_, limit=60):
    t0 = time.time()
    while time.time() - t0 < limit:
        try: m = q.get(timeout=0.2)
        except queue.Empty: continue
        if m.get('id') == id_ and ('result' in m or 'error' in m): return m
        if 'id' in m and 'method' in m: wyslij({"jsonrpc":"2.0","id":m['id'],"result":None})
    return {"error": "timeout"}
root = pathlib.Path.cwd().as_uri()
wyslij({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":os.getpid(),"rootUri":root,"capabilities":{},"initializationOptions":init}})
r = czekaj_na(1)
if 'error' in r: print(json.dumps(r, ensure_ascii=False)); sys.exit(2)
wyslij({"jsonrpc":"2.0","method":"initialized","params":{}})
lang = {'.ts':'typescript','.tsx':'typescriptreact','.js':'javascript','.zig':'zig','.py':'python'}.get(plik.suffix,'plaintext')
wyslij({"jsonrpc":"2.0","method":"textDocument/didOpen","params":{"textDocument":{"uri":plik.as_uri(),"languageId":lang,"version":1,"text":plik.read_text()}}})
time.sleep(czekaj)
pos = {"textDocument":{"uri":plik.as_uri()},"position":{"line":linia,"character":kol}}
if metoda == 'references': pos["context"] = {"includeDeclaration": True}
if metoda == 'rename': pos["newName"] = nowa
if metoda == 'documentSymbol': pos = {"textDocument":{"uri":plik.as_uri()}}
wyslij({"jsonrpc":"2.0","id":2,"method":"textDocument/"+metoda,"params":pos})
r = czekaj_na(2)
print(json.dumps(r.get('result', r), ensure_ascii=False, indent=1)[:3000])
wyslij({"jsonrpc":"2.0","id":3,"method":"shutdown"}); wyslij({"jsonrpc":"2.0","method":"exit"})
try: p.wait(timeout=3)
except subprocess.TimeoutExpired: p.kill()
