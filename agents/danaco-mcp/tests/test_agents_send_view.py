# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy bloków `resource_link` wyniku `danaco_agent_send` (serwer `danaco-agents-mcp`).

Bez prawdziwego agenta: rejestr i katalogi agentów w katalogu tymczasowym, proces w tle jest mockiem (jak w `test_agents_watch.py`)."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
MCP = TESTS.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(MCP))
import mcp_environment  # noqa: E402

sys.path[:0] = [str(MCP), str(TESTS), str(Path(mcp_environment.config_root()) / "danaco-server-config" / "hooks" / "work-mode" / "scripts")]

import agent_watch as W  # noqa: E402
import background_agents as A  # noqa: E402
from test_agents_watch import RESULT_TEXT, SESSION, TOOLS_LIST_SHA256, WatchCase  # noqa: E402,F401

STATUS_URI = "danaco://agent/1/status"
RESULT_URI = "danaco://agent/1/result"


def dead_pid() -> int:
    process = subprocess.Popen(["true"])
    process.wait()
    return process.pid


class SendViewTests(WatchCase):
    def call_send(self, number: int, text: str) -> dict:
        return self.request("tools/call", {"name": "danaco_agent_send", "arguments": {"number": number, "text": text}})["result"]

    def links_of(self, result: dict) -> list[dict]:
        return [block for block in result["content"] if block["type"] == "resource_link"]

    def test_message_to_working_agent_has_status_link_only(self) -> None:
        self.started()
        result = self.call_send(1, "kolejna wiadomość")
        self.assertFalse(result["isError"])
        self.assertEqual([block["type"] for block in result["content"]], ["text", "resource_link"])
        link = result["content"][1]
        self.assertEqual((link["uri"], link["description"], link["mimeType"]), (STATUS_URI, "stan agenta", "text/markdown"))
        text = result["content"][0]["text"]
        self.assertTrue(text.endswith("Wiadomość trafi do działającego agenta przy jego najbliższym kroku."))
        self.assertNotIn("Wznowiono", text)

    def test_text_is_identical_with_links_disabled(self) -> None:
        self.started()
        with_links = self.call_send(1, "treść wiadomości")["content"][0]["text"]
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS": "0"}):
            plain = self.call_send(1, "treść wiadomości")
        self.assertEqual([block["type"] for block in plain["content"]], ["text"])
        self.assertEqual(plain["content"][0]["text"], with_links)

    def test_resume_of_finished_agent_has_status_and_result_links(self) -> None:
        self.started()
        self.write_result()
        self.set_state(1, "zakonczony", koniec=A.teraz(), pid_runnera=dead_pid())
        W.stop()
        result = self.call_send(1, "kolejny etap")
        self.assertFalse(result["isError"])
        self.assertEqual([block["type"] for block in result["content"]], ["text", "resource_link", "resource_link"])
        self.assertEqual([block["uri"] for block in self.links_of(result)], [STATUS_URI, RESULT_URI])
        self.assertEqual(self.links_of(result)[1]["description"], "poprzedni wynik agenta")
        self.assertIn("Wznowiono zakończonego agenta (--resume) z tą wiadomością.", result["content"][0]["text"])
        self.assertTrue(W.running())

    def test_resume_without_result_file_has_status_link_only(self) -> None:
        self.started()
        self.set_state(1, "zakonczony", koniec=A.teraz(), pid_runnera=dead_pid())
        result = self.call_send(1, "kolejny etap")
        self.assertEqual([block["uri"] for block in self.links_of(result)], [STATUS_URI])
        self.assertIn("Wznowiono", result["content"][0]["text"])

    def test_unknown_agent_is_error_without_links(self) -> None:
        self.started()
        result = self.call_send(999, "x")
        self.assertTrue(result["isError"])
        self.assertEqual([block["type"] for block in result["content"]], ["text"])
        self.assertEqual(self.links_of(result), [])

    def test_links_are_readable_resources(self) -> None:
        self.started()
        self.write_result()
        self.set_state(1, "zakonczony", koniec=A.teraz(), pid_runnera=dead_pid())
        for link in self.links_of(self.call_send(1, "dalej")):
            self.assertIn("contents", self.read_resource(link["uri"])["result"], link["uri"])


class SendContractTests(unittest.TestCase):
    def test_tools_list_unchanged(self) -> None:
        import test_agents_watch as watch
        digest = hashlib.sha256(json.dumps(watch.AGENTS.tools_list(), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        self.assertEqual(digest, TOOLS_LIST_SHA256)


if __name__ == "__main__":
    unittest.main()
