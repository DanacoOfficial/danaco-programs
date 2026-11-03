# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy zamykania serwera po końcu wejścia i odporności pętli JSON-RPC na komunikaty niebędące obiektami."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

MCP = Path(__file__).resolve().parents[1]

HUNG_SERVER = """
import sys, threading
sys.path.insert(0, {mcp!r})
import mcp_core as core
core.SHUTDOWN_GRACE_S = {grace}
def hang(arg):
    threading.Event().wait()
def quick(arg):
    return "gotowe"
tools = lambda: {{
    "danaco_hang": (hang, "Zawieszone", "Opis.", core.schema({{}}), {{}}, None),
    "danaco_quick": (quick, "Szybkie", "Opis.", core.schema({{}}), {{}}, None)}}
core.Server("s", "1", tools, "i").serve()
"""


def call(id_: int, name: str) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": id_, "method": "tools/call", "params": {"name": name, "arguments": {}}})


class ShutdownTests(unittest.TestCase):
    def run_server(self, messages: list[str], grace: float = 0.5) -> tuple[subprocess.CompletedProcess[str], float]:
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "server.py"
            script.write_text(textwrap.dedent(HUNG_SERVER).format(mcp=str(MCP), grace=grace), encoding="utf-8")
            environment = dict(os.environ, DANACO_MCP_ENVIRONMENT_FILTERED="1")
            started = time.monotonic()
            done = subprocess.run([sys.executable, str(script)], input="\n".join(messages) + "\n", text=True, capture_output=True,
                                  env=environment, timeout=30, check=False)
        return done, time.monotonic() - started

    def test_hung_call_does_not_keep_the_process_alive_after_input_closes(self):
        done, elapsed = self.run_server([call(1, "danaco_quick"), call(2, "danaco_hang")])
        self.assertEqual(done.returncode, 0)
        self.assertLess(elapsed, 10)
        replies = [json.loads(line) for line in done.stdout.splitlines()]
        self.assertEqual([reply["id"] for reply in replies], [1])
        self.assertEqual(replies[0]["result"]["content"][0]["text"].partition("\n")[2], "gotowe")

    def test_calls_finishing_within_the_grace_period_still_answer(self):
        done, _ = self.run_server([call(1, "danaco_quick")], grace=5.0)
        self.assertEqual(done.returncode, 0)
        self.assertEqual(json.loads(done.stdout.splitlines()[0])["result"]["content"][0]["text"].partition("\n")[2], "gotowe")


class MalformedMessageTests(unittest.TestCase):
    def run_server(self, messages: list[str]) -> list[dict]:
        script = textwrap.dedent(f"""
            import sys
            sys.path.insert(0, {str(MCP)!r})
            import mcp_core as core
            core.Server("s", "1", lambda: {{}}, "i").serve()
        """)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "server.py"
            path.write_text(script, encoding="utf-8")
            done = subprocess.run([sys.executable, str(path)], input="\n".join(messages) + "\n", text=True, capture_output=True,
                                  env=dict(os.environ, DANACO_MCP_ENVIRONMENT_FILTERED="1"), timeout=30, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        return [json.loads(line) for line in done.stdout.splitlines()]

    def test_non_object_messages_and_params_get_errors_and_the_server_survives(self):
        replies = self.run_server(["123", '"napis"', '[1, {"jsonrpc":"2.0","id":4,"method":"ping"}]',
                                   '{"jsonrpc":"2.0","id":5,"method":"tools/list","params":"x"}',
                                   '{"jsonrpc":"2.0","id":6,"method":"ping"}'])
        codes = [reply.get("error", {}).get("code") for reply in replies]
        self.assertEqual(codes.count(-32600), 3)
        self.assertEqual(next(reply for reply in replies if reply["id"] == 5)["error"]["code"], -32602)
        self.assertEqual(next(reply for reply in replies if reply["id"] == 6)["result"], {})
        self.assertEqual(next(reply for reply in replies if reply["id"] == 4)["result"], {})


if __name__ == "__main__":
    unittest.main()
