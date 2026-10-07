#!/usr/bin/env python3
"""Minimalny klient LSP po stdio: ramkowanie Content-Length, JSON-RPC 2.0.
Dziala z dowolnym serwerem LSP uruchomionym jako proces potomny (csharp-ls,
zls, ...). Automatycznie odpowiada na typowe zadania serwer->klient
(workspace/configuration), zeby nie zawiesic sesji.
"""
import json
import queue
import subprocess
import sys
import threading
import time


class LspClient:
    def __init__(self, cmd, cwd=None, log_path=None, env=None):
        self.proc = subprocess.Popen(
            cmd, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, bufsize=0, env=env,
        )
        self._id = 0
        self._q = queue.Queue()
        self._log = open(log_path, "wb") if log_path else None
        self.stderr_lines = []
        threading.Thread(target=self._read_loop, daemon=True).start()
        threading.Thread(target=self._stderr_loop, daemon=True).start()

    def _stderr_loop(self):
        for line in iter(self.proc.stderr.readline, b""):
            self.stderr_lines.append(line)

    def _read_loop(self):
        buf = b""
        while True:
            chunk = self.proc.stdout.read(1)
            if not chunk:
                break
            buf += chunk
            if buf.endswith(b"\r\n\r\n"):
                headers = buf.decode("ascii", "replace")
                length = 0
                for h in headers.split("\r\n"):
                    if h.lower().startswith("content-length"):
                        length = int(h.split(":")[1].strip())
                body = b""
                while len(body) < length:
                    part = self.proc.stdout.read(length - len(body))
                    if not part:
                        break
                    body += part
                if self._log:
                    self._log.write(b"<<< " + body + b"\n")
                    self._log.flush()
                try:
                    msg = json.loads(body.decode("utf-8"))
                except Exception:
                    msg = {"_raw": body.decode("utf-8", "replace")}
                self._q.put(msg)
                buf = b""

    def _send(self, obj):
        data = json.dumps(obj).encode("utf-8")
        header = ("Content-Length: %d\r\n\r\n" % len(data)).encode("ascii")
        if self._log:
            self._log.write(b">>> " + data + b"\n")
            self._log.flush()
        self.proc.stdin.write(header + data)
        self.proc.stdin.flush()

    def notify(self, method, params=None):
        self._send({"jsonrpc": "2.0", "method": method, "params": params or {}})

    def request(self, method, params=None, timeout=20):
        self._id += 1
        my_id = self._id
        self._send({"jsonrpc": "2.0", "id": my_id, "method": method, "params": params or {}})
        return self._wait_for_id(my_id, timeout)

    def _wait_for_id(self, my_id, timeout):
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                msg = self._q.get(timeout=0.5)
            except queue.Empty:
                continue
            if isinstance(msg, dict) and msg.get("id") == my_id and "method" not in msg:
                return msg
            self._dispatch_if_server_request(msg)
        raise TimeoutError("brak odpowiedzi na id=%s w %ss" % (my_id, timeout))

    def _dispatch_if_server_request(self, msg):
        if isinstance(msg, dict) and "method" in msg and "id" in msg:
            method = msg["method"]
            result = None
            if method == "workspace/configuration":
                result = [None for _ in msg.get("params", {}).get("items", [])]
            self._send({"jsonrpc": "2.0", "id": msg["id"], "result": result})

    def drain(self, duration=2.0):
        """Zbiera notyfikacje/zadania serwera przez `duration` sekund (np. publishDiagnostics)."""
        out = []
        deadline = time.time() + duration
        while time.time() < deadline:
            try:
                msg = self._q.get(timeout=0.2)
            except queue.Empty:
                continue
            self._dispatch_if_server_request(msg)
            out.append(msg)
        return out

    def request_polling(self, method, params, tries=10, interval=3, timeout=10):
        """Ponawia zadanie co `interval` s, az odpowiedz bedzie niepusta (przydatne,
        gdy serwer (np. csharp-ls) wciaz laduje projekt w tle)."""
        last = None
        for _ in range(tries):
            last = self.request(method, params, timeout=timeout)
            res = last.get("result")
            if res:
                return last
            time.sleep(interval)
        return last

    def shutdown(self):
        try:
            self.request("shutdown", {}, timeout=5)
            self.notify("exit")
        except Exception:
            pass
        time.sleep(0.3)
        try:
            self.proc.terminate()
        except Exception:
            pass
