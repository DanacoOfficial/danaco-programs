#!/usr/bin/env python3
"""Surowy klient protokolu MI (GDB/MI) do netcoredbg: linia tekstu = jedno
polecenie, odpowiedzi to linie zaczynajace sie od ^ (wynik) / * (zdarzenie
asynchroniczne, np. zatrzymanie na pulapce) / (gdb) (znak zachety).
Cel exec musi byc apphostem (plik wykonywalny bez rozszerzenia obok .dll),
nie samym .dll -- inaczej -exec-run konczy sie ^error,msg="Error: 0x80070002"."""
import subprocess
import sys
import threading
import queue
import time

cmd = ["netcoredbg", "--interpreter=mi"]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, bufsize=1, text=True)
q = queue.Queue()


def reader():
    for line in iter(proc.stdout.readline, ""):
        q.put(line.rstrip("\n"))


threading.Thread(target=reader, daemon=True).start()


def send(line):
    print(">>>", line)
    proc.stdin.write(line + "\n")
    proc.stdin.flush()


def wait_for(predicate, timeout=15):
    deadline = time.time() + timeout
    collected = []
    while time.time() < deadline:
        try:
            line = q.get(timeout=0.3)
        except queue.Empty:
            continue
        print("<<<", line)
        collected.append(line)
        if predicate(line):
            return line
    raise TimeoutError("nie doczekano sie warunku (zebrano %d linii)" % len(collected))


exe = sys.argv[1] if len(sys.argv) > 1 else "bin/Debug/net10.0/Kalkulator"

wait_for(lambda l: l.strip() == "(gdb)", timeout=5)
send("-file-exec-and-symbols %s" % exe)
wait_for(lambda l: l.startswith("^done") or l.startswith("^error"))
send("-break-insert Program.cs:10")
wait_for(lambda l: l.startswith("^done") or l.startswith("^error"))
send("-exec-run")

# Pierwsze zatrzymanie to zwykle "entry-point-hit" (start Main) -- to NIE jest
# jeszcze nasza pulapka. Kontynuuj, az powod to "breakpoint-hit".
while True:
    stopped = wait_for(lambda l: l.startswith("*stopped"), timeout=15)
    if 'reason="breakpoint-hit"' in stopped:
        break
    send("-exec-continue")
    wait_for(lambda l: l.startswith("^running"))

print("=== zatrzymano na pulapce, odczyt zmiennych lokalnych ramki ===")
send("-stack-list-variables --thread 1 --frame 0 1")
wait_for(lambda l: l.startswith("^done") or l.startswith("^error"))
send("-var-create - * netto")
wait_for(lambda l: l.startswith("^done") or l.startswith("^error"))
send("-var-create - * brutto")
wait_for(lambda l: l.startswith("^done") or l.startswith("^error"))

send("-exec-continue")
wait_for(lambda l: l.startswith("^running"))
wait_for(lambda l: l.startswith("*stopped") or "exited" in l.lower(), timeout=15)

send("-gdb-exit")
time.sleep(1)
try:
    proc.terminate()
except Exception:
    pass
