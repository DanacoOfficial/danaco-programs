#!/usr/bin/env python3
"""Minimalny prober LSP: wysyla initialize+initialized przez stdio, TRZYMA stdin otwarte
(tak jak prawdziwy klient), czyta stdout w osobnym watku, potem zamyka stdin i czeka na wyjscie.
Uzycie: python3 lsp_probe.py POLECENIE ARG..."""
import json, subprocess, sys, threading, time


def frame(msg):
    body = json.dumps(msg).encode("utf-8")
    return f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body


def reader(pipe, buf):
    while True:
        chunk = pipe.read(4096)
        if not chunk:
            break
        buf.append(chunk)


def parse_all(data):
    idx, out = 0, []
    while True:
        sep = data.find(b"\r\n\r\n", idx)
        if sep == -1:
            break
        header = data[idx:sep].decode("ascii", errors="replace")
        length = next(
            (int(l.split(":", 1)[1].strip()) for l in header.split("\r\n")
             if l.lower().startswith("content-length:")),
            None,
        )
        if length is None:
            break
        body = data[sep + 4: sep + 4 + length]
        idx = sep + 4 + length
        try:
            out.append(json.loads(body))
        except Exception:
            out.append({"_raw": repr(body[:200])})
    return out


def main():
    cmd = sys.argv[1:]
    init_req = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                "params": {"processId": None, "rootUri": None, "capabilities": {}}}
    initialized = {"jsonrpc": "2.0", "method": "initialized", "params": {}}

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    buf = []
    t = threading.Thread(target=reader, args=(proc.stdout, buf), daemon=True)
    t.start()

    proc.stdin.write(frame(init_req))
    proc.stdin.flush()
    time.sleep(2.0)
    proc.stdin.write(frame(initialized))
    proc.stdin.flush()
    time.sleep(1.5)

    print(f"[probe] po 3.5s (stdin nadal otwarte): {len(parse_all(b''.join(buf)))} wiadomosci")

    proc.stdin.close()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
    t.join(timeout=2)

    msgs = parse_all(b"".join(buf))
    print(f"[probe] PO ZAMKNIECIU stdin, kod wyjscia={proc.returncode}: {len(msgs)} wiadomosci razem")
    for i, m in enumerate(msgs, 1):
        print(f"  {i}: {json.dumps(m)[:300]}")
    print(f"[probe] stderr: {proc.stderr.read()[:400]!r}")


main()
