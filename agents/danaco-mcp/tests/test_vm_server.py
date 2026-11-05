# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy serwerów MCP maszyn wirtualnych (danaco-vm-mcp.py na rdzeniu mcp_core): lista narzędzi każdej puli, zdolności rdzenia,
budowa polecenia `danaco-vm`, znacznik błędu przy kodzie wyjścia różnym od 0, błędy argumentów i zrzut ekranu jako blok obrazu.

Backend `danaco-vm` jest mockiem w katalogu tymczasowym (skrypt sh na początku PATH), więc testy nie dotykają maszyn."""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MCP = Path(__file__).resolve().parents[1]
SERVERS = {"windows": MCP / "danaco-vm-windows-mcp.py", "android": MCP / "danaco-vm-android-mcp.py",
           "linux": MCP / "danaco-vm-linux-mcp.py", "design-studio": MCP / "danaco-vm-design-studio-mcp.py"}
EXPECTED = {
    "windows": ["info", "status", "start", "stop", "exec", "upload", "get", "screenshot", "input"],
    "android": ["info", "status", "start", "stop", "exec", "upload", "get", "screenshot", "input", "install", "run", "ui", "logcat"],
    "linux": ["info", "status", "start", "stop", "exec", "upload", "get"],
    "design-studio": ["info", "status", "start", "stop", "exec", "upload", "get", "screenshot", "input", "sheet", "render", "preview",
                      "profile"],
}
FAKE_VM = """#!/bin/sh
# mock danaco-vm: wypisuje argumenty; kod wyjścia 3 dla polecenia „fail”; operacja ekran zapisuje plik
echo "args: $*"
for last; do :; done
case "$*" in *ekran*) printf 'PNG' > "$last" ;; esac
case "$*" in *fail*) exit 3 ;; esac
exit 0
"""


class VmServerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        (root / "bin").mkdir()
        fake = root / "bin" / "danaco-vm"
        fake.write_text(FAKE_VM, encoding="utf-8")
        fake.chmod(0o755)
        self.env = {"PATH": f"{root / 'bin'}:/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(root), "TMPDIR": str(root),
                    "DANACO_CATALOG": str(root / "catalog")}

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def session(self, pool: str, calls: list[tuple[str, dict]]) -> dict[int, dict]:
        lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                 {"jsonrpc": "2.0", "method": "notifications/initialized"},
                 {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
        lines += [{"jsonrpc": "2.0", "id": 10 + i, "method": "tools/call", "params": {"name": name, "arguments": arguments}}
                  for i, (name, arguments) in enumerate(calls)]
        out = subprocess.run([sys.executable, "-I", str(SERVERS[pool])], input="\n".join(json.dumps(m) for m in lines) + "\n", text=True,
                             capture_output=True, env=self.env, timeout=60, check=True).stdout
        return {message["id"]: message for message in map(json.loads, out.splitlines()) if "id" in message}

    @staticmethod
    def text(response: dict) -> str:
        return response["result"]["content"][0]["text"].partition("\n")[2]  # pierwszy wiersz niesie znak Danaco

    def test_every_pool_lists_its_tools_and_declares_core_capabilities(self):
        for pool in SERVERS:
            with self.subTest(pool=pool):
                answers = self.session(pool, [])
                init = answers[1]["result"]
                self.assertEqual(init["serverInfo"], {"name": f"danaco-vm-{pool}", "version": "1.1.0"})
                self.assertTrue({"tools", "logging", "resources"} <= set(init["capabilities"]))
                self.assertEqual([t["name"] for t in answers[2]["result"]["tools"]], EXPECTED[pool])
                self.assertIn("jednorazowa sesja", init["instructions"])

    def test_exec_builds_the_backend_command(self):
        answers = self.session("linux", [("exec", {"job": "job1", "command": "ls -la", "timeout_s": 30})])
        result = answers[10]["result"]
        self.assertFalse(result["isError"])
        self.assertIn("args: --zadanie job1 linux shell ls -la --czas 30", self.text(answers[10]))

    def test_design_studio_start_maps_public_names_to_backend_arguments(self):
        answers = self.session("design-studio", [("start", {"job": "j", "profile": "graphics", "project": "/danaco-nexus/danaco-projects/x"})])
        self.assertIn("args: --zadanie j design-studio start --profil grafika --projekt /danaco-nexus/danaco-projects/x", self.text(answers[10]))

    def test_nonzero_exit_code_is_reported_as_error(self):
        answers = self.session("windows", [("exec", {"job": "j", "command": "fail"})])
        self.assertTrue(answers[10]["result"]["isError"])
        self.assertTrue(self.text(answers[10]).startswith("kod wyjścia: 3\n"))

    def test_argument_errors_are_reported_with_a_sentence(self):
        answers = self.session("linux", [("exec", {}), ("exec", {"command": "x", "pole_spoza_schematu": 1}), ("get", {"paths": [], "target_dir": "/t"})])
        for id_ in (10, 11, 12):
            self.assertTrue(answers[id_]["result"]["isError"], id_)
            self.assertIn("Błąd argumentów:", self.text(answers[id_]), id_)

    def test_unknown_tool_is_rejected(self):
        answers = self.session("linux", [("screenshot", {})])
        self.assertEqual(answers[10]["error"]["code"], -32602)  # maszyna bez grafiki nie ma tego narzędzia

    def test_screenshot_returns_text_and_image_block(self):
        target = Path(self.tmp.name) / "screen.png"
        answers = self.session("windows", [("screenshot", {"job": "j", "path": str(target)})])
        content = answers[10]["result"]["content"]
        self.assertFalse(answers[10]["result"]["isError"])
        self.assertEqual([block["type"] for block in content], ["text", "image"])
        self.assertIn(f"zrzut: {target}", content[0]["text"])
        self.assertEqual(content[1]["mimeType"], "image/png")
        self.assertEqual(base64.b64decode(content[1]["data"]), b"PNG")

    def test_missing_backend_is_reported(self):
        self.env["PATH"] = "/usr/bin:/bin"
        answers = self.session("linux", [("status", {"job": "j"})])
        self.assertTrue(answers[10]["result"]["isError"])
        self.assertIn("kod wyjścia: 127", self.text(answers[10]))
        self.assertIn("Nie znaleziono polecenia danaco-vm", self.text(answers[10]))


if __name__ == "__main__":
    unittest.main()
