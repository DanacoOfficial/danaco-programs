# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Widok wyniku `danaco_programs_run`: postęp trzech faz, odnośniki `resource_link` z rodzajem pliku, podgląd obrazu i pole `preview`.

Serwer danaco-programs-mcp po stdio w trybie local na tymczasowym katalogu wymiany; wykonanie lokalne, więc testy nie dotykają nexusa.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
MCP = TESTS.parent
import sys  # noqa: E402

sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(MCP))

import result_snapshot  # noqa: E402

SERVER = MCP / "danaco-programs-mcp.py"
RUN = "danaco_programs_run"
PNG = next((TESTS / "snapshots" / "fixtures").glob("*.png"))
FAST_PROGRESS = {"DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS": "0", "DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS": "100"}
HEADER = r"Zadanie \d{8}-\d{6}-[0-9a-f]{6} na danaco-nexus \(lokalnie\): kod wyjścia 0, czas \d+\.\d s\."


class RunServer:
    """Proces serwera programów; `call` zwraca (powiadomienia postępu, odpowiedź)."""

    def __init__(self, tmp: str, extra_env: dict[str, str] | None = None, assignment: dict | None = None) -> None:
        env = result_snapshot.server_environment(tmp, False)
        env.update({"DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT": "1", **(extra_env or {})})
        if assignment is not None:
            Path(env["DANACO_ASSIGNMENT"]).write_text(json.dumps(assignment), encoding="utf-8")
        self.process = subprocess.Popen(["env", "-i", *[f"{key}={value}" for key, value in env.items()], "/usr/bin/python3", "-I", str(SERVER)],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=tmp)
        self.next_id = 0
        self.call_raw("initialize", {"protocolVersion": "2025-06-18"})

    def call_raw(self, method: str, params: dict) -> tuple[list[dict], dict]:
        self.next_id += 1
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params}) + "\n")
        self.process.stdin.flush()
        notifications: list[dict] = []
        while True:
            message = json.loads(self.process.stdout.readline())
            if message.get("id") == self.next_id:
                return notifications, message
            notifications.append(message)

    def call(self, arguments: dict, token: object = None) -> tuple[list[dict], dict]:
        params: dict = {"name": RUN, "arguments": arguments}
        if token is not None:
            params["_meta"] = {"progressToken": token}
        notifications, response = self.call_raw("tools/call", params)
        return [n for n in notifications if n.get("method") == "notifications/progress"], response["result"]

    def close(self) -> None:
        self.process.stdin.close()
        try:
            self.process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.process.kill()


