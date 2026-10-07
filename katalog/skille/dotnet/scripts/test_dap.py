#!/usr/bin/env python3
"""Szybki test netcoredbg --interpreter=vscode (DAP). Ramkowanie
Content-Length identyczne jak LSP, ale ksztalt komunikatu inny: pola
seq/type/command/arguments (request) i seq/type/request_seq/success/body
(response) zamiast jsonrpc/method/params/id."""
import json
import os
import subprocess
import sys
import threading
import queue
import time

EXE = os.path.abspath(sys.argv[1])
SRC = os.path.abspath(sys.argv[2])

proc = subprocess.Popen(["netcoredbg", "--interpreter=vscode"], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
q = queue.Queue()
_seq = 0


def read_loop():
    buf = b""
    while True:
        chunk = proc.stdout.read(1)
        if not chunk:
            break
        buf += chunk
        if buf.endswith(b"\r\n\r\n"):
            length = int([h for h in buf.decode("ascii", "replace").split("\r\n")
                          if h.lower().startswith("content-length")][0].split(":")[1])
            body = b""
            while len(body) < length:
                part = proc.stdout.read(length - len(body))
                if not part:
                    break
                body += part
            q.put(json.loads(body.decode("utf-8")))
            buf = b""


threading.Thread(target=read_loop, daemon=True).start()


def send(obj):
    global _seq
    _seq += 1
    obj["seq"] = _seq
    data = json.dumps(obj).encode("utf-8")
    header = ("Content-Length: %d\r\n\r\n" % len(data)).encode("ascii")
    proc.stdin.write(header + data)
    proc.stdin.flush()
    return _seq


def request(command, arguments=None, timeout=10):
    my_seq = send({"type": "request", "command": command, "arguments": arguments or {}})
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            msg = q.get(timeout=0.3)
        except queue.Empty:
            continue
        if msg.get("type") == "response" and msg.get("request_seq") == my_seq:
            return msg
    raise TimeoutError("brak odpowiedzi na %s" % command)


def wait_event(name, timeout=15):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            msg = q.get(timeout=0.3)
        except queue.Empty:
            continue
        if msg.get("type") == "event" and msg.get("event") == name:
            return msg
    raise TimeoutError("brak zdarzenia %s" % name)


r = request("initialize", {"clientID": "test", "adapterID": "netcoredbg",
                            "linesStartAt1": True, "columnsStartAt1": True, "pathFormat": "path"})
print("initialize success:", r.get("success"))

send({"type": "request", "command": "launch", "arguments": {"program": EXE, "stopAtEntry": False}})
wait_event("initialized", timeout=10)

bp = request("setBreakpoints", {"source": {"path": SRC}, "breakpoints": [{"line": 10}]})
print("setBreakpoints:", json.dumps(bp.get("body"), ensure_ascii=False))

request("configurationDone", {})

stopped = wait_event("stopped", timeout=15)
print("stopped:", json.dumps(stopped, ensure_ascii=False))

tid = stopped["body"]["threadId"]
trace = request("stackTrace", {"threadId": tid})
frame_id = trace["body"]["stackFrames"][0]["id"]
scopes = request("scopes", {"frameId": frame_id})
var_ref = scopes["body"]["scopes"][0]["variablesReference"]
variables = request("variables", {"variablesReference": var_ref})
print("variables:", json.dumps(variables.get("body"), ensure_ascii=False))

send({"type": "request", "command": "disconnect", "arguments": {}})
time.sleep(0.5)
try:
    proc.terminate()
except Exception:
    pass
