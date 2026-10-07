#!/usr/bin/env python3
"""Wsadowa diagnostyka plików przez serwer LSP.
Użycie: lsp_diagnostyka.py [--czekaj S] [--ustawienia JSON] [--jezyk ID] PLIK... -- POLECENIE_SERWERA...
Wypisuje: plik:linia:kolumna: poziom [źródło] komunikat. Kod wyjścia 1, gdy jest choć jeden błąd."""
import json, os, subprocess, sys, threading, time, pathlib, queue

def parsuj_argumenty(argv):
    i = argv.index('--'); opcje, serwer = argv[:i], argv[i+1:]
    czekaj, ustawienia, jezyk, pliki = 4.0, {}, None, []
    it = iter(opcje)
    for a in it:
        if a == '--czekaj': czekaj = float(next(it))
        elif a == '--ustawienia': ustawienia = json.loads(next(it))
        elif a == '--jezyk': jezyk = next(it)
        else: pliki.append(pathlib.Path(a).resolve())
    return czekaj, ustawienia, jezyk, pliki, serwer

def main():
    czekaj, ustawienia, jezyk, pliki, serwer = parsuj_argumenty(sys.argv[1:])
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
    root = pathlib.Path(os.path.commonpath([str(f.parent) for f in pliki])).as_uri()
    wyslij({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":os.getpid(),"rootUri":root,
           "capabilities":{"textDocument":{"publishDiagnostics":{}}, "workspace":{"configuration":True}},
           "initializationOptions":ustawienia}})
    t0 = time.time()
    while time.time() - t0 < 30:          # czekaj na odpowiedź initialize — część serwerów gubi wcześniejsze komunikaty
        try: m = q.get(timeout=0.2)
        except queue.Empty: continue
        if m.get('id') == 1 and 'result' in m: break
    wyslij({"jsonrpc":"2.0","method":"initialized","params":{}})
    if ustawienia: wyslij({"jsonrpc":"2.0","method":"workspace/didChangeConfiguration","params":{"settings":ustawienia}})
    for f in pliki:
        lang = jezyk or {'.yaml':'yaml','.yml':'yaml','.sh':'shellscript','.bash':'shellscript','.java':'java'}.get(f.suffix,'plaintext')
        wyslij({"jsonrpc":"2.0","method":"textDocument/didOpen","params":{"textDocument":{
            "uri":f.as_uri(),"languageId":lang,"version":1,"text":f.read_text()}}})
    diag, koniec = {}, time.time() + czekaj
    while time.time() < koniec:
        try: m = q.get(timeout=0.2)
        except queue.Empty: continue
        if m.get('method') == 'textDocument/publishDiagnostics':
            diag[m['params']['uri']] = m['params']['diagnostics']
        elif m.get('method') == 'workspace/configuration' and 'id' in m:
            wyslij({"jsonrpc":"2.0","id":m['id'],"result":[ustawienia.get(x.get('section',''), ustawienia) for x in m['params']['items']]})
        elif 'id' in m and 'method' in m:
            wyslij({"jsonrpc":"2.0","id":m['id'],"result":None})
    poziomy = {1:'błąd',2:'ostrzeżenie',3:'informacja',4:'wskazówka'}
    bledy = 0
    for f in pliki:
        for d in diag.get(f.as_uri(), []):
            s = d['range']['start']; poz = poziomy.get(d.get('severity',1),'?'); bledy += d.get('severity',1) == 1
            print(f"{f.name}:{s['line']+1}:{s['character']+1}: {poz} [{d.get('source','')}{':'+str(d['code']) if d.get('code') else ''}] {d['message'].splitlines()[0]}")
    wyslij({"jsonrpc":"2.0","id":99,"method":"shutdown"}); wyslij({"jsonrpc":"2.0","method":"exit"})
    try: p.wait(timeout=3)
    except subprocess.TimeoutExpired: p.kill()
    sys.exit(1 if bledy else 0)

main()