class RunViewCase(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = tempfile.TemporaryDirectory(prefix="run-view-")
        self.addCleanup(self.dir.cleanup)
        self.tmp = self.dir.name

    def server(self, extra_env: dict[str, str] | None = None, assignment: dict | None = None) -> RunServer:
        server = RunServer(self.tmp, extra_env, assignment)
        self.addCleanup(server.close)
        return server

    def results(self, name: str) -> str:
        return str(Path(self.tmp) / name)


class ProgressTests(RunViewCase):
    def test_three_phases_end_with_final_message(self):
        notifications, result = self.server(FAST_PROGRESS).call(
            {"command": "printf a > $OUTPUT_DIR/a.txt; printf b > $OUTPUT_DIR/b.png", "results_dir": self.results("w1")}, token="t1")
        self.assertGreaterEqual(len(notifications), 2)
        params = [n["params"] for n in notifications]
        self.assertTrue(all(p["progressToken"] == "t1" for p in params))
        self.assertTrue(params[0]["message"].startswith("1/3 wysyłam pliki"))
        self.assertTrue(params[-1]["message"].startswith("3/3 pobieram wyniki (2 plików, 0.0 MB)"), params[-1])
        self.assertEqual((params[-1]["progress"], params[-1]["total"]), (3, 3))
        self.assertFalse(result["isError"])

    def test_many_files_report_each_file(self):
        sources = []
        for index in range(7):
            source = Path(self.tmp) / f"we{index}.txt"
            source.write_text("x", encoding="utf-8")
            sources.append(str(source))
        notifications, result = self.server({**FAST_PROGRESS, "DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS": "100"}).call(
            {"command": "true", "files": sources, "results_dir": self.results("w-many")}, token=5)
        self.assertFalse(result["isError"])
        messages = [n["params"].get("message", "") for n in notifications]
        self.assertEqual(messages[-1][:3], "3/3")
        self.assertTrue(any(m.startswith("1/3 wysyłam pliki (") for m in messages))

    def test_no_token_no_notifications(self):
        notifications, _ = self.server(FAST_PROGRESS).call({"command": "true", "results_dir": self.results("w-bez")})
        self.assertEqual(notifications, [])

    def test_blocked_has_no_blocks_and_no_progress(self):
        server = self.server(FAST_PROGRESS, {"categories": ["data"], "all": False})
        notifications, result = server.call({"command": "ffmpeg9 -version"}, token="t2")
        self.assertEqual(result["structuredContent"]["type"], "blocked")
        self.assertTrue(result["isError"])
        self.assertEqual([block["type"] for block in result["content"]], ["text"])
        self.assertEqual(notifications, [])


class LinksTests(RunViewCase):
    def test_existing_call_text_unchanged_and_links_with_kind(self):
        results = self.results("w2")
        server = self.server()
        _, result = server.call({"command": "printf a > $OUTPUT_DIR/a.txt; printf b > $OUTPUT_DIR/b.png", "results_dir": results})
        text = result["content"][0]["text"].partition("\n")[2]
        self.assertRegex(text, rf"^{HEADER}\n\nWyniki: 2 plików, 0\.0 MB w {re.escape(results)}\n- {re.escape(results)}/a\.txt\n- {re.escape(results)}/b\.png$")
        blocks = result["content"]
        self.assertEqual([block["type"] for block in blocks], ["text", "resource_link", "resource_link"])
        self.assertEqual([(b["name"], b["description"]) for b in blocks[1:]], [("a.txt", "tekst, 1 B"), ("b.png", "obraz, 1 B")])
        self.assertEqual(blocks[1]["uri"], Path(results, "a.txt").as_uri())
        self.assertEqual(blocks[2]["mimeType"], "image/png")
        structured = result["structuredContent"]
        self.assertEqual(set(structured), {"type", "message", "exitCode", "durationMs", "bytes", "truncated", "stdoutPath", "stderrPath",
                                           "resultsDir", "files", "job"})
        records = [json.loads(line) for path in Path(self.tmp, "activity").rglob("structured.jsonl") for line in path.read_text(encoding="utf-8").splitlines()]
        runs = [r for r in records if r.get("tool") == RUN and r["data"].get("resultsDir") == results]
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0]["data"]["preview"], [{"name": "a.txt", "kind": "tekst", "bytes": 1}, {"name": "b.png", "kind": "obraz", "bytes": 1}])

    def test_simple_call_has_only_text_block(self):
        _, result = self.server().call({"command": "echo ok", "results_dir": self.results("w3")})
        self.assertRegex(result["content"][0]["text"].partition("\n")[2], rf"^{HEADER}\n\n--- stdout ---\nok\n\n\nWyniki: 0 plików, 0\.0 MB w ")
        self.assertEqual([block["type"] for block in result["content"]], ["text"])
        self.assertNotIn("preview", json.dumps(result["structuredContent"]))

    def test_saved_output_gets_full_output_links_first(self):
        results = self.results("w4")
        _, result = self.server().call({"command": "seq 1 5000; seq 1 3000 >&2; printf x > $OUTPUT_DIR/z.pdf", "results_dir": results})
        links = [block for block in result["content"] if block["type"] == "resource_link"]
        self.assertEqual([(b["name"], b["description"]) for b in links],
                         [("output-stdout.txt", "pełne stdout"), ("output-stderr.txt", "pełne stderr"), ("z.pdf", "pdf, 1 B")])

    def test_links_max_limits_blocks(self):
        _, result = self.server({"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX": "2"}).call(
            {"command": "seq 1 5000; seq 1 3000 >&2; printf a > $OUTPUT_DIR/a.txt", "results_dir": self.results("w5")})
        links = [block["name"] for block in result["content"] if block["type"] == "resource_link"]
        self.assertEqual(links, ["output-stdout.txt", "output-stderr.txt"])


class PreviewTests(RunViewCase):
    COMMAND = 'cp "$INPUT_DIR/image.png" "$OUTPUT_DIR/image.png"; printf a > "$OUTPUT_DIR/a.txt"'

    def setUp(self) -> None:
        super().setUp()
        self.image = str(Path(self.tmp) / "image.png")
        shutil.copy(PNG, self.image)

    def test_preview_image_between_text_and_links(self):
        server = self.server({"DANACO_CODE_CLI_TOOLS_PROGRAMS_RUN_PREVIEW_IMAGES": "1"})
        _, result = server.call({"command": self.COMMAND, "files": [self.image], "results_dir": self.results("w6")})
        self.assertEqual([block["type"] for block in result["content"]], ["text", "image", "resource_link", "resource_link"])
        image = result["content"][1]
        self.assertEqual(image["mimeType"], "image/png")
        self.assertTrue(image["data"])
        self.assertNotIn("content_blocks", result["structuredContent"])

    def test_preview_off_by_default(self):
        _, result = self.server().call({"command": self.COMMAND, "files": [self.image], "results_dir": self.results("w7")})
        self.assertEqual([block["type"] for block in result["content"]], ["text", "resource_link", "resource_link"])

    def test_no_preview_on_error(self):
        server = self.server({"DANACO_CODE_CLI_TOOLS_PROGRAMS_RUN_PREVIEW_IMAGES": "1"})
        _, result = server.call({"command": self.COMMAND + "; exit 3", "files": [self.image], "results_dir": self.results("w8")})
        self.assertNotIn("image", [block["type"] for block in result["content"]])


if __name__ == "__main__":
    unittest.main()
